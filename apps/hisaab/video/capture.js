// Captures the screens for the Mushtari Accounts tutorial video.
// Usage: node capture.js <mushtaritrader repo dir> <out dir>
// Serves the website locally, drives the app like a user would and saves a screenshot per step (shots.json lists them).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const SITE = process.argv[2], OUT = process.argv[3], PORT = 8791, BASE = `http://localhost:${PORT}`;
fs.mkdirSync(OUT, { recursive: true });
const shots = []; let n = 0, page;

async function shot(seg, fd = null, url = false) {
  const f = path.join(OUT, `s${String(++n).padStart(3, '0')}.png`);
  await page.screenshot({ path: f });
  shots.push({ seg, file: f, fd, url });
}
async function ring(x, y) {
  await page.evaluate(([x, y]) => {
    const d = document.createElement('div'); d.id = '__ring';
    d.style.cssText = `position:fixed;left:${x - 26}px;top:${y - 26}px;width:52px;height:52px;border-radius:50%;border:4px solid #d4af37;background:rgba(212,175,55,.25);z-index:99999;pointer-events:none;box-shadow:0 0 14px rgba(212,175,55,.8)`;
    document.body.appendChild(d);
  }, [x, y]);
}
const unring = () => page.evaluate(() => document.getElementById('__ring')?.remove());
async function tap(sel, seg, fd = 0.55, url = false) {
  const l = page.locator(sel).first();
  await l.scrollIntoViewIfNeeded(); await page.waitForTimeout(150);
  const b = await l.boundingBox();
  await ring(b.x + b.width / 2, b.y + b.height / 2); await shot(seg, fd, url); await unring();
  await l.click(); await page.waitForTimeout(400);
}
async function type(sel, text, seg) {
  const l = page.locator(sel).first(); await l.scrollIntoViewIfNeeded(); await l.click(); await l.fill('');
  for (let i = 0; i < text.length; i++) { await l.press(text[i] === ' ' ? 'Space' : text[i]); if (i % 2 === 1 || i === text.length - 1) await shot(seg, 0.1); }
}
async function scrollSteps(seg, dy, k, fd = 0.4) { for (let i = 0; i < k; i++) { await page.evaluate(d => scrollBy(0, d), dy); await page.waitForTimeout(120); await shot(seg, fd); } }
const toView = id => page.evaluate(id => { const e = document.getElementById(id); scrollTo(0, e.getBoundingClientRect().top + scrollY - 8); }, id);
const top = () => page.evaluate(() => scrollTo(0, 0));

