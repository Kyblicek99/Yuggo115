"""Oslunění zahrady s čerstvě zasazenou břízou himálajskou a třešní (hlášení #139): zdroj byl spočítaný s dospělými stromy.
Rozdíl "bez třešně a břízy" je spočítaný za celou sezónu, na měsíce se dělí podle toho, kolik slunce v nich stromy berou.
Spouští se jednou z adresáře zdroje/ nad modely/oslun_zahrady.json verze 4, výsledek má verzi 5:
M = dnešní stromy a čerstvá výsadba, SCG 0 = navíc bez švestky, 1 = navíc bez ořechu, 2 = bez obou, 3 = nic, na konci 6 měsíců s dospělými stromy."""
import json, base64, struct, numpy as np
F = "../modely/oslun_zahrady.json"; J = json.load(open(F)); assert J["v"] == 4, "už převedeno"
b = base64.b64decode(J["b"]); nx, nz = struct.unpack("<HH", b[:4]); N = nx * nz; h = b[:4 + 3 * N]; D = np.frombuffer(h[-N:], np.uint8)
R = np.stack([np.frombuffer(b[4 + (3 + k) * N:4 + (4 + k) * N], np.uint8) for k in range(17)]).astype(float)
M, NT, g = R[:6], R[7:13], R[13:]; dif = (NT - M).clip(0); m = np.minimum(NT, M + g[3] * 6 * dif / np.maximum(dif.sum(0), 1e-6)); s = m.mean(0)
z = lambda x: np.minimum(x.clip(0), (NT.mean(0) - s).clip(0)); n = [z(g[0] - g[3]), z(g[2] - g[0]), z(g[2] - g[3]), 0 * s]
out = h + b"".join(np.round(x).astype(np.uint8).tobytes() for x in [*m, R[6], *NT, *n, *M])
json.dump(dict(v=5, b=base64.b64encode(out).decode()), open(F, "w"))
for c, t in ((0, "trávník"), (2, "záhony")):
    k = D == c; a = lambda x: [round(float(((x[k] >= lo) & (x[k] < hi)).sum() * .04)) for lo, hi in ((60, 999), (40 if c == 0 else 30, 60), (-1, 40 if c == 0 else 30))]
    print(t, "průměr teď", round(s[k].mean() / 10, 1), "dospělé", round(M.mean(0)[k].mean() / 10, 1), "plochy teď", a(s), "dospělé", a(M.mean(0)), "zisk bez švestky/ořechu h*m2", [round(float(x[k].sum() / 10 * .04)) for x in n[:2]])
