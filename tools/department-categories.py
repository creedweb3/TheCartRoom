"""Department and subcategory collections -> Shopify Standard Product Taxonomy + vendors.

Every department / subcategory collection is a smart collection that matches ANY of:
  * its tag            (dept:<handle> / sub:<handle>)      -- manual override
  * product categories (with descendants)                  -- automatic, from the supplier's category
  * vendors            (departments only)                  -- automatic, for suppliers that sell one thing
So a product imported from Shopify Collective lands in the right department the moment it
arrives, with no tagging. tools/sort-catalog.py uses the SAME tables to write dept:/sub: tags
(for the product-page chip) and to fill in a category when the supplier sent none.

  python tools/department-categories.py            # print the rule plan
  python tools/department-categories.py --apply    # push rules/handles/titles to the store (Shopify CLI)

data/departments.json stays the source of truth for names; this file is the source of truth
for the mapping. Taxonomy ids verified against the taxonomy API, 17-21 Sep 2026.
"""
import json, subprocess, sys, os, tempfile

STORE = "1psakc-ip.myshopify.com"
T = "gid://shopify/TaxonomyCategory/"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

# collection handle -> collection id. v2 (21 Sep 2026) repurposed the empty anime and
# office-stationery collections as craft-stationery and food-nutrition; ids are stable.
COLLECTIONS = {
    "tech": 697183076690, "home": 697183109458, "garden-diy": 697183142226, "fashion": 697183174994,
    "beauty-wellbeing": 697183207762, "food-nutrition": 697183371602, "kids-baby": 697183240530,
    "pets": 697183273298, "sport-outdoors": 697183306066, "car-bike": 697183338834,
    "craft-stationery": 697185993042, "deals-gifts": 697183404370, "seasonal": 697183437138,
    "tech-phones-cases": 697183469906, "tech-audio-headphones": 697183502674, "tech-chargers-cables": 697183535442,
    "tech-smart-home": 697183568210, "tech-computer-accessories": 697183600978, "tech-gadgets": 697183633746,
    "home-kitchen-dining": 697183666514, "home-fragrance": 697183797586, "home-decor-lighting": 697183764818,
    "home-bedding-bath": 697183732050, "home-storage-organisation": 697183699282,
    "garden-diy-garden-tools": 697183830354, "garden-diy-outdoor-living": 697183863122,
    "garden-diy-tools-hardware": 697183895890, "garden-diy-fixings-adhesives": 697183928658,
    "garden-diy-electrical-lighting": 697183961426,
    "fashion-womens": 697183994194, "fashion-mens": 697184026962, "fashion-shoes": 697184059730,
    "fashion-bags-wallets": 697184092498, "fashion-jewellery-watches": 697184125266, "fashion-accessories": 697184158034,
    "beauty-wellbeing-skincare": 697184190802, "beauty-wellbeing-hair-styling": 697184223570,
    "beauty-wellbeing-makeup-nails": 697184256338, "beauty-wellbeing-fragrance": 697184321874,
    "beauty-wellbeing-health-personal-care": 697184289106,
    "food-nutrition-coffee-tea": 697185075538, "food-nutrition-snacks-sweets": 697185108306,
    "food-nutrition-drinks": 697185141074, "food-nutrition-vitamins-supplements": 697185173842,
    "food-nutrition-sports-nutrition": 697186189650,
    "kids-baby-toys-games": 697184354642, "kids-baby-baby-essentials": 697184387410, "kids-baby-kids-clothing": 697184420178,
    "kids-baby-nursery": 697184485714, "kids-baby-school-bags": 697184518482,
    "pets-dogs": 697184551250, "pets-cats": 697184584018, "pets-small-pets-fish": 697184616786,
    "pets-walking-travel": 697184649554, "pets-feeding-grooming": 697184682322, "pets-food-treats": 698067026258,
    "sport-outdoors-fitness-gym": 697184715090, "sport-outdoors-cycling": 697184747858,
    "sport-outdoors-camping-hiking": 697184780626, "sport-outdoors-water-beach": 697184813394,
    "sport-outdoors-sportswear": 697184846162,
    "car-bike-car-interior": 697184878930, "car-bike-car-care-tools": 697184911698,
    "car-bike-bike-accessories": 697184944466, "car-bike-motorbike-scooter": 697185042770,
    "craft-stationery-yarn-wool": 697186025810, "craft-stationery-knitting-crochet": 697186058578,
    "craft-stationery-art-supplies": 697186091346, "craft-stationery-sewing-haberdashery": 697186124114,
    "craft-stationery-stationery": 697186156882,
    "deals-gifts-under-10": 697185206610, "deals-gifts-gift-sets": 697185239378,
    "deals-gifts-party-celebrations": 697185272146, "deals-gifts-clearance": 697185304914,
    "seasonal-christmas": 697185337682, "seasonal-halloween": 697185370450, "seasonal-easter": 697185403218,
    "seasonal-valentines": 697185435986, "seasonal-mothers-fathers-day": 697185468754,
    "seasonal-summer": 697185501522, "seasonal-back-to-school": 697185534290,
}

