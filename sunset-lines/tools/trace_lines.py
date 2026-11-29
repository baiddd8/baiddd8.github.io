"""Trace the Vice City bus lines from the in-game transit map and put every
in-game stop on its line.

- PATHS: hand-traced waypoints of each line on the in-game "Vice-Dale County
  Transit System" map (pixel coordinates of the cropped photo), converted to
  world coordinates with the affine fit in affine.json (neighbourhood labels).
- Each stop of a line is placed on that line's path, inside the stretch of
  path that crosses its neighbourhood, evenly spaced in letter order.
- A stop served by several lines is placed by the first line of PRIORITY.
- Each line gets a "path" (world polyline) used by the app for drawing.
usage: python3 -I trace_lines.py <network.json> <affine.json> <busstops_gta6map.txt>
"""
import json, sys, math
import numpy as np

net_path, aff_path, src = sys.argv[1:4]
net = json.load(open(net_path, encoding="utf-8"))
M = np.array(json.load(open(aff_path)))
def W(p):
    x, y = p; v = M @ np.array([x, y, 1.0]); return (float(v[0]), float(v[1]))

# neighbourhood anchors, read on the in-game map (pixel coords) -> world
LABEL = {"Balsero": (161, 524), "Rockridge": (384, 460), "Crosstown": (481, 452), "La Perle": (421, 340),
         "Stockyard": (525, 248), "Bayside": (560, 395), "Little Cuba": (387, 630), "Downtown": (520, 630),
         "Salton": (322, 712), "VCIA": (240, 790), "VCIA Terminals": (169, 832), "Tequesta": (425, 871),
         "Peacock Bay": (421, 1072), "Southside": (251, 1127), "Washington Beach": (975, 210), "Ocean Beach": (1003, 560),
         "Port VC": (780, 765), "Gloriana Key": (750, 1080), "Catalan Key": (600, 1040), "Decor District": (585, 200),
         "Panos Plaza": (556, 505), "Waxman Island": (810, 630), "Catalan Island": (680, 400), "Vespucci Island": (750, 380),
         "Casanova Island": (830, 355), "Oldby Island": (930, 335), "Washington Island": (880, 240), "Penmarch Isle": (800, 240)}
AREA = {k: W(v) for k, v in LABEL.items()}

PATHS = {  # pixel waypoints, in travel order (first area of the line first)
 "1050": [(209,565),(162,575),(100,520),(67,472),(110,457),(200,437),(290,410),(365,407),(365,438),(450,437),(520,440),(573,443),(633,418),(700,400),(750,388),(850,355),(920,338),(975,325),(995,332)],
 "N02":  [(150,840),(140,805),(170,790),(230,790),(285,760),(330,720),(400,700),(470,690),(545,688),(550,650),(553,600),(556,540),(600,533),(660,542),(700,565),(735,605),(770,625),(850,642),(910,628),(955,612),(995,600),(1003,540),(1008,470),(1005,420),(1003,360),(1000,300),(995,250),(985,225),(965,195),(935,165),(905,240),(880,242),(820,240),(790,240)],
 "1029": [(220,1160),(260,1140),(290,1137),(337,1132),(375,1128),(395,1080),(415,1030),(435,995),(460,960),(480,900),(505,850),(530,800),(552,740),(557,698),(547,663),(530,630),(523,600),(523,560),(525,520),(528,477),(528,440),(510,400),(500,375),(520,350),(540,320),(562,290),(573,263),(585,230),(588,205),(620,225),(700,236),(780,238),(800,240)],
 "1618": [(600,190),(640,205),(615,240),(597,280),(578,303),(565,332),(553,360),(555,393),(567,423),(560,463),(553,490),(553,520),(552,560),(575,535),(620,533),(670,545),(705,570),(735,605),(770,625),(850,642),(910,628),(960,612),(1000,610),(1022,600),(1027,555),(1032,500),(1035,460),(1030,420),(1025,380),(1028,340),(1030,300),(1020,255),(990,225),(960,232),(905,240),(880,242)],
 "1071": [(285,442),(330,443),(400,440),(455,437),(485,455),(490,500),(495,583),(498,640),(498,700),(492,760),(480,810),(463,893),(448,937),(437,990),(480,1007),(580,1017),(630,1010),(636,1050),(640,1090),(703,1090),(753,1090),(768,1095)],
 "1024": [(335,725),(345,690),(330,640),(317,600),(317,550),(335,515),(360,480),(395,463),(420,452),(445,420),(450,377),(465,343),(445,315),(470,290),(500,267),(543,260),(573,258),(585,230),(588,200)],
 "420":  [(300,447),(320,470),(333,493),(353,522),(377,550),(387,593),(393,657),(395,703),(410,753),(417,800),(418,860),(422,903),(402,943),(388,980),(380,1010),(393,1053),(400,1080)],
 "1032": [(140,455),(143,500),(155,545),(200,575),(257,568),(273,602),(293,620),(313,640),(330,690),(345,740),(375,790),(330,820),(295,820),(290,880),(295,950),(290,1000),(270,1040),(240,1065),(225,1100),(225,1130)],
 "A55":  [(480,650),(475,612),(430,612),(393,613),(345,632),(300,655),(285,648),(270,625),(290,600),(297,557),(260,567),(200,568),(165,552),(140,543)],
 "LC":   [(360,540),(375,500),(390,455),(410,420),(428,367),(425,320),(450,300),(490,300)],
 "69":   [(290,660),(330,700),(380,712),(433,717),(520,735),(630,752),(700,745),(760,750),(790,768)],
}
LINE_AREAS = {}
for l in net["lines"]:
    LINE_AREAS[l["id"]] = l

