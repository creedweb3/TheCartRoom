<div align="center">

<a href="https://thecartroom.com/"><img src="docs/readme/banner.png" alt="The Cart Room: everything you need, one cart. A Shopify theme." width="100%"></a>

<br>

<a href="https://thecartroom.com/"><img src="docs/readme/badge-demo.png" height="26" alt="demo: live"></a>
<a href="theme/"><img src="docs/readme/badge-shopify.png" height="26" alt="shopify: liquid"></a>
<a href="https://themes.shopify.com/themes/origin"><img src="docs/readme/badge-origin.png" height="26" alt="built on: origin"></a>
<a href="theme/sections"><img src="docs/readme/badge-sections.png" height="26" alt="sections: 21"></a>
<a href="static-demo/"><img src="docs/readme/badge-pages.png" height="26" alt="hosted on: cloudflare pages"></a>

<br>

### A loud, playful Shopify theme for a 13-department shop

Liquid sections, hand-written CSS and a little JavaScript on top of Shopify's Origin theme.<br>
The live demo runs without a store: browse freely, checkout is switched off.

<br>

<a href="https://thecartroom.com/"><img src="docs/readme/pill-demo.png" alt="Live demo" height="46"></a>&nbsp;
<a href="theme/"><img src="docs/readme/pill-theme.png" alt="Theme code" height="46"></a>&nbsp;
<a href="static-demo/"><img src="docs/readme/pill-static.png" alt="Static demo" height="46"></a>&nbsp;
<a href="brand/"><img src="docs/readme/pill-brand.png" alt="Brand kit" height="46"></a>

</div>

<br>

## ✦ What you get

<p>
<img src="docs/readme/card-home.png" alt="A home page that shouts: ticker, thirteen department pills, a hand-drawn hero, deals, trending picks, reviews and a newsletter band" width="49%">
<img src="docs/readme/card-collection.png" alt="Departments and subcategories: each department has its own head, subcategory chips with counts, sorting and taped-on product cards" width="49%">
<img src="docs/readme/card-product.png" alt="Product pages with character: a ticket-style photo frame, a price tag, dispatch timing, a trust band and Goes with picks" width="49%">
<img src="docs/readme/card-phones.png" alt="Built for phones first: a full-screen pick a room menu, a basket drawer and layouts tested at every common screen size" width="49%">
</p>

<img src="docs/readme/features.png" alt="21 sections, 13 departments, 3 colours, 0 leaks" width="100%">

## ✦ How the demo ships

<img src="docs/readme/pipeline.png" alt="Pipeline: theme, saved pages, leak scan, assets, build, Cloudflare Pages" width="100%">

## ✦ Link previews

<img src="docs/readme/previews.png" alt="Link previews: a wide 1200x627 picture listed first for LinkedIn, Facebook, X and Discord, and a 1200x1200 square listed second for apps with square thumbnails" width="100%">

Every page links to them with full `https://` addresses; product pages lead with their own photo. Both are drawn from [docs/readme/og.html](docs/readme/og.html): `node docs/readme/render.cjs` redraws them, and each build tags the links with a version so no one is shown a stale copy.

## ✦ Run it locally

<p align="center">
<a href="https://thecartroom.com/"><img src="docs/readme/btn-demo.png" alt="Open the live demo" height="56"></a>&nbsp;&nbsp;
<a href="theme/"><img src="docs/readme/btn-theme.png" alt="Browse the theme code" height="56"></a>
</p>

```bash
git config core.hooksPath .githooks                 # switch on the leak check, once per clone
bash static-demo/build.sh                           # build the demo into static-demo/site
node static-demo/serve.cjs static-demo/site 8800    # then open http://127.0.0.1:8800
```

Headless checks for every page and every screen size, and for the menus, search, sorting and basket:

```bash
node static-demo/test-pages.cjs
node static-demo/test-ui.cjs
```

## ✦ Inside the repo

<p>
<a href="theme/sections"><img src="docs/readme/tile-sections.png" alt="Sections: theme/sections" width="49%"></a>
<a href="theme/assets"><img src="docs/readme/tile-assets.png" alt="Styles and script: theme/assets" width="49%"></a>
<a href="static-demo"><img src="docs/readme/tile-demo.png" alt="Static demo: static-demo" width="49%"></a>
<a href="tools"><img src="docs/readme/tile-tools.png" alt="Catalog tools: tools" width="49%"></a>
<a href="brand"><img src="docs/readme/tile-brand.png" alt="Brand kit: brand" width="49%"></a>
<a href=".githooks"><img src="docs/readme/tile-hooks.png" alt="Leak checks: .githooks" width="49%"></a>
</p>

<div align="center">
<br>
<sub>The theme adds its own sections, snippets and styles on top of Shopify's free <a href="https://themes.shopify.com/themes/origin">Origin</a> theme.<br>The demo is a portfolio piece: browse freely, checkout is switched off. README images are made by <a href="docs/readme/">docs/readme</a>. Not affiliated with Shopify.<br>Made by Deep Patel · <a href="https://heydeep.dev">heydeep.dev</a></sub>
</div>
