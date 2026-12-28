"""Build the static demo of The Cart Room from the saved pages.
usage: python3 -I build_site.py <static-demo dir> <repo theme dir>   (run fetch_assets.py first; build.sh does both)"""
import gzip, hashlib, json, os, re, shutil, sys

S, THEME = sys.argv[1], sys.argv[2]
sys.path.insert(0, S)
from urlmap import local  # noqa: E402

SITE = S + '/site'
pages = json.load(gzip.open(S + '/dl/pages.json.gz'))
products = json.load(open(S + '/products.json'))['products']
HOST = 'the-cart-room.myshopify.com'

DROP_INLINE = ['exit_interstitial', 'standard-events', "shopify.content_", '"accessToken"', 'Shopify).modules', 'SignInWithShop',
               'shop-js', 'featureAssets', 'var __st', 'PaypalV4', 'captcha-bootstrap', 'var platform = navigator.platform', '#_st=',
               'webmcp', 'PaymentButton', 'portableWallets', 'OnlineStorePreviewBarNextData', 'TREKKIE', 'wpmLoader',
               'ShopifyAnalytics', 'customDocumentWrite', 'function n(){var o=[];function n(){o.push', 'shopify-cfh',
               'standard-actions.js', 'shopifycloud']


def balanced_div(h, start):
    """index just past the </div> that closes the <div at start"""
    depth = 0
    for m in re.compile(r'<div\b|</div>').finditer(h, start):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced div')


def cards(h):
    out = []
    for m in re.finditer(r'<div class="cr-sticker cr-card"', h):
        end = balanced_div(h, m.start())
        hm = re.search(r'href="/products/([a-z0-9-]+)', h[m.start():end])
        out.append((hm.group(1) if hm else None, m.start(), end))
    return out


def fix_script(m):
    tag, body = m.group(1), m.group(2)
    src = re.search(r'\bsrc=["\']([^"\']+)', tag)
    if src:
        return m.group(0) if '/cdn/shop/t/3/assets/' in src.group(1) else ''
    if any(k in body or k in tag for k in DROP_INLINE):
        return ''
    return m.group(0)


def asset(m):
    l = local(m.group(1))
    return l if l else m.group(0)


def clean_fragment(h):
    h = re.sub(r'(?:https?:)?//' + re.escape(HOST) + r'(/cdn/(?:shop|fonts)/[^"\'\s)>,]+)', asset, h)
    return re.sub(r'https?://' + re.escape(HOST), '', h)


def clean(h):
    h = re.sub(r'<script\b([^>]*)>(.*?)</script>', fix_script, h, flags=re.S)
    h = re.sub(r'<link\b[^>]*(?:shopifycloud|monorail|fonts\.shopifycdn|cdn\.shopify\.com|shopifysvc|\.atom"|oembed|/checkouts|rel="next"|rel="prev"|/\.well-known)[^>]*>', '', h)
    h = re.sub(r'<meta\b[^>]*name="shopify-[^>]*>', '', h)
    h = re.sub(r'(?:https?:)?//' + re.escape(HOST) + r'(/cdn/(?:shop|fonts)/[^"\'\s)>,]+)', asset, h)
    def esc_asset(m):
        l = local(m.group(1).replace('\\/', '/'))
        if l and not os.path.exists(SITE + l):
            alts = sorted(f for f in os.listdir(SITE + '/_a/f') if f.startswith(os.path.basename(l).rsplit('.', 1)[0] + '_w'))
            l = '/_a/f/' + alts[-1] if alts else l
        return ('https://thecartroom.com' + l).replace('/', '\\/') if l else m.group(0)
    h = re.sub(r'https?:\\/\\/' + re.escape(HOST) + r'(\\/cdn\\/(?:shop|fonts)\\/[^"\s]+)', esc_asset, h)
    h = h.replace('https:\\/\\/' + HOST, 'https:\\/\\/thecartroom.com')
    h = re.sub(r'https?://' + re.escape(HOST) + r'/customer_authentication/[^"\']*', '/account', h)
    h = re.sub(r'https?://' + re.escape(HOST), '', h)
    h = h.replace(' onchange="this.form.submit()"', '')
    h = h.replace('<head>', '<head>\n<link rel="stylesheet" href="/_a/demo.css"><script src="/_a/demo.js"></script>', 1)
    h = re.sub(r'(<body\b[^>]*>)', r'\1\n<div class="cr-demo-bar">Portfolio demo of a Shopify theme by Deep Patel &middot; <strong>browse freely, checkout is switched off</strong></div>', h, count=1)
    return h


