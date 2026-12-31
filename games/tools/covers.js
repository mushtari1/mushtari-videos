#!/usr/bin/env node
/* Takes 1920x1080 in-game screenshots of the hub mini-games for the CrazyGames cover / screenshots
   (the five big games get theirs from test_web.js --shots). Then run build_web.py --covers to add the titles.
     node games/tools/covers.js <out-dir> [game ...]      -> <out-dir>/shots/<game>-play.png */
'use strict';
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const args = process.argv.slice(2);
const OUT = path.resolve(args[0] || '/tmp/claude-0/s/466858583335/scratchpad/crazygames');
const sleep = ms => new Promise(r => setTimeout(r, ms));

// per game: what to tap (canvas button id from __mg.UI.last, or x,y in a 1280x720 view) and when to take the picture
const PLAN = {
  'mushtari-pinball': [{ hold: [640, 600], ms: 900 }, { wait: 2200 }],
  'mushtari-puzzle': [{ id: 'go' }, { wait: 1500 }],
  'mushtari-solitaire': [{ id: 'sol_go' }, { wait: 2500 }],
  'mushtari-roller': [{ wait: 2200 }],
  'mushtari-splitter': [{ wait: 3500 }],
  'mushtari-fruit': [{ wait: 2600 }],
  'mushtari-kitchen': [{ wait: 3500 }],
  'mushtari-ludo': [{ id: 'go' }, { wait: 3000 }, { tap: [640, 360] }, { wait: 2500 }],
  'mushtari-blocks': [{ wait: 1200 }],
  'mushtari-rung': [{ id: 'go' }, { wait: 5000 }],
  'mushtari-moti': [{ tap: [640, 196] }, { wait: 3500 }],
  'mushtari-lafz': [{ id: 'lafz_daily' }, { wait: 2000 }],
  'mushtari-bhaag': [{ id: 'bh_go' }, { wait: 4500 }],
};
const games = args.slice(1).length ? args.slice(1) : Object.keys(PLAN);

(async () => {
  fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  let port = 8840;
  for (const g of games) {
    const srv = spawn('nice', ['-n', '10', 'python3', '-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: path.join(OUT, g), stdio: 'ignore' });
    await sleep(600);
    const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
    const p = await ctx.newPage();
    await p.route('https://sdk.crazygames.com/**', r => r.abort());
    await p.goto(`http://127.0.0.1:${port}/index.html?test=1`, { waitUntil: 'load' });
    await sleep(1500);
    for (const s of PLAN[g] || [{ wait: 2000 }]) {
      if (s.wait) await sleep(s.wait);
      if (s.id) {
        const xy = await p.evaluate(id => { const r = (window.__mg.UI.last || []).find(q => q.id === id); return r ? [r.x + r.w / 2, r.y + r.h / 2] : null; }, s.id);
        if (xy) await p.mouse.click(xy[0], xy[1]); else console.log(g, 'no button', s.id);
        await sleep(300);
      }
      if (s.tap) { await p.mouse.click(s.tap[0], s.tap[1]); await sleep(300); }
      if (s.hold) { await p.mouse.move(s.hold[0], s.hold[1]); await p.mouse.down(); await sleep(s.ms); await p.mouse.up(); }
    }
    await p.screenshot({ path: path.join(OUT, 'shots', g + '-play.png') });
    console.log('shot', g);
    await ctx.close(); srv.kill(); port++;
  }
  await b.close();
})();
