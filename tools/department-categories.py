"""Department and subcategory collections → Shopify Standard Product Taxonomy.

Builds the collectionUpdate mutations that make every department / subcategory collection
match on product *category* (with descendants) as well as its dept:/sub: tag, so products
from any supplier land in the right place without tagging. Run it to print the mutation
batches; they are sent through the Admin API (see tools/staged-upload.js for the workflow).

  python tools/department-categories.py            # prints batches to stdout
  python tools/department-categories.py --json     # one JSON list of mutation strings

Keep this file the source of truth for the mapping; data/departments.json stays the source
of truth for the taxonomy itself.
"""
import json
import sys

T = "gid://shopify/TaxonomyCategory/"

# collection handle -> collection id (the store's smart collections, created 15 Sep 2026)
COLLECTIONS = {
    "tech": 697183076690, "home": 697183109458, "garden-diy": 697183142226, "fashion": 697183174994,
    "beauty-wellbeing": 697183207762, "kids-baby": 697183240530, "pets": 697183273298,
    "sport-outdoors": 697183306066, "car-bike": 697183338834, "office-stationery": 697183371602,
    "deals-gifts": 697183404370, "seasonal": 697183437138, "anime": 697185993042,
    "tech-phones-cases": 697183469906, "tech-audio-headphones": 697183502674, "tech-chargers-cables": 697183535442,
    "tech-smart-home": 697183568210, "tech-computer-accessories": 697183600978, "tech-gadgets": 697183633746,
    "home-kitchen-dining": 697183666514, "home-storage-organisation": 697183699282, "home-bedding-bath": 697183732050,
    "home-decor-lighting": 697183764818, "home-cleaning": 697183797586,
    "garden-diy-garden-tools": 697183830354, "garden-diy-outdoor-living": 697183863122,
    "garden-diy-tools-hardware": 697183895890, "garden-diy-fixings-adhesives": 697183928658,
    "garden-diy-electrical-lighting": 697183961426,
    "fashion-womens": 697183994194, "fashion-mens": 697184026962, "fashion-shoes": 697184059730,
    "fashion-bags-wallets": 697184092498, "fashion-jewellery-watches": 697184125266, "fashion-accessories": 697184158034,
    "beauty-wellbeing-skincare": 697184190802, "beauty-wellbeing-hair-styling": 697184223570,
    "beauty-wellbeing-makeup-nails": 697184256338, "beauty-wellbeing-health-personal-care": 697184289106,
    "beauty-wellbeing-massage-relaxation": 697184321874,
    "kids-baby-toys-games": 697184354642, "kids-baby-baby-essentials": 697184387410, "kids-baby-kids-clothing": 697184420178,
    "kids-baby-nursery": 697184485714, "kids-baby-school-craft": 697184518482,
    "pets-dogs": 697184551250, "pets-cats": 697184584018, "pets-small-pets-fish": 697184616786,
    "pets-walking-travel": 697184649554, "pets-feeding-grooming": 697184682322,
    "sport-outdoors-fitness-gym": 697184715090, "sport-outdoors-cycling": 697184747858,
    "sport-outdoors-camping-hiking": 697184780626, "sport-outdoors-water-beach": 697184813394,
    "sport-outdoors-sportswear": 697184846162,
    "car-bike-car-interior": 697184878930, "car-bike-car-care-tools": 697184911698,
    "car-bike-bike-accessories": 697184944466, "car-bike-motorbike-scooter": 697185042770,
    "office-stationery-desk-setup": 697185075538, "office-stationery-stationery": 697185108306,
    "office-stationery-storage-filing": 697185141074, "office-stationery-study-home-office": 697185173842,
    "deals-gifts-under-10": 697185206610, "deals-gifts-gift-sets": 697185239378,
    "deals-gifts-party-celebrations": 697185272146, "deals-gifts-clearance": 697185304914,
    "seasonal-christmas": 697185337682, "seasonal-halloween": 697185370450, "seasonal-easter": 697185403218,
    "seasonal-valentines": 697185435986, "seasonal-mothers-fathers-day": 697185468754,
    "seasonal-summer": 697185501522, "seasonal-back-to-school": 697185534290,
    "anime-figures-collectibles": 697186025810, "anime-clothing-cosplay": 697186058578, "anime-plushies": 697186091346,
    "anime-posters-wall-art": 697186124114, "anime-accessories-keychains": 697186156882,
    "anime-stationery-stickers": 697186189650,
}

