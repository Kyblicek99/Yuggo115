"""Textury interiéru. Všechny se počítají tady, žádná není z fotografie ani z vizualizace. Každá se opakuje po rozměru v metrech uvedeném v MERITKO."""
import io, numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
MERITKO = dict(beton=1.15, lista=1, rohoz=.12, parkety=1.0, sklep=1.2, obklad_s=1.2, zelene=.52, kremove=.52, travertin=1.6, dub=1.2, koberec=.5, terazo=.8, osb=.8, dub_s=1.2, obrazy=1)
def sum_(n, f, sd, ax=(1, 1)):                                        # dlaždicový šum, f = počet vln na šířku
    r = np.random.default_rng(sd); q = np.fft.fftfreq(n) * n; k = np.hypot(q[:, None] / ax[0], q[None] / ax[1]); a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-((k - f) / (f * .45)) ** 2)).real; return a / a.std()
def frak(n, sd, f0=2, okt=6, p=.55, ax=(1, 1)): return sum(sum_(n, f0 * 2 ** i, sd + i, ax) * p ** i for i in range(okt)) / 1.6
def warp(a, dx, dy): n = len(a); y, x = np.mgrid[0:n, 0:n].astype(float); return map_coordinates(a, [y + dy, x + dx], order=1, mode='wrap')
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return np.array(a) * (1 - t) + np.array(b) * t
def obr(a, q=86):
    b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(b, 'JPEG', quality=q, subsampling=1); return Image.open(b)
def beton(n=1024):                                                    # leštěný beton: měkké mraky, jemné kamínky z výbrusu, pár pórů
    c = warp(frak(n, 21, 1.5, 4, .5), frak(n, 1, 2, 3) * 30, frak(n, 9, 2, 3) * 30); j = frak(n, 61, 10, 4, .6); r = np.random.default_rng(17); k = gaussian_filter(r.normal(size=(n, n)), 1.3, mode='wrap'); k /= k.std(); p = gaussian_filter(r.normal(size=(n, n)), .8, mode='wrap'); p /= p.std()
    o = mix([.515, .515, .505], [.64, .635, .62], .5 + .26 * c + .07 * j); o = mix(o, [.42, .42, .415], (k - 1.7) * .45); o = mix(o, [.73, .725, .71], (-k - 1.8) * .5); o = mix(o, [.33, .33, .325], (p - 3.5) * 1.2); return obr(o, 90)
def lista(n=64):                                                      # hrana betonového stupně: čtyři protiskluzové drážky, dole čelo
    v = np.linspace(0, 1, n, endpoint=False)[::-1]; g = np.ones(n) * .575
    for c in (.17, .30, .43, .56): g -= .25 * np.exp(-((v - c) / .022) ** 2); g += .05 * np.exp(-((v - c - .045) / .02) ** 2)
    g[v > .8] = .55; a = np.repeat(g[:, None], n, 1) + gaussian_filter(np.random.default_rng(3).normal(size=(n, n)), 3, mode='wrap') * .12; return obr(np.stack([a, a * .997, a * .98], -1), 95)
def rohoz(n=128):
    y, x = np.mgrid[0:n, 0:n] / n; d = np.full((n, n), 9.); 
    for cx, cy in [(i / 3 + (j % 2) / 6, j / 4) for i in range(-1, 5) for j in range(-1, 6)]: d = np.minimum(d, np.hypot((x - cx), (y - cy)))
    a = np.where(d < .115, .012, .045) + np.exp(-((d - .125) / .012) ** 2) * .05; return obr(np.repeat(a[..., None], 3, 2), 90)
def letokruhy(u, v, sd):                                              # kresba dřeva, u napříč, v podél (metry)
    r = np.random.default_rng(sd); f = r.random(6) * 6; w = .012 * np.sin(v * 2.1 + f[0]) + .006 * np.sin(v * 5.3 + f[1]); q = u + w; g = np.zeros_like(u)
    for i, k in enumerate((55, 95, 170, 330)): g += np.sin(q * 2 * np.pi * k + f[2 + i % 4] + 1.4 * np.sin(v * 3 + i)) / (1 + .6 * i)
    fl = np.exp(-((u - .012 * np.sin(f[3])) / .018) ** 2) * np.sin((v * 1.0 + 9 * u * u * 60) * 2 * np.pi * 4 + f[4]); return g * .5 + fl * .7
def parkety(n=1024):                                                  # dub, stromeček: sloupce 50 cm, vlysy 9 cm pod 45 stupni
    y, x = np.mgrid[0:n, 0:n] / n; sl = (x >= .5).astype(int); xl = np.where(sl, 1 - x, x) ; s = (y + xl) % 1; i = np.floor(s * 8).astype(int); fr = s * 8 - i; u = (fr - .5) * .088; v = (xl * 1.414)
    r = np.random.default_rng(5); o = np.zeros((n, n, 3)); po = gaussian_filter(np.random.default_rng(6).normal(size=(n, n)), .6)
    for a in range(2):
        for b in range(8):
            m = (sl == a) & (i == b); t = r.random(); base = mix([.665, .54, .395], [.765, .64, .485], np.array([t]))[0]; g = letokruhy(u[m], v[m] + r.random() * 5, a * 8 + b); o[m] = base * (1 + .032 * g[:, None] + .018 * po[m][:, None])
    sp = (np.minimum(fr, 1 - fr) * .088 < .0011) | (np.minimum(np.abs(x - .5), np.minimum(x, 1 - x)) < .0011); o[sp] *= .60; return obr(o, 88)
