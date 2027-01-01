"""Fotografické povrchy domu, zahrady a ulice: vymění textury v modely/textury a jejich malé kopie v modely/zaklad.glb.
Barva (průměr), měřítko a spáry zůstávají podle původních textur, z fotografie je kresba, zrno, reliéf a drsnost.
    python3 zdroje/scripts/foto_textury.py [--nahled slozka]     pak zdroje/scripts/textury_tel.py
Recepty se vážou na materiál (jméno v zaklad.glb), textury sdílené více materiály se vymění u všech."""
import hashlib, io, json, os, struct, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foto import *
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modely'); NAHLED = sys.argv[2] if len(sys.argv) > 2 else None
# f = fotografie, n = opakování na dlaždici, b = barevnost, s = síla kresby, h = potlačení dlouhých vln, v = výřez, nn = síla reliéfu, z = základ: p průměr | n měkké skvrny z původní textury | s původní spáry a tóny kusů
R = dict(
    fasada_plna=dict(f='white_stucco_02', n=2, b=.3, s=.45, h=.12, nn=.8, z='n'), strecha_plocha=dict(f='asphalt_05', n=2, b=.2, s=.9, h=.2, z='n'),
    strecha_tasky=dict(f='roof_09', r='2k', b=.35, s=.75, h=.35), tasky=dict(f='roof_09', r='2k', b=.35, s=.75, h=.35),
    ulice_dlazba=dict(f='pebble_ground_01', r='2k', b=.35, s=.55, h=.08, nn=.5, z='s'), ulice_trava=dict(f='grass_ground', r='2k', b=.30, s=.95, h=.25), trava=dict(f='grass_ground', r='2k', b=.30, s=.95, h=.25),
    ulice_zula=dict(f='granite_tile_03', r='2k', v=(.345, .02, .655, .485), b=.5, s=.9, h=.3, vel=1024), ulice_asfalt=dict(f='gravel_stones', n=2, b=.25, s=.70, h=.15, z='n'),
    teren_zemina=dict(f='brown_mud_dry', r='2k', b=.45, s=.9, h=.4), zemina=dict(f='brown_mud_dry', r='2k', b=.45, s=.9, h=.4),
    teren_t_mlat=dict(f='gravelly_sand', r='2k', b=.5, s=1., h=.2), mlat=dict(f='gravelly_sand', r='2k', b=.5, s=1., h=.2),
    teren_mulc=dict(f='wood_chips', r='2k', v=(.1, .1, .7, .7), b=.6, s=.9), mulc=dict(f='wood_chips', r='2k', v=(.1, .1, .7, .7), b=.6, s=.9),
    cihla_kus1=dict(f='large_red_bricks', plocha=1, b=.8, s=1.), zidka=dict(f='large_red_bricks', r='2k', n=2, b=1., s=.95, h=.4),
    kacirek=dict(f='ganges_river_pebbles', r='2k', b=.8, s=1.), strecha_kacirek=dict(f='ganges_river_pebbles', r='1k', n=3, b=.7, s=.95, h=.3),
    drevo=dict(f='oak_veneer_01', r='2k', prkna=1, b=.6, s=1.25, z='s'), omitka=dict(f='white_stucco', r='2k', b=.3, s=.8, nn=1.2, z='n'), rimsa=dict(f='white_stucco', r='2k', b=.3, s=.8, nn=1., z='n'),
    sloup_zb=dict(f='concrete_wall_008', r='2k', v=(.30, .32, .70, .68), b=.3, s=.8, h=.5, nn=.8))
