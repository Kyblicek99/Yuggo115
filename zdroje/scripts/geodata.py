"""Zmenší stažená otevřená data (Brno, ČÚZK) na to, co model potřebuje, a uloží je do geodata/.
použití: python3 scripts/geodata.py SLOŽKA_SE_STAŽENÝMI_JSON_A_TIF"""
import json, sys, numpy as np
from PIL import Image
G = sys.argv[1] + "/"; O = "geodata/"
KEEP = {"parcely": ["druhpozemkukod", "zpusobyvyuzitipozemku", "cisloparcely"], "stavebni_objekty_opendata": ["stavobj_kod", "vyuz_nazev"], "objekty": ["kod"],
        "plochy_zelene": ["druh_bio_kod"], "pasport_zelene_tech_prvky": ["druh_bio_kod"], "stromy_kere": ["druh_bio_kod", "nazev", "nazev_cz"], "chodniky": [],
        "useky_placeneho_stani": [], "z_ulice": ["typulice_p", "nazev"], "z_tram": [], "mobiliar_nabytek_a_vybaveni": ["typ_tid"], "mobiliar_hriste": ["popis"],
        "odpadkove_kose": ["konstrukce_odpadkove_kose"], "kontejnery_separovany": ["komodita_odpad_separovany", "objem"]}
def rnd(g):
    if isinstance(g, list): return [round(x, 2) if isinstance(x, float) else rnd(x) for x in g]
    return g
out = {}
for n, ks in KEEP.items():
    L = []
    for f in json.load(open(G + n + ".json"))["features"]:
        g = f.get("geometry") or {}
        q = {"rings": g["rings"]} if "rings" in g else {"paths": g["paths"]} if "paths" in g else {"pt": (g.get("points") or [[g.get("x"), g.get("y")]])[0]}
        L.append(dict({k: rnd(v) for k, v in q.items()}, **{k: f["attributes"].get(k) for k in ks}))
    out[n] = L
json.dump(out, open(O + "vektory.json", "w"), ensure_ascii=False, separators=(",", ":"))
def mos(n):
    A = np.zeros((2640, 2640), np.float32)
    for k in (0, 1):
        for l in (0, 1): A[(1 - l) * 1320:(1 - l) * 1320 + 1320, k * 1320:k * 1320 + 1320] = np.array(Image.open(G + f"{n}_{k}{l}.tif"))
    return A
# centimetres above 200 m, delta coded along rows (much smaller file)
for n in ("dmt", "dmp"):
    q = np.round((mos(n) - 200) * 100).astype(np.int16); q[:, 1:] = q[:, 1:] - q[:, :-1]
    np.savez_compressed(O + n + "_025.npz", d=q)