# A category rule matches the category and everything beneath it.
DEPARTMENTS = {
    "tech": ["el", "co", "aa-6-12"],
    "home": ["hg-1", "hg-3", "hg-8", "hg-9", "hg-10", "hg-11", "hg-13", "hg-14", "hg-15", "hg-16", "fr"],
    "garden-diy": ["hg-12", "hg-17", "hg-18", "hg-5", "hg-6", "hg-21", "ha"],
    "fashion": ["aa", "lb"],
    "beauty-wellbeing": ["hb-3", "hb-2", "hb-1-8", "hb-1-12", "hb-1-16", "hb-1-17", "hb-1-24", "hb-1-26"],
    "food-nutrition": ["fb", "hb-1-9"],
    "kids-baby": ["bt", "tg", "fr-1", "aa-1-25", "aa-2-33", "lb-1-12", "lb-4", "aa-5-4-17"],
    "pets": ["ap"],
    "sport-outdoors": ["sg", "aa-1-1"],
    "car-bike": ["vp", "sg-4-4", "sg-4-15"],
    "craft-stationery": ["ae-2-1", "os", "fr-12", "fr-13", "el-13"],
    "deals-gifts": ["ae-3-1", "ae-3-2", "gc"],       # plus: any product under GBP 10
    "seasonal": ["hg-3-58", "aa-3"],
}

