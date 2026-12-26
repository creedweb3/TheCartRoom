// Pass 1: every page at every size. Headless. Reports script errors, failed requests, sideways scroll,
// unclipped elements past the right edge, broken images and text overflowing buttons.
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const fs = require('fs');
const BASE = process.env.BASE || 'http://127.0.0.1:8800';
const SIZES = (process.env.SIZES || '375x812,414x896,768x1024,820x1180,1024x768,1280x800,1440x900').split(',').map(s => s.split('x').map(Number));
const urls = JSON.parse(fs.readFileSync(process.argv[2]));
const out = process.argv[3];

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  const results = [];
  const jobs = [];
  for (const [w, h] of SIZES) for (const u of urls) jobs.push({ u, w, h });
  let next = 0;
  async function worker() {
    while (next < jobs.length) {
      const { u, w, h } = jobs[next++];
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, isMobile: w < 768, hasTouch: w < 768, deviceScaleFactor: 1 });
      const page = await ctx.newPage();
      const issues = [];
      page.on('pageerror', e => issues.push('pageerror: ' + e.message.slice(0, 200)));
      page.on('console', m => { if (m.type() === 'error') issues.push('console: ' + m.text().slice(0, 200)); });
      page.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)/.test(r.url())) issues.push('failed: ' + r.url().replace(BASE, '') + ' ' + (r.failure() || {}).errorText); });
      page.on('response', r => { if (r.status() >= 400) issues.push('http ' + r.status() + ': ' + r.url().replace(BASE, '')); });
      try {
        const resp = await page.goto(BASE + u, { waitUntil: 'load', timeout: 30000 });
        if (resp.status() !== 200) issues.push('status ' + resp.status());
        // scroll through so lazy images load and scroll-triggered layouts run
        await page.evaluate(async () => {
          const step = innerHeight * 0.8;
          for (let y = 0; y < document.documentElement.scrollHeight; y += step) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
          scrollTo(0, 0);
        });
        await page.waitForTimeout(700);
        const r = await page.evaluate(() => {
          const vw = document.documentElement.clientWidth, res = { sw: document.documentElement.scrollWidth, bsw: document.body.scrollWidth, vw, off: [], broken: [], textOver: [] };
          const clips = el => { for (let a = el.parentElement; a && a !== document.body && a !== document.documentElement; a = a.parentElement) { const s = getComputedStyle(a); if (s.overflowX !== 'visible' || s.clipPath !== 'none' || s.contain.includes('paint')) return true; } return false; };
          const visible = el => { const s = getComputedStyle(el); return s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0; };
          for (const el of document.body.querySelectorAll('*')) {
            const b = el.getBoundingClientRect();
            if (!b.width || !b.height) continue;
            if ((b.right > vw + 2 || b.left < -2) && visible(el) && !clips(el) && getComputedStyle(el).position !== 'fixed' && !el.closest('[hidden],[aria-hidden="true"],.visually-hidden,dialog:not([open]),details:not([open]) > :not(summary)')) {
              res.off.push((el.id ? '#' + el.id : el.tagName.toLowerCase() + '.' + String(el.className).trim().split(/\s+/).slice(0, 2).join('.')) + ' [' + Math.round(b.left) + '..' + Math.round(b.right) + ']');
            }
          }
          for (const img of document.images) if (img.complete && img.naturalWidth === 0 && img.getAttribute('src') && visible(img)) res.broken.push(img.getAttribute('src'));
          for (const el of document.querySelectorAll('button, .cr-btn, a.button, .button, .cr-depts__list a, .cr-pill, summary')) {
            const s = getComputedStyle(el);
            if (visible(el) && el.offsetWidth && !el.matches('.skip-to-content-link, .visually-hidden *') && el.scrollWidth > el.clientWidth + 2 && s.overflow !== 'visible' && el.textContent.trim()) res.textOver.push(el.textContent.trim().slice(0, 40));
          }
          res.off = [...new Set(res.off)].slice(0, 8);
          return res;
        });
        if (r.sw > r.vw + 1) issues.push('sideways scroll: page ' + r.sw + 'px wide on ' + r.vw);
        if (r.off.length) issues.push('past edge: ' + r.off.join(', '));
        if (r.broken.length) issues.push('broken img: ' + r.broken.slice(0, 3).join(', '));
        if (r.textOver.length) issues.push('text cut: ' + [...new Set(r.textOver)].slice(0, 5).join(' | '));
      } catch (e) { issues.push('error: ' + e.message.slice(0, 200)); }
      if (issues.length) results.push({ u, size: w + 'x' + h, issues: [...new Set(issues)] });
      await ctx.close();
    }
  }
  await Promise.all(Array.from({ length: 6 }, worker));
  await browser.close();
  fs.writeFileSync(out, JSON.stringify(results, null, 1));
  console.log('jobs', jobs.length, 'with issues', results.length);
})();
