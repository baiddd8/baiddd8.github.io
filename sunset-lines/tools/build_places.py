"""Build Sunset Lines places.json (points of interest).
Sources: gtadb.org landmarks (CC BY 4.0, exact coords) + GTA6 GPS category lists
(name | area, no coordinates). A GTA6 GPS place is matched by name to a gtadb
landmark when possible (exact coords); otherwise it is placed near its
neighbourhood centre and flagged approximate.
usage: python3 -I build_places.py <landmarks.json> <poi_dir> <outdir>
"""
import json, sys, os, re, hashlib, math, collections, unicodedata

lm = json.load(open(sys.argv[1])); poi_dir = sys.argv[2]; out = sys.argv[3]
X0, X1, Y0, Y1 = -7800, 2400, -7000, 7800

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()

# neighbourhood centres from gtadb
acc = collections.defaultdict(list)
entries = []
for k, v in lm.items():
    if not isinstance(v[1], list) or len(v[1]) < 2:
        continue
    parts = [p.strip() for p in v[0].split(",")]
    for p in parts[1:]:
        acc[p].append(v[1])
    entries.append((parts, v[1], v[6] if len(v) > 6 else []))
CENTER = {a: (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)) for a, pts in acc.items() if len(pts) >= 2}
CENTER.update({"Buckskin": (-4073, 920), "Vice City": (-900, 300), "Leonard County": (-600, 4200),
               "Lummox County": (-4600, 7000), "Yorktown": (-5300, 6900), "Kelly County": (-5000, 3800),
               "Mariana County": (-4300, -3000), "Gloriana Key": (617, -1629), "Southwind": (-6340, -6415)})
SPREAD = {"Vice City": 900, "Kelly County": 900, "Mariana County": 900, "Lummox County": 700, "Leonard County": 600}

CATS = {"hair": "#hair", "gym": "#gym", "clothes": "#clothes", "shoes": "#shoes", "electronics": "#electronics",
        "tattoo": "#tattoos", "cafe": "#food", "bar": "#bar", "fastfood": "#fastfood", "shop": "#supermarket",
        "liquor": "#liquor", "gas": "#gas", "hospital": "#hospital", "police": "#police", "golf": "#golf",
        "marina": "#marina", "garage": "#modshop"}
TAG2CAT = {v: k for k, v in CATS.items()}
TAG2CAT.update({"#tennis": "sport", "#volleyball": "sport", "#gym": "gym", "#drinks": "bar", "#ice": "cafe",
                "#pharmacy": "health", "#jewels": "shopping", "#diamonds": "shopping", "#pay'n'spray": "garage",
                "#carwash": "garage", "#bikeshop": "garage", "#nightclub": "night", "#stripclub": "night",
                "#racetrack": "leisure", "#ferriswheel": "leisure", "#sculpture": "landmark", "#landmark": "landmark",
                "#curiosity": "landmark", "#airport": "airport", "#bank": "bank", "#vendor": "cafe", "#guns": "shopping",
                "#fence": "shopping", "#electronics": "electronics", "#shoes": "shoes"})
GEN = {"hotel": "hotel", "restaurant": "cafe", "leisure": "leisure", "landmark": "landmark", "events": "landmark",
       "public": "leisure", "government": "public", "retail": "shopping", "office": "public"}

places = []; used_lm = set()
by_head = collections.defaultdict(list)
for i, (parts, xy, tags) in enumerate(entries):
    by_head[norm(parts[0])].append(i)

def jitter(name, area):
    h = int(hashlib.md5((name + area).encode()).hexdigest()[:8], 16)
    ang = (h % 3600) / 3600 * 2 * math.pi
    r = SPREAD.get(area, 260) * (0.25 + ((h >> 12) % 1000) / 1000 * 0.75)
    return math.cos(ang) * r, math.sin(ang) * r

stats = collections.Counter()
for cat in CATS:
    f = os.path.join(poi_dir, cat + ".txt")
    for line in open(f, encoding="utf-8"):
        if "|" not in line:
            continue
        name, area = [s.strip() for s in line.split("|", 1)]
        m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", name)
        base, paren = (m.group(1), m.group(2)) if m else (name, None)
        areas = [a.strip() for a in area.split(",")]
        loc = paren if paren and paren in CENTER else areas[0]
        # match gtadb by name
        hit = None
        for i in by_head.get(norm(base), []):
            if i in used_lm:
                continue
            p = entries[i][0]
            if loc in p or areas[0] in p or len(by_head[norm(base)]) == 1:
                hit = i; break
        if hit is not None:
            used_lm.add(hit); x, y = entries[hit][1]; approx = 0; stats["exact"] += 1
        else:
            if loc not in CENTER:
                loc = next((a for a in areas if a in CENTER), None)
            if not loc:
                stats["skipped"] += 1; continue
            cx, cy = CENTER[loc]; dx, dy = jitter(name, loc); x, y = cx + dx, cy + dy; approx = 1; stats["approx"] += 1
        sub = paren if paren and paren != loc else ""
        places.append({"n": base if paren and paren == loc else name, "s": loc, "x": round(x), "y": round(y), "c": cat, "a": approx})

# remaining gtadb landmarks with a useful category
for i, (parts, (x, y), tags) in enumerate(entries):
    if i in used_lm or parts[0].startswith("?") or not (X0 < x < X1 and Y0 < y < Y1):
        continue
    if "demolished" in tags or "//may-not-exist" in tags or "closed" in tags:
        continue
    head = parts[0]
    if head.lower().startswith(("bus stop", "metro station", "train station", "train bridge", "train tunnel", "gas station", "metro mover")):
        continue
    cat = next((TAG2CAT[t] for t in tags if t in TAG2CAT), None) or next((GEN[t] for t in tags if t in GEN), None)
    if not cat:
        continue
    places.append({"n": head, "s": ", ".join(parts[1:3]), "x": round(x), "y": round(y), "c": cat, "a": 0})
    stats["gtadb"] += 1

# dedupe by name+rounded position
seen = set(); final = []
for p in places:
    key = (norm(p["n"]), round(p["x"] / 60), round(p["y"] / 60))
    if key in seen:
        continue
    seen.add(key); final.append(p)
final.sort(key=lambda p: (p["c"], p["n"]))
json.dump(final, open(os.path.join(out, "places.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(dict(stats), len(final), collections.Counter(p["c"] for p in final).most_common())