# /collections/all: Shopify split it over three pages; the static copy shows all 52 on one
allp = pages['collections/all/index.html']
have = {c[0] for c in cards(allp)}
pool = {}
for k, h in pages.items():
    for handle, a, b in cards(h):
        if handle and handle not in pool:
            pool[handle] = h[a:b]
missing = [p['handle'] for p in products if p['handle'] not in have]
last_end = cards(allp)[-1][2]
allp = allp[:last_end] + ''.join(pool[x] for x in missing if x in pool) + allp[last_end:]
allp = re.sub(r'<nav class="cr-pages".*?</nav>', '', allp, flags=re.S)
pages['collections/all/index.html'] = allp
print('collections/all: added', len([x for x in missing if x in pool]), 'cards; not found:', [x for x in missing if x not in pool])

# the header section's inline script changed in the repo after the pages were saved: apply the same edits
reps = json.load(open(S + '/header-reps.json'))
patched = 0
for k in pages:
    for a, b in reps:
        if a in pages[k]:
            pages[k] = pages[k].replace(a, b); patched += 1
print('header script edits applied:', patched, 'of', len(reps) * len(pages))

SITE_URL = 'https://thecartroom.com'
HOME_DESC = ("A loud, playful storefront for a 13-department shop, built on Shopify&#39;s Origin theme. "
             "Portfolio demo by Deep Patel: browse freely, checkout is switched off.")
# a version tag that changes with the picture, so LinkedIn and the CDN never serve a stale copy
OGV = {n: hashlib.sha1(open(S + '/demo/' + n, 'rb').read()).hexdigest()[:8] for n in ('og.png', 'og-square.png')}
OG_IMAGE = ('<meta property="og:image" content="' + SITE_URL + '/_a/og.png?v=' + OGV['og.png'] + '">\n'
            '<meta property="og:image:secure_url" content="' + SITE_URL + '/_a/og.png?v=' + OGV['og.png'] + '">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="627">\n'
            '<meta property="og:image:alt" content="The Cart Room: a Shopify theme shown on a laptop and a phone">\n'
            # second, square: for apps that show square thumbnails; most sites take the first image above
            '<meta property="og:image" content="' + SITE_URL + '/_a/og-square.png?v=' + OGV['og-square.png'] + '">\n'
            '<meta property="og:image:secure_url" content="' + SITE_URL + '/_a/og-square.png?v=' + OGV['og-square.png'] + '">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="1200">\n'
            '<meta property="og:image:alt" content="The Cart Room: a Shopify theme shown on a laptop and a phone">\n')
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" type="image/png" sizes="32x32" href="/_a/icon-32.png">\n'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n')


