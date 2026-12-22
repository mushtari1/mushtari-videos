// Captures Mushtari TV screens for the promo video (promo=1: name cards instead of other channels' thumbnails).
// Usage: node capture.js <mushtaritrader repo dir> <out dir>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const SITE = process.argv[2], OUT = process.argv[3], PORT = 8792, BASE = `http://localhost:${PORT}`;
fs.mkdirSync(OUT, { recursive: true });
const shots = []; let n = 0, page;
async function shot(seg, fd = null) { const f = path.join(OUT, `s${String(++n).padStart(3, '0')}.png`); await page.screenshot({ path: f }); shots.push({ seg, file: f, fd }); }
async function ring(x, y) { await page.evaluate(([x, y]) => { const d = document.createElement('div'); d.id = '__ring';
  d.style.cssText = `position:fixed;left:${x - 26}px;top:${y - 26}px;width:52px;height:52px;border-radius:50%;border:4px solid #d4af37;background:rgba(212,175,55,.25);z-index:99999;pointer-events:none;box-shadow:0 0 14px rgba(212,175,55,.8)`;
  document.body.appendChild(d); }, [x, y]); }
const unring = () => page.evaluate(() => document.getElementById('__ring')?.remove());
async function tap(loc, seg, fd = 0.6) { await loc.scrollIntoViewIfNeeded(); await page.waitForTimeout(150); const b = await loc.boundingBox();
  await ring(b.x + b.width / 2, b.y + b.height / 2); await shot(seg, fd); await unring(); await loc.click(); await page.waitForTimeout(1300); }
const cat = (id) => page.locator(`[data-cat="${id}"]`).first();
const tile = (t) => page.locator('.tile', { hasText: t }).first();
async function scrollSteps(seg, dy, k, fd = 0.45) { for (let i = 0; i < k; i++) { await page.evaluate(d => scrollBy(0, d), dy); await page.waitForTimeout(700); await shot(seg, fd); } }
async function back(seg) { await page.goBack(); await page.waitForTimeout(400); }
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', String(PORT)], { cwd: SITE, stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 400, height: 650 }, deviceScaleFactor: 2.25, isMobile: true, hasTouch: true,
    userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36' });
  await ctx.route(/^(?!http:\/\/localhost)(?!https:\/\/(i\.ytimg\.com|yt3\.googleusercontent\.com))/, r => r.abort());
  page = await ctx.newPage();
  await page.goto(BASE + '/tv/?promo=1&pics=1&app=1'); await page.waitForTimeout(4000);
  await page.evaluate(() => localStorage.clear());
  // 1 intro: home, Jupiter turning
  for (let i = 0; i < 8; i++) { await shot(1, 0.3); await page.waitForTimeout(300); }
  // 2 Star / Sony dramas
  await tap(cat('inddrama'), 2); await page.evaluate(() => scrollTo(0, 0)); await page.waitForTimeout(1500); await shot(2, 0.8);
  await scrollSteps(2, 260, 5, 0.5); await page.evaluate(() => scrollTo(0, 0));
  await tap(tile('Kyunki Saas'), 2, 0.7); await shot(2, 1.4); await back();
  await tap(tile('Shararat (Season'), 2, 0.6); await shot(2, 1.0); await back();
  // 3 classic films + bollywood
  await page.evaluate(() => scrollTo(0, 0)); await tap(cat('classic'), 3); await page.evaluate(() => scrollTo(0, 0)); await shot(3, 0.8);
  await scrollSteps(3, 300, 5, 0.45); await page.evaluate(() => scrollTo(0, 0));
  await tap(tile('Devdas'), 3, 0.6); await shot(3, 1.0); await back();
  await tap(cat('bollywood'), 3, 0.5); await page.evaluate(() => scrollTo(0, 0)); await shot(3, 0.8); await scrollSteps(3, 300, 2, 0.45);
  // 4 news live
  await page.evaluate(() => scrollTo(0, 0)); await tap(cat('news'), 4); await page.evaluate(() => scrollTo(0, 0)); await shot(4, 0.8);
  await tap(cat('world'), 4, 0.5); await page.evaluate(() => scrollTo(0, 0)); await shot(4, 0.8);
  await tap(cat('indnews'), 4, 0.5); await page.evaluate(() => scrollTo(0, 0)); await shot(4, 0.8);
  // 5 islamic
  await tap(cat('islamic'), 5, 0.5); await page.evaluate(() => scrollTo(0, 0)); await shot(5, 0.8); await scrollSteps(5, 280, 2, 0.5);
  // 6 search one click
  await page.evaluate(() => scrollTo(0, 0)); await tap(cat('all'), 6, 0.4);
  const q = page.locator('#q'); await q.click();
  for (const t of ['H', 'Ha', 'Hat', 'Hati', 'Hatim']) { await q.fill(t); await page.waitForTimeout(120); await shot(6, 0.15); }
  await page.waitForTimeout(200); await shot(6, 0.6); await tap(tile('Hatim'), 6, 0.6); await shot(6, 1.2); await back(); await q.fill('');
  // 7 end: home again
  await page.evaluate(() => scrollTo(0, 0)); await shot(7);
  fs.writeFileSync(path.join(OUT, 'shots.json'), JSON.stringify(shots, null, 1));
  await b.close(); srv.kill(); console.log('shots', shots.length);
})();
