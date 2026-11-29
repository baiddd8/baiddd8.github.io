"""Place the in-game bus stops (street + letter, neighbourhood from gta6map.io)
at an approximate position: on their street inside their neighbourhood when
gtadb.org has landmarks on that street, otherwise at the neighbourhood centre.
Stops of the same street and neighbourhood are spread north -> south in the
source order. Writes network["gamestops"] = [[label, area, x, y, [lines]], ...]
and removes the older network["aliases"].
usage: python3 -I place_gamestops.py <landmarks.json> <network.json> <busstops_gta6map.txt>
"""
import json, sys, re, collections, statistics, hashlib

lm = json.load(open(sys.argv[1])); net_path = sys.argv[2]; src = sys.argv[3]
net = json.load(open(net_path, encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

by_part = collections.defaultdict(list)
for v in lm.values():
    if not isinstance(v[1], list) or len(v[1]) < 2:
        continue
    for p in [p.strip() for p in v[0].split(",")][1:]:
        by_part[norm(p)].append(tuple(v[1]))

def centre(name):
    pts = by_part.get(norm(name))
    if not pts or len(pts) < 2:
        return None
    return (statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts))

AREA_ALIAS = {"Decor District": "Vice Decor District", "Port VC": "Port Vice City",
              "VCIA": "Vice City International Airport", "VCIA Terminals": "Vice City International Airport"}
AREA_FIXED = {"Panos Plaza": (-430, 560), "Catalan Island": (150, 1150), "Vespucci Island": (450, 1250),
              "Casanova Island": (750, 1300), "Oldby Island": (1050, 1330), "Waxman Island": (700, 51),
              "Washington Island": (1350, 2250), "Penmarch Isle": (1150, 2350), "Grassrivers": (-4300, -2600),
              "VCIA Terminals": (-2152, -779)}

rows = []
for i, line in enumerate(open(src, encoding="utf-8")):
    if "|" not in line:
        continue
    name, area, lines = [p.strip() for p in line.split("|")]
    street, _, letter = [p.strip() for p in name.partition(" - ")]
    codes = [] if lines == "none" else [{"State Loop": "SL", "Keys Loop": "KL"}.get(c.strip(), c.strip()) for c in lines.split(";")]
    rows.append(dict(i=i, street=street, letter=letter, area=area, lines=codes))

def area_xy(area):
    if area in AREA_FIXED:
        return AREA_FIXED[area]
    return centre(AREA_ALIAS.get(area, area))

groups = collections.defaultdict(list)
for r in rows:
    groups[(r["street"], r["area"])].append(r)

out, stats = [], collections.Counter()
for (street, area), rs in groups.items():
    a = area_xy(area)
    street_pts = by_part.get(norm(street), [])
    base = None
    if a and street_pts:
        near = sorted(street_pts, key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)[:6]
        if (near[0][0] - a[0]) ** 2 + (near[0][1] - a[1]) ** 2 < 1300 ** 2:
            base = (statistics.median(p[0] for p in near), statistics.median(p[1] for p in near)); stats["street"] += 1
    if base is None and a:
        base = a; stats["area"] += 1
    if base is None:
        stats["skip"] += 1; continue
    rs.sort(key=lambda r: r["i"])          # source lists stops north -> south
    n = len(rs); step = 110
    for k, r in enumerate(rs):
        h = int(hashlib.md5((street + r["letter"]).encode()).hexdigest()[:6], 16)
        dx = (h % 81) - 40
        dy = ((n - 1) / 2 - k) * step
        label = f"{street} – {r['letter']}" if r["letter"] else street
        out.append([label, area, round(base[0] + dx), round(base[1] + dy), r["lines"]])

net.pop("aliases", None)
net["gamestops"] = sorted(out)
json.dump(net, open(net_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "game stops", dict(stats))
for o in out:
    if o[0].startswith("Catalan Blvd – ") and o[0][-1] in "STUAK":
        print(o)
