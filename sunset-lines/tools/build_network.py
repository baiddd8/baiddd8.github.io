"""Build Sunset Lines network.json + places.json.
Station coordinates: gtadb.org landmarks (CC BY 4.0). Bus line names/termini/streets: gta6gps.com stop list.
Line paths and stop order between known points are ESTIMATED.
usage: python3 -I build_network.py <landmarks.json> <outdir>
"""
import json, sys, math, os

lm = json.load(open(sys.argv[1]))
out = sys.argv[2]

# ---------- stops: id -> (name, area, x, y, source) ----------
S = {}
def stop(i, name, area, x, y, src="est"):
    S[i] = dict(id=i, name=name, area=area, x=round(x), y=round(y), src=src)

def L(key):  # coordinates from gtadb landmark id
    return lm[key][1]

# rail / metro / mover (gtadb coordinates)
stop("vcia_metro", "VCIA Metro", "Salton", *L("L3147"), "gtadb")
stop("vcia_train", "VCIA Train Station", "Salton", *L("L3146"), "gtadb")
stop("vcia_mover", "VCIA Metro Mover", "Salton", *L("L218"), "gtadb")
stop("vcia_term", "VCIA Terminal", "Aéroport", *L("L1274"), "gtadb")
stop("airport_village", "Airport Village", "Salton", *L("L3148"), "gtadb")
stop("civic_center", "Vice Civic Center", "Little Cuba", -1150, 60)
stop("dt_metro", "Downtown", "Downtown", *L("L1279"), "gtadb")
stop("dt_north", "Downtown North", "Downtown", *L("L1698"), "gtadb")
stop("courthouse", "Courthouse", "Downtown", *L("L2911"), "gtadb")
stop("crosstown_m", "Crosstown", "Crosstown", *L("L613"), "gtadb")
stop("fleeca", "Fleeca Field", "Rockridge", *L("L197"), "gtadb")
stop("tequesta_m", "Tequesta", "Tequesta", *L("L2492"), "gtadb")
stop("tequesta_st", "Tequesta Station", "Tequesta", *L("L1257"), "gtadb")
stop("peacock_m", "Peacock Bay", "Peacock Bay", *L("L3145"), "gtadb")
stop("arts", "Vice City Arts Center", "Downtown", *L("L441"), "gtadb")
stop("mover_dt", "Downtown Mover", "Downtown", *L("L720"), "gtadb")
stop("mover_catalan", "Catalan Blvd", "Downtown", *L("L746"), "gtadb")
stop("mover_xt", "Crosstown Mover", "Crosstown", *L("L3205"), "gtadb")
stop("shoreline_park", "Shoreline Park", "Shoreline", -300, 420)
# trains
stop("amloco", "Amloco Railway", "Vice-Dale", *L("L2029"), "gtadb")
stop("belville_t", "Belville", "Belville", *L("L2028"), "gtadb")
stop("waning_t", "Waning Sands", "Waning Sands", *L("L1915"), "gtadb")
stop("millport_t", "Millport", "Millport", *L("L1916"), "gtadb")
stop("ambrosia_t", "Ambrosia", "Ambrosia", *L("L591"), "gtadb")
stop("redhill_t", "Redhill", "Lummox County", *L("L1917"), "gtadb")
stop("grayson_t", "Grayson", "Lummox County", *L("L2104"), "gtadb")
stop("draper_t", "Draper Island", "Kelly County", *L("L3149"), "gtadb")
stop("gellhorn_t", "Port Gellhorn", "Port Gellhorn", *L("L538"), "gtadb")
stop("capri_t", "Capri", "Mariana County", *L("L1878"), "gtadb")