SUBCATEGORIES = {
    "tech-phones-cases": ["el-4-8-4", "el-4-8-5"],
    "tech-audio-headphones": ["el-2"],
    "tech-chargers-cables": ["el-7-15", "el-7-7", "el-7-1"],
    "tech-smart-home": ["hg-2"],
    "tech-computer-accessories": ["el-7-8", "el-7-9", "el-6", "el-12", "el-13"],
    "tech-gadgets": ["el-7-16", "el-7-14", "el-10", "co", "aa-6-12", "el-17", "el-18", "el-19"],
    "home-kitchen-dining": ["hg-11"],
    "home-fragrance": ["hg-3-40", "hg-3-39", "hg-3-34", "hb-3-21", "hb-3-22"],
    "home-decor-lighting": ["hg-3", "hg-13", "hg-14"],
    "home-bedding-bath": ["hg-15", "hg-1"],
    "home-storage-organisation": ["hg-10", "fr-4", "fr-19", "hg-10-16"],
    "garden-diy-garden-tools": ["hg-12-1", "hg-12-3", "hg-12-4", "hg-12-6"],
    "garden-diy-outdoor-living": ["hg-12-2", "fr-15", "fr-16", "hg-18", "hg-3-62", "hg-3-43", "hg-3-36", "hg-3-8", "hg-3-10", "hg-3-35", "hg-3-70", "hg-3-71", "hg-3-33"],
    "garden-diy-tools-hardware": ["ha-15", "ha-14", "ha-6-24", "ha-9"],
    "garden-diy-fixings-adhesives": ["ha-1", "ha-6-14", "ha-6-16", "ha-6-15", "ha-6-1"],
    "garden-diy-electrical-lighting": ["ha-11", "hg-13"],
    "fashion-womens": ["aa-1-4", "aa-1-15", "aa-1-16", "aa-1-6", "aa-1-7", "aa-1-22"],
    "fashion-mens": ["aa-1-8", "aa-1-19", "aa-2-23", "aa-2-6", "aa-2-16", "aa-2-28"],
    "fashion-shoes": ["aa-8", "aa-7"],
    "fashion-bags-wallets": ["aa-5", "aa-4", "lb"],
    "fashion-jewellery-watches": ["aa-6"],
    "fashion-accessories": ["aa-2", "aa-1-18"],
    "beauty-wellbeing-skincare": ["hb-3-2-9"],
    "beauty-wellbeing-hair-styling": ["hb-3-10", "aa-2-14"],
    "beauty-wellbeing-makeup-nails": ["hb-3-2-6", "hb-3-2-7", "hb-3-2-5", "hb-3-2-3", "hb-3-18"],
    "beauty-wellbeing-fragrance": ["hb-3-2-8"],
    "beauty-wellbeing-health-personal-care": ["hb-3-2-1", "hb-3-2-2", "hb-3-14", "hb-3-5", "hb-3-12", "hb-3-9", "hb-3-19", "hb-3-6", "hb-3-11", "hb-3-15", "hb-3-20", "hb-1-8", "hb-1-16"],
    "food-nutrition-coffee-tea": ["fb-1-3", "fb-1-14", "fb-1-6"],
    "food-nutrition-snacks-sweets": ["fb-2"],
    "food-nutrition-drinks": ["fb-1-4", "fb-1-5", "fb-1-7", "fb-1-8", "fb-1-11", "fb-1-12", "fb-1-13", "fb-1-16"],
    "food-nutrition-vitamins-supplements": ["hb-1-9-6"],
    "food-nutrition-sports-nutrition": ["hb-1-9-1", "hb-1-9-2", "hb-1-9-3", "hb-1-9-7"],
    "kids-baby-toys-games": ["tg"],
    "kids-baby-baby-essentials": ["bt", "lb-4"],
    "kids-baby-kids-clothing": ["aa-1-25", "aa-2-33"],
    "kids-baby-nursery": ["fr-1", "bt-12"],
    "kids-baby-school-bags": ["lb-1-12", "aa-5-4-17", "os-3-16"],
    "pets-dogs": ["ap-2-3"],
    "pets-cats": ["ap-2-2"],
    "pets-small-pets-fish": ["ap-2-47", "ap-2-4", "ap-2-1", "ap-2-46"],
    "pets-walking-travel": ["ap-2-17", "ap-2-31", "ap-2-30", "ap-2-16", "ap-2-15", "ap-2-39"],
    "pets-feeding-grooming": ["ap-2-14", "ap-2-26", "ap-2-24", "ap-2-25", "ap-2-12", "ap-2-13", "ap-2-36"],
    "pets-food-treats": ["ap-2-3-9", "ap-2-3-3", "ap-2-2-1", "ap-2-42"],
    "sport-outdoors-fitness-gym": ["sg-2", "sg-1-4"],
    "sport-outdoors-cycling": ["sg-4-4"],
    "sport-outdoors-camping-hiking": ["sg-4-2", "sg-4-3", "sg-4-11", "sg-4-10"],
    "sport-outdoors-water-beach": ["sg-4-1", "aa-1-20"],
    "sport-outdoors-sportswear": ["aa-1-1"],
    "car-bike-car-interior": ["vp-1-4-11", "vp-1-4-2", "vp-1-4-15", "vp-1-3", "vp-1-5-4"],
    "car-bike-car-care-tools": ["vp-1-5", "vp-1-6", "vp-1-7"],
    "car-bike-bike-accessories": ["sg-4-4"],
    "car-bike-motorbike-scooter": ["sg-4-15"],
    "craft-stationery-yarn-wool": ["ae-2-1-2-6"],
    "craft-stationery-knitting-crochet": ["ae-2-1-4-13", "ae-2-1-6-4", "ae-2-1-1"],
    "craft-stationery-art-supplies": ["ae-2-1-2-1", "ae-2-1-2-3", "ae-2-1-2-4", "ae-2-1-2-12", "ae-2-1-4", "ae-2-1-3", "tg-5-2"],
    "craft-stationery-sewing-haberdashery": ["ae-2-1-7", "ae-2-1-2-14", "ae-2-1-2-8", "ae-2-1-5", "ae-2-1-4-17"],
    "craft-stationery-stationery": ["os", "fr-12", "fr-13"],
    "deals-gifts-under-10": [],
    "deals-gifts-gift-sets": ["ae-3-1", "hb-3-2-2", "hb-3-20", "bt-2", "fb-2-8"],
    "deals-gifts-party-celebrations": ["ae-3-2", "ae-3-3"],
    "deals-gifts-clearance": [],
    "seasonal-christmas": ["hg-3-58-1", "hg-3-58-2", "hg-3-58-3", "hg-3-58-5", "hg-3-58-6", "hg-3-58-7", "hg-3-58-8", "hg-3-58-9", "hg-3-58-11", "hg-3-58-12", "hg-3-58-13"],
    "seasonal-halloween": ["aa-3"],
    "seasonal-easter": ["hg-3-58-4"],
    "seasonal-valentines": [], "seasonal-mothers-fathers-day": [], "seasonal-summer": [], "seasonal-back-to-school": [],
}

