import re
def local(p):
    p = p.replace('&amp;', '&')
    path, _, q = p.partition('?')
    qs = dict(x.split('=', 1) for x in q.split('&') if '=' in x)
    if path.startswith('/cdn/shop/t/3/assets/'): return '/_a/t/' + path.rsplit('/', 1)[1]
    if path.startswith('/cdn/fonts/'): return '/_a/fonts/' + path[len('/cdn/fonts/'):]
    if path.startswith('/cdn/shop/files/'):
        name = path[len('/cdn/shop/files/'):]
        if 'width' in qs:
            b, _, e = name.rpartition('.'); return '/_a/f/%s_w%s.%s' % (b, qs['width'], e)
        return '/_a/f/' + name
    return None
