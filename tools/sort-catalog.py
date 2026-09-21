"""Sort every active product into a department + subcategory from its Shopify category
(or, failing that, its supplier), using the tables in tools/department-categories.py.

What it writes per product:
  * tags dept:<dept> and sub:<sub>   (the product-page chip and the manual-override rules read these)
  * a product category, only when the supplier sent none and VENDORS has a default for them

Run it any time new products have landed (it is idempotent: a product already tagged the way the
tables say is skipped):

  python tools/sort-catalog.py            # dry run: prints what would change
  python tools/sort-catalog.py --apply    # bulk-apply through Shopify CLI (needs write_products)

Precedence when a product could sit in more than one place:
  0. a PINNED_VENDORS supplier fixes the department; the sub still comes from the category
  1. the most specific category match (longest taxonomy id) among the real departments
  2. deals-gifts / seasonal subs, only if nothing else matched (they overlay other departments)
  3. the supplier's default sub from VENDORS
  3b. inside Fashion, an existing men's/women's tag beats the category (the taxonomy has no gender)
  4. whatever dept:/sub: tags the product already carries, if they still exist in the taxonomy
"""
import json, os, subprocess, sys, tempfile, importlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
dc = importlib.import_module("department-categories")
STORE = dc.STORE
OVERLAY = {"deals-gifts", "seasonal"}


def short_id(gid):
    return gid.split("/")[-1] if gid else None


def matches(prefix, cat):
    return cat == prefix or cat.startswith(prefix + "-")


def best_sub(cat, allow_overlay, within=None):
    best, best_len = None, -1
    for handle, ids in dc.SUBCATEGORIES.items():
        if (dc.dept_of(handle) in OVERLAY) != allow_overlay:
            continue
        if within and dc.dept_of(handle) != within:
            continue
        for i in ids:
            if matches(i, cat) and len(i) > best_len:
                best, best_len = handle, len(i)
    return best


GENDERED = {"mens", "womens"}


def decide(p):
    """-> (dept, sub, category_to_set or None, reason)"""
    d, s, cat, why = _decide(p)
    # the taxonomy carries no gender: a men's/women's tag already on the product beats the category
    if d == "fashion" and s in GENDERED:
        old = next((t[4:] for t in p["tags"] if t.startswith("sub:")), None)
        if old in GENDERED and old != s:
            return d, old, cat, why + " (kept gendered tag)"
    return d, s, cat, why


def _decide(p):
    cat = short_id((p.get("category") or {}).get("id"))
    v = dc.VENDORS.get(p["vendor"])
    if v and p["vendor"] in dc.PINNED_VENDORS:
        d, s, default_cat = v
        h = best_sub(cat, False, within=d) if cat else None
        return d, (dc.sub_of(h) if h else s), (None if cat else default_cat), "pinned vendor"
    if cat:
        h = best_sub(cat, False) or best_sub(cat, True)
        if h:
            return dc.dept_of(h), dc.sub_of(h), None, "category " + cat
    v = dc.VENDORS.get(p["vendor"])
    if v:
        d, s, default_cat = v
        return d, s, (None if cat else default_cat), "vendor default"
    tags = p["tags"]
    d = next((t[5:] for t in tags if t.startswith("dept:")), None)
    s = next((t[4:] for t in tags if t.startswith("sub:")), None)
    if d in dc.DEPARTMENTS and s and (d + "-" + s) in dc.SUBCATEGORIES:
        return d, s, None, "existing tags"
    return None, None, None, "UNSORTED"


def export():
    with tempfile.TemporaryDirectory() as td:
        q = os.path.join(td, "q.graphql")
        open(q, "w").write("{ products(query: \"status:active\") { edges { node { id title vendor tags category { id } } } } }")
        out = os.path.join(td, "out.jsonl")
        subprocess.run(["shopify", "store", "bulk", "execute", "-s", STORE, "--query-file", q, "--watch", "--output-file", out],
                       capture_output=True, text=True, shell=True)
        return [json.loads(l) for l in open(out, encoding="utf-8")]


def plan(products):
    lines, report = [], collections.Counter()
    unsorted = []
    for p in products:
        d, s, cat, why = decide(p)
        if not d:
            unsorted.append((p["vendor"], p["title"]))
            report["unsorted"] += 1
            continue
        want = [t for t in p["tags"] if not (t.startswith("dept:") or t.startswith("sub:"))] + ["dept:" + d, "sub:" + s]
        inp = {"id": p["id"]}
        if sorted(want) != sorted(p["tags"]):
            inp["tags"] = want
        if cat:
            inp["category"] = dc.T + cat
        if len(inp) > 1:
            lines.append({"input": inp})
            report["changed"] += 1
        else:
            report["already right"] += 1
        report["dept " + d] += 1
    return lines, report, unsorted


def apply(lines):
    with tempfile.TemporaryDirectory() as td:
        q = os.path.join(td, "m.graphql")
        open(q, "w").write("mutation Sort($input: ProductUpdateInput!) { productUpdate(product: $input) { product { id } userErrors { field message } } }")
        v = os.path.join(td, "v.jsonl")
        with open(v, "w", encoding="utf-8") as f:
            for l in lines:
                f.write(json.dumps(l, ensure_ascii=False) + "\n")
        out = os.path.join(td, "r.jsonl")
        r = subprocess.run(["shopify", "store", "bulk", "execute", "-s", STORE, "--query-file", q, "--variable-file", v,
                            "--allow-mutations", "--watch", "--output-file", out], capture_output=True, text=True, shell=True)
        ok = err = 0
        if os.path.exists(out):
            for l in open(out, encoding="utf-8"):
                o = json.loads(l)
                pu = (o.get("data") or {}).get("productUpdate") or {}
                if pu.get("userErrors"):
                    err += 1; print("  error", pu["userErrors"])
                elif pu.get("product"):
                    ok += 1
        print("applied", ok, "errors", err)
        if not ok and not err:
            print(r.stdout[-1500:])


if __name__ == "__main__":
    products = export()
    lines, report, unsorted = plan(products)
    print("active products", len(products))
    for k, n in sorted(report.items()):
        print(f"  {k:40s} {n}")
    if unsorted:
        print("UNSORTED (add the vendor to VENDORS or give the product a category):")
        for v, t in unsorted[:40]:
            print("   -", v, "|", t)
    if "--apply" in sys.argv and lines:
        apply(lines)
    elif lines:
        print("dry run: %d products would change; re-run with --apply" % len(lines))