# Supplier -> (department, default sub, default category for products that arrive with none).
# Suppliers that sell one kind of thing get a VENDOR rule on their department collection; the
# sub/category are what sort-catalog.py falls back to when a product carries no usable category.
VENDORS = {
    "Brian Oak": ("fashion", "mens", None),
    "TruClothing": ("fashion", "mens", None),
    "Sock Stack": ("fashion", "mens", None),
    "Spiral Direct": ("fashion", "womens", None),
    "Uggly and Co": ("fashion", "accessories", "aa-2-17"),
    "Esin Akan": ("fashion", "bags-wallets", None),
    "Happy Vanilla Crochet": ("fashion", "jewellery-watches", None),
    "thezoey.co.uk": ("kids-baby", "school-bags", "lb-1-12"),
    "For Your Little One": ("kids-baby", "nursery", None),
    "Venture": ("kids-baby", "baby-essentials", None),
    "Cozy Crew Club": ("kids-baby", "baby-essentials", "bt-2"),
    "ebebek": ("kids-baby", "baby-essentials", None),
    "Mosschem": ("car-bike", "car-care-tools", "vp-1-5"),
    "Best4Trade-Retail": ("car-bike", "car-interior", None),
    "World Of Wool": ("craft-stationery", "yarn-wool", "ae-2-1-2-6-4"),
    "Skull Crusher Coffee": ("food-nutrition", "coffee-tea", "fb-1-3"),
    "Feel Güd": ("food-nutrition", "vitamins-supplements", "hb-1-9-6"),
    "Tail Tips": ("pets", "food-treats", "ap-2-3-9"),
    "Ralph & Co": ("pets", "dogs", None),
    "Pupps": ("pets", "dogs", None),
    "PupClub Couture": ("pets", "dogs", None),
    "Superwild": ("pets", "dogs", None),
    "Pet Source UK": ("pets", "dogs", None),
    "Bro Candle": ("home", "fragrance", "hg-3-40-2"),
    "Russell + White": ("home", "fragrance", "hg-3-40-2"),
    "InStock": ("home", "decor-lighting", None),
    "DIALECT": ("beauty-wellbeing", "fragrance", "hb-3-2-8"),
    "REEF Perfumes UK": ("beauty-wellbeing", "fragrance", "hb-3-2-8"),
    "hollywood mirrors": ("beauty-wellbeing", "makeup-nails", None),
    "The London Brow Company": ("beauty-wellbeing", "makeup-nails", None),
    "White Rabbit Skin Care": ("beauty-wellbeing", "skincare", "hb-3-2-9"),
    "Highborn London": ("beauty-wellbeing", "skincare", "hb-3-2-9"),
    "Ammuri Beauty": ("beauty-wellbeing", "skincare", "hb-3-2-9"),
    "MAD ABOUT SKIN": ("beauty-wellbeing", "skincare", "hb-3-2-9"),
    "Shakeup Cosmetics": ("beauty-wellbeing", "skincare", "hb-3-2-9"),
    "Noughty": ("beauty-wellbeing", "hair-styling", "hb-3-10"),
    "HikeWare": ("sport-outdoors", "camping-hiking", None),
    "ENPI Golf": ("sport-outdoors", "fitness-gym", None),
    "SunCatcher-UK": ("garden-diy", "outdoor-living", None),
    "MINT Outdoor": ("garden-diy", "outdoor-living", None),
    "Arbor Garden Solutions": ("garden-diy", "outdoor-living", None),
    "The Healing Herb Garden": ("garden-diy", "garden-tools", None),
    "The Electronics Hub": ("tech", "gadgets", None),
    "Phone Base": ("tech", "gadgets", None),
    "GeToday": ("car-bike", "car-care-tools", "vp-1-6"),
}
# suppliers that sell across departments get no vendor rule; their products sort by category
MIXED_VENDORS = {"Grounded Body"}
# suppliers whose whole range belongs to one department even when a product's category says
# otherwise (garden art categorised as decor, cot sheets as bedding, hiking socks as clothing):
# sort-catalog.py pins the department and picks the sub by category within it.
PINNED_VENDORS = {"SunCatcher-UK", "MINT Outdoor", "For Your Little One", "Venture", "Cozy Crew Club", "thezoey.co.uk",
                  "ebebek", "HikeWare", "Uggly and Co", "Mosschem", "GeToday", "Esin Akan", "Ralph & Co", "Pupps",
                  "Superwild", "PupClub Couture", "Tail Tips", "Pet Source UK", "TruClothing", "Brian Oak", "Sock Stack",
                  "Spiral Direct", "The London Brow Company", "World Of Wool", "Skull Crusher Coffee"}

