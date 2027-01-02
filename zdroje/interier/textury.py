"""Textury interiéru. Kresba dřeva, kamene, omítky, desek a látek je z fotografií povrchů Poly Haven (CC0, viz ../scripts/foto.py), skladba, spáry a barvy se počítají tady. Nic není z fotek domu ani z vizualizací. Každá se opakuje po rozměru v metrech uvedeném v MERITKO."""
import io, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts')); import foto as FO
def _kresba(n, r='2k', b=.6, s=1., h=None, otoc=False, v=None, _c={}):    # fotografie jako poměr k průměru v sRGB, první osa je podél vláken (dolů)
    k = (n, r, b, s, h, otoc, v)
    if k not in _c: d = FO.kresba(FO.obraz(n, r=r, otoc=otoc, vyrez=v), b, 1., h); d = FO.srgb(np.clip(d * .4, 0, 1)); _c[k] = (d / d.mean((0, 1))) ** s
    return _c[k]
def vzorek(d, u, v): return np.stack([map_coordinates(d[..., k], [(v % 1) * d.shape[0], (u % 1) * d.shape[1]], order=1, mode='grid-wrap') for k in range(3)], -1)      # u napříč, v podél, v podílech fotografie
def drevo(u, v, sd, M=1., f='oak_veneer_05', ot=True, s=1., per=0.):  # prkno z dýhy: u, v v metrech, každé jinde ve fotografii; per = délka, po které se má kresba opakovat
    r = np.random.default_rng(sd); z = -1 if r.random() < .5 else 1; return vzorek(_kresba(f, otoc=ot, s=s, h=.12), z * u / M + r.random(), v / (per or M) + r.random())
MERITKO = dict(tablet=1., kvh=1.2, beton=1.0, teraco_t=.6, rohoz=.12, parkety=1.2 * 2 ** .5, parkety_s=1.2, sklep=1.2, obklad_s=1.2, zelene=.75, kremove=.75, stul=1.2, travertin=1.6, stuk=1.8, dub=1.2, koberec=.5, vzor=1, koberec_p=.8, terazo=.8, obklad_v=2.0, dlazba_v=2.4, osb=.8, dub_s=1.2, obrazy=1, mahagon=1.2)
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
        m = ix == q; c = r.random(); ton = mix([.735, .610, .445], [.835, .720, .555], np.array([c ** .8]))[0] * (np.array([.92, .895, .85]) if r.random() < .13 else 1); o[m] = ton * drevo(u[m] * w, v[m] * w, 100 + q, s=1.1, f=('oak_veneer_05', 'silver_oak_veneer_01')[q % 2])
    e = np.minimum(np.minimum(u + .5, .5 - u), np.minimum(v, N - v)) * w; return obr(o * (1 - .30 * np.exp(-(e / .0011) ** 2))[..., None], 88)
def fosny(n, M, sirky, barvy, sd, sila=1., f='oak_veneer_05'):                      # spárovka z průběžných lamel, kresba podél y se po M metrech opakuje
    y, x = np.mgrid[0:n, 0:n] / n * M; h = np.cumsum([0, *sirky]); h = h / h[-1] * M; i = np.clip(np.searchsorted(h, x[0], side='right') - 1, 0, len(sirky) - 1); o = np.zeros((n, n, 3)); r = np.random.default_rng(sd)
    for k in range(len(sirky)):
        m = i == k; u = x[:, m] - (h[k] + h[k + 1]) / 2; g = drevo(u, y[:, m], sd * 10 + k, s=sila, per=M, f=f); t = mix(*barvy, np.array([r.random()]))[0]; s = (r.random(), r.random())
        o[:, m] = t * g * (1 + .018 * np.sin(y[:, m] / M * 2 * np.pi + s[0] * 6)[..., None])
    return obr(o, 88)
def vinyl(n=1024):                                                    # stejný vinyl jako rybina na podlaze, lamely 10 cm široké v celku přes šířku stupně (#360)
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; i = np.floor(x / .1).astype(int); o = np.zeros((n, n, 3)); r = np.random.default_rng(43)
    for q in range(12): m = i == q; ton = mix([.735, .610, .445], [.835, .720, .555], np.array([r.random() ** .8]))[0] * (np.array([.92, .895, .85]) if r.random() < .13 else 1); o[m] = ton * drevo(x[m] - (q + .5) * .1, y[m], 100 + q * 7, s=1.1, per=1.2, f=('oak_veneer_05', 'silver_oak_veneer_01')[q % 2])
    e = np.minimum(x - i * .1, (i + 1) * .1 - x); return obr(o * (1 - .30 * np.exp(-(e / .0011) ** 2))[..., None], 88)
