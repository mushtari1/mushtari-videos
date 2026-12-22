const { chromium } = require('playwright');
const O = '/tmp/claude-0/s/466858583335/scratchpad/psxsite/';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 432, height: 768 }, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true });
  await p.goto('http://localhost:8765/index.html', { waitUntil: 'domcontentloaded' }); await p.waitForTimeout(2500);
  await p.evaluate(() => { document.querySelectorAll('[id*=popup],[id*=Popup],[id*=modal]').forEach(e => e.remove()); });
  await p.evaluate(() => window.switchView('PSX_DESK')); await p.waitForTimeout(2000);
  await p.addStyleTag({ content: '*{scroll-behavior:auto!important}' });
  await p.evaluate(() => { document.querySelectorAll('body *').forEach(e => { const s = getComputedStyle(e).position; if ((s === 'fixed' || s === 'sticky') && !e.closest('#view-psx-desk')) e.style.display = 'none'; }); });
  await p.waitForTimeout(300);
  await p.locator('#view-psx-desk').screenshot({ path: O + 'full.png' });
  await p.fill('#psx-q', 'meezan'); await p.waitForTimeout(500);
  await p.locator('#psx-rates').evaluate(e => e.parentElement.id = 'psx-panel');
  await p.locator('#psx-panel').screenshot({ path: O + 'search.png' });
  // nav strip
  await p.fill('#psx-q', '');
  const nav = await p.$('#tab-PSX_DESK'); console.log(!!nav);
  await b.close();
})();