# bus stops (gtadb bus-stop coords where available, else neighborhood estimates)
B = [
 ("b_vcia_circ", "VCIA Circular", "Aéroport", -2050, -650),
 ("b_salton", "Westbrook Dr (Salton)", "Salton", *L("L3107")),
 ("b_salton_s", "Salton Bus Station", "Salton", *L("L2591")),
 ("b_westbrook_n", "Westbrook Dr Nord", "Salton", -1500, 600),
 ("b_balsero", "Balsero", "Balsero", -2233, 587),
 ("b_tisha", "Tisha-Wocka", "Balsero", -2619, 839),
 ("b_nw15", "NW 15th Ave", "Rockridge", -1700, 800),
 ("b_rockridge", "Rockridge", "Rockridge", *L("L1417")),
 ("b_nw17", "NW 17th St", "Rockridge", -1150, 1000),
 ("b_littlecuba", "Little Cuba", "Little Cuba", *L("L3106")),
 ("b_nw9", "NW 9th St", "Little Cuba", -1000, 400),
 ("b_west_royale", "West Royale St", "Little Cuba", -1050, -250),
 ("b_ne1", "NE 1st St", "Downtown", -600, 150),
 ("b_south_vice", "South Vice Ave", "Downtown", -760, -300),
 ("b_sw5", "SW 5th Ave", "Tequesta", *L("L3298")),
 ("b_tequesta", "Tequesta", "Tequesta", *L("L3246")),
 ("b_sw10", "SW 10th Ave", "Tequesta", -1300, -1350),
 ("b_sw9", "SW 9th Ave", "Peacock Bay", -1394, -2055),
 ("b_peacock", "Peacock Bay", "Peacock Bay", -1196, -1905),
 ("b_calderone", "Calderone Ave", "Southside", *L("L3116")),
 ("b_cicada", "Cicada Ave", "Southside", *L("L3114")),
 ("b_eljoven", "El Joven Blvd", "Southside", -1616, -2057),
 ("b_catalan_s", "Catalan Blvd Sud", "Shoreline", *L("L3196")),
 ("b_catalan", "Catalan Blvd", "Shoreline", *L("L1416")),
 ("b_gulf", "Gulf St", "Shoreline", -150, -250),
 ("b_crosstown", "Crosstown", "Crosstown", *L("L3121")),
 ("b_catalan_x", "Catalan Blvd (Crosstown)", "Crosstown", *L("L3110")),
 ("b_delphino", "Delphino Cir", "Bayside", -290, 900),
 ("b_rialto", "Rialto Cswy", "Bayside", *L("L1506")),
 ("b_mirimar", "Mirimar Dr", "Crosstown", *L("L3120")),
 ("b_laperle", "La Perle", "La Perle", -924, 1449),
 ("b_stockyard", "Stockyard", "Stockyard", *L("L1419")),
 ("b_decor", "Vice Decor District", "Decor District", *L("L3108")),
 ("b_leaf", "Leaf Links", "Leaf Links", 537, 2479),
 ("b_rialto_isl", "Rialto Islands", "Rialto Islands", 510, 1254),
 ("b_starfish", "Starfish Island", "Starfish Island", 762, 479),
 ("b_admiral", "Admiral Cswy", "Ferry Island", *L("L3111")),
 ("b_port", "Port Vice City", "Port Vice City", 722, -522),
 ("b_thompson_s", "Thompson Ave Sud", "Ocean Beach", *L("L1415")),
 ("b_thompson", "Thompson Ave", "Ocean Beach", *L("L4976")),
 ("b_ocean", "Ocean Beach", "Ocean Beach", *L("L1413")),
 ("b_atlantic", "Atlantic Ave", "Vice Beach", *L("L1414")),
 ("b_koko", "Koko Blvd", "Vice Beach", 1700, 1250),
 ("b_azelia", "Azelia St", "Vice Beach", 1500, 1300),
 ("b_wash", "Washington Beach", "Washington Beach", *L("L1412")),
 ("b_shorebeach", "Shorebeach Rd", "Washington Beach", 1760, 2038),
 ("b_catalan_key", "Barentine Dr", "Catalan Key", -194, -2109),
 ("b_gloriana", "Gloriana Key Rd", "Gloriana Key", 617, -1629),
 ("b_virginia", "Virginia Key", "Gloriana Key", 900, -1500),
 ("b_bluegrass", "Bluegrass", "Vice-Dale", -2485, -2409),
 ("b_hamlet", "Hamlet", "Hamlet", -2689, -3506),
 ("b_peregrine", "Peregrine Bay", "Peregrine Bay", -1589, -3512),
 ("b_keylento", "Key Lento", "Key Lento", -2090, -5517),
 ("b_keylento_w", "Ocean Sound Rd", "Key Lento", -3116, -6604),
 ("b_watson", "Watson Bay", "Mariana County", -5116, -3329),
 ("b_capri", "Capri (US-82)", "Mariana County", -6400, 200),
 ("b_gellhorn", "Port Gellhorn (US-9)", "Port Gellhorn", -6500, 3600),
 ("b_emerald", "Emerald Springs", "Kelly County", -4282, 2248),
 ("b_belville", "Discovery St", "Belville", -1336, 2873),
]
for b in B:
    stop(b[0], b[1], b[2], b[3], b[4], "gtadb" if len(b) == 5 and isinstance(b[3], float) else "est")

