<div align="center">

<a href="https://thecartroom.com/"><img src="docs/readme/banner.png" alt="The Cart Room: everything you need, one cart. A Shopify theme." width="100%"></a>

<br>

[![Live demo](https://img.shields.io/website?url=https%3A%2F%2Fthecartroom.com&style=flat-square&label=demo&up_message=live&labelColor=0b0b0b&color=ffce1b)](https://thecartroom.com/)
[![Shopify Liquid](https://img.shields.io/badge/shopify-liquid-ffce1b?style=flat-square&labelColor=0b0b0b&logo=shopify&logoColor=white)](theme/)
[![Built on Origin](https://img.shields.io/badge/built_on-origin-e4e4e4?style=flat-square&labelColor=0b0b0b)](https://themes.shopify.com/themes/origin)
[![Cloudflare Pages](https://img.shields.io/badge/hosted_on-cloudflare_pages-e4e4e4?style=flat-square&labelColor=0b0b0b&logo=cloudflare&logoColor=white)](static-demo/)
[![Last commit](https://img.shields.io/github/last-commit/creedweb3/TheCartRoom?style=flat-square&label=updated&labelColor=0b0b0b&color=e4e4e4)](https://github.com/creedweb3/TheCartRoom/commits/main)

**A loud, playful Shopify storefront for a shop with thirteen departments.**<br>
Liquid sections, hand-written CSS and a little JavaScript on top of Shopify's Origin theme, with a static demo anyone can browse.

[**Live demo**](https://thecartroom.com/) &nbsp;·&nbsp; [**Theme code**](theme/) &nbsp;·&nbsp; [**Static demo**](static-demo/) &nbsp;·&nbsp; [**Brand kit**](brand/)

</div>

<br>

## ✦ What you get

<table>
<tr>
<td width="50%" valign="top"><img src="docs/readme/shot-home.png" alt="Home page with the yellow hero"><br><b>A home page that shouts.</b> Ticker, thirteen department pills, a hand-drawn hero, deals, trending picks, reviews and a newsletter band.</td>
<td width="50%" valign="top"><img src="docs/readme/shot-collection.png" alt="Department page with product cards"><br><b>Departments and subcategories.</b> Each department has its own head, subcategory chips with counts, sorting and taped-on product cards.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="docs/readme/shot-product.png" alt="Product page with ticket-style photo frame"><br><b>Product pages with character.</b> A ticket-style photo frame, a price tag, dispatch timing, a trust band and "Goes with" picks.</td>
<td width="50%" valign="top"><img src="docs/readme/phones.png" alt="Three phone screens: home, room picker menu, product"><br><b>Built for phones first.</b> A full-screen "pick a room" menu, a basket drawer and layouts tested at every common screen size.</td>
</tr>
</table>

<table>
<tr>
<td align="center" width="25%"><b>21 sections</b><br><sub>Every block of the shop is a section you can move around in the theme editor.</sub></td>
<td align="center" width="25%"><b>13 departments</b><br><sub>Products sort themselves into departments from their Shopify category.</sub></td>
<td align="center" width="25%"><b>One brand</b><br><sub>Ink, paper and yellow, Luckiest Guy type and a cart with eyes.</sub></td>
<td align="center" width="25%"><b>No leaks</b><br><sub>A commit hook and a build scan keep store keys and personal details out.</sub></td>
</tr>
</table>

## ✦ How the demo ships

<img src="docs/readme/pipeline.png" alt="Pipeline: theme, saved pages, leak scan, assets, build, Cloudflare Pages" width="100%">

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
<sub>The theme adds its own sections, snippets and styles on top of Shopify's free <a href="https://themes.shopify.com/themes/origin">Origin</a> theme.<br>The demo is a portfolio piece: browse freely, checkout is switched off. README images are made by <a href="docs/readme/">docs/readme</a>. Not affiliated with Shopify.</sub>
</div>
