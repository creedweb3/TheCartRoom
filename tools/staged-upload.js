// Upload local theme files to Shopify staged-upload targets.
// Usage: node staged-upload.js <targets.json>
// targets.json: { "date": "20260915T114830Z", "expiration": "2026-09-16T11:48:30Z",
//                 "files": [ { "local": "...", "key": "tmp/.../name", "sig": "<hex>" } ] }
// The policy document is regenerated locally (it is deterministic), so only the key and
// signature need to be copied from the stagedUploadsCreate response.
const fs = require('fs');
const path = require('path');
const BS = String.fromCharCode(92); // backslash, kept out of the source literal

const cfg = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const root = process.argv[3] || process.cwd();

function policy(key) {
  const doc = {
    conditions: [
      { 'Content-Type': 'text/plain' },
      { success_action_status: '201' },
      { acl: 'private' },
      ['content-length-range', 1, 20971520],
      { bucket: 'shopify-staged-uploads' },
      { key },
      { 'x-goog-date': cfg.date },
      { 'x-goog-credential': 'merchant-assets@shopify-tiers.iam.gserviceaccount.com/' + cfg.date.slice(0, 8) + '/auto/storage/goog4_request' },
      { 'x-goog-algorithm': 'GOOG4-RSA-SHA256' },
    ],
    expiration: cfg.expiration,
  };
  return Buffer.from(JSON.stringify(doc).split('/').join(BS + '/')).toString('base64');
}

(async () => {
  let failed = 0;
  for (const f of cfg.files) {
    const body = new FormData();
    const params = [
      ['Content-Type', 'text/plain'],
      ['success_action_status', '201'],
      ['acl', 'private'],
      ['key', f.key],
      ['x-goog-date', cfg.date],
      ['x-goog-credential', 'merchant-assets@shopify-tiers.iam.gserviceaccount.com/' + cfg.date.slice(0, 8) + '/auto/storage/goog4_request'],
      ['x-goog-algorithm', 'GOOG4-RSA-SHA256'],
      ['x-goog-signature', f.sig],
      ['policy', policy(f.key)],
    ];
    for (const [k, v] of params) body.append(k, v);
    const name = f.key.split('/').pop();
    body.append('file', new Blob([fs.readFileSync(path.resolve(root, f.local), 'utf8')], { type: 'text/plain' }), name);
    const res = await fetch('https://shopify-staged-uploads.storage.googleapis.com/', { method: 'POST', body });
    console.log(name, res.status);
    if (res.status !== 201) { failed++; console.log((await res.text()).slice(0, 300)); }
  }
  process.exit(failed ? 1 : 0);
})();
