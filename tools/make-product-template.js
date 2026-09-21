// Writes theme/templates/product.json. The info column is Origin's main-product with our own
// custom_liquid blocks around its price / variant / quantity / buy machinery, followed by the
// Cart Room details band, trust band and "goes with". Usage: node tools/make-product-template.js
const fs = require('fs');
const path = require('path');
const root = path.join(__dirname, '..');

const dept = `{%- liquid
  assign dept_handle = ''
  for tag in product.tags
    if tag contains 'dept:'
      assign dept_handle = tag | remove: 'dept:'
      break
    endif
  endfor
  if dept_handle == ''
    for col in product.collections
      if col.handle == 'tech' or col.handle == 'home' or col.handle == 'garden-diy' or col.handle == 'fashion' or col.handle == 'beauty-wellbeing' or col.handle == 'food-nutrition' or col.handle == 'kids-baby' or col.handle == 'pets' or col.handle == 'sport-outdoors' or col.handle == 'car-bike' or col.handle == 'craft-stationery'
        assign dept_handle = col.handle
        break
      endif
    endfor
  endif
  assign dept = collections[dept_handle]
-%}
<div class="cr-pdp__eyebrow">
  {%- if dept != blank -%}
    <a class="cr-eyebrow cr-pdp__dept" href="{{ dept.url }}">{% render 'cart-room-dept-name', handle: dept.handle, title: dept.title %}</a>
  {%- endif -%}
  {%- if product.vendor != blank and product.vendor != shop.name -%}
    <span class="cr-pdp__vendor">{{ product.vendor | escape }}</span>
  {%- endif -%}
</div>`;

const title = `<h1 class="cr-pdp__title cr-display">{{ product.metafields.custom.display_title | default: product.title | escape }}</h1>`;

const highlights = `{%- assign hl = product.metafields.custom.highlights.value -%}
{%- if hl != blank -%}
  <ul class="cr-pdp-highlights">
    {%- assign lines = hl | newline_to_br | split: '<br />' -%}
    {%- for line in lines limit: 4 -%}
      {%- assign l = line | strip -%}
      {%- if l != blank -%}<li>{{ l | escape }}</li>{%- endif -%}
    {%- endfor -%}
  </ul>
{%- endif -%}`;

const sizelink = `{%- if product.metafields.custom.size_chart.value != blank -%}
  <a href="#cr-size-chart" class="cr-pdp__sizelink">Size chart &darr;</a>
{%- endif -%}`;

const dispatch = `{%- if localization.market.handle == 'gb' -%}
<div class="cr-dispatch" data-cutoff-hour="14" data-cutoff-minute="0">
  <span class="cr-dispatch__dot" aria-hidden="true"></span>
  <span class="cr-dispatch__text">Order by 2 pm for dispatch today</span>
</div>
<script>
  (function () {
    var el = document.currentScript.previousElementSibling;
    if (!el) return;
    var out = el.querySelector('.cr-dispatch__text');
    var cutH = parseInt(el.dataset.cutoffHour, 10), cutM = parseInt(el.dataset.cutoffMinute, 10);
    var fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/London', weekday: 'short', hour: 'numeric', minute: 'numeric', hour12: false });
    var days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    function tick() {
      var parts = {};
      fmt.formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; });
      var day = days.indexOf(parts.weekday), h = parseInt(parts.hour, 10) % 24, m = parseInt(parts.minute, 10);
      var mins = (cutH * 60 + cutM) - (h * 60 + m);
      var text;
      if (day <= 4 && mins > 0) {
        var hh = Math.floor(mins / 60), mm = mins % 60;
        text = 'Order in the next ' + (hh ? hh + 'h ' : '') + mm + 'm for dispatch today';
      } else if (day === 4 || day === 5 || day === 6) {
        text = 'Order now for dispatch on Monday';
      } else {
        text = 'Order now for dispatch tomorrow';
      }
      out.textContent = text;
    }
    tick();
    setInterval(tick, 30000);
  })();
</script>
{%- endif -%}`;