# Shopify taxonomy ids (verified against the taxonomy API, 17 Sep 2026). A category rule
# matches the category and everything beneath it, so top levels are enough for departments.
DEPARTMENTS = {
    "tech": ["el", "co", "aa-6-12"],
    "home": ["hg-1", "hg-3", "hg-8", "hg-9", "hg-10", "hg-11", "hg-13", "hg-14", "hg-15", "hg-16", "fr"],
    "garden-diy": ["hg-12", "hg-17", "hg-18", "hg-5", "hg-6", "hg-21", "ha"],
    "fashion": ["aa", "lb"],
    "beauty-wellbeing": ["hb"],
    "kids-baby": ["bt", "tg", "fr-1", "aa-1-25", "aa-2-33"],
    "pets": ["ap"],
    "sport-outdoors": ["sg", "aa-1-1"],
    "car-bike": ["vp", "sg-4-4", "sg-4-15"],
    "office-stationery": ["os", "fr-12", "fr-13", "el-13"],
    "anime": [],                                   # no taxonomy for it: tags only
    "deals-gifts": ["ae-3-1", "ae-3-2", "gc"],       # plus: any product under £10
    "seasonal": ["hg-3-58", "aa-3"],
}

SUBCATEGORIES = {
    # tech
    "tech-phones-cases": ["el-4-8-4", "el-4-8-5"],
    "tech-audio-headphones": ["el-2"],
    "tech-chargers-cables": ["el-7-15", "el-7-7", "el-7-1"],
    "tech-smart-home": ["hg-2"],
    "tech-computer-accessories": ["el-7-8", "el-7-9", "el-6", "el-12", "el-13"],
    "tech-gadgets": ["el-7-16", "el-7-14", "el-10", "co", "aa-6-12", "el-17", "el-18", "el-19"],
    # home
    "home-kitchen-dining": ["hg-11"],
    "home-storage-organisation": ["hg-10-16", "fr-4", "fr-19"],
    "home-bedding-bath": ["hg-15", "hg-1"],
    "home-decor-lighting": ["hg-3", "hg-13", "hg-14"],
    "home-cleaning": ["hg-10-6", "hg-10-9", "hg-10-5", "hg-10-18"],
    # garden & diy
    "garden-diy-garden-tools": ["hg-12-1", "hg-12-3", "hg-12-4", "hg-12-6"],
    "garden-diy-outdoor-living": ["hg-12-2", "fr-15", "fr-16", "hg-18"],
    "garden-diy-tools-hardware": ["ha-15", "ha-14", "ha-6-24", "ha-9"],
    "garden-diy-fixings-adhesives": ["ha-1", "ha-6-14", "ha-6-16", "ha-6-15", "ha-6-1"],
    "garden-diy-electrical-lighting": ["ha-11", "hg-13"],
    # fashion (men's / women's are gender-neutral in the taxonomy: those two lean on tags)
    "fashion-womens": ["aa-1-4", "aa-1-15", "aa-1-16", "aa-1-6", "aa-1-7", "aa-1-22"],
    "fashion-mens": ["aa-1-8", "aa-1-19"],
    "fashion-shoes": ["aa-8", "aa-7"],
    "fashion-bags-wallets": ["aa-5", "aa-4", "lb"],
    "fashion-jewellery-watches": ["aa-6"],
    "fashion-accessories": ["aa-2"],
    # beauty & wellbeing
    "beauty-wellbeing-skincare": ["hb-3-2-9", "hb-3-2-1"],
    "beauty-wellbeing-hair-styling": ["hb-3-10", "aa-2-14"],
    "beauty-wellbeing-makeup-nails": ["hb-3-2-6", "hb-3-2-7", "hb-3-2-5", "hb-3-2-3"],
    "beauty-wellbeing-health-personal-care": ["hb-1", "hb-3-5", "hb-3-12", "hb-3-14", "hb-3-9", "hb-3-19", "hb-3-6"],
    "beauty-wellbeing-massage-relaxation": ["hb-3-11", "hb-3-1", "hb-3-15", "hb-3-21", "hb-3-22"],
    # kids & baby
    "kids-baby-toys-games": ["tg"],
    "kids-baby-baby-essentials": ["bt"],
    "kids-baby-kids-clothing": ["aa-1-25", "aa-2-33"],
    "kids-baby-nursery": ["fr-1", "bt-12"],
    "kids-baby-school-craft": ["ae-2-1", "os-3-16"],
    # pets
    "pets-dogs": ["ap-2-3"],
    "pets-cats": ["ap-2-2"],
    "pets-small-pets-fish": ["ap-2-47", "ap-2-4", "ap-2-1", "ap-2-46"],
    "pets-walking-travel": ["ap-2-17", "ap-2-31", "ap-2-30", "ap-2-16", "ap-2-15", "ap-2-39"],
    "pets-feeding-grooming": ["ap-2-14", "ap-2-26", "ap-2-24", "ap-2-25", "ap-2-12", "ap-2-13", "ap-2-36"],
    # sport & outdoors
    "sport-outdoors-fitness-gym": ["sg-2", "sg-1-4", "hb-1-9"],
    "sport-outdoors-cycling": ["sg-4-4"],
    "sport-outdoors-camping-hiking": ["sg-4-2", "sg-4-3", "sg-4-11", "sg-4-10"],
    "sport-outdoors-water-beach": ["sg-4-1", "aa-1-20"],
    "sport-outdoors-sportswear": ["aa-1-1"],
    # car & bike
    "car-bike-car-interior": ["vp-1-4-11", "vp-1-4-2", "vp-1-4-15", "vp-1-3", "vp-1-5-4"],
    "car-bike-car-care-tools": ["vp-1-5", "vp-1-6", "vp-1-7"],
    "car-bike-bike-accessories": ["sg-4-4"],
    "car-bike-motorbike-scooter": ["sg-4-15"],
    # office & stationery
    "office-stationery-desk-setup": ["fr-12", "fr-13", "os-2", "os-6", "os-8", "os-7"],
    "office-stationery-stationery": ["os-4", "os-11"],
    "office-stationery-storage-filing": ["os-3"],
    "office-stationery-study-home-office": ["os-10", "os-13", "el-13", "os-1"],
    # anime: tags only
    "anime-figures-collectibles": [], "anime-clothing-cosplay": [], "anime-plushies": [],
    "anime-posters-wall-art": [], "anime-accessories-keychains": [], "anime-stationery-stickers": [],
    # deals & gifts
    "deals-gifts-under-10": [],                     # price rule below
    "deals-gifts-gift-sets": ["ae-3-1", "hb-3-2-2", "hb-3-20", "bt-2"],
    "deals-gifts-party-celebrations": ["ae-3-2", "ae-3-3"],
    "deals-gifts-clearance": [],                    # tags only: Shopify's "compare-at is set" rule also matches
                                                    # compare-at == price, which every Collective import has
    # seasonal
    "seasonal-christmas": ["hg-3-58-1", "hg-3-58-2", "hg-3-58-3", "hg-3-58-5", "hg-3-58-6", "hg-3-58-7",
                           "hg-3-58-8", "hg-3-58-9", "hg-3-58-11", "hg-3-58-12", "hg-3-58-13"],
    "seasonal-halloween": ["aa-3"],
    "seasonal-easter": ["hg-3-58-4"],
    "seasonal-valentines": [], "seasonal-mothers-fathers-day": [], "seasonal-summer": [], "seasonal-back-to-school": [],
}

