"""Remove store credentials and per-visit IDs from the saved storefront pages (dl/pages.json.gz).
The pages were saved while signed in to the store admin, so Shopify added its preview-bar data
(with a theme sharing token), the storefront access token, the shop ID, admin links and request IDs.
None of that is needed to build the demo. Run it on every newly saved pages.json.gz; it is safe to
run again. usage: python3 -I scrub_pages.py <static-demo dir>"""
import gzip, json, os, re, sys

D = sys.argv[1]
SRC = os.path.join(D, 'dl/pages.json.gz')

RULES = [
    # Shopify admin preview bar: its data block carries the theme sharing token and admin links
    (r'<script id="OnlineStorePreviewBarNextData"[^>]*>.*?</script>', ''),
    (r"<script[^>]*preview-bar/preview-bar-modules\.js[^>]*>\s*</script>", ''),
    (r'"sharingAccessToken":"[^"]*"', '"sharingAccessToken":""'),
    # storefront API access token (shopify-features JSON and the buy-now button attribute)
    (r'"accessToken":"[0-9a-f]{20,}"', '"accessToken":""'),
    (r'access-token="[0-9a-f]{20,}"', 'access-token=""'),
    # admin links, request and visitor IDs
    (r'https?:(?:\\?/){2}[a-z0-9-]+\.myshopify\.com(?:\\?/)admin(?:\\?/)[^"\'\s<]*', ''),
    (r'"reqid":"[^"]*"', '"reqid":""'),
    (r'"u":"[0-9a-f]{12}"', '"u":""'),
]

pages = json.load(gzip.open(SRC))
# the shop's numeric ID, read from the pages themselves so it is never written into this file
ids = {m for h in pages.values() for m in re.findall(r'"shopId":(\d{6,})', h)}
RULES += [(i, '0') for i in sorted(ids)]
counts = [0] * len(RULES)
for k, h in pages.items():
    for i, (pat, rep) in enumerate(RULES):
        h, n = re.subn(pat, rep, h, flags=re.S)
        counts[i] += n
    pages[k] = h

LEFT = [r'sharingAccessToken":"[^"]', r'"accessToken":"[^"]', r'access-token="[^"]', r'myshopify\.com\\?/admin',
        r'"reqid":"[^"]', r'"shopId":[1-9]', 'OnlineStorePreviewBar', 'preview_key='] + sorted(ids)
left = {p: sum(len(re.findall(p, h)) for h in pages.values()) for p in LEFT}
with gzip.open(SRC + '.tmp', 'wt', encoding='utf-8', compresslevel=9) as f:
    json.dump(pages, f, ensure_ascii=False)
os.replace(SRC + '.tmp', SRC)
print('scrubbed:', sum(counts), 'replacements', counts)
print('left:', {k: v for k, v in left.items() if v} or 'none')
sys.exit(1 if any(left.values()) else 0)
