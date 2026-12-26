// Pass 2: interactions. Headless. Phone menu (every room panel), search, sorting, basket, newsletter, product page, 404.
const { chromium } = require(process.env.PLAYWRIGHT_CORE || 'playwright-core');
const BASE = process.env.BASE || 'http://127.0.0.1:8800';
const fails = [], passes = [];
const ok = (cond, name, info) => { (cond ? passes : fails).push(name + (cond || !info ? '' : ' :: ' + info)); };

async function newPage(browser, w, h) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, isMobile: w < 768, hasTouch: w < 768 });
  const page = await ctx.newPage();
  page.errs = [];
  page.on('pageerror', e => page.errs.push(e.message.slice(0, 160)));
  page.on('console', m => { if (m.type() === 'error' && !/portfolio demo/.test(m.text())) page.errs.push('console: ' + m.text().slice(0, 160)); });
  return page;
}
const rect = (page, sel) => page.evaluate(s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, r: r.right, b: r.bottom }; }, sel);
const toastOn = page => page.evaluate(() => { const t = document.getElementById('cr-demo-toast'); return !!t && t.classList.contains('is-on') && t.textContent.length > 10; });

async function phoneMenu(browser, w, h) {
  const tag = `menu ${w}x${h}`;
  const page = await newPage(browser, w, h);
  await page.goto(BASE + '/', { waitUntil: 'load' });
  const summary = 'header-drawer > details > summary';
  if (!(await page.locator(summary).isVisible())) { ok(true, tag + ': no phone menu at this size'); await page.context().close(); return; }
  await page.click(summary);
  await page.waitForTimeout(2400);
  const sheet = await rect(page, '.cr-header .menu-drawer');
  ok(sheet && sheet.w >= w * 0.95 && sheet.b <= h + 40, tag + ': sheet fills the screen', JSON.stringify(sheet));
  const st = await page.evaluate(() => [...document.querySelectorAll('.menu-drawer__navigation > .menu-drawer__menu > li')].map(li => {
    const el = li.querySelector(':scope > details > summary, :scope > a'); const r0 = el.getBoundingClientRect();
    el.scrollIntoView({ block: 'nearest' }); const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    const sh = document.querySelector('.cr-header .menu-drawer').getBoundingClientRect();
    const res = { t: el.textContent.trim().split('\n')[0], x: r0.left, y: r0.top, r: r0.right, b: r0.bottom, op: +s.opacity, ok: r.left >= 0 && r.right <= innerWidth && r.top >= sh.top - 1 && r.bottom <= Math.min(innerHeight, sh.bottom) + 1, needScroll: r0.bottom > Math.min(innerHeight, sh.bottom) + 1 };
    document.querySelector('.menu-drawer__navigation-container').scrollTop = 0; return res;
  }));
  const off = st.filter(s => !s.ok || s.op < 0.9);
  ok(!off.length, tag + ': all ' + st.length + ' stickers reachable on the sheet', off.map(s => s.t + ' ' + [s.x, s.y, s.r, s.b].map(Math.round)).join('; '));
  if (h >= 740) ok(!st.some(s => s.needScroll), tag + ': no scrolling needed on a normal-height phone', st.filter(s => s.needScroll).map(s => s.t).join(', '));
  const over = [];
  for (let i = 0; i < st.length; i++) for (let j = i + 1; j < st.length; j++) {
    const a = st[i], b = st[j], ix = Math.min(a.r, b.r) - Math.max(a.x, b.x), iy = Math.min(a.b, b.b) - Math.max(a.y, b.y);
    if (ix > 6 && iy > 6) over.push(a.t + ' / ' + b.t);
  }
  ok(!over.length, tag + ': stickers do not overlap', over.join('; '));
  const subFlips = await page.evaluate(() => document.querySelectorAll('.menu-drawer__submenu .cr-flip').length);
  const wallFlips = await page.evaluate(() => document.querySelectorAll('.menu-drawer__navigation > .menu-drawer__menu > li .cr-flip').length);
  ok(subFlips === 0 && wallFlips >= 12, tag + ': nicknames only on the wall stickers', subFlips + ' in panels, ' + wallFlips + ' on wall');
  const dupes = await page.evaluate(() => [...document.querySelectorAll('.menu-drawer__submenu')].map(s => [...s.querySelectorAll('a')].map(a => a.textContent.trim().toLowerCase())).filter(t => new Set(t).size !== t.length).length);
  ok(dupes === 0, tag + ': no panel lists the same name twice', dupes + ' panels');
  const n = await page.locator('.menu-drawer__navigation > .menu-drawer__menu > li > details').count();
  for (let i = 0; i < n; i++) {
    const li = page.locator('.menu-drawer__navigation > .menu-drawer__menu > li > details').nth(i);
    const name = (await li.locator('> summary').innerText()).trim().split('\n')[0];
    await li.locator('> summary').click();
    await page.waitForTimeout(700);
    const sub = await li.evaluate(d => { const s = d.querySelector(':scope > .menu-drawer__submenu'); const r = s.getBoundingClientRect(); const cs = getComputedStyle(s);
      const links = [...s.querySelectorAll('a')].map(a => { const b = a.getBoundingClientRect(); return { t: a.textContent.trim(), x: b.left, r: b.right, y: b.top, b: b.bottom, w: b.width, h: b.height }; });
      const back = s.querySelector('.menu-drawer__close-button').getBoundingClientRect();
      return { x: r.left, y: r.top, w: r.width, h: r.height, vis: cs.visibility, links, back: { y: back.top, h: back.height } }; });
    const badLinks = sub.links.filter(l => !l.w || !l.h || l.x < 0 || l.r > w + 1);
    ok(sub.vis === 'visible' && sub.w >= sheet.w * 0.9 && sub.h >= sheet.h * 0.8 && Math.abs(sub.x - sheet.x) < 4, `${tag}: ${name} panel fills the sheet`, JSON.stringify({ x: sub.x, w: sub.w, h: sub.h, sheet }));
    ok(sub.links.length > 0 && !badLinks.length, `${tag}: ${name} panel shows its ${sub.links.length} links`, badLinks.map(l => l.t).join(', '));
    const reach = await li.evaluate(d => { const s = d.querySelector(':scope > .menu-drawer__submenu'); const a = [...s.querySelectorAll('a')].pop(); a.scrollIntoView({ block: 'nearest' }); const r = a.getBoundingClientRect(), p = s.getBoundingClientRect();
      return r.top >= p.top - 1 && r.bottom <= Math.min(innerHeight, p.bottom) + 1 ? 'ok' : [Math.round(r.top), Math.round(r.bottom), Math.round(p.bottom), innerHeight].join(','); });
    ok(reach === 'ok', `${tag}: ${name} last link reachable`, reach);
    await li.locator('.menu-drawer__close-button').first().click();
    await page.waitForTimeout(700);
    const back = await li.evaluate(d => getComputedStyle(d.querySelector(':scope > .menu-drawer__submenu')).visibility);
    const stickersBack = await page.evaluate(() => getComputedStyle(document.querySelector('.menu-drawer__navigation > .menu-drawer__menu')).visibility);
    ok(back === 'hidden' && stickersBack === 'visible', `${tag}: ${name} back button returns to the stickers`, back + '/' + stickersBack);
  }
  // follow a room link
  await page.locator('.menu-drawer__navigation > .menu-drawer__menu > li > details').first().locator('> summary').click();
  await page.waitForTimeout(700);
  const firstLink = page.locator('.menu-drawer__navigation > .menu-drawer__menu > li > details').first().locator('.menu-drawer__submenu a').first();
  const href = await firstLink.getAttribute('href');
  await Promise.all([page.waitForURL('**' + href.split('?')[0] + '*', { timeout: 8000 }).catch(() => {}), firstLink.click()]);
  ok(page.url().includes(href.split('?')[0]), `${tag}: room link opens ${href}`, page.url());
  // close by the menu button, and with Escape
  await page.goto(BASE + '/', { waitUntil: 'load' });
  await page.click(summary); await page.waitForTimeout(2400);
  await page.click(summary); await page.waitForTimeout(2600);
  const closed = await page.evaluate(() => ({ open: document.querySelector('header-drawer > details').open, closing: document.documentElement.classList.contains('cr-menu-closing'),
    depts: getComputedStyle(document.querySelector('.cr-depts')).opacity, sheetVis: getComputedStyle(document.querySelector('.cr-header .menu-drawer')).visibility }));
  ok(!closed.open && !closed.closing && closed.sheetVis === 'hidden' && +closed.depts > 0.9, `${tag}: menu button closes and the shelf comes back`, JSON.stringify(closed));
  await page.click(summary); await page.waitForTimeout(2400);
  await page.keyboard.press('Escape'); await page.waitForTimeout(2600);
  ok(!(await page.evaluate(() => document.querySelector('header-drawer > details').open)), `${tag}: Escape closes the menu`);
  ok(!page.errs.length, `${tag}: no script errors`, page.errs.join(' | '));
  await page.context().close();
}

