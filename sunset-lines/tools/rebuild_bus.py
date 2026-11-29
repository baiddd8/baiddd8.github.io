"""Rebuild the bus lines of Sunset Lines from the in-game stops.
The neighbourhood order of each line is read from the in-game "Vice-Dale County
Transit System" map; the stops of each line come from gta6map.io (street + letter,
neighbourhood, lines). Inside a neighbourhood, stops keep the source north->south
order, reversed when that continues the route better.
Replaces every estimated bus stop (b_*) by the in-game stops (g_*).
usage: python3 -I rebuild_bus.py <network.json> <busstops_gta6map.txt>
"""
import json, sys, math, re

net_path, src = sys.argv[1], sys.argv[2]
net = json.load(open(net_path, encoding="utf-8"))
order = {}
for i, line in enumerate(open(src, encoding="utf-8")):
    if "|" in line:
        n = line.split("|")[0].strip()
        st, _, le = n.partition(" - ")
        order[f"{st} – {le}" if le else st] = i
G = [dict(n=g[0], area=g[1], x=g[2], y=g[3], lines=g[4], i=order.get(g[0], 0)) for g in net["gamestops"]]
slug = lambda s: "g_" + re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
for g in G:
    g["id"] = slug(g["n"])

SEQ = {
 "N02": ["VCIA Terminals", "VCIA", "Salton", "Downtown", "Waxman Island", "Ocean Beach", "Washington Beach", "Washington Island", "Penmarch Isle"],
 "1029": ["Southside", "Peacock Bay", "Tequesta", "Downtown", "Crosstown", "Bayside", "Stockyard", "Decor District", "Penmarch Isle"],
 "1618": ["Decor District", "Stockyard", "Bayside", "Panos Plaza", "Downtown", "Waxman Island", "Ocean Beach", "Washington Beach", "Washington Island"],
 "1071": ["Rockridge", "Crosstown", "Downtown", "Tequesta", "Catalan Key", "Gloriana Key"],
 "1024": ["Salton", "Rockridge", "La Perle", "Stockyard", "Decor District"],
 "1050": ["Balsero", "Rockridge", "Crosstown", "Bayside", "Catalan Island", "Vespucci Island", "Casanova Island", "Oldby Island", "Ocean Beach"],
 "420": ["Rockridge", "Little Cuba", "Downtown", "Tequesta", "Peacock Bay"],
 "1032": ["Balsero", "Salton", "VCIA", "Southside"],
 "A55": ["Downtown", "Little Cuba", "Salton", "Balsero"],
 "LC": ["Rockridge", "La Perle"],
 "69": ["Salton", "Port VC"],
 "SL": ["Crosstown", "Belville", "Port Gellhorn", "Grassrivers", "Hamlet", "Bluegrass", "Salton", "Crosstown"],
 "KL": ["Crosstown", "Salton", "Hamlet", "Key Lento", "Southwind", "Crosstown"],
}
d = lambda a, b: math.hypot(a["x"] - b["x"], a["y"] - b["y"])

new_lines = {}
for lid, areas in SEQ.items():
    seq, seen = [], set()
    for area in areas:
        grp = [g for g in G if lid in g["lines"] and g["area"] == area and g["id"] not in seen]
        if not grp:
            continue
        grp.sort(key=lambda g: g["i"])
        if seq:
            if d(seq[-1], grp[-1]) < d(seq[-1], grp[0]):
                grp.reverse()
        elif len(areas) > 1:
            nxt = [g for g in G if lid in g["lines"] and g["area"] == areas[1]]
            if nxt and d(grp[0], nxt[0]) < d(grp[-1], nxt[0]):
                grp.reverse()
        seq += grp; seen.update(g["id"] for g in grp)
    missing = [g["n"] for g in G if lid in g["lines"] and g["id"] not in seen]
    if missing:
        print(lid, "stops not placed (area not in sequence):", missing)
    loop = areas[0] == areas[-1]
    ids = [g["id"] for g in seq] + ([seq[0]["id"]] if loop else [])
    new_lines[lid] = (ids, loop)

# replace estimated bus stops by game stops
keep = [s for s in net["stops"] if not s["id"].startswith("b_")]
used = {i for ids, _ in new_lines.values() for i in ids}
for g in G:
    if g["id"] in used:
        keep.append(dict(id=g["id"], name=g["n"], area=g["area"], x=g["x"], y=g["y"], src="game-approx"))
net["stops"] = keep
S = {s["id"]: s for s in keep}
SPEED, WIND, DWELL = 9.0, 1.35, 15
for l in net["lines"]:
    if l["id"] in new_lines:
        ids, loop = new_lines[l["id"]]
        l["stops"], l["loop"] = ids, loop
        l["times"] = [round(d(S[a], S[b]) * WIND / SPEED + DWELL) for a, b in zip(ids, ids[1:])]
        l["src"] = "in-game transit map (order), gta6map.io (stops)"
net["note"] = ("Gares et stations : noms et coordonnées d'après GTA6 GPS et gtadb.org (CC BY 4.0). Bus : arrêts du jeu d'après "
               "gta6map.io, ordre des quartiers d'après le plan du réseau affiché dans le jeu. Positions des arrêts et temps estimés.")
json.dump(net, open(net_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for lid, (ids, loop) in new_lines.items():
    print(lid, len(ids), "stops:", " > ".join(S[i]["name"] for i in ids[:6]), "...", S[ids[-1]]["name"])
