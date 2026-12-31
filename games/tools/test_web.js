#!/usr/bin/env node
/* Headless test of the CrazyGames web builds made by build_web.py.
     node games/tools/test_web.js <out-dir> [game ...] [--nosdk] [--shots]
   For each game: serve <out-dir>/<game> with python http.server on 127.0.0.1, open it in Chromium (SwiftShader WebGL),
   click through to gameplay, and check
     (a) it reaches gameplay (CG.playing) with no page errors,
     (b) no outbound link / APK / website text is visible on the menu or in play,
     (c) bytes fetched until gameplay starts (and 8 s later),
   plus that the SDK calls arrive (a mock SDK is served for sdk.crazygames.com; --nosdk blocks it instead) and that a
   hidden tab sends gameplayStop. --shots saves a 1920x1080 screenshot per game in <out-dir>/shots/.
   Results: <out-dir>/test_report[_nosdk].json */
'use strict';
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const args = process.argv.slice(2);
const OUT = path.resolve(args.find(a => !a.startsWith('--')) || '/tmp/claude-0/s/466858583335/scratchpad/crazygames');
const NOSDK = args.includes('--nosdk');
const SHOTS = args.includes('--shots');
let games = args.filter(a => !a.startsWith('--')).slice(1);
if (!games.length) games = fs.readdirSync(OUT).filter(d => fs.existsSync(path.join(OUT, d, 'index.html'))).sort();

const SDK_URL = 'https://sdk.crazygames.com/crazygames-sdk-v3.js';
const MOCK_SDK = `(function(){var c=window.__sdkCalls=[];function f(n){return function(){c.push(n);}}
window.CrazyGames={SDK:{environment:'local',init:function(){c.push('init');return new Promise(function(r){setTimeout(r,30);});},
game:{loadingStart:f('loadingStart'),loadingStop:f('loadingStop'),gameplayStart:f('gameplayStart'),gameplayStop:f('gameplayStop'),happytime:f('happytime')},
ad:{requestAd:function(t,cb){cb&&cb.adFinished&&cb.adFinished();}}}};})();`;

// clicks needed to get from the title screen to gameplay (each: wait until the element is visible, then click)
const STEPS = {
  'mushtari-racer': [{ sel: '#start' }],
  'mushtari-dangal': [{ sel: '#go' }, { sel: '#howX', optional: true, wait: 2500 }],
  'mushtari-flight': [{ sel: '#mis button' }],
  'mushtari-fight': [{ sel: '#hgGo' }, { sel: '#fmisL button:not([disabled])' }],
  'mushtari-karachi': [{ sel: '#go', wait: 120000 }],
};
const HUB_STEPS = [{ sel: '[data-a="gohow"]', optional: true, wait: 6000 }];
// some play input after gameplay starts, so the screenshot shows action
const PLAY = {
  'mushtari-racer': async p => { await p.keyboard.down('ArrowUp'); },
  'mushtari-karachi': async p => { await p.keyboard.down('KeyW'); },
  'mushtari-flight': async p => { },
  'mushtari-dangal': async p => { for (let i = 0; i < 6; i++) { await p.keyboard.press('KeyD'); await p.keyboard.press('KeyJ'); } },
};

const sleep = ms => new Promise(r => setTimeout(r, ms));

