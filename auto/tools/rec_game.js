// Virtual-time gameplay recorder (free: Playwright Chromium + ffmpeg). Smooth 30 fps clips even though software GL is slow:
// performance.now, Date.now and requestAnimationFrame are replaced, and the page is stepped 33.33 ms per recorded frame.
//
// Usage: node auto/tools/rec_game.js <game.html> <out folder | out.mp4> <frames> <plan.json>
//   out folder -> 0000.jpg, 0001.jpg, ...   out.mp4 -> frames are piped straight into ffmpeg (no frame dump on disk)
//
// plan.json (every field optional):
// {
//   "viewport": [540, 1100], "dpr": 1,              // page size in CSS px, device pixel ratio (screenshot = viewport * dpr)
//   "storage": {"key": "value"},                    // localStorage set before the page loads (e.g. quality HIGH)
//   "routes": [{"match": "cdnjs\\.cloudflare\\.com.*three\\.min\\.js", "file": "/abs/three.min.js", "type": "text/javascript"}],
//   "block": ["fonts\\.(googleapis|gstatic)\\.com"],  // URL regexes to abort
//   "boot_steps": 20, "wait_ms": 0,                 // virtual frames stepped right after load, then a real-time wait (tile loading etc.)
//   "start": [{"click": "#start"}, {"eval": "__test.begin()"}, {"key": "Enter"}, {"wait_ms": 1000}],
//   "css": ".pad,.togs{display:none!important}",    // extra CSS (hide touch buttons for a clean shot)
//   "warmup": 60,                                    // frames stepped before recording starts (not saved)
//   "events": [{"f": 40, "down": "ArrowLeft"}, {"f": 70, "up": "ArrowLeft"}, {"f": 100, "press": "KeyF"},
//              {"f": -30, "eval": "..."}, {"f": 0, "wait_ms": 2000}],
//              // f = recorded frame index; negative f happens during warm-up (-warmup .. -1)
//   "hold": [{"key": "ArrowLeft", "from": 40, "to": 70}],  // same as a down/up pair
//   "every_frame": "window.__pilot && __pilot()",    // JS evaluated before every step (an autopilot, a camera script, ...)
//   "jpeg_quality": 92, "crf": 18
// }
const { chromium } = require('playwright');
const fs = require('fs');
const { spawn } = require('child_process');

(async () => {
  const [html, out, nArg, planPath] = process.argv.slice(2);
  if (!html || !out) { console.log('usage: node rec_game.js <game.html> <out folder|out.mp4> <frames> <plan.json>'); process.exit(2); }
  const N = +nArg || 330, plan = planPath ? JSON.parse(fs.readFileSync(planPath, 'utf8')) : {};
  const [vw, vh] = plan.viewport || [540, 1100], dpr = plan.dpr || 1, q = plan.jpeg_quality || 92, warm = plan.warmup ?? 60;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: vw, height: vh }, deviceScaleFactor: dpr });
  p.on('pageerror', e => console.log('page error:', e.message));
  for (const r of plan.routes || []) await p.route(new RegExp(r.match), x => x.fulfill({ path: r.file, contentType: r.type || 'text/javascript' }));
  for (const m of plan.block || ['fonts\\.(googleapis|gstatic)\\.com']) await p.route(new RegExp(m), x => x.abort());
  await p.addInitScript(st => {
    try { for (const k in st) localStorage.setItem(k, st[k]); } catch (e) {}
    let t = 0, q = [];
    performance.now = () => t; Date.now = () => 1798600000000 + t;
    window.requestAnimationFrame = cb => { q.push(cb); return q.length; };
    window.cancelAnimationFrame = () => {};
    window.__step = ms => { t += ms; const c = q; q = []; c.forEach(f => { try { f(t); } catch (e) { console.error(e); } }); };
  }, plan.storage || {});
  await p.goto('file://' + require('path').resolve(html));
  if (plan.css) await p.addStyleTag({ content: plan.css });
  const step = async () => { if (plan.every_frame) await p.evaluate(plan.every_frame); await p.evaluate(() => __step(33.33)); };
  for (let i = 0; i < (plan.boot_steps ?? 20); i++) await p.evaluate(() => __step(33.33));
  if (plan.wait_ms) await p.waitForTimeout(plan.wait_ms);
  const act = async a => {
    if (a.click) await p.click(a.click);
    if (a.eval) { const r = await p.evaluate(a.eval); if (r !== undefined) console.log('eval ->', JSON.stringify(r).slice(0, 200)); }
    if (a.key) await p.keyboard.press(a.key);
    if (a.press) await p.keyboard.press(a.press);
    if (a.down) await p.keyboard.down(a.down);
    if (a.up) await p.keyboard.up(a.up);
    if (a.wait_ms) await p.waitForTimeout(a.wait_ms);
  };
  for (const a of plan.start || []) await act(a);
  const ev = (plan.events || []).slice();
  for (const h of plan.hold || []) { ev.push({ f: h.from, down: h.key }); ev.push({ f: h.to, up: h.key }); }
  let ff = null;
  const toMp4 = /\.mp4$/i.test(out);
  if (toMp4) {
    ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
      '-c:v', 'libx264', '-crf', String(plan.crf || 18), '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  } else fs.mkdirSync(out, { recursive: true });
  const t0 = Date.now();
  for (let i = -warm; i < N; i++) {
    for (const a of ev.filter(e => e.f === i)) await act(a);
    await step();
    if (i < 0) continue;
    const buf = await p.screenshot({ type: 'jpeg', quality: q });
    if (ff) { if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    else fs.writeFileSync(`${out}/${String(i).padStart(4, '0')}.jpg`, buf);
    if (i % 30 === 0) console.log(`frame ${i}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await b.close();
  if (ff) { ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
  console.log('OK', out, N, 'frames');
})();