def dub(): return fosny(1024, 1.2, [13, 9, 16, 11, 14, 8, 15, 12, 10, 14], ([.770, .635, .470], [.840, .712, .550]), 8, 1.1)           # světlý dub na parapety, dveře a obklady
def stul(n=1024): y, x = np.mgrid[0:n, 0:n] / n; return obr(np.array([.738, .562, .378]) * vzorek(_kresba('oak_wood_planks', b=.75, s=.9, h=.3, otoc=True), x, y), 88)            # teplejší spárovka s výraznou kresbou na stoly a pracovní desky, fotografie má stejných 1,2 m
def mahagon(n=768): y, x = np.mgrid[0:n, 0:n] / n; return obr(np.array([.35, .212, .165]) * vzorek(_kresba('oak_veneer_05', otoc=True, s=1.5, h=.12), x, y), 86)            # tmavě mořená dýha toaletního stolku
def sklep(n=1024):                                                    # dlaždice s dekorem dubu 15 x 60 cm napříč domem, čtyři řady s posunem 1/2, 1/6 a 1/3, tmavá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; j = np.floor(y / .15).astype(int); of = np.array([0, 2 / 3, 5 / 6, 1 / 3])[j % 4] * .6; xx = (x + of) % 1.2; i = np.floor(xx / .6).astype(int); lx, ly = xx % .6, y % .15; r = np.random.default_rng(12); o = np.zeros((n, n, 3))
    for a in range(8):
        for b in range(2):
            m = (j == a) & (i == b); t = mix([.500, .435, .335], [.585, .512, .402], np.array([r.random()]))[0]; o[m] = t * drevo(ly[m] - .075, lx[m], 300 + a * 2 + b, s=1.5)
    e = np.minimum(np.minimum(lx, .6 - lx), np.minimum(ly, .15 - ly)); o[e < .0016] = [.075, .068, .06]; return obr(o, 88)
def obklad_s(n=768):                                                  # šedé dlaždice 60 x 30 na střih, jemné světlé zrnění, světlá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; j = np.floor(y / .3).astype(int); i = np.floor(x / .6).astype(int); t = np.random.default_rng(3).random((4, 2))[j, i]; z = np.clip(frak(n, 77, 90, 3, .8) - 1.1, 0, 2) * np.clip(.6 + frak(n, 78, 3, 3), 0, 2); a = .405 + .025 * (t - .5) + .010 * frak(n, 90, 3, 4) + .011 * frak(n, 93, 40, 4, .8) + .05 * z; o = np.stack([a * .985, a, a * 1.002], -1); k = _kresba('granular_concrete', b=.2, s=.55, h=.1); ij = np.random.default_rng(13).random((4, 2, 2))[j, i]; o = (.405 + .02 * (t - .5))[..., None] * np.array([.985, 1, 1.002]) * vzorek(k, x / 1.2 + ij[..., 0], y / 1.2 + ij[..., 1])
    o[(np.minimum(x % .6, .6 - x % .6) < .0013) | (np.minimum(y % .3, .3 - y % .3) < .0013)] = .60; return obr(o)