PRICE_RULES = {
    "deals-gifts": ['{ column: VARIANT_PRICE, relation: LESS_THAN, condition: "10" }'],
    "deals-gifts-under-10": ['{ column: VARIANT_PRICE, relation: LESS_THAN, condition: "10" }'],
}


def dept_of(handle):
    if handle in DEPARTMENTS:
        return handle
    return next(d for d in sorted(DEPARTMENTS, key=len, reverse=True) if handle.startswith(d + "-"))


def sub_of(handle):
    return handle[len(dept_of(handle)) + 1:]


def rules_for(handle):
    rules = []
    if handle in DEPARTMENTS:
        rules.append('{ column: TAG, relation: EQUALS, condition: "dept:%s" }' % handle)
        cats = DEPARTMENTS[handle]
        for v, (d, _s, _c) in VENDORS.items():
            if d == handle and v not in MIXED_VENDORS:
                rules.append('{ column: VENDOR, relation: EQUALS, condition: %s }' % json.dumps(v, ensure_ascii=False))
    else:
        rules.append('{ column: TAG, relation: EQUALS, condition: "sub:%s" }' % sub_of(handle))
        cats = SUBCATEGORIES[handle]
    for c in cats:
        rules.append('{ column: PRODUCT_CATEGORY_ID_WITH_DESCENDANTS, relation: EQUALS, condition: "%s%s" }' % (T, c))
    rules += PRICE_RULES.get(handle, [])
    return rules