async function headerAndBasket(browser, w, h) {
  const tag = `basics ${w}x${h}`;
  const page = await newPage(browser, w, h);
  await page.goto(BASE + '/', { waitUntil: 'load' });
  // basket icon opens the empty drawer, which closes again
  await page.click('#cart-icon-bubble'); await page.waitForTimeout(900);
  const drawer = await page.evaluate(() => { const d = document.querySelector('cart-drawer'); const r = d.querySelector('.drawer__inner').getBoundingClientRect(); return { active: d.classList.contains('active'), x: r.left, r: r.right, w: r.width }; });
  ok(drawer.active && drawer.x >= -1 && drawer.r <= w + 1, `${tag}: basket drawer opens on screen`, JSON.stringify(drawer));
  await page.keyboard.press('Escape'); await page.waitForTimeout(700);
  if (await page.evaluate(() => document.querySelector('cart-drawer').classList.contains('active'))) { await page.locator('cart-drawer .drawer__close').first().click(); await page.waitForTimeout(700); }
  ok(!(await page.evaluate(() => document.querySelector('cart-drawer').classList.contains('active'))), `${tag}: basket drawer closes`);
  // add to basket from a home card
  const add = page.locator('main form[action="/cart/add"] [type=submit]:visible').first();
  if (await add.count()) { await add.click(); await page.waitForTimeout(400); ok(await toastOn(page), `${tag}: card add-to-basket shows the demo note`); }
  // newsletter
  const email = page.locator('form[action^="/contact"] input[type=email]:visible').first();
  if (await email.count()) {
    await email.fill('test@example.com'); await email.press('Enter'); await page.waitForTimeout(400);
    ok(await toastOn(page) && page.url().replace(/\/$/, '') === BASE, `${tag}: newsletter shows the demo note and stays put`, page.url());
  }
  // header search
  const q = page.locator('header form[action="/search"] input[name="q"]:visible').first();
  if (await q.count()) {
    await q.fill('bag'); await Promise.all([page.waitForURL('**/search*'), q.press('Enter')]);
    await page.waitForTimeout(1500);
    const res = await page.evaluate(() => ({ n: document.querySelectorAll('[data-cr-search-results] .cr-card').length, status: (document.querySelector('[data-cr-search-status]') || {}).textContent }));
    ok(res.n > 0, `${tag}: header search finds products for "bag"`, JSON.stringify(res));
  } else ok(false, `${tag}: header search box visible`);
  ok(!page.errs.length, `${tag}: no script errors`, page.errs.join(' | '));
  await page.context().close();
}

