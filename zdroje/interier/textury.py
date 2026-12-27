"""Textury interiéru. Všechny se počítají tady, žádná není z fotografie ani z vizualizace. Každá se opakuje po rozměru v metrech uvedeném v MERITKO."""
import io, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
MERITKO = dict(beton=1.0, teraco_t=.6, rohoz=.12, parkety=1.2 * 2 ** .5, sklep=1.2, obklad_s=1.2, zelene=.75, kremove=.75, stul=1.2, travertin=1.6, dub=1.2, koberec=.5, terazo=.8, osb=.8, dub_s=1.2, obrazy=1)
def sum_(n, f, sd, ax=(1, 1)):                                        # dlaždicový šum, f = počet vln na šířku
    r = np.random.default_rng(sd); q = np.fft.fftfreq(n) * n; k = np.hypot(q[:, None] / ax[0], q[None] / ax[1]); a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-((k - f) / (f * .45)) ** 2)).real; return a / a.std()
def frak(n, sd, f0=2, okt=6, p=.55, ax=(1, 1)): return sum(sum_(n, f0 * 2 ** i, sd + i, ax) * p ** i for i in range(okt)) / 1.6
def warp(a, dx, dy): n = len(a); y, x = np.mgrid[0:n, 0:n].astype(float); return map_coordinates(a, [y + dy, x + dx], order=1, mode='wrap')
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return np.array(a) * (1 - t) + np.array(b) * t
def obr(a, q=86):
    b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(b, 'JPEG', quality=q, subsampling=1); return Image.open(b)
def teraco(n, m, pocet, spara, barvy, vahy, sd, mezera):               # leštěné teraco: ostrohranná kamenná drť různé velikosti v cementové spáře
    from scipy.spatial import cKDTree
    r = np.random.default_rng(sd); k = int(pocet * m * m); p = r.random((k, 2)) * n; q = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); q = np.concatenate([q[:k * 0], q]); keep = ((q > -n * .06) & (q < n * 1.06)).all(1); ix = np.tile(np.arange(k), 9)[keep]; q = q[keep]
    y, x = np.mgrid[0:n, 0:n]; g = np.stack([y + sum_(n, 60, sd + 1) * .5, x + sum_(n, 60, sd + 2) * .5], -1).reshape(-1, 2); d, i = cKDTree(q).query(g, k=3, workers=-1); t = ix[i[:, 0]]; mm = n / m / 1000
    e = np.full(len(g), 1e9)
    for c in (1, 2): v = q[i[:, c]] - q[i[:, 0]]; L = np.linalg.norm(v, axis=1); e = np.minimum(e, np.abs(((q[i[:, c]] + q[i[:, 0]]) / 2 - g) * v).sum(1) / L)   # vzdálenost od hrany zrna
    zm = (r.random(k) ** 1.6 * mezera + .25) * mm; C = np.array(barvy)[r.choice(len(barvy), k, p=np.array(vahy) / sum(vahy))] * r.uniform(.90, 1.08, (k, 1)); zila = 1 + .045 * frak(n, sd + 3, 24, 4).reshape(-1)[:, None]; s = np.clip((e - zm[t]) / (.45 * mm) + .5, 0, 1)[:, None]
    o = np.array(spara) * (1 + .05 * frak(n, sd + 9, 30, 3).reshape(-1)[:, None]) * (1 - s) + C[t] * zila * s; return obr(o.reshape(n, n, 3), 88)
def beton(): return teraco(1280, 1.0, 16000, [.565, .555, .525], [[.80, .785, .745], [.70, .68, .63], [.57, .56, .54], [.36, .36, .355], [.17, .17, .175], [.66, .56, .42], [.55, .40, .32]], [26, 24, 20, 12, 7, 8, 3], 17, 2.6)
def teraco_t(): return teraco(768, .6, 17000, [.085, .087, .09], [[.12, .12, .125], [.20, .20, .205], [.34, .34, .335], [.74, .73, .70]], [46, 30, 16, 8], 27, 2.2)
def rohoz(n=128):
    y, x = np.mgrid[0:n, 0:n] / n; d = np.full((n, n), 9.); 
    for cx, cy in [(i / 3 + (j % 2) / 6, j / 4) for i in range(-1, 5) for j in range(-1, 6)]: d = np.minimum(d, np.hypot((x - cx), (y - cy)))
    a = np.where(d < .115, .012, .045) + np.exp(-((d - .125) / .012) ** 2) * .05; return obr(np.repeat(a[..., None], 3, 2), 90)
