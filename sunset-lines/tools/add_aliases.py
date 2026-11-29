"""Attach in-game bus stop names (street + letter, from GTA6 GPS) to the nearest
matching stop of the estimated network. Adds network["aliases"] = [[label, stop_id, lines], ...].
usage: python3 -I add_aliases.py <network.json> <busstops.txt>
"""
import json, sys, re

net_path, src = sys.argv[1], sys.argv[2]
net = json.load(open(net_path, encoding="utf-8"))
stops = {s["id"]: s for s in net["stops"]}
serves = {sid: set() for sid in stops}
for l in net["lines"]:
    for sid in l["stops"]:
        serves[sid].add(l["id"])
CODE = {"State Loop": "SL", "Keys Loop": "KL"}
REGION = {"Vice Beach": {"Ocean Beach", "Vice Beach", "Washington Beach"}}
STREET_XY = {"Catalan Blvd": (-463, 482), "Westbrook Dr": (-1519, 223), "SW 9th Ave": (-1394, -2055),
             "SW 3rd Ave": (-1823, -2095), "El Joven Blvd": (-1616, -2057), "Calderone Ave": (-1834, -1873),
             "Thompson Ave": (-1731, 869), "Shore Dr": (1932, 492), "Mirimar Dr": (-625, 1200),
             "Delphino Cir": (-290, 951), "Rialto Cswy": (-308, 1021)}
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

aliases, unmatched = [], 0
for line in open(src, encoding="utf-8"):
    if "|" not in line:
        continue
    region, name, lines = [p.strip() for p in line.split("|")]
    street = name.split("—")[0].strip()
    letter = name.split("—")[1].strip() if "—" in name else ""
    codes = {CODE.get(c.strip(), c.strip()) for c in lines.split(",")}
    cands = [sid for sid in stops if serves[sid] & codes]
    if not cands:
        unmatched += 1; continue
    sxy = STREET_XY.get(street)
    def score(sid):
        s = stops[sid]
        name_hit = norm(street) in norm(s["name"])
        area_hit = s["area"] in REGION.get(region, {region}) or region == "Vice City" and s["area"] not in REGION["Vice Beach"]
        d = ((s["x"] - sxy[0]) ** 2 + (s["y"] - sxy[1]) ** 2) ** .5 if sxy else 0
        return (name_hit, len(serves[sid] & codes), area_hit, -d)
    best = max(cands, key=score)
    label = f"{street} – {letter}" if letter else street
    aliases.append([label, best, sorted(codes)])
net["aliases"] = aliases
json.dump(net, open(net_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(aliases), "aliases,", unmatched, "unmatched")
for a in aliases:
    if a[0].startswith("Catalan Blvd – S") or a[0].startswith("Catalan Blvd – T") or a[0].startswith("Catalan Blvd – U"):
        print(a, stops[a[1]]["name"])