async function searchPage(browser) {
  const page = await newPage(browser, 1280, 800);
  await page.goto(BASE + '/search?q=zzzqqq', { waitUntil: 'load' }); await page.waitForTimeout(1200);
  ok(await page.evaluate(() => !document.querySelector('[data-cr-search-empty]').hidden), 'search: nonsense shows the empty message');
  await page.goto(BASE + '/search?q=a', { waitUntil: 'load' }); await page.waitForTimeout(1200);
  const sel = page.locator('[data-cr-search-sort]');
  if (await sel.isVisible()) {
    await sel.selectOption('price-ascending'); await page.waitForTimeout(300);
    const prices = await page.evaluate(() => [...document.querySelectorAll('[data-cr-search-results] .cr-card')].map(c => +c.dataset.price));
    ok(prices.every((p, i) => !i || p >= prices[i - 1]), 'search: price sort works', prices.join(','));
  }
  await page.goto(BASE + '/search', { waitUntil: 'load' }); await page.waitForTimeout(800);
  const box = page.locator('[data-cr-search-form] input[name="q"]');
  if (await box.count()) { await box.fill('coffee'); await box.press('Enter'); await page.waitForTimeout(1200);
    ok(await page.evaluate(() => document.querySelectorAll('[data-cr-search-results] .cr-card').length) > 0, 'search: page box finds "coffee"'); }
  ok(!page.errs.length, 'search: no script errors', page.errs.join(' | '));
  await page.context().close();
}

async function collectionSort(browser) {
  const page = await newPage(browser, 1280, 800);
  await page.goto(BASE + '/collections/all', { waitUntil: 'load' });
  const count = await page.locator('.cr-colgrid .cr-cards > .cr-card').count();
  const handles = await page.evaluate(() => new Set([...document.querySelectorAll('.cr-colgrid .cr-cards > .cr-card a.cr-card__media')].map(a => a.getAttribute('href'))).size);
  ok(count === 52 && handles === 52, 'collection: all 52 products on one page, no repeats', count + '/' + handles);
  for (const [how, check] of [['price-ascending', (a, b) => a.p <= b.p], ['price-descending', (a, b) => a.p >= b.p], ['title-ascending', (a, b) => a.t.localeCompare(b.t) <= 0], ['created-descending', null]]) {
    await page.selectOption('#cr-sort', how); await page.waitForTimeout(500);
    const cards = await page.evaluate(() => [...document.querySelectorAll('.cr-colgrid .cr-cards > .cr-card')].map(c => ({ p: +c.dataset.price, t: c.querySelector('.cr-card__media').getAttribute('aria-label').toLowerCase() })));
    ok(cards.length === 52 && (!check || cards.every((c, i) => !i || check(cards[i - 1], c))), 'collection: sort ' + how, cards.slice(0, 5).map(c => c.p).join(','));
  }
  await page.goto(BASE + '/collections/tech?sort_by=price-descending', { waitUntil: 'load' }); await page.waitForTimeout(300);
  const p = await page.evaluate(() => [...document.querySelectorAll('.cr-colgrid .cr-cards > .cr-card')].map(c => +c.dataset.price));
  ok(p.length > 0 && p.every((x, i) => !i || x <= p[i - 1]), 'collection: ?sort_by= in the address works', p.join(','));
  ok(!page.errs.length, 'collection: no script errors', page.errs.join(' | '));
  await page.context().close();
}

