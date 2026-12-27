// Takes the README screenshots of the static demo, headless. Build the demo first (bash static-demo/build.sh),
// then run from the repo root: node docs/readme/shots.cjs   (PLAYWRIGHT_CORE / CHROMIUM_PATH can point at a playwright-core install and a browser)
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const { spawn } = require('child_process');
const path = require('path');
const root = path.resolve(__dirname, '../..'), out = __dirname, port = 8817, BASE = `http://127.0.0.1:${port}`;
const shots = [
  { name: 'shot-home', url: '/', w: 1440, h: 900 },
  { name: 'shot-collection', url: '/collections/beauty-wellbeing', w: 1440, h: 900, act: async p => { await p.waitForTimeout(4000); await p.evaluate(() => scrollTo(0, 300)); await p.waitForTimeout(1200); } },
  { name: 'shot-product', url: '/products/adjustable-webbing-leash', w: 1440, h: 900 },
  
  { name: 'shot-phone-home', url: '/', w: 390, h: 844 },
  { name: 'shot-phone-menu', url: '/', w: 390, h: 844, act: async p => { await p.click('header-drawer > details > summary'); await p.waitForTimeout(2500); } },
  { name: 'shot-phone-product', url: '/products/adjustable-webbing-leash', w: 390, h: 844 },
];
(async () => {
  const srv = spawn('node', [path.join(root, 'static-demo/serve.cjs'), path.join(root, 'static-demo/site'), String(port)], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined });
  try {
    for (const s of shots) {
      const ctx = await browser.newContext({ viewport: { width: s.w, height: s.h }, deviceScaleFactor: 2, isMobile: s.w < 768, hasTouch: s.w < 768 });
      const p = await ctx.newPage();
      await p.goto(BASE + s.url, { waitUntil: 'networkidle' });
      await p.addStyleTag({ content: '#cr-demo-toast{display:none!important}' });
      await p.waitForTimeout(1500);
      if (s.act) await s.act(p);
      await p.screenshot({ path: path.join(out, s.name + '.png'), fullPage: !!s.full });
      await ctx.close();
      console.log('saved', s.name);
    }
  } finally { await browser.close(); srv.kill(); }
})();