def titles():
    deps = json.load(open(os.path.join(ROOT, "data", "departments.json"), encoding="utf-8"))["departments"]
    out = {}
    for d in deps:
        out[d["handle"]] = d["title"]
        for s in d["subs"]:
            out[d["handle"] + "-" + s["handle"]] = s["title"]
    return out


def run_graphql(query, variables=None, mutation=False):
    with tempfile.TemporaryDirectory() as td:
        q = os.path.join(td, "q.graphql")
        open(q, "w", encoding="utf-8").write(query)
        cmd = ["shopify", "store", "execute", "-s", STORE, "--query-file", q, "-j"]
        if variables is not None:
            v = os.path.join(td, "v.json")
            json.dump(variables, open(v, "w", encoding="utf-8"), ensure_ascii=False)
            cmd += ["--variable-file", v]
        if mutation:
            cmd.append("--allow-mutations")
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=True).stdout
        try:
            return json.loads(out[out.index("{"):out.rindex("}") + 1])
        except ValueError:
            return {"_raw": out}


def publish(gid):
    """A collection made through the API is unpublished until it is put on every sales channel."""
    r = run_graphql("{ publications(first: 20) { nodes { id } } }")
    pubs = [n["id"] for n in (r.get("publications") or {}).get("nodes", [])]
    if not pubs:
        print("  (could not list publications - needs read_publications; publish it in admin)"); return
    r = run_graphql("mutation($id: ID!, $input: [PublicationInput!]!) { publishablePublish(id: $id, input: $input) { userErrors { message } } }",
                    {"id": gid, "input": [{"publicationId": p} for p in pubs]}, mutation=True)
    errs = (r.get("publishablePublish") or {}).get("userErrors")
    print("  published to %d channels" % len(pubs) if not errs else "  PUBLISH FAILED %s" % errs)


def apply():
    tt = titles()
    for handle, cid in list(COLLECTIONS.items()):
        if cid is None:
            r = run_graphql(
                "mutation($i: CollectionInput!) { collectionCreate(input: $i) { collection { id handle } userErrors { message } } }",
                {"i": {"title": tt[handle], "handle": handle,
                       "ruleSet": {"appliedDisjunctively": True,
                                   "rules": [{"column": "TAG", "relation": "EQUALS", "condition": "sub:" + sub_of(handle)}]}}},
                mutation=True)
            cc = r.get("collectionCreate") or {}
            if cc.get("collection"):
                COLLECTIONS[handle] = int(cc["collection"]["id"].split("/")[-1])
                print("created", handle, COLLECTIONS[handle], "<- paste this id into COLLECTIONS")
                publish(cc["collection"]["id"])
            else:
                print("CREATE FAILED", handle, r)
                return
    for handle, cid in COLLECTIONS.items():
        q = ('mutation { collectionUpdate(input: { id: "gid://shopify/Collection/%d", handle: "%s", title: %s, '
             'ruleSet: { appliedDisjunctively: true, rules: [%s] } }) { collection { handle title } userErrors { field message } } }'
             % (cid, handle, json.dumps(tt[handle], ensure_ascii=False), ", ".join(rules_for(handle))))
        r = run_graphql(q, mutation=True)
        cu = r.get("collectionUpdate") or {}
        if cu.get("userErrors") or not cu.get("collection"):
            print("ERROR", handle, r)
        else:
            print("ok  ", handle, "->", cu["collection"]["title"], "(%d rules)" % len(rules_for(handle)))


if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply()
    else:
        for h in COLLECTIONS:
            print(h, len(rules_for(h)), "rules")
