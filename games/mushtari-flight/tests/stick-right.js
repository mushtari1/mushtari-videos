// Headless joystick direction test (v2.4). Holds the on-screen stick RIGHT for 2 s with real pointer events (and, once,
// keyboard D), in the air in every camera (chase / cockpit / tower) and, in Mushtari Flight, while taxiing on the Jinnah
// runway. Pass = the heading turns CLOCKWISE seen from above (true heading increases), the plane banks right in the air,
// and in the chase camera the right wing tip is on the right of the screen and lower (in the air) or the nose swings right
// (on the ground).
//   usage:  node tests/stick-right.js            (from the game folder; needs Playwright + Chromium)
//           PLAYWRIGHT=/path/to/node_modules/playwright node tests/stick-right.js
// Exit code 0 = pass, 1 = a direction is reversed.
const path = require('path'), fs = require('fs'), http = require('http');
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const GDIR = path.resolve(__dirname, '..'), GAME = path.basename(GDIR), fight = GAME === 'mushtari-fight';
const MIME = { '.html': 'text/html', '.js': 'application/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.mp3': 'audio/mpeg', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const f = path.join(GDIR, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(GDIR) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
srv.listen(0, '127.0.0.1', async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
  await ctx.route(/three(\.min)?\.js$/, r => r.fulfill({ path: path.join(GDIR, 'android/three.min.js'), contentType: 'application/javascript' }));
  await ctx.route(/index\.html(\?.*)?$/, r => {   // expose the game's scope to the test (the page is otherwise unchanged)
    const h = fs.readFileSync(path.join(GDIR, 'index.html'), 'utf8').replace('\nfunction start() {', '\nwindow.__X = s => eval(s);\nfunction start() {');
    r.fulfill({ body: h, contentType: 'text/html' });
  });
  const p = await ctx.newPage(), errs = []; p.on('pageerror', e => errs.push(String(e.message).slice(0, 300)));
  await p.goto(`http://127.0.0.1:${port}/index.html?gfx=low`, { waitUntil: 'load', timeout: 240000 });
  await p.waitForFunction(() => window.__game && window.__X, null, { timeout: 240000 }); await p.waitForTimeout(2000);
  const out = []; let fail = 0;
  const probe = () => p.evaluate(() => __X(`(()=>{axes();cam.updateMatrixWorld();const pr=v=>{const q=v.clone().project(cam);return [q.x,q.y];};
    const sp=K.span||10, R=pr(S.pos.clone().addScaledVector(right,sp/2)), L=pr(S.pos.clone().addScaledVector(right,-sp/2)), N=pr(S.pos.clone().addScaledVector(fwd,300));
    const hd=((S.onGround?S.psi:headA())/DEG+HDG0/DEG+720)%360; return {hdg:hd,R,L,N,bank:bankA()/DEG,ground:S.onGround};})()`));
  async function run(label, setup, how, camI) {
    await p.evaluate(s => __X(s), setup); await p.waitForTimeout(300);
    await p.evaluate(c => __X(`camMode=${c};if(typeof updCamBtn==='function')updCamBtn();camInit=true;`), camI); await p.waitForTimeout(600);
    const a = await probe();
    if (how === 'stick') {
      const bx = await p.evaluate(() => { const r = document.getElementById('stick').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width]; });
      await p.mouse.move(bx[0], bx[1]); await p.mouse.down(); await p.mouse.move(bx[0] + bx[2] * .45, bx[1], { steps: 4 });
    } else await p.keyboard.down('KeyD');
    await p.waitForTimeout(2000);
    const m = await probe();
    if (how === 'stick') await p.mouse.up(); else await p.keyboard.up('KeyD');
    const dh = ((m.hdg - a.hdg + 540) % 360) - 180;
    let ok = dh > .5 && (m.ground || m.bank > 0);
    if (camI === 0) ok = ok && (m.ground ? m.N[0] > -.02 : (m.R[0] > m.L[0] && m.R[1] < m.L[1]));
    if (!ok) fail++;
    out.push(`${ok ? 'ok  ' : 'FAIL'} ${label} ${how} cam ${['chase', 'cockpit', 'tower'][camI]}: heading ${dh >= 0 ? '+' : ''}${dh.toFixed(1)} deg, bank ${m.bank.toFixed(0)} deg`);
    await p.waitForTimeout(300);
  }
  if (fight) { await p.evaluate(() => __fighter.start(0)); await p.waitForTimeout(2500); }
  else { await p.evaluate(() => __game.start(0, { plane: 'air', tod: 'day' })); await p.waitForTimeout(1500); }
  const air = `(()=>{placeAir(0,GROUND+900,RZ-3000,0,K.vs*1.7,0,0,false);S.p=S.q=S.r=0;})()`;
  for (const c of [0, 1, 2]) await run('air', air, 'stick', c);
  await run('air', air, 'key', 0);
  const taxi = `(()=>{placeOnRunway();S.brake=false;S.thr=0;S.vel.set(0,0,-9);S.gs=9;if(typeof syncThr==='function')syncThr();})()`;
  if (!fight) for (const c of [0, 1]) await run('taxi', taxi, 'stick', c);
  console.log(GAME + '\n' + out.join('\n')); if (errs.length) console.log('page errors:', errs.slice(0, 3));
  console.log(fail ? `FAIL (${fail} reversed)` : 'PASS: stick right = turn right');
  await b.close(); srv.close(); process.exit(fail || errs.length ? 1 : 0);
});
