"""Block personal details and credentials from reaching the public repo or the live demo.
Checks text files (and the saved pages inside .gz files) for store tokens, admin links, home folder
paths, phone numbers, postcodes and any email address that is not on the allowed list.
usage:
  python3 -I leak_scan.py --staged        files staged for the next commit (the pre-commit hook)
  python3 -I leak_scan.py --tree <dir>    every file in a checkout (the Cloudflare build)
Exits 1 and lists what it found, so the commit or the build stops."""
import gzip, os, re, subprocess, sys

ALLOWED_EMAILS = {
    'dkpatel24@proton.me',                                    # the public contact address
    'test@example.com',                                       # test-ui.cjs newsletter test
    '117869313+creedweb3@users.noreply.github.com',           # GitHub noreply commit address (.githooks/commit-msg)
    'merchant-assets@shopify-tiers.iam.gserviceaccount.com',  # Shopify's upload service (tools/staged-upload.js)
}
SKIP_DIRS = {'.git', 'node_modules', '.wrangler'}
SKIP_PATHS = {'static-demo/site'}  # built output, rebuilt from the scanned sources
BINARY = ('.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.woff', '.woff2', '.ttf', '.otf', '.pdf', '.bundle')
THIS = 'static-demo/leak_scan.py'

CHECKS = [
    ('Shopify admin/API token', r'shp(?:at|ss|ca|pa|ua)_[0-9a-fA-F]{20,}'),
    ('GitHub token', r'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}'),
    ('cloud API key', r'AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{30,}|xox[baprs]-[A-Za-z0-9-]{10,}'),
    ('private key', r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    ('theme sharing token', r'sharingAccessToken\\?"\s*:\s*\\?"[A-Za-z0-9]{8,}'),
    ('storefront access token', r'accessToken\\?"\s*:\s*\\?"[0-9a-f]{20,}|access-token=\\?"[0-9a-f]{20,}'),
    ('theme preview key', r'preview_key=[A-Za-z0-9]'),
    ('store admin link', r'[a-z0-9-]+\.myshopify\.com\\?/admin\b'),
    ('Shopify admin preview bar', r'OnlineStorePreviewBarNextData\\?"\s*type'),
    ('shop ID', r'shopId\\?"?\s*:\s*[1-9]\d{5,}|shop-id=\\?"[1-9]\d{5,}'),
    ('request ID', r'\\?"reqid\\?"\s*:\s*\\?"[0-9a-f]'),
    ('home folder path', r'/home/[a-z_][a-z0-9_-]*/|/Users/[A-Za-z][A-Za-z0-9._-]*/|[A-Z]:\\\\Users\\\\[^\\\\"]+'),
    ('UK phone number', r'(?<![\d.])(?:\+44\s?7\d{3}|\b07\d{3})[\s-]?\d{3}[\s-]?\d{3}\b'),
    ('UK postcode', r'\b(?:[A-PR-UWYZ][0-9]{1,2}|[A-PR-UWYZ][A-HK-Y][0-9]{1,2}|[A-PR-UWYZ][0-9][A-HJKPSTUW]|[A-PR-UWYZ][A-HK-Y][0-9][ABEHMNPRVWXY])\s[0-9][ABD-HJLNP-UW-Z]{2}\b'),
]
EMAIL = re.compile(rb'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PATTERNS = [(name, re.compile(p.encode())) for name, p in CHECKS]


def scan(path, data):
    if path == THIS or path.lower().endswith(BINARY):
        return []
    if path.endswith('.gz'):
        try:
            data = gzip.decompress(data)
        except OSError:
            return []
    if b'\0' in data[:4096]:
        return []
    found = []
    for name, rx in PATTERNS:
        for m in rx.finditer(data):
            found.append((name, m.group(0)))
    for m in EMAIL.finditer(data):
        e = m.group(0).decode('utf-8', 'replace')
        if e.lower() not in ALLOWED_EMAILS and not e.lower().endswith(('.png', '.jpg', '.webp', '.svg', '.gif')):
            found.append(('email address', m.group(0)))
    return found


def staged():
    names = subprocess.run(['git', 'diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z'],
                           capture_output=True, check=True).stdout.split(b'\0')
    for n in filter(None, names):
        p = n.decode()
        yield p, subprocess.run(['git', 'show', ':' + p], capture_output=True, check=True).stdout


def tree(root):
    # in a git checkout (as on Cloudflare) check what git would publish: tracked plus new, not ignored
    ls = subprocess.run(['git', '-C', root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                        capture_output=True)
    if ls.returncode == 0:
        paths = sorted({p.decode() for p in ls.stdout.split(b'\0') if p})
    else:
        paths = []
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            paths += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/') for f in files]
    for p in paths:
        if any(p == s or p.startswith(s + '/') for s in SKIP_PATHS) or not os.path.isfile(os.path.join(root, p)):
            continue
        with open(os.path.join(root, p), 'rb') as fh:
            yield p, fh.read()


if len(sys.argv) >= 2 and sys.argv[1] == '--staged':
    items = staged()
elif len(sys.argv) >= 3 and sys.argv[1] == '--tree':
    items = tree(sys.argv[2])
else:
    sys.exit(__doc__)

problems, files = [], 0
for path, data in items:
    files += 1
    for name, value in scan(path, data):
        v = value.decode('utf-8', 'replace')
        problems.append('  %s: %s  (%s%s)' % (path, name, v[:6], '...' if len(v) > 6 else ''))

if problems:
    print('leak scan: found %d possible leak(s) in %d file(s) checked:' % (len(problems), files))
    print('\n'.join(sorted(set(problems))[:50]))
    print('Remove them (saved pages: python3 -I static-demo/scrub_pages.py static-demo), or add a safe'
          ' value to ALLOWED_EMAILS in static-demo/leak_scan.py.')
    sys.exit(1)
print('leak scan: %d file(s) clean' % files)
