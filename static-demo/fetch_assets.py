"""Download the shop's own files (Origin CSS/JS, fonts, product images) that the saved pages use into site/_a.
They load from the dev store's CDN without the storefront password.
usage: python3 -I fetch_assets.py <static-demo dir>"""
import gzip, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

D = sys.argv[1]
sys.path.insert(0, D)
from urlmap import local  # noqa: E402

HOST = 'the-cart-room.myshopify.com'
pages = json.load(gzip.open(os.path.join(D, 'dl/pages.json.gz')))
want = {}
for h in pages.values():
    for m in re.findall(r'(?:https?:)?//' + re.escape(HOST) + r'(/cdn/(?:shop|fonts)/[^"\'\s)>,]+)', h):
        l = local(m)
        if l:
            want[l] = m.replace('&amp;', '&')
want['/_a/t/sparkle.gif'] = '/cdn/shop/t/3/assets/sparkle.gif'  # referenced from inside a stylesheet


def get(item):
    l, path = item
    out = os.path.join(D, 'site') + l
    if os.path.exists(out) and os.path.getsize(out) > 0:
        return 'kept'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    req = urllib.request.Request('https://' + HOST + path, headers={'User-Agent': 'cart-room-static-demo'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(out, 'wb') as f:
                f.write(data)
            return 'got'
        except Exception as e:  # noqa: BLE001
            err = e
    return 'FAILED %s %s' % (path, err)


with ThreadPoolExecutor(16) as ex:
    res = list(ex.map(get, want.items()))
bad = [r for r in res if r.startswith('FAILED')]
print('assets: %d downloaded, %d already there, %d failed' % (res.count('got'), res.count('kept'), len(bad)))
for b in bad[:10]:
    print(b)
sys.exit(1 if bad else 0)