EXTRA_RULES = {
    "deals-gifts": ['{ column: VARIANT_PRICE, relation: LESS_THAN, condition: "10" }'],
    "deals-gifts-under-10": ['{ column: VARIANT_PRICE, relation: LESS_THAN, condition: "10" }'],
}


def rules_for(handle):
    rules = []
    if handle in DEPARTMENTS:
        cats = DEPARTMENTS[handle]
        rules.append('{ column: TAG, relation: EQUALS, condition: "dept:%s" }' % handle)
    else:
        cats = SUBCATEGORIES[handle]
        # the sub handle is the collection handle with its department prefix removed
        dept = next(d for d in DEPARTMENTS if handle.startswith(d + "-"))
        sub = handle[len(dept) + 1:]
        rules.append('{ column: TAG, relation: EQUALS, condition: "sub:%s" }' % sub)
    for c in cats:
        rules.append('{ column: PRODUCT_CATEGORY_ID_WITH_DESCENDANTS, relation: EQUALS, condition: "%s%s" }' % (T, c))
    rules += EXTRA_RULES.get(handle, [])
    return rules


def mutations(batch=16):
    handles = list(DEPARTMENTS) + list(SUBCATEGORIES)
    out = []
    for i in range(0, len(handles), batch):
        parts = []
        for j, h in enumerate(handles[i:i + batch]):
            parts.append(
                'c%d: collectionUpdate(input: { id: "gid://shopify/Collection/%d", ruleSet: { appliedDisjunctively: true, rules: [%s] } }) '
                '{ collection { handle } userErrors { field message } }'
                % (j, COLLECTIONS[h], ", ".join(rules_for(h)))
            )
        out.append("mutation { " + " ".join(parts) + " }")
    return out


if __name__ == "__main__":
    ms = mutations()
    if "--json" in sys.argv:
        print(json.dumps(ms))
    else:
        for m in ms:
            print(m)
            print()
