// Renders the README images: banner.html -> banner.png, and every [data-out] element of cards.html -> <data-out>.png.
// Headless. Run from the repo root after shots.cjs: node docs/readme/render.cjs
// (PLAYWRIGHT_CORE / CHROMIUM_PATH can point at a playwright-core install and a browser)
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const path = require('path'), url = require('url');
const dir = __dirname, page = f => url.pathToFileURL(path.join(dir, f)).href;
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROMIUM_PATH || undefined });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 460 }, deviceScaleFactor: 2 });
    const p = await ctx.newPage();
    await p.goto(page('banner.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(dir, 'banner.png') });
    console.log('saved banner');
    await p.setViewportSize({ width: 1200, height: 900 });
    await p.goto(page('cards.html'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    for (const el of await p.$$('[data-out]')) {
      const name = await el.getAttribute('data-out');
      await el.screenshot({ path: path.join(dir, name + '.png'), omitBackground: true });
      console.log('saved', name);
    }
  } finally { await browser.close(); }
})();