async function productPage(browser, w, h, set, handle) {
  const tag = `product ${set} ${w}x${h} ${handle}`;
  const page = await newPage(browser, w, h);
  await page.goto(`${BASE}/products/${handle}?set=${set}`, { waitUntil: 'load' });
  ok(await page.evaluate(s => document.documentElement.dataset.pdpSet === s, set), `${tag}: set applied`);
  // quantity buttons
  const plus = page.locator('product-info quantity-input button[name="plus"]:visible').first();
  if (await plus.count()) { await plus.click(); ok(await page.locator('product-info quantity-input input:visible').first().inputValue() === '2', `${tag}: quantity + works`); }
  // add to basket
  await page.locator('product-info form[action="/cart/add"] [type=submit]:visible').first().click(); await page.waitForTimeout(400);
  ok(await toastOn(page), `${tag}: add to basket shows the demo note`);
  // goes with: scroll to it, cards load
  await page.evaluate(async () => { const r = document.querySelector('product-recommendations'); if (!r) return; const to = r.getBoundingClientRect().top + scrollY - innerHeight / 2; for (let y = scrollY; y < to; y += innerHeight / 3) { scrollTo(0, y); await new Promise(f => setTimeout(f, 50)); } scrollTo(0, to); });
  await page.waitForTimeout(1500);
  const rel = await page.evaluate(() => { const cards = [...document.querySelectorAll('.cr-related__cards > .cr-card')].filter(c => c.offsetWidth); const vw = document.documentElement.clientWidth;
    return { n: cards.length, off: cards.filter(c => { const r = c.getBoundingClientRect(); return r.width < 40 || r.height < 40; }).length, sw: document.documentElement.scrollWidth, vw }; });
  ok(rel.n > 0 && !rel.off, `${tag}: "Goes with" shows cards`, JSON.stringify(rel));
  ok(rel.sw <= rel.vw + 1, `${tag}: no sideways scroll after "Goes with" loads`, rel.sw + ' > ' + rel.vw);
  const bundle = page.locator('[data-cr-add-bundle]:visible, [data-cr-add-ticked]:visible').first();
  if (await bundle.count() && await bundle.isEnabled()) { await bundle.click(); await page.waitForTimeout(400); ok(await toastOn(page), `${tag}: bundle/ticked add shows the demo note`); }
  // detail tabs (tidy set)
  const tabs = page.locator('[data-cr-tab]:visible');
  for (let i = 0; i < Math.min(await tabs.count(), 6); i++) { await tabs.nth(i).click(); }
  ok(!page.errs.length, `${tag}: no script errors`, page.errs.join(' | '));
  await page.context().close();
}

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  const sizes = [[320, 640], [375, 667], [375, 812], [390, 844], [414, 896], [600, 960], [749, 1000], [768, 1024], [820, 1180], [1024, 768], [1280, 800], [1440, 900]];
  const tasks = [];
  for (const [w, h] of sizes) { tasks.push(() => phoneMenu(browser, w, h)); tasks.push(() => headerAndBasket(browser, w, h)); }
  tasks.push(() => searchPage(browser), () => collectionSort(browser));
  const sets = ['shop-floor', 'sticker-wall', 'big-yellow', 'paper-trail', 'tidy', 'editorial', 'fun-fair', 'bundle-up'];
  const prods = ['side-step', 'adjustable-y-front-harness', 'lions-mane-powder', 'ethiopian-washed'];
  for (const s of sets) for (const [w, h] of [[375, 812], [768, 1024], [1280, 800]]) tasks.push(() => productPage(browser, w, h, s, prods[(sets.indexOf(s) + w) % prods.length]));
  let i = 0;
  await Promise.all(Array.from({ length: 5 }, async () => { while (i < tasks.length) { const t = tasks[i++]; try { await t(); } catch (e) { ok(false, 'task crashed', e.message.split('\n')[0]); } } }));
  await browser.close();
  console.log('PASS', passes.length, 'FAIL', fails.length);
  fails.forEach(f => console.log('FAIL', f));
})();