(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT)], { cwd: SITE, stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 400, height: 650 }, deviceScaleFactor: 2.25, isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36' });
  // outside requests: only the page's own style and font libraries load, so the shots stay stable
  await ctx.route(/^(?!http:\/\/localhost)(?!https:\/\/(cdn\.tailwindcss\.com|fonts\.(googleapis|gstatic)\.com|unpkg\.com|cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com))/, r => r.abort());
  page = await ctx.newPage();

  // 1. intro (demo data, Jupiter turning)
  await page.goto(BASE + '/accounts/'); await page.waitForTimeout(900);
  await page.evaluate(() => document.getElementById('get-bar').hidden = true);
  for (let i = 0; i < 10; i++) { await shot(1, 0.3); await page.waitForTimeout(300); }
  await shot(1);

  // 2. download from the website
  const acc = page; page = await ctx.newPage();
  await page.goto(BASE + '/'); await page.waitForTimeout(2600);
  await shot(2, 1.2, true);
  await tap('#welcome-popup a[href="/accounts/"]', 2, 0.8, true);
  await page.waitForTimeout(900); await shot(2, 1.0, true);
  await tap('#b-install', 2, 0.8, true); await shot(2, null, true);
  await page.close(); page = acc;

  // 3. Kharcha MIS (demo data)
  await top(); await tap('a[href="#mis"]', 3, 0.6); await toView('v-mis'); await shot(3, 1.2);
  await scrollSteps(3, 230, 6, 0.55); await shot(3);
  // 4. Munafa MIS
  await toView('v-mis'); await tap('#mis-side button[data-s=pl]', 4, 0.6); await shot(4, 1.2); await scrollSteps(4, 240, 4, 0.6); await shot(4);
  // 5. Mahina close report card
  await top(); await tap('a[href="#mahina"]', 5, 0.6); await toView('v-mahina'); await shot(5, 1.5); await scrollSteps(5, 240, 5, 0.6); await shot(5);

  // 6. start own hisaab
  await top(); await tap('#b-start', 6, 0.7); await shot(6, 0.7);
  await type('#n-name', 'Mushtari Store', 6); await type('#n-cash', '20000', 6); await type('#n-bank', '100000', 6);
  await tap('#dlg-ok', 6, 0.6); await top(); await page.waitForTimeout(300); await shot(6);

  // 7. kharcha entries
  await toView('v-aaj'); await shot(7, 0.8);
  await type('#f-amt', '850', 7); await tap('#f-cls button[data-c=need]', 7, 0.5);
  await type('#f-note', 'Doodh, anday', 7); await tap('#f-save', 7, 0.6); await shot(7, 0.8);
  await toView('v-aaj'); await tap('#f-cats button[data-c="Sigrette / Paan"]', 7, 0.7); await shot(7, 0.8);
  await type('#f-amt', '300', 7); await tap('#f-save', 7, 0.6);
  await page.evaluate(() => { const e = document.getElementById('tx-list'); scrollTo(0, e.getBoundingClientRect().top + scrollY - 120); }); await shot(7);

  // 8. aamdani + petty cash refill
  await toView('v-aaj'); await tap('#f-kind button[data-k=inc]', 8, 0.5); await type('#f-amt', '5000', 8); await tap('#f-save', 8, 0.5);
  await toView('v-aaj'); await tap('#f-kind button[data-k=trf]', 8, 0.5); await type('#f-amt', '3000', 8); await tap('#f-save', 8, 0.5);
  await top(); await page.waitForTimeout(300); await shot(8);

  // 9. lena dena
  await tap('a[href="#lena-dena"]', 9, 0.5); await toView('v-lena-dena'); await shot(9, 0.8);
  await type('#ld-party', 'Ali Traders', 9); await type('#ld-amt', '12000', 9);
  await page.fill('#ld-due', new Date(Date.now() + 7 * 864e5).toISOString().slice(0, 10));
  await tap('#f-ld button[type=submit]', 9, 0.6);
  await tap('#ld-list button[data-part]', 9, 0.7); await shot(9, 0.6);
  await page.fill('#pp-a', ''); await type('#pp-a', '5000', 9); await tap('#dlg-ok', 9, 0.6);
  await page.evaluate(() => { const e = document.getElementById('ld-list'); scrollTo(0, e.getBoundingClientRect().top + scrollY - 160); }); await shot(9);

  // 10. balance sheet
  await top(); await tap('a[href="#balance-sheet"]', 10, 0.5); await toView('v-balance-sheet'); await shot(10, 1.2); await scrollSteps(10, 250, 3, 0.7); await shot(10);

  // 11. tarteeb: budget + backup
  await top(); await tap('a[href="#tarteeb"]', 11, 0.5); await toView('v-tarteeb'); await shot(11, 0.8);
  await page.locator('#b-backup').scrollIntoViewIfNeeded(); await page.evaluate(() => scrollBy(0, 120));
  const bb = await page.locator('#b-backup').boundingBox(); await ring(bb.x + bb.width / 2, bb.y + bb.height / 2); await shot(11, 1.2); await unring();
  await page.locator('#bud-list').scrollIntoViewIfNeeded(); await shot(11);

  fs.writeFileSync(path.join(OUT, 'shots.json'), JSON.stringify(shots, null, 1));
  console.log('shots', shots.length);
  await b.close(); srv.kill();
})().catch(e => { console.error(e); process.exit(1); });
