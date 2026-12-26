/* The Cart Room, static portfolio demo.
   The real shop runs on Shopify; this copy is plain files, so the parts that need Shopify's server are answered here:
   basket writes get a friendly "checkout is off" note, the basket reads as empty, section reloads fetch the plain page,
   and collection sorting happens in the browser. */
(function () {
  'use strict';
  var MSG = 'This is a portfolio demo, so the basket and checkout are switched off.';
  var MAIL = 'This is a portfolio demo, so no emails are collected.';
  var EMPTY = { token: 'demo', note: null, attributes: {}, original_total_price: 0, total_price: 0, total_discount: 0, total_weight: 0,
    item_count: 0, items: [], requires_shipping: false, currency: 'GBP', items_subtotal_price: 0, cart_level_discount_applications: [] };

  var timer;
  function toast(text) {
    var el = document.getElementById('cr-demo-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'cr-demo-toast'; el.className = 'cr-demo-toast'; el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
      document.body.appendChild(el);
    }
    el.textContent = text;
    el.classList.add('is-on');
    clearTimeout(timer);
    timer = setTimeout(function () { el.classList.remove('is-on'); }, 3800);
  }
  window.crDemoToast = toast;

  function json(obj, status) {
    return new Response(JSON.stringify(obj), { status: status || 200, headers: { 'Content-Type': 'application/json' } });
  }

  // what Shopify's own scripts would have set up on the page
  window.Shopify = window.Shopify || { shop: 'thecartroom.com', locale: 'en', currency: { active: 'GBP', rate: '1.0' }, country: 'GB', routes: { root: '/' }, designMode: false };
  window.StandardEvents = window.StandardEvents || { createViewEventElement: function (Base) { return class extends (Base || HTMLElement) { connectedCallback() {} disconnectedCallback() {} attributeChangedCallback() {} dispatchViewEvent() {} }; } };
  ['collection-component', 'product-component'].forEach(function (n) { if (!customElements.get(n)) customElements.define(n, window.StandardEvents.createViewEventElement()); });

  var realFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    var url = typeof input === 'string' ? input : (input && input.url) || String(input);
    var u;
    try { u = new URL(url, location.href); } catch (e) { return realFetch(input, init); }
    if (u.origin !== location.origin) return realFetch(input, init);
    var p = u.pathname.replace(/\/+$/, '');
    if (/^\/cart\/(add|change|update|clear)(\.js|\.json)?$/.test(p)) {
      toast(MSG);
      return Promise.resolve(json({ status: 422, message: 'Portfolio demo', description: MSG, errors: MSG }, 422));
    }
    if (/^\/cart\.(js|json)$/.test(p)) return Promise.resolve(json(EMPTY));
    if (/^\/search\/suggest/.test(p)) {
      return Promise.resolve(new Response('<div id="shopify-section-predictive-search"><div id="predictive-search-results"></div></div>', { status: 200, headers: { 'Content-Type': 'text/html' } }));
    }
    if (p === '/recommendations/products') return realFetch('/recommendations/' + u.searchParams.get('product_id'));
    if (u.searchParams.has('section_id') || u.searchParams.has('sections')) return realFetch(u.pathname, init && { credentials: init.credentials });
    return realFetch(input, init);
  };

  // forms that would post to Shopify: basket, checkout, newsletter and contact
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!f || !f.getAttribute) return;
    var a = f.getAttribute('action') || '';
    if (/^\/(cart|checkout)/.test(a) || /^\/contact/.test(a)) {
      e.preventDefault();
      e.stopImmediatePropagation();
      toast(/^\/contact/.test(a) ? MAIL : MSG);
    }
  }, true);
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('[name="checkout"], a[href^="/checkout"], a[href^="/buy/"], .shopify-payment-button__button');
    if (b) { e.preventDefault(); e.stopImmediatePropagation(); toast(MSG); }
  }, true);

  // collection sorting, in the browser (the static host can't re-render the grid)
  var created = null;
  function loadCreated() {
    if (created) return Promise.resolve(created);
    return realFetch('/products.json').then(function (r) { return r.json(); }).then(function (j) {
      created = {};
      (j.products || []).forEach(function (p) { created[p.handle] = Date.parse(p.created_at) || 0; });
      return created;
    }).catch(function () { created = {}; return created; });
  }
  function handleOf(card) { var a = card.querySelector('a[href^="/products/"]'); return a ? a.getAttribute('href').split('/')[2].split('?')[0] : ''; }
  function titleOf(card) { var a = card.querySelector('.cr-card__media[aria-label]'); return (a ? a.getAttribute('aria-label') : card.textContent).trim().toLowerCase(); }
  function sortGrid(grid, how) {
    var cards = Array.prototype.slice.call(grid.children);
    cards.forEach(function (c, i) { if (c.dataset.crOrder == null) c.dataset.crOrder = i; });
    var by = {
      'title-ascending': function (a, b) { return titleOf(a).localeCompare(titleOf(b)); },
      'title-descending': function (a, b) { return titleOf(b).localeCompare(titleOf(a)); },
      'price-ascending': function (a, b) { return (+a.dataset.price || 0) - (+b.dataset.price || 0); },
      'price-descending': function (a, b) { return (+b.dataset.price || 0) - (+a.dataset.price || 0); },
      'created-ascending': function (a, b) { return (created[handleOf(a)] || 0) - (created[handleOf(b)] || 0); },
      'created-descending': function (a, b) { return (created[handleOf(b)] || 0) - (created[handleOf(a)] || 0); }
    }[how] || function (a, b) { return a.dataset.crOrder - b.dataset.crOrder; };
    var go = function () { cards.sort(by).forEach(function (c) { grid.appendChild(c); }); };
    if (/^created/.test(how)) loadCreated().then(go); else go();
  }
  function initSort() {
    document.querySelectorAll('form.cr-colgrid__sort select[name="sort_by"]').forEach(function (sel) {
      var grid = sel.closest('.cr-colgrid') && sel.closest('.cr-colgrid').querySelector('.cr-cards');
      if (!grid) return;
      var want = new URLSearchParams(location.search).get('sort_by');
      if (want && sel.querySelector('option[value="' + want + '"]')) { sel.value = want; sortGrid(grid, want); }
      sel.addEventListener('change', function () {
        sortGrid(grid, sel.value);
        var q = new URLSearchParams(location.search); q.set('sort_by', sel.value);
        history.replaceState(null, '', location.pathname + '?' + q.toString());
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initSort); else initSort();
})();