def prkno(u, v, sd, per=0., st=.045, sir=.0052, zv=1.):               # řez kmenem: letokruhy jsou soustředné kolem dřeně v proměnlivé hloubce, z toho plyne fládr; u napříč, v podél (metry)
    r = np.random.default_rng(sd); f = r.random(12) * 6.28; P = per or 1.7; w = lambda k, i: np.sin(v * 2 * np.pi * k / P + f[i]); c = r.uniform(-.045, .045); h = st * (1 + .42 * w(1, 0) + .26 * w(2, 1) + .12 * w(3, 2)) + .0011 * np.sin(u * 62 + f[3] + 2 * w(2, 4)) + .0005 * np.sin(u * 131 + f[5] + 3 * w(3, 6))
    q = np.hypot(u - c + .003 * w(1, 7) + .0014 * w(4, 8), h) / sir * zv; q = q + .30 * np.sin(q * .73 + f[9]) + .2 * np.sin(q * .31 + f[10]); a = q - np.floor(q); return np.clip(a ** 2.6 - np.clip((a - .93) / .07, 0, 1) * .75, 0, 1) - .24
def poly_(n, sd, a=26, b=.7): p = gaussian_filter(np.random.default_rng(sd).normal(size=(n, n)), (a, b), mode='wrap'); return p / p.std()      # jemné póry podél dřeva
def rybina(n=1536):                                                   # dub, rybina: vlysy 10 x 60 cm s rovnými čely pod 45 stupni
    M = 1.2 * 2 ** .5; w = .1; N = 6; y, x = np.mgrid[0:n, 0:n] / n * M; a, b = (x + y) / 2 ** .5 / w, (y - x) / 2 ** .5 / w; i, j = np.floor(a).astype(int), np.floor(b).astype(int); k = (i - j) % (2 * N); vod = k < N
    u = np.where(vod, b - j, a - i) - .5; v = np.where(vod, a - i + k, b - j + 2 * N - 1 - k); r1, r2 = np.where(vod, i - k, i), np.where(vod, j, j - (2 * N - 1 - k))       # počátek vlysu
    # stejné vlysy se po rozměru textury opakují: posun (12, 12) podél y a (12, -12) podél x
    s, t = (r1 + r2), (r1 - r2); s2 = s % 24; t2 = t % 24; kl = np.where(vod, 0, 1) + 2 * (s2 + 24 * t2); U, ix = np.unique(kl, return_inverse=True); ix = ix.reshape(n, n); o = np.zeros((n, n, 3)); r = np.random.default_rng(41); por = {True: 0, False: 1}
    for q in range(len(U)):
        m = ix == q; c = r.random(); ton = mix([.735, .610, .445], [.835, .720, .555], np.array([c ** .8]))[0] * (np.array([.92, .895, .85]) if r.random() < .13 else 1); g = prkno(u[m] * w, v[m] * w + r.random() * 9, 100 + q, st=r.uniform(.022, .075), sir=r.uniform(.0045, .0075)); rz = np.random.default_rng(700 + q); p = gaussian_filter1d(rz.normal(size=(90, 700)), 9, axis=1); p /= p.std(); po = p[np.clip(((u[m] + .5) * 89).astype(int), 0, 89), np.clip((v[m] / N * 699).astype(int), 0, 699)]
        o[m] = ton * (1 - g[:, None] * np.array([.075, .095, .125]) - po[:, None] * np.array([.012, .014, .017]))
    e = np.minimum(np.minimum(u + .5, .5 - u), np.minimum(v, N - v)) * w; return obr(o * (1 - .30 * np.exp(-(e / .0011) ** 2))[..., None], 88)