order = {}
for i, line in enumerate(open(src, encoding="utf-8")):
    if "|" in line:
        n = line.split("|")[0].strip(); st, _, le = n.partition(" - ")
        order[f"{st} – {le}" if le else st] = i
S = {s["id"]: s for s in net["stops"]}

def resample(pts, step=40.0):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b); n = max(1, int(d // step))
        for k in range(1, n + 1):
            t = k / n; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out

PRIORITY = ["1050", "1071", "1618", "N02", "1029", "420", "1024", "1032", "A55", "LC", "69"]
placed = {}
for lid in PRIORITY:
    line = LINE_AREAS[lid]
    path = resample([W(p) for p in PATHS[lid]])
    line["path"] = [[round(x), round(y)] for x, y in path]
    stops = [S[i] for i in dict.fromkeys(line["stops"])]
    areas = list(dict.fromkeys(s["area"] for s in stops))
    # label each path vertex with an area, monotonic along the line
    lab, cur = [], 0
    for p in path:
        best = cur
        for j in range(cur, min(cur + 2, len(areas))):
            if math.dist(p, AREA.get(areas[j], p)) < math.dist(p, AREA.get(areas[best], p)) - 1e-6:
                best = j
        cur = best; lab.append(cur)
    cum = [0.0]
    for a, b in zip(path, path[1:]):
        cum.append(cum[-1] + math.dist(a, b))
    def at(s):
        for k in range(1, len(cum)):
            if cum[k] >= s:
                t = (s - cum[k - 1]) / max(1e-9, cum[k] - cum[k - 1]); a, b = path[k - 1], path[k]
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        return path[-1]
    for j, area in enumerate(areas):
        idx = [k for k, v in enumerate(lab) if v == j]
        grp = [s for s in stops if s["area"] == area]
        if not idx:  # area never closest: put its stops near the closest point of the path
            a = AREA.get(area); k = min(range(len(path)), key=lambda k: math.dist(path[k], a)) if a else 0
            idx = [k]
        s0, s1 = cum[idx[0]], cum[idx[-1]]
        if s1 - s0 < 60:
            s0, s1 = max(0, s0 - 80), min(cum[-1], s1 + 80)
        # keep the letter order of the line (already ordered in line["stops"])
        n = len(grp)
        for k, s in enumerate(grp):
            if s["id"] in placed:
                continue
            x, y = at(s0 + (s1 - s0) * (k + 0.5) / n)
            s["x"], s["y"] = round(x), round(y); s["src"] = "game-map"; placed[s["id"]] = lid

# re-order every traced line by the position of its stops along its own path
def proj(path, q):
    best, bt, acc = 1e18, 0.0, 0.0
    for a, b in zip(path, path[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1e-9
        t = max(0.0, min(1.0, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2))
        px_, py_ = a[0] + dx * t, a[1] + dy * t; dd = (q[0] - px_) ** 2 + (q[1] - py_) ** 2
        if dd < best:
            best, bt = dd, acc + math.sqrt(L2) * t
        acc += math.sqrt(L2)
    return bt
for lid in PRIORITY:
    line = LINE_AREAS[lid]; path = [tuple(p) for p in line["path"]]
    ids = list(dict.fromkeys(line["stops"]))
    ids.sort(key=lambda i: proj(path, (S[i]["x"], S[i]["y"])))
    line["stops"] = ids

# recompute times
SPEED = {"bus": 9.0, "metro": 16.0, "mover": 8.0, "train": 24.0}
WIND = {"bus": 1.25, "metro": 1.15, "mover": 1.2, "train": 1.2}
DWELL = {"bus": 15, "metro": 30, "mover": 20, "train": 45}
for l in net["lines"]:
    m = l["mode"]
    l["times"] = [round(math.dist((S[a]["x"], S[a]["y"]), (S[b]["x"], S[b]["y"])) * WIND[m] / SPEED[m] + DWELL[m])
                  for a, b in zip(l["stops"], l["stops"][1:])]
json.dump(net, open(net_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("stops placed on traced lines:", len(placed))