def dub(n=512):
    y, x = np.mgrid[0:n, 0:n] / n; o = np.zeros((n, n, 3)); r = np.random.default_rng(8)
    for k in range(4):
        m = (np.floor(x * 4) == k); per = np.sin(np.pi * y[m]) ** 2; g = letokruhy((x[m] * 4 % 1 - .5) * .3, y[m] * 1.2, 30 + k) * per + letokruhy((x[m] * 4 % 1 - .5) * .3, (y[m] + .5) % 1 * 1.2, 30 + k) * (1 - per); o[m] = np.array([.755, .62, .465]) * (.975 + .05 * r.random()) * (1 + .035 * g[:, None])
    return obr(o + gaussian_filter(r.normal(size=(n, n)), (3, .5))[..., None] * .02, 88)
def sklep(n=1024):                                                    # dlaždice s dekorem dřeva 20 x 120 cm, posun o třetinu, tmavá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; i = np.floor(x / .2).astype(int); of = np.array([0, .4, .8, .2, .6, 1.0])[i]; yy = (y + of) % 1.2; r = np.random.default_rng(12); o = np.zeros((n, n, 3)); po = gaussian_filter(r.normal(size=(n, n)), (5, .6), mode='wrap') * 1.8
    for k in range(6):
        m = i == k; b = mix([.42, .305, .215], [.55, .42, .305], np.array([r.random()]))[0]; per = np.sin(np.pi * yy[m] / 1.2) ** .5; g = letokruhy(x[m] % .2 - .1, yy[m] * 1.6, 50 + k); sk = letokruhy((x[m] % .2 - .1) * .35, yy[m] * .8, 60 + k); o[m] = b * (1 + (.07 * g + .10 * sk + .05 * po[m])[:, None])
    sp = (np.minimum(x % .2, .2 - x % .2) < .0014) | (np.minimum(yy, 1.2 - yy) < .0014); o[sp] = [.115, .095, .08]; return obr(o, 87)
def obklad_s(n=512):                                                  # tmavě šedé dlaždice 60 x 30, světlá spára
    y, x = np.mgrid[0:n, 0:n] / n * 1.2; j = np.floor(y / .3).astype(int); xx = (x + .3 * (j % 2)) % .6; i = np.floor(((x + .3 * (j % 2)) % 1.2) / .6).astype(int); t = np.random.default_rng(3).random((2, 4))[i, j]; a = .155 + .02 * t + .012 * frak(n, 90, 4, 5); o = np.stack([a, a * 1.01, a * 1.03], -1)
    o[(np.minimum(xx, .6 - xx) < .0014) | (np.minimum(y % .3, .3 - y % .3) < .0014)] = .42; return obr(o)
def zellige(c0, c1, sp, sd, n=512):                                   # svislé glazované obkladačky 6,5 x 17,3 cm na střih, každá jiný tón a mírné zvlnění
    y, x = np.mgrid[0:n, 0:n] / n * .52; i = np.floor(x / .065).astype(int); j = np.floor(y / (.52 / 3)).astype(int); r = np.random.default_rng(sd); t = r.random((8, 3))[i, j]; gx, gy = r.normal(size=(2, 8, 3)); u = x / .065 % 1; v = y / (.52 / 3) % 1
    o = mix(c0, c1, .15 + .7 * t + .13 * frak(n, sd, 6, 4) + .10 * (gx[i, j] * (u - .5) + gy[i, j] * (v - .5))); e = np.minimum(np.minimum(u, 1 - u) * .065, np.minimum(v, 1 - v) * .52 / 3); o *= (1 - .22 * np.exp(-(e / .0035) ** 2))[..., None]; o[e < .0009] = sp; return obr(o)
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
VSE = dict(int_terazo=(terazo, 'terazo'), int_osb=(osb, 'osb'), int_dub_s=(dub_s, 'dub_s'), int_obraz=(obrazy, 'obrazy'), int_beton=(beton, 'beton'), int_beton_s=(beton, 'beton'), int_lista=(lista, 'lista'), int_rohoz=(rohoz, 'rohoz'), int_podlaha=(parkety, 'parkety'), int_dub=(dub, 'dub'), int_drevo=(dub, 'dub'), int_dlazba=(sklep, 'sklep'), int_obklad_s=(obklad_s, 'obklad_s'),
    int_zelene=(lambda: zellige([.36, .375, .30], [.565, .57, .475], [.58, .57, .50], 7), 'zelene'), int_kremove=(lambda: zellige([.70, .645, .55], [.82, .775, .69], [.62, .57, .49], 17), 'kremove'), int_travertin=(travertin, 'travertin'), int_koberec=(koberec, 'koberec'))
def tex(k, _c={}):
    f, m = VSE[k]
    if m not in _c: _c[m] = f()
    return _c[m]
def prumer(k): a = np.asarray(tex(k).convert('RGB')).reshape(-1, 3) / 255.; return (a ** 2.2).mean(0)
if __name__ == '__main__':
    W = Image.new('RGB', (5 * 400, 3 * 400)); done = []
    for k, (f, m) in VSE.items():
        if m in done: continue
        i = len(done); done.append(m); t = tex(k); s = max(.06, MERITKO[m]); W.paste(t.convert('RGB').resize((396, 396), Image.LANCZOS), (i % 5 * 400, i // 5 * 400))
    W.save('../clean/tex.png')