def lico(vel, r=np.random.default_rng(5)):
    """Povrch jednotlivé cihly 0,5 × 0,5 m: líce cihel vyříznuté z fotografie zdiva, náhodně přes sebe s měkkým okrajem."""
    A = [obraz('large_red_bricks', m, '4k') for m in ('Diffuse', 'nor_gl', 'Rough')]; L = lin(A[0]).mean(-1); N = len(L); sp = ndimage.gaussian_filter(L, 6, mode='wrap')
    c = lin(A[0]); cerv = ndimage.gaussian_filter((c[..., 0] - c[..., 2]) / (c.sum(-1) + .01), 5, mode='wrap'); cihla = ndimage.binary_erosion(cerv > np.percentile(cerv, 38), iterations=14); lab, k = ndimage.label(cihla); ob = [o for o in ndimage.find_objects(lab) if 110 < o[0].stop - o[0].start < 330 and 420 < o[1].stop - o[1].start < 1300]
    assert len(ob) > 12, len(ob)
    P = vel / .5; zv = (.255 / 1150) * P; H = []
    for o in ob:
        y0, y1, x0, x1 = o[0].start + 8, o[0].stop - 8, o[1].start + 14, o[1].stop - 14; h, w = int((y1 - y0) * zv), int((x1 - x0) * zv); H.append([zmen(a[y0:y1, x0:x1], (h, w)) for a in A])
    S = [np.zeros((vel, vel, 3), f32) for _ in A]; W = np.zeros((vel, vel, 1), f32); pr = lin(H[0][0]).mean((0, 1)) * 0 + np.mean([lin(q[0]).mean((0, 1)) for q in H], 0)
    for _ in range(420):
        q = H[r.integers(len(H))]; h, w = q[0].shape[:2]; y, x = r.integers(0, vel, 2); u = np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * .28); v = np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .2); m = (np.clip(u, 0, 1)[:, None] * np.clip(v, 0, 1)[None])[..., None]; m = m * m * (3 - 2 * m)
        iy, ix = np.ix_((np.arange(h) + y) % vel, (np.arange(w) + x) % vel); d = lin(q[0]); d = d * (pr / d.mean((0, 1))) ** .75
        for s, a in zip(S, (d, q[1], q[2])): s[iy, ix] = s[iy, ix] * (1 - m) + a * m
        W[iy, ix] = np.maximum(W[iy, ix], m)
    assert W.min() > .5, W.min(); return srgb(S[0]), S[1], S[2]
def prkna(stara, A):
    """Každé prkno má vlastní úsek fotografie: posun kresby podle spár v původní textuře."""
    s = lin(stara).mean((0, 2)); g = s - ndimage.gaussian_filter1d(s, 12, mode='wrap'); N = len(s); i = [k for k in range(N) if g[k] == g[np.arange(k - 60, k + 61) % N].min() and g[k] < -3 * g.std()]; r = np.random.default_rng(3); o = [np.empty_like(a) for a in A]
    for q, a in enumerate(i):
        b = i[(q + 1) % len(i)] + (N if q + 1 == len(i) else 0); c = np.arange(a, b) % N; dx, dy = r.integers(0, N, 2)
        for s_, t in zip(o, A): s_[:, c] = np.roll(t, dy, 0)[:, (np.arange(b - a) + dx) % N]
    print('   prken', len(i)); return o
