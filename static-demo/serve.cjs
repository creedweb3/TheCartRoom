// Static server that acts like Cloudflare Pages: /x and /x/ serve x/index.html, queries are ignored, 404.html for misses.
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(process.argv[2]), port = +process.argv[3] || 8800;
const types = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg',
  '.png': 'image/png', '.gif': 'image/gif', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.txt': 'text/plain' };
http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0].split('#')[0]);
  const tries = [p, p.replace(/\/$/, '') + '/index.html', p.replace(/\/$/, '') + '.html'];
  for (const t of tries) {
    const f = path.join(root, t);
    if (!f.startsWith(root)) break;
    try { if (fs.statSync(f).isFile()) { res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); return fs.createReadStream(f).pipe(res); } } catch (e) {}
  }
  res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8' });
  fs.createReadStream(path.join(root, '404.html')).pipe(res);
}).listen(port, '127.0.0.1', () => console.log('serving', root, 'on', port));