# ---------- lines ----------
LINES = [
 # mode, id, short, name, color, headway(min), stops, loop
 ("metro", "M1", "M1", "Ligne Verte · Fleeca Field ↔ Peacock Bay", "#3DDC84", 6,
  ["fleeca", "crosstown_m", "dt_north", "dt_metro", "courthouse", "tequesta_m", "tequesta_st", "peacock_m"], False),
 ("metro", "M2", "M2", "Ligne Orange · VCIA ↔ Downtown", "#FF8A3D", 8,
  ["vcia_metro", "civic_center", "dt_metro", "dt_north"], False),
 ("mover", "MV", "MV", "Metromover · Boucle Downtown", "#2DE2E6", 3,
  ["mover_xt", "arts", "shoreline_park", "dt_north", "mover_dt", "mover_catalan", "mover_xt"], True),
 ("mover", "AX", "AX", "Airport Mover · VCIA", "#7FE7FF", 4,
  ["airport_village", "vcia_mover", "vcia_term"], False),
 ("train", "T1", "T1", "Train Côte · VCIA ↔ Millport", "#FFD23F", 20,
  ["vcia_train", "amloco", "belville_t", "waning_t", "millport_t"], False),
 ("train", "T2", "T2", "Train Leonida · VCIA ↔ Capri", "#C77DFF", 30,
  ["vcia_train", "amloco", "ambrosia_t", "redhill_t", "grayson_t", "draper_t", "gellhorn_t", "capri_t"], False),
 ("bus", "N02", "N02", "VCIA ↔ Washington Beach", "#FF2E88", 12,
  ["b_vcia_circ", "b_salton_s", "b_west_royale", "b_ne1", "b_catalan_s", "b_admiral", "b_thompson_s", "b_thompson", "b_ocean", "b_atlantic", "b_wash"], False),
 ("bus", "1029", "1029", "Southside ↔ Washington Beach", "#FF2E88", 12,
  ["b_cicada", "b_calderone", "b_peacock", "b_tequesta", "b_south_vice", "b_ne1", "b_catalan", "b_catalan_x", "b_mirimar", "b_stockyard", "b_decor", "b_leaf", "b_wash"], False),
 ("bus", "1618", "1618", "Decor District ↔ Washington Beach", "#FF2E88", 12,
  ["b_decor", "b_stockyard", "b_delphino", "b_catalan", "b_starfish", "b_rialto_isl", "b_koko", "b_atlantic", "b_shorebeach"], False),
 ("bus", "1071", "1071", "Rockridge ↔ Virginia Key", "#FF2E88", 15,
  ["b_rockridge", "b_nw17", "b_rialto", "b_catalan_x", "b_ne1", "b_south_vice", "b_sw5", "b_catalan_key", "b_gloriana", "b_virginia"], False),
 ("bus", "1024", "1024", "Salton ↔ Decor District", "#FF2E88", 12,
  ["b_salton", "b_westbrook_n", "b_nw9", "b_littlecuba", "b_laperle", "b_mirimar", "b_stockyard", "b_decor"], False),
 ("bus", "1050", "1050", "Balsero ↔ Washington Beach", "#FF2E88", 15,
  ["b_balsero", "b_nw15", "b_rockridge", "b_laperle", "b_rialto", "b_rialto_isl", "b_azelia", "b_wash"], False),
 ("bus", "420", "420", "Rockridge ↔ Peacock Bay", "#FF2E88", 12,
  ["b_rockridge", "b_nw9", "b_littlecuba", "b_ne1", "b_south_vice", "b_sw5", "b_tequesta", "b_peacock"], False),
 ("bus", "1032", "1032", "Balsero ↔ Southside", "#FF2E88", 15,
  ["b_tisha", "b_balsero", "b_westbrook_n", "b_salton", "b_salton_s", "b_sw10", "b_sw9", "b_eljoven"], False),
 ("bus", "A55", "A55", "Downtown ↔ Balsero", "#FF2E88", 15,
  ["b_ne1", "b_nw9", "b_nw17", "b_nw15", "b_balsero"], False),
 ("bus", "LC", "LC", "Crosstown ↔ Little Cuba", "#FF2E88", 10,
  ["b_crosstown", "b_mirimar", "b_laperle", "b_nw9", "b_littlecuba"], False),
 ("bus", "69", "69", "Salton ↔ Port Vice City", "#FF2E88", 20,
  ["b_salton", "b_littlecuba", "b_west_royale", "b_gulf", "b_port"], False),
 ("bus", "SL", "SL", "State Loop · tour de Leonida", "#FF5ACD", 30,
  ["b_ne1", "b_littlecuba", "b_belville", "b_emerald", "b_gellhorn", "b_capri", "b_watson", "b_hamlet", "b_bluegrass", "b_cicada", "b_ne1"], True),
 ("bus", "KL", "KL", "Keys Loop · Hamlet ↔ Key Lento", "#FF5ACD", 30,
  ["b_ne1", "b_cicada", "b_hamlet", "b_peregrine", "b_keylento", "b_keylento_w", "b_hamlet", "b_ne1"], True),
]

