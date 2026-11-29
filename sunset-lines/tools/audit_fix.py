"""Audit fix for Sunset Lines network.json (2026-11-29).
- Rail stations: in-game names and coordinates from GTA6 GPS (train-stations list).
- Rail lines: in-game line names (Mule City Line, Central Line, Mule Airport Line, Amloco Railway).
- Adds SND Data Center (missing station).
- Bus stops of the estimated network take the name of the nearest in-game stop that shares a line.
- Recomputes segment times from the corrected coordinates.
usage: python3 -I audit_fix.py <network.json>
"""
import json, sys, math

p = sys.argv[1]
net = json.load(open(p, encoding="utf-8"))
S = {s["id"]: s for s in net["stops"]}

RAIL = {  # id: (in-game name, x, y or None to keep, src)
    "vcia_train": ("Vice City Central", -1549, -181, "gta6gps"),
    "vcia_metro": ("Vice City Airport Central", -1589, -171, "gta6gps"),
    "vcia_mover": ("Vice City Airport Central (Mover)", -1584, -266, "gta6gps"),
    "vcia_term": ("VCIA Terminal", None, None, "gtadb"),
    "airport_village": ("Vice City Airport Village", None, None, "gtadb"),
    "civic_center": ("Vice City Civic Center", None, None, "est"),
    "dt_metro": ("Courthouse", None, None, "est-name"),
    "dt_north": ("Vice Civic Center", None, None, "est-name"),
    "courthouse": ("Downtown", -873, -397, "gta6gps"),
    "mover_dt": ("Downtown North", -531, 0, "gta6gps"),
    "crosstown_m": ("Crosstown", -655, 997, "gta6gps"),
    "mover_xt": ("Crosstown (Metromover)", None, None, "gtadb"),
    "fleeca": ("Fleeca Field", -1535, 1187, "gta6gps"),
    "tequesta_m": ("Tequesta North", None, None, "gtadb"),
    "tequesta_st": ("Tequesta", -913, -1224, "gta6gps"),
    "peacock_m": ("Peacock Bay", -1272, -1494, "gta6gps"),
    "arts": ("Vice City Arts Center", -575, 754, "gta6gps"),
    "amloco": ("Vice-Dale County", -2400, 1485, "gta6gps"),
    "belville_t": ("Belville", -373, 3028, "gta6gps"),
    "waning_t": ("Waning Sands", -3, 3967, "gta6gps"),
    "millport_t": ("Millport", -750, 6199, "gta6gps"),
    "ambrosia_t": ("Ambrosia", -2276, 3738, "gta6gps"),
    "redhill_t": ("Redhill", -3861, 7273, "gta6gps"),
    "grayson_t": ("Grayson", -5508, 6783, "gta6gps"),
    "draper_t": ("Draper Island", None, None, "gtadb"),
    "gellhorn_t": ("Port Gellhorn", -6591, 3601, "gta6gps"),
    "capri_t": ("Capri", -6542, 547, "gta6gps"),
}
for sid, (name, x, y, src) in RAIL.items():
    s = S[sid]; s["name"] = name; s["src"] = src
    if x is not None:
        s["x"], s["y"] = x, y
S["courthouse"]["area"] = "Downtown"; S["tequesta_st"]["area"] = "Tequesta"
net["stops"].append(dict(id="snd_t", name="SND Data Center", area="Mariana County", x=-4364, y=-1912, src="gta6gps"))
S["snd_t"] = net["stops"][-1]

L = {l["id"]: l for l in net["lines"]}
RENAME = {"M1": ("MCL", "Mule City Line · Fleeca Field ↔ Peacock Bay"),
          "M2": ("CL", "Central Line · Vice City Airport Central ↔ Downtown"),
          "AX": ("MAL", "Mule Airport Line · VCIA"),
          "MV": ("MV", "Metromover · boucle Downtown"),
          "T1": ("T1", "Train régional · Vice City Central ↔ Millport"),
          "T2": ("AR", "Amloco Railway · Vice City Central ↔ Capri")}
for lid, (short, name) in RENAME.items():
    L[lid]["short"], L[lid]["name"] = short, name
net["lines"].append(dict(id="T3", mode="train", short="T3", name="Train du sud · Vice City Central ↔ Capri via SND Data Center",
                         color="#E0AAFF", headway=30, stops=["vcia_train", "snd_t", "capri_t"], times=[], loop=False))

# bus stops: take the nearest in-game stop name sharing a line
serves = {sid: set() for sid in S}
for l in net["lines"]:
    for sid in l["stops"]:
        serves[sid].add(l["id"])
games = net.get("gamestops", [])
used = set(); renamed = kept = 0
for s in net["stops"]:
    if not s["id"].startswith("b_"):
        continue
    cands = sorted(((math.hypot(g[2] - s["x"], g[3] - s["y"]), g) for g in games if set(g[4]) & serves[s["id"]]), key=lambda t: t[0])
    pick = next((g for d, g in cands if d < 700 and g[0] not in used), None)
    if pick:
        s["est_name"] = s["name"]; s["name"] = pick[0]; s["area"] = pick[1]; used.add(pick[0]); renamed += 1
    else:
        kept += 1

SPEED = {"bus": 9.0, "metro": 16.0, "mover": 8.0, "train": 24.0}
WIND = {"bus": 1.35, "metro": 1.15, "mover": 1.2, "train": 1.2}
DWELL = {"bus": 20, "metro": 30, "mover": 20, "train": 45}
for l in net["lines"]:
    m = l["mode"]
    l["times"] = [round(math.hypot(S[a]["x"] - S[b]["x"], S[a]["y"] - S[b]["y"]) * WIND[m] / SPEED[m] + DWELL[m])
                  for a, b in zip(l["stops"], l["stops"][1:])]
net["note"] = ("Noms et coordonnées des gares/stations d'après GTA6 GPS et gtadb.org (CC BY 4.0) ; noms des lignes de bus, "
               "terminus et arrêts du jeu d'après GTA6 GPS et gta6map.io. Ordre des arrêts, tracés et temps estimés.")
json.dump(net, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("bus stops renamed:", renamed, "kept (no game stop nearby):", kept)
for s in net["stops"]:
    if s["id"].startswith("b_"):
        print(f'{s.get("est_name", s["name"]):28s} -> {s["name"]}')