def fosny(n, M, sirky, barvy, sd, kont, tmave=0.):                      # spárovka z průběžných lamel, kresba podél y se po M metrech opakuje
    y, x = np.mgrid[0:n, 0:n] / n * M; h = np.cumsum([0, *sirky]); h = h / h[-1] * M; i = np.clip(np.searchsorted(h, x[0], side='right') - 1, 0, len(sirky) - 1); o = np.zeros((n, n, 3)); r = np.random.default_rng(sd); po = poly_(n, sd + 5) ; pt = np.clip(poly_(n, sd + 6, 60, 1.6) - 1.7, 0, 2)
    for k in range(len(sirky)):
        m = i == k; u = x[:, m] - (h[k] + h[k + 1]) / 2; g = prkno(u, y[:, m], sd * 10 + k, M, r.uniform(.02, .085), r.uniform(.0045, .008)); t = mix(*barvy, np.array([r.random()]))[0]; s = (r.random(), r.random())
        o[:, m] = t * (1 - g[..., None] * np.array(kont) - po[:, m][..., None] * np.array(kont) * .16 - (tmave * pt[:, m])[..., None] * np.array([.30, .36, .40]) + .018 * np.sin(y[:, m] / M * 2 * np.pi + s[0] * 6)[..., None])
    return obr(o, 88)
def dub(): return fosny(1024, 1.2, [13, 9, 16, 11, 14, 8, 15, 12, 10, 14], ([.745, .585, .400], [.825, .670, .480]), 8, [.10, .135, .18])           # světlý dub na parapety, dveře a obklady
def stul(): return fosny(1024, 1.2, [17, 11, 21, 14, 19, 13, 16, 11], ([.645, .452, .285], [.755, .548, .350]), 9, [.17, .21, .25], .55)            # teplejší dřevo s výraznou kresbou na stoly a pracovní desky
def sklep(n=1024):                                                    # dlaždice s dekorem dubu 15 x 60 cm napříč domem, čtyři řady s posunem 1/2, 1/6 a 1/3, tmavá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; j = np.floor(y / .15).astype(int); of = np.array([0, 2 / 3, 5 / 6, 1 / 3])[j % 4] * .6; xx = (x + of) % 1.2; i = np.floor(xx / .6).astype(int); lx, ly = xx % .6, y % .15; r = np.random.default_rng(12); o = np.zeros((n, n, 3)); po = poly_(n, 14).T
    for a in range(8):
        for b in range(2):
            m = (j == a) & (i == b); t = mix([.500, .435, .335], [.585, .512, .402], np.array([r.random()]))[0]; g = prkno(ly[m] - .075, lx[m] + r.random() * 9, 300 + a * 2 + b, st=r.uniform(.03, .09), sir=r.uniform(.006, .010)); o[m] = t * (1 - g[:, None] * np.array([.15, .165, .18]) - .022 * po[m][:, None])
    e = np.minimum(np.minimum(lx, .6 - lx), np.minimum(ly, .15 - ly)); o[e < .0016] = [.075, .068, .06]; return obr(o, 88)
def obklad_s(n=768):                                                  # šedé dlaždice 60 x 30 na střih, jemné světlé zrnění, světlá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; j = np.floor(y / .3).astype(int); i = np.floor(x / .6).astype(int); t = np.random.default_rng(3).random((4, 2))[j, i]; z = np.clip(frak(n, 77, 90, 3, .8) - 1.1, 0, 2) * np.clip(.6 + frak(n, 78, 3, 3), 0, 2); a = .405 + .025 * (t - .5) + .010 * frak(n, 90, 3, 4) + .011 * frak(n, 93, 40, 4, .8) + .05 * z; o = np.stack([a * .985, a, a * 1.002], -1)
    o[(np.minimum(x % .6, .6 - x % .6) < .0013) | (np.minimum(y % .3, .3 - y % .3) < .0013)] = .60; return obr(o)