def median(s, v): return lin(np.asarray(Image.fromarray((zmen(s, v) * 255 + .5).astype('uint8')).filter(ImageFilter.MedianFilter(5)), f32) / 255)      # původní spáry a tóny kusů bez zrna
def uloz(a, q=82): b = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('uint8')).save(b, 'WEBP', quality=q, method=6); return b.getvalue()
def zpracuj(jm, c, T):
    stara = np.asarray(Image.open(f"{K}/{T['map']}").convert('RGB'), f32) / 255; h, w = stara.shape[:2]; n = c.get('n', 1); vel = c.get('vel'); h, w = (vel, vel * w // h) if vel else (h, w); q = (round(h / n), round(w / n)); L = lin(stara); pr = L.mean((0, 1))
    mapy = ['Diffuse', 'nor_gl', 'Rough']; o = dict(r=c.get('r', '1k'), vel=q, otoc=c.get('otoc', False), vyrez=c.get('v'))
    A = list(lico(h)) if c.get('plocha') else [poskladej(obraz(c['f'], m, **o), n) for m in mapy]
    if c.get('prkna'): A = prkna(stara, A)
    h, w = A[0].shape[:2]; L = lin(zmen(stara, (h, w))) if (h, w) != stara.shape[:2] else L; z = c.get('z', 'p')
    zak = pr if z == 'p' else rozmaz(L, h / 14) if z == 'n' else median(stara, (h, w))
    V = dict(map=srgb(obarvi(kresba(A[0], c['b'], c['s'], c.get('h')), zak, pr)))
    if 'normalMap' in T:
        N_ = normala(A[1], c.get('nn', 1.))
        if z == 's': N_ = sluc(N_, normala(zmen(np.asarray(Image.open(f"{K}/{T['normalMap']}").convert('RGB'), f32) / 255, (h, w))))
        V['normalMap'] = N_ * .5 + .5
    if 'roughnessMap' in T:
        s = zmen(np.asarray(Image.open(f"{K}/{T['roughnessMap']}").convert('RGB'), f32) / 255, (h, w)); g = A[2][..., 0]; z_ = s[..., 1] if z == 's' else s[..., 1].mean(); V['roughnessMap'] = np.stack([s[..., 0], np.clip(z_ + (g - g.mean()) * .8, .05, 1), s[..., 2]], -1)
    return V
def _jeden(a): return a[0], zpracuj(*a)
def main():
    p = f'{K}/zaklad.glb'; b = open(p, 'rb').read(); nj = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + nj]); B = b[28 + nj:]; jm = lambda t: J['images'][J['textures'][t['index']].get('source', J['textures'][t['index']].get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]['name']
    Q = {}
    for m in J['materials']:
        r = m.get('pbrMetallicRoughness', {})
        if 'baseColorTexture' in r: Q[m['name']] = {k: jm(t) for k, t in (('map', r['baseColorTexture']), ('normalMap', m.get('normalTexture')), ('roughnessMap', r.get('metallicRoughnessTexture'))) if t}
    nove, male = {}, {}
    from multiprocessing import Pool
    [soubor(c['f'], m, c.get('r', '1k')) for c in R.values() for m in ('Diffuse', 'nor_gl', 'Rough')]; vys = Pool(4).imap(_jeden, [(k, c, Q[k]) for k, c in R.items()])
    for k, V in vys:
        print(k, {s: a.shape[:2] for s, a in V.items()}, 'prumer', lin(V['map']).mean((0, 1)).round(3), flush=True)
        for s, a in V.items():
            d = uloz(a, 80 if s == 'map' else 84); f = 'textury/' + hashlib.sha1(d).hexdigest()[:12] + '.webp'; nove[Q[k][s]] = f; h, w = a.shape[:2]; male[f] = uloz(zmen(a, (256 * h // w, 256)), 72)
            if NAHLED: Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).resize((512, 512), Image.LANCZOS).save(f'{NAHLED}/{k}_{s}.jpg', quality=90)
            if NAHLED and s == 'map': Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).crop((0, 0, 700, 700)).save(f'{NAHLED}/{k}_detail.jpg', quality=92)
            nove.setdefault('_d', {})[f] = d
    D = nove.pop('_d')
    if NAHLED: return
    for f, d in D.items(): open(f'{K}/{f}', 'wb').write(d)
    L = json.load(open(f'{K}/lod.json'))
    for s in L['mats'].values():
        for k in s: s[k] = nove.get(s[k], s[k])
    json.dump(L, open(f'{K}/lod.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    vym = {}
    for i in J['images']:
        if i['name'] in nove: i['name'] = nove[i['name']]; vym[i['bufferView']] = male[i['name']]; i['mimeType'] = 'image/webp'
    # přeskládat binární část: úseky zůstanou v pořadí, obrázky mají novou délku
    us = []
    for k, v in enumerate(J['bufferViews']):
        e = v.get('extensions', {}).get('EXT_meshopt_compression')
        for x in ([e] if e else []) + ([v] if v['buffer'] == 0 else []): us.append((x.get('byteOffset', 0), k, x))
    o = bytearray(); hot = {}
    for of, k, x in sorted(us, key=lambda q: (q[0], q[1])):
        d = vym[k] if k in vym else B[of:of + x['byteLength']]; kl = (d if k in vym else (of, x['byteLength']))
        if kl not in hot: o += b'\0' * (-len(o) % 8); hot[kl] = len(o); o += d
        x['byteOffset'] = hot[kl]; x['byteLength'] = len(d)
    o += b'\0' * (-len(o) % 4); J['buffers'][0]['byteLength'] = len(o); j = json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(o)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(o), b'BIN\0') + bytes(o))
    uz = {f for s in L['mats'].values() for f in s.values()}; pryc = [f for f in nove if f not in uz and os.path.exists(f'{K}/{f}')]; [os.remove(f'{K}/{f}') for f in pryc]; print('vymeneno', len(nove), 'smazano', len(pryc), 'zaklad.glb', len(b), '->', 28 + len(j) + len(o))
if __name__ == '__main__': main()