def social(h, home=False):
    """Link previews (LinkedIn, WhatsApp, Discord, X) need full https links and a picture on every page."""
    h = re.sub(r'(<meta property="og:(?:url|image|image:secure_url)" content="|<link rel="canonical" href=")/(?!/)', r'\1' + SITE_URL + '/', h)
    if 'property="og:image"' not in h:
        h = h.replace('</head>', OG_IMAGE + '</head>', 1)
    if 'name="twitter:image"' not in h:
        img = re.search(r'<meta property="og:image" content="([^"]+)"', h).group(1)
        h = h.replace('</head>', '<meta name="twitter:image" content="' + img + '">\n</head>', 1)
    # pages Shopify gave no description of their own ("The Cart Room") get one that names the page
    t = re.search(r'<meta property="og:title" content="([^"]*)"', h)
    t = t.group(1) if t else 'The Cart Room'
    weak = 'property="og:description" content="The Cart Room"' in h or '<meta name="description"' not in h
    own = re.search(r'<meta name="description" content="([^"]+)"', h)
    if home or weak:
        desc = HOME_DESC if home or t == 'The Cart Room' else own.group(1) if own else (
            t + ' at The Cart Room, a loud, playful Shopify storefront across 13 departments. '
            'Portfolio demo: browse freely, checkout is switched off.')
        if home or 'property="og:description" content="The Cart Room"' in h:
            h = re.sub(r'(<meta (?:property="og|name="twitter):description" content=")[^"]*', lambda m: m.group(1) + desc, h)
        if '<meta name="description"' not in h:
            h = h.replace('</head>', '<meta name="description" content="' + desc + '">\n</head>', 1)
    if 'rel="icon"' not in h:
        h = h.replace('</head>', ICONS + '</head>', 1)
    return h


def flat(k):
    # Cloudflare Pages serves x/y.html at /x/y exactly; x/y/index.html would 308 every link to /x/y/
    return k if k == 'index.html' else k[:-len('/index.html')] + '.html'


for k, h in pages.items():
    path = os.path.join(SITE, flat(k))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write(social(clean(h), home=(k == 'index.html')))

# "Goes with": Shopify renders these on request; here each product gets a ready file (same department first, then best sellers)
REL = ('<product-recommendations class="product-recommendations cr-related"><section class="cr-section cr-band cr-related__inner"><div class="page-width">'
       '<div class="cr-section__head"><div><span class="cr-eyebrow">Same basket</span><h2 class="cr-display cr-section__title">Goes with</h2>'
       '<p class="cr-related__note">Things that turn up in the same basket</p></div>'
       '<div class="cr-carousel__nav cr-related__nav"><button type="button" class="cr-carousel__btn" data-cr-scroll="-1" aria-label="Scroll back">&larr;</button>'
       '<button type="button" class="cr-carousel__btn" data-cr-scroll="1" aria-label="Scroll forward">&rarr;</button></div>'
       '<div class="cr-related__tickbar"><button type="button" class="cr-btn cr-btn--yellow" data-cr-add-ticked><span data-cr-ticked-label>Add ticked</span></button></div>'
       '</div><div class="cr-cards cr-related__cards" style="--cols: 4;" data-cr-track>%s</div></div></section></product-recommendations>')
TAPE = '<span class="cr-card__tape" aria-hidden="true"></span>'
def dept(p): return next((t for t in p['tags'] if t.startswith('dept:')), '')
selling = [p['handle'] for p in products if 'selling-now' in p['tags']]
os.makedirs(SITE + '/recommendations', exist_ok=True)
for p in products:
    picks = [q['handle'] for q in products if q['handle'] != p['handle'] and dept(q) == dept(p)]
    picks += [h for h in selling + [q['handle'] for q in products] if h != p['handle'] and h not in picks]
    out = []
    for h in picks[:6]:
        c = pool[h]
        title = re.search(r'aria-label="([^"]*)"', c).group(1)
        dis = '' if 'data-nobundle' not in c[:300] else ' disabled'
        c = c.replace(TAPE, TAPE + '<label class="cr-card__tick"><input type="checkbox" name="cr-tick"%s><span class="visually-hidden">Add %s too</span></label>' % (dis, title), 1)
        out.append(clean_fragment(c))
    open('%s/recommendations/%d.html' % (SITE, p['id']), 'w').write(REL % ''.join(out))

# simple pages that Shopify served dynamically: built on the cart page's frame
frame = clean(pages['cart/index.html'])