// ---- English UI check: Roman Urdu words left in the DOM text (visible and hidden panels) and in canvas text
const UW = JSON.parse(fs.readFileSync(path.join(__dirname, 'i18n', 'urdu_words.json'), 'utf8'));
function keepWordsFor(game) {
  const out = [];
  for (const f of ['common.json', game + '.json']) {
    const p = path.join(__dirname, 'i18n', f);
    if (!fs.existsSync(p) || (f === 'common.json' && /^mushtari-(racer|dangal|flight|fight|karachi)$/.test(game))) continue;
    const d = JSON.parse(fs.readFileSync(p, 'utf8'));
    out.push(...(d['@keep_words'] || []), ...(d['@keep'] || []).map(k => '#' + k));
  }
  return out;
}
const CANVAS_HOOK = () => {
  const seen = window.__cgText = new Set();
  const P = CanvasRenderingContext2D.prototype;
  for (const n of ['fillText', 'strokeText']) {
    const o = P[n];
    P[n] = function (t) { if (typeof t === 'string' && seen.size < 4000) seen.add(t); return o.apply(this, arguments); };
  }
};
const URDU_JS = ({ words, keep, keepw }) => {
  const W = new Set(words), KW = new Set(keepw.filter(k => k[0] !== '#').map(k => k.toLowerCase()));
  const KS = new Set(keepw.filter(k => k[0] === '#').map(k => k.slice(1).replace(/\s+/g, ' ').trim().toLowerCase()));
  const KP = new RegExp('\\b(' + keep.map(k => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|') + ')\\b', 'gi');
  const bad = t => {
    t = t.replace(/\s+/g, ' ').trim(); if (!t || KS.has(t.toLowerCase())) return null;
    const ws = (t.replace(KP, ' ').match(/[A-Za-z']+/g) || []).filter(w => { const l = w.toLowerCase().replace(/^'+|'+$/g, ''); return W.has(l) && !KW.has(l); });
    return ws.length ? t.slice(0, 90) + '  [' + ws.slice(0, 4).join(' ') + ']' : null;
  };
  const vis = new Set(), hid = new Set(), can = new Set(), scr = new Set();
  // visible text lines
  for (const line of (document.body.innerText || '').split('\n')) { const b = bad(line); if (b) vis.add(b); }
  // every text node, hidden panels too (pause, game over, help)
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = tw.nextNode())) {
    const p = n.parentNode; if (!p || p.tagName === 'SCRIPT' || p.tagName === 'STYLE') continue;
    const b = bad(n.nodeValue || ''); if (b && ![...vis].some(v => v.startsWith(b.split('  [')[0].slice(0, 40)))) hid.add(b);
    if (/[\u0600-\u06FF]/.test(n.nodeValue || '')) scr.add('dom: ' + n.nodeValue.trim().slice(0, 40));
  }
  for (const t of (window.__cgText || [])) { const b = bad(t); if (b) can.add(b); else if (/[\u0600-\u06FF]/.test(t)) scr.add('canvas: ' + t.slice(0, 40)); }
  return { visible: [...vis], hidden: [...hid], canvas: [...can], urdu_script: [...scr].slice(0, 30), canvas_strings: (window.__cgText || new Set()).size };
};
async function urduCheck(page, game) {
  return page.evaluate(URDU_JS, { words: UW.words, keep: UW.keep, keepw: keepWordsFor(game) }).catch(e => ({ error: String(e) }));
}

function serve(dir, port) {
  const ps = spawn('nice', ['-n', '10', 'python3', '-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: dir, stdio: 'ignore' });
  return ps;
}

async function waitVisible(page, sel, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const ok = await page.evaluate(s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; }, sel).catch(() => false);
    if (ok) return true;
    await sleep(250);
  }
  return false;
}

const LEAK_JS = () => {
  const vis = e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && +cs.opacity !== 0; };
  const out = [];
  for (const a of document.querySelectorAll('a[href]')) {
    const h = a.getAttribute('href');
    if (vis(a) && !/^(#|javascript:)/.test(h) && !a.href.startsWith(location.origin)) out.push('link: ' + a.href);
  }
  const t = document.body.innerText || '';
  for (const re of [/\bAPK\b/, /download/i, /mushtaritrader/i, /update aaya/i, /play store|app store|google play/i]) { const m = t.match(re); if (m) out.push('text: ' + m[0]); }
  return out;
};

async function testGame(browser, game, port) {
  const dir = path.join(OUT, game);
  const srv = serve(dir, port);
  await sleep(700);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: SHOTS ? 1.5 : 1 });
  const page = await ctx.newPage();
  await page.addInitScript(CANVAS_HOOK);
  const res = { game, mode: NOSDK ? 'nosdk' : 'mocksdk', errors: [], leaks: [], ok: false };
  let bytes = 0, reqs = 0, external = [];
  await page.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(SDK_URL)) return NOSDK ? route.abort() : route.fulfill({ status: 200, contentType: 'text/javascript', body: MOCK_SDK });
    if (!u.startsWith('http://127.0.0.1:' + port) && !u.startsWith('data:') && !u.startsWith('blob:')) { external.push(u); return route.abort(); }
    return route.continue();
  });
  page.on('response', r => {
    if (!r.url().startsWith('http://127.0.0.1')) return;
    reqs++; bytes += +(r.headers()['content-length'] || 0);
    if (r.status() >= 400) res.errors.push('http ' + r.status() + ': ' + r.url().replace(/^http:\/\/127\.0\.0\.1:\d+/, ''));
  });
  page.on('pageerror', e => res.errors.push('pageerror: ' + String(e.message || e).slice(0, 300)));
  page.on('console', m => {
    if (m.type() !== 'error') return;
    const loc = (m.location() && m.location().url) || '';
    if (/crazygames/.test(loc + m.text())) return;
    if (/Failed to load resource: the server responded with a status of 4/.test(m.text())) return;   // logged with its URL by the response handler
    res.errors.push('console: ' + m.text().slice(0, 300));
  });
  const t0 = Date.now();
  try {
    await page.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'load', timeout: +(process.env.LOAD_TIMEOUT || 240000) });
    res.load_s = +((Date.now() - t0) / 1000).toFixed(1);
    const steps = STEPS[game] || HUB_STEPS;
    // menu screen: wait for the first step's element (or a moment), check for leaks
    // wait until the adapter says loading is done (the title screen can be under a loading overlay before that)
    for (const tl = Date.now(); Date.now() - tl < 150000;) { if (await page.evaluate(() => !!(window.CG && window.CG.loaded)).catch(() => false)) break; await sleep(250); }
    res.loaded_s = +((Date.now() - t0) / 1000).toFixed(1);
    if (steps[0]) await waitVisible(page, steps[0].sel, steps[0].wait || 60000); else await sleep(1500);
    res.leaks.push(...(await page.evaluate(LEAK_JS)).map(x => 'menu ' + x));
    res.urdu_menu = await urduCheck(page, game);
    if (SHOTS) await page.screenshot({ path: path.join(OUT, 'shots', game + '-menu.png') });
    res.menu_bytes = bytes;
    for (const st of steps) {
      const ok = await waitVisible(page, st.sel, st.wait || 60000);
      if (!ok) { if (!st.optional) res.errors.push('step not visible: ' + st.sel); continue; }
      // a DOM click (not a mouse click): slow SwiftShader frames make Playwright's stability checks time out
      const clicked = await page.evaluate(s => { const e = document.querySelector(s); if (!e) return false; e.click(); return true; }, st.sel).catch(() => false);
      if (!clicked) res.errors.push('click failed: ' + st.sel);
      await sleep(400);
    }
    // wait for gameplay (as the adapter sees it)
    const tp = Date.now(); let playing = false;
    while (Date.now() - tp < 90000) {
      playing = await page.evaluate(() => !!(window.CG && window.CG.playing)).catch(() => false);
      if (playing) break;
      // the hub games show a first-time "how to play" panel
      if (await page.evaluate(() => { const b = document.querySelector('[data-a="gohow"]'); if (b && b.offsetWidth) { b.click(); return true; } return false; }).catch(() => false)) continue;
      await sleep(250);
    }
    res.playing = playing;
    res.to_play_s = +((Date.now() - t0) / 1000).toFixed(1);
    res.bytes_to_play = bytes; res.requests_to_play = reqs;
    if (playing && PLAY[game]) await PLAY[game](page);
    await sleep(8000);
    res.bytes_after_8s = bytes;
    res.leaks.push(...(await page.evaluate(LEAK_JS)).map(x => 'play ' + x));
    res.urdu_play = await urduCheck(page, game);
    { const u = [res.urdu_menu || {}, res.urdu_play || {}], cat = k => [...new Set(u.flatMap(x => x[k] || []))];
      res.urdu = { visible: cat('visible'), hidden: cat('hidden'), canvas: cat('canvas'), urdu_script: cat('urdu_script') };
      res.urdu_count = res.urdu.visible.length + res.urdu.hidden.length + res.urdu.canvas.length; delete res.urdu_menu; delete res.urdu_play; }
    res.fps = await page.evaluate(() => new Promise(r => { let n = 0; const t = performance.now(); (function f() { n++; if (performance.now() - t < 2000) requestAnimationFrame(f); else r(Math.round(n / 2)); })(); }));
    // packed map tiles (kpack.js): how many tiles the game has parsed (st 2) or failed (st 9)
    res.tiles = await page.evaluate(() => { try { if (typeof TILES === 'undefined') return null; const c = {}; for (const t of TILES.values()) c[t.st] = (c[t.st] || 0) + 1; return c; } catch (e) { return null; } });
    if (SHOTS) await page.screenshot({ path: path.join(OUT, 'shots', game + '.png') });
    // hidden tab -> gameplayStop; visible again -> the game decides (most stay paused)
    await page.evaluate(() => { Object.defineProperty(document, 'hidden', { value: true, configurable: true }); Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
    await sleep(600);
    res.stopped_when_hidden = await page.evaluate(() => !(window.CG && window.CG.playing));
    await page.evaluate(() => { Object.defineProperty(document, 'hidden', { value: false, configurable: true }); Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
    await sleep(400);
    res.adapter_log = await page.evaluate(() => window.CG ? window.CG.log.map(x => x[0]) : null);
    res.sdk_calls = await page.evaluate(() => window.__sdkCalls || null);
    res.sdk_failed = await page.evaluate(() => window.CG ? window.CG.sdkFailed : null);
    res.external_requests = [...new Set(external)].filter(u => !u.startsWith(SDK_URL));
    const need = ['loadingStart', 'loadingStop', 'gameplayStart', 'gameplayStop'];
    const calls = NOSDK ? (res.adapter_log || []) : (res.sdk_calls || []);
    res.missing_calls = need.filter(n => !calls.includes(n));
    res.ok = playing && !res.errors.length && !res.leaks.length && !res.missing_calls.length && res.stopped_when_hidden && !res.external_requests.length;
  } catch (e) {
    res.errors.push('test: ' + e.message.split('\n')[0]);
  }
  await ctx.close();
  srv.kill();
  return res;
}

(async () => {
  if (SHOTS) fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true });
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const repf = path.join(OUT, NOSDK ? 'test_report_nosdk.json' : 'test_report.json');
  const all = fs.existsSync(repf) ? JSON.parse(fs.readFileSync(repf, 'utf8')) : {};
  let port = +(process.env.TEST_PORT || 8711);
  for (const g of games) {
    const r = await testGame(browser, g, port++);
    all[g] = r;
    fs.writeFileSync(repf, JSON.stringify(all, null, 1));
    console.log(`${r.ok ? 'PASS' : 'FAIL'} ${g.padEnd(20)} play=${r.playing} t=${r.to_play_s}s bytes_to_play=${((r.bytes_to_play || 0) / 1048576).toFixed(2)}MB +8s=${((r.bytes_after_8s || 0) / 1048576).toFixed(2)}MB fps=${r.fps}${r.tiles ? ' tiles=' + JSON.stringify(r.tiles) : ''} hiddenStop=${r.stopped_when_hidden} calls=${JSON.stringify(NOSDK ? r.adapter_log : r.sdk_calls)}`);
    for (const e of r.errors.slice(0, 6)) console.log('   ERR ' + e);
    for (const e of r.leaks) console.log('   LEAK ' + e);
    if (r.urdu) {
      console.log(`   ENGLISH roman-urdu leftovers: ${r.urdu_count} (visible ${r.urdu.visible.length}, hidden panels ${r.urdu.hidden.length}, canvas ${r.urdu.canvas.length}); urdu-script ${r.urdu.urdu_script.length}`);
      for (const k of ['visible', 'hidden', 'canvas']) for (const e of r.urdu[k].slice(0, 12)) console.log(`     ${k}: ${e}`);
    }
    if (r.missing_calls && r.missing_calls.length) console.log('   MISSING ' + r.missing_calls.join(','));
    if (r.external_requests && r.external_requests.length) console.log('   EXTERNAL ' + r.external_requests.slice(0, 5).join(' '));
  }
  await browser.close();
})();