SPEED = {"bus": 9.0, "metro": 16.0, "mover": 8.0, "train": 24.0}   # units / s
WIND = {"bus": 1.35, "metro": 1.15, "mover": 1.2, "train": 1.2}
DWELL = {"bus": 20, "metro": 30, "mover": 20, "train": 45}

def dist(a, b):
    return math.hypot(S[a]["x"] - S[b]["x"], S[a]["y"] - S[b]["y"])

lines = []
for mode, lid, short, name, color, hw, stops, loop in LINES:
    for s in stops:
        assert s in S, s
    seg = []
    for a, b in zip(stops, stops[1:]):
        t = dist(a, b) * WIND[mode] / SPEED[mode] + DWELL[mode]
        seg.append(round(t))
    lines.append(dict(id=lid, mode=mode, short=short, name=name, color=color,
                      headway=hw, stops=stops, times=seg, loop=loop))

used = {s for l in lines for s in l["stops"]}
stops = [S[k] for k in S if k in used]
missing = set(S) - used
assert not missing, missing

net = dict(
    version="2026-11-29",
    note="Réseau estimé : positions des gares/stations d'après gtadb.org (CC BY 4.0), noms et terminus des lignes de bus d'après gta6gps.com. L'ordre des arrêts et les temps sont des estimations à vérifier en jeu.",
    stops=stops, lines=lines)
os.makedirs(out, exist_ok=True)
json.dump(net, open(os.path.join(out, "network.json"), "w"), ensure_ascii=False, separators=(",", ":"))

# ---------- places (searchable destinations) ----------
X0, X1, Y0, Y1 = -7800, 2400, -7000, 7800
places = []
seen = set()
for k, v in lm.items():
    name = v[0]
    tags = v[6] if len(v) > 6 else []
    if not isinstance(v[1], list) or len(v[1]) < 2:
        continue
    x, y = v[1]
    if not (X0 < x < X1 and Y0 < y < Y1):
        continue
    if name.startswith("?") or "demolished" in tags or "//may-not-exist" in tags:
        continue
    head = name.split(",")[0].strip()
    if head.lower() in ("bus stop", "metro station", "train station", "train station?", "train bridge", "train tunnel", "gas station") or "unconfirmed" in tags:
        continue
    if not (set(tags) & {"enterable", "landmark", "#landmark", "hotel", "leisure", "events", "restaurant", "public", "government", "retail"}) and not any(t.startswith("#") for t in tags):
        continue
    if name in seen:
        continue
    seen.add(name)
    places.append([name, round(x), round(y)])
places.sort()
json.dump(places, open(os.path.join(out, "places.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(stops), "stops", len(lines), "lines", len(places), "places")