def page(path, title, body):
    h = re.sub(r'(<main\b[^>]*>).*?(</main>)', lambda m: m.group(1) + '<div class="cr-demo-page page-width">' + body + '</div>' + m.group(2), frame, count=1, flags=re.S)
    h = re.sub(r'<title>.*?</title>', '<title>' + title + ' &ndash; The Cart Room</title>', h, count=1, flags=re.S)
    url = '/' + path[:-len('.html')]  # the frame is the cart page: point its link tags at this page instead
    h = re.sub(r'(<meta property="og:url" content="|<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<meta (?:property="og|name="twitter):title" content=")[^"]*', lambda m: m.group(1) + title, h)
    os.makedirs(os.path.dirname(os.path.join(SITE, path)), exist_ok=True)
    open(os.path.join(SITE, path), 'w').write(social(h))


back = '<a class="cr-btn" href="/collections/all">Browse all products</a>'
page('pages/delivery.html', 'Delivery', '<h1 class="cr-display">Delivery</h1><p>In the real shop every UK order ships tracked. This copy is a portfolio demo, so nothing is sold or sent.</p>' + back)
page('account.html', 'Account', '<h1 class="cr-display">Accounts</h1><p>Customer accounts live on Shopify. This copy is a portfolio demo, so sign-in is switched off.</p>' + back)
page('404.html', 'Page not found', '<h1 class="cr-display">Page not found</h1><p>That page isn&rsquo;t part of this demo.</p>' + back)

# theme files: the repo's fixed copy wins over what the shop served; the search reads its words from the address bar
# every CSS/JS file the repo has replaces the copy the shop served, so pushing a theme fix also updates the demo
for name in sorted(os.listdir(os.path.join(THEME, 'assets'))):
    if name.endswith(('.css', '.js')) and os.path.exists(os.path.join(SITE, '_a/t', name)):
        shutil.copy(os.path.join(THEME, 'assets', name), os.path.join(SITE, '_a/t', name))
js = open(os.path.join(SITE, '_a/t/cart-room.js')).read()
old = "q = root.dataset.q || ''"
if old in js:
    js = js.replace(old, "q = root.dataset.q || new URLSearchParams(location.search).get('q') || ''")
    open(os.path.join(SITE, '_a/t/cart-room.js'), 'w').write(js)
else:
    print('WARN: search patch not applied')
shutil.copy(S + '/demo/demo.js', SITE + '/_a/demo.js')
shutil.copy(S + '/demo/demo.css', SITE + '/_a/demo.css')
shutil.copy(S + '/demo/og.png', SITE + '/_a/og.png')  # both made by docs/readme/render.cjs from docs/readme/og.html
shutil.copy(S + '/demo/og-square.png', SITE + '/_a/og-square.png')
shutil.copy(S + '/products.json', SITE + '/products.json')
open(SITE + '/_headers', 'w').write('/_a/*\n  Cache-Control: public, max-age=86400\n')
BRAND = os.path.join(S, '..', 'brand')
shutil.copy(BRAND + '/favicon.ico', SITE + '/favicon.ico')
shutil.copy(BRAND + '/png/cart-room-icon-180.png', SITE + '/apple-touch-icon.png')
shutil.copy(BRAND + '/png/cart-room-icon-32.png', SITE + '/_a/icon-32.png')
# sitemap of every real page (not the 404 or the "Goes with" fragments), so search engines find all of them
urls = sorted('/' if f == 'index.html' else '/' + f[:-len('.html')]
              for f in (os.path.relpath(os.path.join(dp, n), SITE) for dp, _, fs in os.walk(SITE) for n in fs if n.endswith('.html'))
              if f not in ('404.html', 'account.html') and '</head>' in open(os.path.join(SITE, f)).read())
open(SITE + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                       + ''.join('<url><loc>' + SITE_URL + u + '</loc></url>\n' for u in urls) + '</urlset>\n')
open(SITE + '/robots.txt', 'w').write('User-agent: *\nAllow: /\nSitemap: ' + SITE_URL + '/sitemap.xml\n')
print('sitemap urls:', len(urls))

left = sum(open(os.path.join(dp, f)).read().count(HOST) for dp, _, fs in os.walk(SITE) for f in fs if f.endswith('.html'))
print('pages written:', len(pages) + 3, '| leftover host mentions:', left)