def zellige(nx, ny, barvy, vahy, sp, sd, tecky, n=768):                # svislé glazované obkladačky na střih, 75 cm = nx x ny kusů; každá jiný tón, mraky v glazuře, tmavší okraje. Vrací i zvlnění glazury
    M = .75; y, x = np.mgrid[0:n, 0:n] / n; i, j = np.floor(x * nx).astype(int), np.floor(y * ny).astype(int); r = np.random.default_rng(sd); T = (nx, ny); C = np.array(barvy)[r.choice(len(barvy), T, p=np.array(vahy) / sum(vahy))]; D = np.array(barvy)[r.choice(len(barvy), T)]; px, py = r.integers(0, n, (2, *T)); yy, xx = (np.arange(n)[:, None] + py[i, j]) % n, (np.arange(n)[None] + px[i, j]) % n
    F = lambda q: q[yy, xx]; mr = F(frak(n, sd, 5, 5, .62)); mr2 = F(frak(n, sd + 20, 9, 5, .7)); jem = F(frak(n, sd + 40, 60, 3, .8)); u, v = x * nx % 1, y * ny % 1; e = np.minimum(np.minimum(u, 1 - u) * M / nx, np.minimum(v, 1 - v) * M / ny)
    o = mix(C[i, j], D[i, j], np.clip(.18 + .20 * mr + (v - .5) * r.uniform(-.7, .7, T)[i, j], 0, .75)) * (1 + .045 * mr2 + .018 * jem)[..., None]; o *= (1 - (.10 + .16 * r.random(T)[i, j]) * np.exp(-e / .0045) * np.clip(.8 + .5 * mr2, 0, 1.6))[..., None]
    if tecky: o *= (1 - .38 * np.clip(F(sum_(n, 95, sd + 60)) - 2.7, 0, 1) * r.random(T)[i, j])[..., None]
    o[e < .0009] = sp; hl = .55 * F(frak(n, sd + 80, 3, 3, .45)) + r.uniform(-1, 1, T)[i, j] * (u - .5) * 1.6 + r.uniform(-1, 1, T)[i, j] * (v - .5) * 1.6 - 2.2 * np.exp(-(np.maximum(e - .0009, 0) / .0022)) - 1.5 * (e < .0009); hl = gaussian_filter(hl, .8, mode='wrap'); k = n / M / 1000 * .42; gx, gy = (np.roll(hl, -1, 1) - np.roll(hl, 1, 1)) * k / 2, (np.roll(hl, -1, 0) - np.roll(hl, 1, 0)) * k / 2
    N = np.stack([-gx, gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return obr(o, 89), obr(N * .5 + .5, 90)
ZEL = lambda _c=[]: _c[0] if _c else _c.append(zellige(12, 3, [[.635, .655, .545], [.570, .595, .480], [.690, .700, .600], [.520, .540, .430], [.650, .620, .510], [.480, .480, .375], [.585, .630, .555]], [28, 22, 24, 9, 7, 2, 8], [.80, .79, .73], 7, 1)) or _c[0]
KRE = lambda _c=[]: _c[0] if _c else _c.append(zellige(10, 3, [[.830, .765, .650], [.875, .825, .725], [.805, .735, .620], [.905, .870, .790], [.770, .690, .565]], [30, 28, 20, 16, 6], [.70, .68, .62], 17, 0)) or _c[0]
def kamen(u, v): return vzorek(_kresba('marble_01', b=.5, s=1.15, h=.06, v=(.375, .02, .615, .18)), u * 3, v * 2)                  # póry a zrno skutečného vápence
def travertin(n=1024):
    w = frak(n, 3, 1.5, 4) * 26; a = warp(frak(n, 31, 3, 6, .6, (4.5, 1)), w * .3, w); b = warp(frak(n, 51, 14, 4, .6, (3, 1)), w * .3, w); o = mix([.735, .675, .585], [.83, .775, .69], .5 + .24 * a); o = mix(o, [.64, .56, .46], (b - 1.6) * .6); y, x = np.mgrid[0:n, 0:n] / n; return obr(o * kamen(x, y))
def stuk(n=1024):                                                     # hlazená vápenná omítka: měkké mraky a drobné stopy hladítka, bez žil
    a = frak(n, 131, 2.5, 5, .55); b = warp(frak(n, 151, 16, 4, .6, (1.6, 1)), a * 14, a * 14); o = mix([.775, .705, .605], [.850, .795, .705], .5 + .20 * a + .10 * b); y, x = np.mgrid[0:n, 0:n] / n; return obr(o * vzorek(_kresba('scuffed_cement', b=.15, s=.38, h=.3), x, y), 88)
def _desky(n, M, a, b, sir, sd):                                       # velké dlaždice a x b m na rastr: číslo dlaždice a krytí spáry (0–1) i na šířku menší než pixel
    y, x = np.mgrid[0:n, 0:n] / n * M; i, j = np.floor(x / a).astype(int), np.floor(y / b).astype(int); d = np.minimum(np.minimum(x % a, a - x % a), np.minimum(y % b, b - y % b)); r = np.random.default_rng(sd); g = (int(round(M / b)), int(round(M / a))); p = M / n
    return i, j, d, np.clip((sir / 2 + p / 2 - d) / p, 0, 1), r.random(g)[j, i], (np.arange(n)[:, None] + r.integers(0, n, g)[j, i]) % n, (np.arange(n)[None] + r.integers(0, n, g)[j, i]) % n
def obklad_v(n=1024):                                                  # velkoformátový béžový obklad 100 x 50 cm, spára 3 mm (#304)
    i, j, d, s, t, yy, xx = _desky(n, 2.0, 1.0, .5, .0035, 41); a = frak(n, 131, 2.5, 5, .55)[yy, xx]; b = frak(n, 151, 14, 4, .6, (1.6, 1))[yy, xx]; o = mix([.775, .705, .605], [.850, .795, .705], .5 + .18 * a + .09 * b) * (1 + .045 * (t - .5) - .05 * np.exp(-d / .004))[..., None] * vzorek(_kresba('scuffed_cement', b=.15, s=.32, h=.25), xx / n, yy / n)
    return obr(mix(o, [.60, .545, .465], s * .95), 90)
def dlazba_v(n=1024):                                                  # velkoformátová dlažba 60 x 60 cm s kresbou travertinu, spára 3 mm (#304)
    i, j, d, s, t, yy, xx = _desky(n, 2.4, .6, .6, .0035, 43); w = frak(n, 3, 2.2, 4) * 20; a = warp(frak(n, 31, 4.5, 6, .6, (4.5, 1)), w * .3, w)[yy, xx]; b = warp(frak(n, 51, 20, 4, .6, (3, 1)), w * .3, w)[yy, xx]
    o = mix([.735, .675, .585], [.83, .775, .69], .5 + .24 * a); o = mix(o, [.64, .56, .46], (b - 1.6) * .6) * (1 + .06 * (t - .5) - .05 * np.exp(-d / .004))[..., None] * kamen(xx / n * 1.5, yy / n * 1.5); return obr(mix(o, [.53, .48, .41], s * .95), 90)
def koberec(n=512):
    y, x = np.mgrid[0:n, 0:n] / n; a = .5 + .5 * np.sin(x * 2 * np.pi * 40) * np.sin(y * 2 * np.pi * 20 + np.pi * np.floor(x * 40)); r = np.random.default_rng(4).normal(size=(n, n)); o = np.array([.805, .75, .662]) * (1 + .07 * (a - .5))[..., None] * vzorek(_kresba('hessian_230', '1k', .15, .55), x * 2, y * 2); return obr(o)
def terazo(n=512):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(6); p = r.random((1500, 2)) * n; q = np.concatenate([p + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(q).query(np.stack([x, y], -1).reshape(-1, 2), k=2); i0 = i[:, 0] % 1500; R = r.random(1500) ** 3 * 4.2 + 1.0; C = np.array([[.84, .81, .76], [.66, .63, .58], [.74, .68, .60], [.90, .88, .84]])[r.integers(0, 4, 1500)]
    o = np.tile([.765, .74, .695], (n * n, 1)); k = (d[:, 0] < R[i0]) & (d[:, 1] - d[:, 0] > 1); o[k] = C[i0[k]]; return obr(o.reshape(n, n, 3))
def osb(n=1024): return obr(np.array([.655, .505, .33]) * vzorek(_kresba('oriented_strand_board', b=.9, s=1.1, v=(.1, .1, .49, .49)), *np.meshgrid(np.arange(n) / n, np.arange(n) / n)), 84)      # skutečná dřevoštěpková deska
def dub_s(): return obr(np.asarray(dub().convert('RGB')) / 255. * [.80, .80, .81])
def vzor(n=384):                                                      # drobný květinový tisk na povlečení: větvičky, lístky a kvítky, 30 cm
    r = np.random.default_rng(23); o = np.ones((n, n, 3)) * [.925, .895, .845]; y, x = np.mgrid[0:n, 0:n] / n; B = np.array([[.62, .60, .46], [.70, .54, .42], [.80, .62, .55], [.55, .52, .40]])
    def el(cx, cy, a, b, t, c, k=.85): dx, dy = (x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5; u, v = dx * np.cos(t) + dy * np.sin(t), dy * np.cos(t) - dx * np.sin(t); m = np.clip((1 - np.hypot(u / a, v / b)) * 5, 0, 1) * k; o[:] = o * (1 - m[..., None]) + np.array(c) * m[..., None]
    for i in range(6):
        for j in range(6):
            cx, cy = (i + (j % 2) / 2 + r.uniform(-.13, .13)) / 6, (j + r.uniform(-.13, .13)) / 6; t = r.random() * 6.28
            for q in range(5): p = (q - 2) * .017; s = 1 if q % 2 else -1; el(cx + p * np.cos(t) - s * .008 * np.sin(t), cy + p * np.sin(t) + s * .008 * np.cos(t), .013, .0045, t + s * .8, B[0] * r.uniform(.9, 1.1))
            if (i + j) % 2: [el(cx + .045 * np.cos(t) + .009 * np.cos(q * 1.257), cy + .045 * np.sin(t) + .009 * np.sin(q * 1.257), .0075, .0055, q * 1.257, B[2]) for q in range(5)]; el(cx + .045 * np.cos(t), cy + .045 * np.sin(t), .004, .004, 0, B[1])
    return obr(o * (1 + .02 * frak(n, 5, 60, 2))[..., None], 88)
def koberec_p(n=768):                                                  # krémový vlněný koberec s řídkými tmavšími tečkami
    r = np.random.default_rng(31); y, x = np.mgrid[0:n, 0:n] / n; f = frak(n, 8, 40, 3, .8); o = np.array([.865, .815, .735]) * vzorek(_kresba('curly_teddy_natural', '1k', .3, .7), x * 3, y * 3)
    for i in range(5):
        for j in range(5): cx, cy = (i + (j % 2) / 2) / 5 + r.uniform(-.02, .02), j / 5 + r.uniform(-.02, .02); d = np.hypot((x - cx + .5) % 1 - .5, (y - cy + .5) % 1 - .5) * (1 + .12 * f); m = np.clip((.021 - d) * 130, 0, .8)[..., None]; o = o * (1 - m) + np.array([.50, .42, .33]) * m
    return obr(o, 86)
def obrazy(n=384):                                                    # dvanáct vlastních obrázků malovaných jako akvarel: 0–1 oblé tvary, 2 a 7 větvičky, 3, 4, 6 a 11 krajiny se stromy, 5 balon, 8 zajíc, 9 ptáček, 10 traviny
    N = 12; o = np.ones((n, N * n, 3)); y, x = np.mgrid[0:n, 0:n] / n; r = np.random.default_rng(2); pap = 1 + .018 * frak(n, 91, 50, 3); skv = frak(n, 92, 4, 5, .6); okr = frak(n, 93, 14, 4, .6); Z = np.array([[.44, .47, .35], [.74, .62, .49], [.24, .25, .24], [.63, .50, .39], [.82, .74, .63], [.52, .43, .33]])
    def skvrna(a, d, c, kryt=.8, mek=.006): z = min(.006, mek * .4) if mek < .005 else .006; m = np.clip(-(d + z * okr) / mek, 0, 1) * np.clip(kryt * (1 + .20 * skv), 0, 1); e = np.exp(-((d + z * okr + .006) / .006) ** 2) * .16; a *= 1 - m[..., None] * (1 - np.array(c)) - (e * (m > .2))[..., None]
    def el(cx, cy, a, b, t=0): u, v = (x - cx) * np.cos(t) + (y - cy) * np.sin(t), (y - cy) * np.cos(t) - (x - cx) * np.sin(t); q = np.hypot(u / a, v / b); return (q - 1) * min(a, b)
    def cara(p, q, s0, s1): p, q = np.array(p), np.array(q); d = q - p; t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - p[0] - t * d[0], y - p[1] - t * d[1]) - (s0 + (s1 - s0) * t)
    def vetev(a, p, u, l, s, c, h):
        q = (p[0] + np.cos(u) * l, p[1] - np.sin(u) * l); skvrna(a, cara(p, q, s, s * .6), c, .9, .003)
        if h: [vetev(a, (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), u + w * r.uniform(.35, .8), l * r.uniform(.55, .75), s * .6, c, h - 1) for t, w in ((.62, -1), (.8, 1), (1, r.choice([-1, 1]) * .3))]
        return q
    def strom(a, cx, zem, v, c, l): vetev(a, (cx, zem), np.pi / 2, v * .42, .011 * v / .5, Z[2], 3); [skvrna(a, el(cx + v * .40 * R_ * np.cos(b), zem - v * .72 + v * .27 * R_ * np.sin(b), .020 * v * 2 * s, .014 * v * 2 * s, b), l[r.integers(0, len(l))] * r.uniform(.85, 1.1), .5) for R_, b, s in zip(np.sqrt(r.random(110)), r.random(110) * 6.28, r.uniform(.6, 1.5, 110))]
    for k in range(N):
        a = np.ones((n, n, 3)) * [.945, .925, .885] * pap[..., None]
        if k < 2: skvrna(a, el(.42, .64, .33, .25, .5), Z[(1, 3)[k]]); skvrna(a, el(.63, .36, .23, .25, -.4), Z[(4, 0)[k]]); skvrna(a, el(.52, .50, .10, .30, .3 - k), Z[2], .9)
        elif k in (2, 7):
            vetev(a, (.5, .93), 1.57, .74, .006, Z[5], 0)
            for i in range(11): t = i / 11; s = 1 if i % 2 else -1; b = s * (.55 + .1 * t); g = .15 * (1.1 - t * .55); skvrna(a, el(.5 + s * g * .82, .82 - t * .62 - g * .45, g, g * .26, b * -1), Z[0] * r.uniform(.85, 1.25), .8)
        elif k == 5:
            for q in range(-3, 4): skvrna(a, np.maximum(el(.5, .36, .25, .27), np.abs(x - .5 - q * .071 * np.sqrt(np.clip(1 - ((y - .36) / .27) ** 2, .04, 1))) - .034 * np.sqrt(np.clip(1 - ((y - .36) / .27) ** 2, .04, 1))), Z[(1, 4)[q % 2]], .85)
            skvrna(a, np.maximum(np.abs(x - .5) - .045, np.abs(y - .82) - .035), Z[5], .9); [skvrna(a, cara((.5 + s * .13, .60), (.5 + s * .04, .79), .0025, .0025), Z[2], .9, .003) for s in (-1, 1)]; [skvrna(a, el(*q, .09, .016), [.86, .87, .85], .8) for q in ((.17, .30), (.83, .52), (.80, .17))]
        elif k == 8:
            c = Z[1] * 1.06; skvrna(a, el(.50, .72, .19, .20), c); skvrna(a, el(.50, .45, .125, .115), c); [skvrna(a, el(.5 + s * .055, .24, .034, .135, s * .10), c) for s in (-1, 1)]; [skvrna(a, el(.5 + s * .055, .25, .014, .09, s * .10), [.86, .70, .62], .8) for s in (-1, 1)]; skvrna(a, el(.50, .77, .11, .12), [.93, .89, .82], .9); [skvrna(a, el(.5 + s * .05, .44, .011, .014), Z[2], 1., .003) for s in (-1, 1)]; skvrna(a, el(.5, .485, .012, .008), [.62, .42, .36], 1., .003); [skvrna(a, el(.5 + s * .10, .90, .065, .032), c * .96) for s in (-1, 1)]
        elif k == 9: vetev(a, (.12, .78), .22, .80, .007, Z[5], 1); skvrna(a, el(.50, .50, .17, .115, -.45), [.60, .62, .60]); skvrna(a, el(.62, .37, .075, .07), [.52, .54, .52]); skvrna(a, el(.44, .52, .15, .06, -.55), [.40, .42, .42], .8); skvrna(a, cara((.36, .60), (.20, .74), .022, .010), [.42, .44, .44], .9); skvrna(a, cara((.69, .365), (.745, .38), .012, .002), Z[1], 1., .003); skvrna(a, el(.645, .355, .009, .009), Z[2], 1., .003); [skvrna(a, cara((.5 + s, .60), (.505 + s, .70), .003, .003), Z[2], .9, .003) for s in (0, .04)]
        elif k == 10: [skvrna(a, cara((.5 + .02 * q, .95), (.5 + .085 * q, .20 + .035 * abs(q) + r.uniform(0, .1)), .003, .002), Z[0], .8, .003) for q in range(-4, 5)]; [skvrna(a, el(.5 + .085 * q * (1 - t * .28), .24 + .035 * abs(q) + t * .28, .026, .009, 1.2 - .1 * q), Z[(1, 3, 5)[q % 3]] * r.uniform(.9, 1.1), .75) for q in range(-4, 5) for t in np.linspace(0, 1, 7)]
        else:
            c = {3: ([.79, .72, .62], [.63, .54, .43]), 4: ([.80, .78, .73], [.56, .55, .50]), 6: ([.80, .74, .66], [.55, .47, .38]), 11: ([.80, .80, .74], [.55, .57, .47])}[k]; t = np.clip(y / .75, 0, 1)[..., None]; a *= 1 - .22 * (1 - t) * np.clip(.6 + .4 * skv, 0, 1.4)[..., None] * (1 - np.array(c[0]))
            for i, h in enumerate((.60, .68, .77)): skvrna(a, h + .035 * np.sin(x * (5 + 3 * i) + i * 2 + k) - y, 1 - (1 - np.array(c[1])) * (.35 + .3 * i), .75, .012)
            strom(a, (.36, .64, .5, .42)[(3, 4, 6, 11).index(k)], .80, .62, Z[2], np.array([c[1], np.array(c[1]) * .8, Z[5]])); strom(a, (.80, .22, .86, .78)[(3, 4, 6, 11).index(k)], .73, .26, Z[2], np.array([c[1]]))
        o[:, k * n:(k + 1) * n] = a
    return obr(o, 90)
def tablet():                                                          # obrazovka iPadu ve zdi: ovládání domácnosti (#384), kreslí se tady
    from PIL import ImageDraw, ImageFont
    W, H = 1134, 756; S = 2; o = Image.new('RGB', (W * S, H * S)); d = ImageDraw.Draw(o); P = '/usr/share/fonts/truetype/dejavu/'; F = lambda v, b=0, s=0: ImageFont.truetype(P + ('DejaVuSerif.ttf' if s else 'DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf'), v * S)
    for y in range(H * S): t = y / H / S; d.line([(0, y), (W * S, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip((58, 50, 42), (30, 26, 23))))
    R = lambda x, y, w, h, c, r=22: d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=c); T = lambda x, y, t, v, c=(240, 232, 218), b=0, s=0, k='la': d.text((x * S, y * S), t, font=F(v, b, s), fill=c, anchor=k); O = lambda x, y, r, c, w=0: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], **(dict(outline=c, width=w * S) if w else dict(fill=c)))
    T(46, 34, 'Jugoslávská 115', 40, s=1); T(46, 88, 'Domácnost', 22, (190, 176, 156)); zl, tm, sv, hn = (214, 168, 92), (66, 57, 49), (236, 226, 208), (52, 42, 34)
    for i, (n, q, on) in enumerate((('Obývák', 'Svítí na 60 %', 1), ('Kuchyň', 'Svítí na 80 %', 1), ('Ložnice', 'Zhasnuto', 0), ('Chodba', 'Svítí na 30 %', 1), ('Podkroví', 'Zhasnuto', 0), ('Schodiště', 'Čidlo pohybu', 0))):
        x, y = 46 + 232 * (i % 3), 136 + 176 * (i // 3); R(x, y, 216, 160, sv if on else tm); O(x + 42, y + 44, 20, zl if on else (104, 92, 80)); R(x + 34, y + 62, 16, 9, zl if on else (104, 92, 80), 3); T(x + 24, y + 88, n, 25, hn if on else (232, 222, 206), 1); T(x + 24, y + 122, q, 18, (122, 104, 82) if on else (160, 146, 128))
    R(46, 488, 680, 116, tm); T(74, 512, 'Scény', 20, (190, 176, 156))
    for i, n in enumerate(('Večer', 'Film', 'Noc', 'Odchod')): R(74 + 160 * i, 544, 146, 44, (92, 79, 66) if i else zl, 20); T(147 + 160 * i, 566, n, 20, (240, 232, 218) if i else hn, 1, k='mm')
    R(742, 136, 346, 336, tm); T(770, 160, 'Podlahové topení', 21, (190, 176, 156)); d.arc([835 * S, 206 * S, 995 * S, 366 * S], 140, 400, fill=(98, 85, 72), width=12 * S); d.arc([835 * S, 206 * S, 995 * S, 366 * S], 140, 300, fill=zl, width=12 * S); T(915, 284, '21,5°', 42, k='mm', s=1)
    for i, (n, q) in enumerate((('Ložnice', '20,0°'), ('Koupelna', '24,0°'))): T(770, 394 + 34 * i, n, 20); T(1060, 394 + 34 * i, q, 20, k='ra')
    R(742, 488, 346, 116, tm); T(770, 512, 'Vchod', 20, (190, 176, 156)); T(770, 546, 'Zamčeno', 27, b=1); O(1040, 546, 26, (122, 142, 96)); d.line([(1028 * S, 546 * S), (1037 * S, 556 * S), (1053 * S, 536 * S)], fill=(245, 240, 228), width=5 * S)
    R(46, 622, 1042, 88, tm); T(74, 652, 'Kamera před domem', 21); T(470, 652, 'Garáž zavřená', 21); T(800, 652, 'Žaluzie nahoře', 21); R(W / 2 - 110, 734, 220, 6, (150, 138, 122), 3)
    return o.resize((W, H), Image.LANCZOS)
def kvh(): return fosny(1024, 1.2, [20, 20, 20, 20, 20, 20], ([.835, .700, .505], [.890, .770, .585]), 33, 1., 'silver_oak_veneer_01')           # smrkové hranoly KVH: světlé dřevo s jemnou kresbou (#277)
VSE = dict(int_tablet=(tablet, 'tablet'), int_mahagon=(mahagon, 'mahagon'), int_kvh=(kvh, 'kvh'), int_vzor=(vzor, 'vzor'), int_koberec_p=(koberec_p, 'koberec_p'), int_terazo=(terazo, 'terazo'), int_osb=(osb, 'osb'), int_dub_s=(dub_s, 'dub_s'), int_obraz=(obrazy, 'obrazy'), int_beton=(beton, 'beton'), int_beton_s=(beton, 'beton'), int_teraco_t=(teraco_t, 'teraco_t'), int_rohoz=(rohoz, 'rohoz'), int_podlaha=(rybina, 'parkety'), int_dub=(dub, 'dub'), int_drevo=(dub, 'dub'), int_dlazba=(sklep, 'sklep'), int_schod=(sklep, 'sklep'), int_podlaha_s=(vinyl, 'parkety_s'), int_obklad_s=(obklad_s, 'obklad_s'),
    int_zelene=(lambda: ZEL()[0], 'zelene'), int_kremove=(lambda: KRE()[0], 'kremove'), int_stul=(stul, 'stul'), int_travertin=(travertin, 'travertin'), int_stuk=(stuk, 'stuk'), int_obklad_v=(obklad_v, 'obklad_v'), int_dlazba_v=(dlazba_v, 'dlazba_v'), int_koberec=(koberec, 'koberec'),
    int_kuchyn_p=(stul, 'stul'), int_kuchyn_q=(stul, 'stul'), int_kuchyn_n=(dub, 'dub'), int_kuchyn_z=(travertin, 'travertin'))      # plochy kuchyně, které jde v aplikaci přebarvit (#256)
def tex(k, _c={}):
    f, m = VSE[k]
    if m not in _c: _c[m] = f()
    return _c[m]
def relief(k, sila, n=768): h = FO.rozmaz(np.asarray(tex(k).convert('RGB').resize((n, n), Image.LANCZOS), dtype='f4').mean(-1) / 255, .6); return obr(FO.z_vysky(h, sila) * .5 + .5, 84)     # reliéf z kresby: tmavé póry a spáry jsou níž
NORM = dict(int_podlaha=lambda: relief('int_podlaha', 1.1), int_dlazba=lambda: relief('int_dlazba', 1.1), int_schod=lambda: relief('int_schod', 1.1), int_podlaha_s=lambda: relief('int_podlaha_s', 1.1), int_osb=lambda: relief('int_osb', 1.2, 512), int_koberec=lambda: relief('int_koberec', 1.6, 512), int_obklad_v=lambda: relief('int_obklad_v', 1.5), int_dlazba_v=lambda: relief('int_dlazba_v', 1.5), int_zelene=lambda: ZEL()[1], int_kremove=lambda: KRE()[1])            # zvlnění glazury
def prumer(k): a = np.asarray(tex(k).convert('RGB')).reshape(-1, 3) / 255.; return (a ** 2.2).mean(0)
if __name__ == '__main__':
    W = Image.new('RGB', (5 * 400, 3 * 400)); done = []
    for k, (f, m) in VSE.items():
        if m in done: continue
        i = len(done); done.append(m); t = tex(k); s = max(.06, MERITKO[m]); W.paste(t.convert('RGB').resize((396, 396), Image.LANCZOS), (i % 5 * 400, i // 5 * 400))
    W.save('../clean/tex.png')