const delivery = `<ul class="cr-pdp-notes">
  <li><svg viewBox="0 0 48 48" class="cr-icon" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 13 H29 V34 H3 Z" class="cr-icon__y"/><path d="M29 20 H37 L45 28 V34 H29 Z" class="cr-icon__y"/><circle cx="12" cy="36" r="4.5" class="cr-icon__p"/><circle cx="36" cy="36" r="4.5" class="cr-icon__p"/></svg>
    {%- if localization.market.handle == 'gb' -%}Tracked delivery, 2–3 working days{%- else -%}Tracked delivery to {{ localization.country.name }}, priced in {{ localization.country.currency.iso_code }} at checkout{%- endif -%}</li>
  <li><svg viewBox="0 0 48 48" class="cr-icon" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 22 A14 14 0 1 1 15 33" stroke-width="3.6"/><path d="M9 12 V22 H19" stroke-width="3.6"/><circle cx="24" cy="24" r="5" class="cr-icon__y"/></svg>
    30-day returns, refund within 5 working days</li>
</ul>`;

const trustBlocks = {
  t1: { type: 'item', settings: { icon: 'check', title: 'Picked by people', text: 'Chosen by us, not by an algorithm', show: 'all' } },
  t2: { type: 'item', settings: { icon: 'pin', title: 'Sent from the UK', text: 'Usually dispatched within 1 working day', show: 'uk' } },
  x1: { type: 'item', settings: { icon: 'globe', title: 'Shipped to {country}', text: 'From a local warehouse wherever we can', show: 'intl' } },
  t3: { type: 'item', settings: { icon: 'truck', title: 'Tracked to your door', text: 'A tracking number on every order', show: 'uk' } },
  x2: { type: 'item', settings: { icon: 'truck', title: 'Tracked to your door', text: 'A tracking number on every order', show: 'intl' } },
  t4: { type: 'item', settings: { icon: 'return', title: '30-day returns', text: 'Refund within 5 working days', show: 'all' } },
};

const template = {
  sections: {
    main: {
      type: 'main-product',
      blocks: {
        dept: { type: 'custom_liquid', settings: { custom_liquid: dept } },
        title: { type: 'custom_liquid', settings: { custom_liquid: title } },
        price: { type: 'price', settings: {} },
        highlights: { type: 'custom_liquid', settings: { custom_liquid: highlights } },
        variant_picker: { type: 'variant_picker', settings: { picker_type: 'button', swatch_shape: 'circle' } },
        sizelink: { type: 'custom_liquid', settings: { custom_liquid: sizelink } },
        quantity_selector: { type: 'quantity_selector', settings: {} },
        buy_buttons: { type: 'buy_buttons', settings: { show_dynamic_checkout: true, show_gift_card_recipient: false } },
        dispatch: { type: 'custom_liquid', settings: { custom_liquid: dispatch } },
        delivery: { type: 'custom_liquid', settings: { custom_liquid: delivery } },
        share: { type: 'share', settings: { share_label: 'Share' } },
      },
      block_order: ['dept', 'title', 'price', 'highlights', 'variant_picker', 'sizelink', 'quantity_selector', 'buy_buttons', 'dispatch', 'delivery', 'share'],
      settings: {
        enable_sticky_info: true,
        color_scheme: 'scheme-1',
        media_size: 'medium',
        constrain_to_viewport: true,
        media_fit: 'contain',
        gallery_layout: 'thumbnail_slider',
        media_position: 'left',
        image_zoom: 'lightbox',
        mobile_thumbnails: 'show',
        hide_variants: true,
        enable_video_looping: false,
        padding_top: 24,
        padding_bottom: 8,
      },
    },
    details: {
      type: 'cart-room-product-details',
      settings: {
        eyebrow: 'Read the label',
        title: "Everything you'd ask us in the shop",
        delivery_page: 'delivery',
        returns_page: 'returns',
        sizing_note: '<p>Measurements are in centimetres. Between sizes? Take the larger one — wrong size, return it within 30 days and we swap it.</p>',
      },
    },
    trust: {
      type: 'cart-room-trust',
      blocks: trustBlocks,
      block_order: Object.keys(trustBlocks),
      settings: { show_payment: true, payment_label: 'Secure checkout' },
    },
    related: { type: 'cart-room-related', settings: { eyebrow: 'Same basket', title: 'Goes with', limit: 6 } },
  },
  order: ['main', 'details', 'related', 'trust'],
};

fs.writeFileSync(path.join(root, 'theme/templates/product.json'), JSON.stringify(template, null, 2) + '\n');
console.log('wrote theme/templates/product.json');
