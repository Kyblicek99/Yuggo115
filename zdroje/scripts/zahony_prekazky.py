"""Rostliny, které by rostly skrz kládovou lavičku v záhonu 5, poklopy šachet v záhonu 3 nebo v kmeni stromu, posune na nejbližší volné místo v témže záhonu.
Spouští se po zahony.py z adresáře zdroje/, čte a přepisuje ../modely/zahony.json. Počet rostlin se nemění."""
import json, lzma, pickle, numpy as np, shapely
P = pickle.load(lzma.open("house_v3.pkl.xz"))
klady = [shapely.MultiPoint((np.asarray(V, float) / 1000)[:, [0, 2]] + [.295, -.141 - .30]).convex_hull for p, V, F in P if len(p) > 3 and p[3] == "NAUO801"]
kmeny = [shapely.Point(t["x"], t["z"]).buffer(.15) for t in json.load(open("../modely/stromy.json")) if t["zdroj"] == "tvůj model" or "rust" in t] + [shapely.box(x - .22, 9.355, x + .22, 9.795) for x in (.18, 4.65, 8.30)]      # poslední jsou betonové sloupy nástavby (#224)
lampy = [shapely.Point(p).buffer(.11) for p in ((7.86, 16.2), (7.32, 19), (5.86, 21.6), (2.3, 23.6), (1.24, 27), (1.12, 30.4), (1.76, 33.8), (1.46, 38.2))]      # stejné jako v noc.js
kamen = [shapely.Point(3.85, 40.05).buffer(.60)]      # vodní kámen (#237), stejné místo jako v kamen.js
POKLOPY = (2.8, 12.22), (3.58, 11.88), (5.60, 10.225)      # filtr, čerpadlo, kanalizace
poklopy = [shapely.Point(p).buffer(.47) for p in POKLOPY]      # stejná místa jako v destovka.py
K = shapely.union_all([k.buffer(.07) for k in klady] + kmeny + lampy + kamen + poklopy); D = json.load(open("../modely/zahony.json")); n = 0
for b in D["zahony"]:
    B = shapely.union_all([shapely.Polygon([(q[0], q[2]) for q in l]) for l in b["okraj"]]).buffer(-.05)
    if not B.intersects(K): continue
    R = b["rostliny"]; X = np.array([[r[1], r[3]] for r in R]); Y = np.array([r[2] for r in R]); inn = shapely.contains_xy(K, X[:, 0], X[:, 1])
    volno = B.difference(K); x0, z0, x1, z1 = volno.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, .04), np.arange(z0, z1, .04)), -1).reshape(-1, 2); g = g[shapely.contains_xy(volno, g[:, 0], g[:, 1])]
    y0 = Y.copy(); X0 = X.copy()
    for i in np.nonzero(inn)[0]:
        jine = np.delete(X, i, 0); d = np.hypot(*(g[:, None] - jine[None]).transpose(2, 0, 1)).min(1); c = np.hypot(*(g - X0[i]).T) + 2.0 * np.maximum(0, .13 - d)
        j = c.argmin(); X[i] = g[j]; w = 1 / (np.hypot(*(X0 - g[j]).T) + .03) ** 2; w[inn] *= .2; R[i][1] = round(float(g[j][0]), 2); R[i][3] = round(float(g[j][1]), 2); R[i][2] = round(float((w * y0).sum() / w.sum()), 2); n += 1
    print("záhon", b["id"], "posunuto", int(inn.sum()), "nejdál o", round(float(np.hypot(*(X - X0).T).max()), 2), "m; v překážce zbývá", int(shapely.contains_xy(K, X[:, 0], X[:, 1]).sum()))
json.dump(D, open("../modely/zahony.json", "w"), ensure_ascii=False, separators=(",", ":"))

# kapková hadice obejde poklopy šachet obloukem (dá se spustit i opakovaně)
W = json.load(open("../modely/zavlaha.json")); R_ = .30
for h in (h for o in W["okruhy"] for h in o.get("hadice", [])):
    for cx, cz in POKLOPY:
        L, N, zm = h["l"], [h["l"][0]], False
        for a, b in zip(L, L[1:]):
            d = ((b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2) ** .5; n = max(1, int(d / .06)) if shapely.LineString([(a[0], a[2]), (b[0], b[2])]).distance(shapely.Point(cx, cz)) < R_ - .005 else 1
            for i in range(1, n + 1):
                p = [a[k] + (b[k] - a[k]) * i / n for k in range(3)]; r = ((p[0] - cx) ** 2 + (p[2] - cz) ** 2) ** .5
                if r < R_ - .004: p[0] = cx + (p[0] - cx) / r * R_; p[2] = cz + (p[2] - cz) / r * R_; zm = True
                N.append([round(v, 3) for v in p])
        if zm: h["l"] = N; print("hadice", h["j"], "obchází poklop", cx, cz)
json.dump(W, open("../modely/zavlaha.json", "w"), ensure_ascii=False, separators=(",", ":"))