def zellige(nx, ny, barvy, vahy, sp, sd, tecky, n=768):                # svislé glazované obkladačky na střih, 75 cm = nx x ny kusů; každá jiný tón, mraky v glazuře, tmavší okraje. Vrací i zvlnění glazury
    M = .75; y, x = np.mgrid[0:n, 0:n] / n; i, j = np.floor(x * nx).astype(int), np.floor(y * ny).astype(int); r = np.random.default_rng(sd); T = (nx, ny); C = np.array(barvy)[r.choice(len(barvy), T, p=np.array(vahy) / sum(vahy))]; D = np.array(barvy)[r.choice(len(barvy), T)]; px, py = r.integers(0, n, (2, *T)); yy, xx = (np.arange(n)[:, None] + py[i, j]) % n, (np.arange(n)[None] + px[i, j]) % n
    F = lambda q: q[yy, xx]; mr = F(frak(n, sd, 5, 5, .62)); mr2 = F(frak(n, sd + 20, 9, 5, .7)); jem = F(frak(n, sd + 40, 60, 3, .8)); u, v = x * nx % 1, y * ny % 1; e = np.minimum(np.minimum(u, 1 - u) * M / nx, np.minimum(v, 1 - v) * M / ny)
    o = mix(C[i, j], D[i, j], np.clip(.18 + .20 * mr + (v - .5) * r.uniform(-.7, .7, T)[i, j], 0, .75)) * (1 + .045 * mr2 + .018 * jem)[..., None]; o *= (1 - (.10 + .16 * r.random(T)[i, j]) * np.exp(-e / .0045) * np.clip(.8 + .5 * mr2, 0, 1.6))[..., None]
    if tecky: o *= (1 - .38 * np.clip(F(sum_(n, 95, sd + 60)) - 2.7, 0, 1) * r.random(T)[i, j])[..., None]
    o[e < .0009] = sp; hl = .55 * F(frak(n, sd + 80, 3, 3, .45)) + r.uniform(-1, 1, T)[i, j] * (u - .5) * 1.6 + r.uniform(-1, 1, T)[i, j] * (v - .5) * 1.6 - 2.2 * np.exp(-(np.maximum(e - .0009, 0) / .0022)) - 1.5 * (e < .0009); hl = gaussian_filter(hl, .8, mode='wrap'); k = n / M / 1000 * .42; gx, gy = (np.roll(hl, -1, 1) - np.roll(hl, 1, 1)) * k / 2, (np.roll(hl, -1, 0) - np.roll(hl, 1, 0)) * k / 2
    N = np.stack([-gx, gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return obr(o, 89), obr(N * .5 + .5, 90)
ZEL = lambda _c=[]: _c[0] if _c else _c.append(zellige(12, 3, [[.560, .580, .470], [.480, .500, .385], [.620, .625, .520], [.395, .400, .305], [.585, .540, .425], [.330, .310, .230], [.500, .545, .475]], [24, 22, 20, 10, 10, 6, 8], [.80, .79, .73], 7, 1)) or _c[0]
KRE = lambda _c=[]: _c[0] if _c else _c.append(zellige(10, 3, [[.830, .765, .650], [.875, .825, .725], [.780, .700, .570], [.905, .870, .790], [.735, .645, .510]], [28, 26, 22, 14, 10], [.70, .68, .62], 17, 0)) or _c[0]
def travertin(n=1024):
    w = frak(n, 3, 1.5, 4) * 26; a = warp(frak(n, 31, 3, 6, .6, (4.5, 1)), w * .3, w); b = warp(frak(n, 51, 14, 4, .6, (3, 1)), w * .3, w); o = mix([.735, .675, .585], [.83, .775, .69], .5 + .24 * a); o = mix(o, [.64, .56, .46], (b - 1.6) * .6); return obr(o + frak(n, 71, 60, 2)[..., None] * .008)
def koberec(n=256):
    y, x = np.mgrid[0:n, 0:n] / n; a = .5 + .5 * np.sin(x * 2 * np.pi * 40) * np.sin(y * 2 * np.pi * 20 + np.pi * np.floor(x * 40)); r = np.random.default_rng(4).normal(size=(n, n)); o = np.array([.70, .63, .53]) * (.80 + .2 * a + .05 * gaussian_filter(r, .8, mode='wrap') * 2)[..., None]; return obr(o)
def terazo(n=512):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(6); p = r.random((1500, 2)) * n; q = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(q).query(np.stack([x, y], -1).reshape(-1, 2), k=2); i0 = i[:, 0] % 1500; R = r.random(1500) ** 3 * 6 + 1.2; C = np.array([[.80, .77, .71], [.55, .52, .47], [.68, .60, .50], [.90, .88, .84]])[r.integers(0, 4, 1500)]
    o = np.tile([.70, .675, .63], (n * n, 1)); k = (d[:, 0] < R[i0]) & (d[:, 1] - d[:, 0] > 1); o[k] = C[i0[k]]; return obr(o.reshape(n, n, 3))
def osb(n=512):
    r = np.random.default_rng(9); o = np.tile([.60, .45, .28], (n, n, 1)); y, x = np.mgrid[0:n, 0:n]
    for _ in range(900):
        cx, cy = r.random(2) * n; a = r.random() * np.pi; l, w = r.uniform(14, 34), r.uniform(4, 10); dx = (x - cx + n / 2) % n - n / 2; dy = (y - cy + n / 2) % n - n / 2; o[(np.abs(dx * np.cos(a) + dy * np.sin(a)) < l) & (np.abs(-dx * np.sin(a) + dy * np.cos(a)) < w)] = np.array([.66, .51, .33]) * r.uniform(.78, 1.14)
    return obr(o)
def dub_s(): return obr(np.asarray(dub().convert('RGB')) / 255. * [.80, .80, .81])
def obrazy(n=256):                                                    # osm vlastních drobných grafik: oblé tvary, listy, stromy, balon
    o = np.ones((n, 8 * n, 3)) * [.93, .905, .86]; y, x = np.mgrid[0:n, 0:n] / n; c = np.array([[.42, .43, .33], [.72, .60, .46], [.30, .31, .28], [.62, .50, .40], [.80, .72, .60]])
    def el(a, cx, cy, rx, ry, b, t=0): u = (x - cx) * np.cos(t) + (y - cy) * np.sin(t); v = -(x - cx) * np.sin(t) + (y - cy) * np.cos(t); a[(u / rx) ** 2 + (v / ry) ** 2 < 1] = b
    r = np.random.default_rng(2)
    for k in range(8):
        a = o[:, k * n:(k + 1) * n]
        if k < 2: el(a, .4, .62, .34, .27, c[(1, 3)[k]], .5); el(a, .62, .36, .24, .26, c[(4, 0)[k]], -.4); el(a, .5, .5, .10, .33, c[2], .3 - k)
        elif k in (2, 7):
            for i in range(9): t = i / 9; el(a, .5 + (.12 if i % 2 else -.12) * (1.1 - t), .85 - t * .68, .13 * (1.1 - t * .6), .035, c[0] * (.85 + .3 * r.random()), (-.6 if i % 2 else .6))
            a[(np.abs(x - .5) < .006) & (y > .14) & (y < .95)] = c[2]
        elif k == 5: el(a, .5, .38, .27, .29, c[3]); el(a, .5, .38, .13, .29, c[4]); a[(np.abs(x - .5) < .05) & (y > .78) & (y < .86)] = c[2]; a[(np.abs(np.abs(x - .5) - (.05 + (.80 - y) * .7)) < .004) & (y > .62) & (y < .80)] = c[2]
        else:
            a[y > .80] = c[4] * .95
            for _ in range(240): q, w = r.normal(size=2); el(a, .5 + .13 * q, .40 + .13 * w, .03, .022, c[(0, 2, 1)[r.integers(0, 3)]] * r.uniform(.8, 1.25), r.random() * 3)
            a[(np.abs(x - .5) < .014) & (y > .45) & (y < .82)] = c[2]
    return obr(o, 90)
VSE = dict(int_terazo=(terazo, 'terazo'), int_osb=(osb, 'osb'), int_dub_s=(dub_s, 'dub_s'), int_obraz=(obrazy, 'obrazy'), int_beton=(beton, 'beton'), int_beton_s=(beton, 'beton'), int_teraco_t=(teraco_t, 'teraco_t'), int_rohoz=(rohoz, 'rohoz'), int_podlaha=(rybina, 'parkety'), int_dub=(dub, 'dub'), int_drevo=(dub, 'dub'), int_dlazba=(sklep, 'sklep'), int_obklad_s=(obklad_s, 'obklad_s'),
    int_zelene=(lambda: ZEL()[0], 'zelene'), int_kremove=(lambda: KRE()[0], 'kremove'), int_stul=(stul, 'stul'), int_travertin=(travertin, 'travertin'), int_koberec=(koberec, 'koberec'))
def tex(k, _c={}):
    f, m = VSE[k]
    if m not in _c: _c[m] = f()
    return _c[m]
NORM = dict(int_zelene=lambda: ZEL()[1], int_kremove=lambda: KRE()[1])            # zvlnění glazury
def prumer(k): a = np.asarray(tex(k).convert('RGB')).reshape(-1, 3) / 255.; return (a ** 2.2).mean(0)
if __name__ == '__main__':
    W = Image.new('RGB', (5 * 400, 3 * 400)); done = []
    for k, (f, m) in VSE.items():
        if m in done: continue
        i = len(done); done.append(m); t = tex(k); s = max(.06, MERITKO[m]); W.paste(t.convert('RGB').resize((396, 396), Image.LANCZOS), (i % 5 * 400, i // 5 * 400))
    W.save('../clean/tex.png')
