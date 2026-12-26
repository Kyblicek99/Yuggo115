"""Postava v zahradě: obecný člověk 175 cm z volných podkladů MakeHuman (CC0).

python3 clovek.py <makehuman/data> <makehuman-data balíček/public/data> <výstup.glb>
Základní tělo + tvar (muž, střední věk) → oblečení a vlasy podle těla → póza → výška 1,75 m → GLB s jedním atlasem.
"""
import sys, json, struct, io, re
import numpy as np
from PIL import Image, ImageFilter
MH, PK, OUT = sys.argv[1:4]
H = 1.75
# ---- základní síť ----
V = []; VT = []; F = []; FT = []; grp = ''
for l in open(f"{MH}/3dobjs/base.obj"):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '): VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '): grp = l.split()[1]
    elif l.startswith('f ') and grp == 'body':
        q = [p.split('/') for p in l.split()[1:]]; F.append([int(p[0]) - 1 for p in q]); FT.append([int(p[1]) - 1 for p in q])
V = np.array(V); VT = np.array(VT); F = np.array(F); FT = np.array(FT)
def target(name, w):
    for l in open(f"{MH}/targets/{name}.target"):
        if l[0] in '#"\n': continue
        i, x, y, z = l.split(); V[int(i)] += w * np.array([float(x), float(y), float(z)])
for age, w in (("young", .72), ("old", .28)):
    target(f"macrodetails/caucasian-male-{age}", w)
    target(f"macrodetails/universal-male-{age}-averagemuscle-averageweight", w * .75); target(f"macrodetails/universal-male-{age}-averagemuscle-maxweight", w * .1); target(f"macrodetails/universal-male-{age}-maxmuscle-averageweight", w * .15)
for t, w in (('mouth-corner-puller', .55), ('eyebrows-left-up', .3), ('eyebrows-right-up', .3), ('eye-left-slit', .12), ('eye-right-slit', .12)): target(f'expression/units/caucasian/{t}', w)      # klidný, vstřícný výraz
# ---- oblečení, vlasy, obočí, oči ----
def quads(j):
    f = j['faces']; o = []; t = []; i = 0
    while i < len(f):
        ty = f[i]; i += 1; k = 4 if ty & 1 else 3; vi = f[i:i + k]; i += k
        if ty & 2: i += 1
        ti = vi
        if ty & 8: ti = f[i:i + k]; i += k
        if k == 3: vi = vi + [vi[2]]; ti = ti + [ti[2]]
        o.append(vi); t.append(ti)
    return np.array(o), np.array(t)
def proxy(path):
    j = json.load(open(f"{PK}/proxies/{path}")); R = np.array(j['ref_vIdxs']); W = np.array(j['weights']); P = (V[R] * W[..., None]).sum(1) + np.array(j['offsets'])
    f, t = quads(j); return dict(P=P, F=f, T=t, UV=np.array(j['uvs'][0]).reshape(-1, 2), R=R, W=W, dele=np.array(j['metadata']['deleteVerts'], bool))
parts = {}
parts['odev'] = proxy('clothes/male_casualsuit06/male_casualsuit06.json')
parts['boty'] = proxy('clothes/shoes01/shoes01.json')
parts['vlasy'] = proxy('hair/short02/short02.json')
parts['oboci'] = proxy('eyebrows/eyebrow001/eyebrow001.json')
def eyes():
    P = []; UV = []; f = []; t = []
    for l in open(f"{MH}/eyes/low-poly/low-poly.obj"):
        if l.startswith('v '): P.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): UV.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):
            q = [p.split('/') for p in l.split()[1:]]; q = q + [q[-1]] * (4 - len(q)); f.append([int(p[0]) - 1 for p in q]); t.append([int(p[1]) - 1 for p in q])
    R = []; W = []; O = []; on = False
    for l in open(f"{MH}/eyes/low-poly/low-poly.mhclo"):
        s = l.split()
        if s and s[0] == 'verts': on = True; continue
        if on and s and re.match(r'^-?\d', s[0]):
            if len(s) == 1: R.append([int(s[0])] * 3); W.append([1, 0, 0]); O.append([0, 0, 0])
            else: R.append([int(x) for x in s[:3]]); W.append([float(x) for x in s[3:6]]); O.append([float(x) for x in s[6:9]] if len(s) > 8 else [0, 0, 0])
        elif on and s: break
    R = np.array(R)[:len(P)]; W = np.array(W, float)[:len(P)]; O = np.array(O, float)[:len(P)]
    return dict(P=(V[R] * W[..., None]).sum(1) + O, F=np.array(f), T=np.array(t), UV=np.array(UV), R=R, W=W)
parts['oci'] = eyes()
hide = np.zeros(len(V), bool)
for p in ('odev', 'boty'): hide |= parts[p]['dele'][:len(V)]
keep = ~hide[F].all(1)
parts['telo'] = dict(P=V.copy(), F=F[keep], T=FT[keep], UV=VT, R=np.stack([np.arange(len(V))] * 3, 1), W=np.tile([1., 0, 0], (len(V), 1)))
# ---- kostra a póza ----
rig = json.load(open(f"{MH}/rigs/default.mhskel")); B = rig['bones']; J = {k: V[v].mean(0) for k, v in rig['joints'].items()}
wj = json.load(open(f"{MH}/rigs/default_weights.mhw"))['weights']; names = list(B); ix = {n: i for i, n in enumerate(names)}
VW = np.zeros((len(V), len(names)), np.float32)
for b, L in wj.items():
    if b in ix:
        for i, w in L: VW[int(i), ix[b]] += w
s = VW.sum(1, keepdims=True); VW = np.where(s > 0, VW / np.maximum(s, 1e-9), 0); VW[s[:, 0] == 0, ix['root']] = 1
def rot(ax, deg):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); a = np.radians(deg); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
X, Y, Z = np.eye(3); pose = {}
def add(b, ax, d): pose[b] = rot(ax, d) @ pose.get(b, np.eye(3))
# x = vlevo postavy, y = nahoru, z = dopředu. Ruce podél těla, levá váha, hlava lehce otočená
for sd, sg in (('L', 1), ('R', -1)):
    add(f'clavicle.{sd}', Z, -5 * sg); add(f'upperarm01.{sd}', Z, -(31 if sg > 0 else 30) * sg); add(f'upperarm01.{sd}', X, 4 if sg > 0 else -5)
    add(f'lowerarm01.{sd}', X, 14 if sg > 0 else 24); add(f'lowerarm01.{sd}', Z, -9 * sg); add(f'lowerarm02.{sd}', Y, 28 * sg); add(f'wrist.{sd}', Y, 22 * sg)
add('upperleg01.R', Z, 3.5); add('upperleg01.R', X, -6); add('lowerleg01.R', X, 9); add('foot.R', X, -3); add('upperleg01.L', Z, -6.5); add('foot.R', Z, -3.5); add('foot.L', Z, 6)
add('spine03', Z, 1.5); add('spine01', Y, 4); add('neck01', Y, 7); add('head', X, 5); add('head', Y, 8)
for sd in 'LR':                                   # prsty lehce pokrčené
    for k in range(2, 6):
        a, b = J[B[f'finger{k}-1.{sd}']['head']], J[B[f'finger{k}-3.{sd}']['tail']]; d = b - a; side = J[B[f'finger2-1.{sd}']['head']] - J[B[f'finger5-1.{sd}']['head']]
        for q, g in ((1, 14 + 4 * k), (2, 20 + 4 * k), (3, 14)): add(f'finger{k}-{q}.{sd}', side if sd == 'L' else -side, -g)
G = {}
def glob(b):
    if b in G: return G[b]
    j = J[B[b]['head']]; R = pose.get(b, np.eye(3)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = j - R @ j; p = B[b]['parent']; G[b] = glob(p) @ M if p else M; return G[b]
GM = np.stack([glob(b) for b in names])
def skin(p):
    w = (VW[p['R']] * p['W'][..., None]).sum(1); w = np.maximum(w, 0); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); M = np.einsum('vb,bij->vij', w, GM); return np.einsum('vij,vj->vi', M, np.c_[p['P'], np.ones(len(p['P']))])[:, :3]
# ---- atlas 1024 ----
def img(p, s, m='RGBA'): return Image.open(p).convert(m).resize((s, s), Image.LANCZOS)
AT = Image.new('RGBA', (1024, 1024), (128, 110, 100, 255)); C = {}
def put(k, im, x, y): AT.paste(im, (x, y)); C[k] = (x, y, im.size[0])
sk = np.asarray(img(f"{PK}/skins/middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png", 512), float).copy(); sk[..., :3] *= [.96, .885, .84]; put('telo', Image.fromarray(np.clip(sk, 0, 255).astype(np.uint8)), 0, 0)
sh = Image.open(f"{PK}/proxies/clothes/male_casualsuit06/textures/male_casualsuit06_diffuse.png").convert('RGB'); ao = Image.open(f"{PK}/proxies/clothes/male_casualsuit06/textures/male_casualsuit06_ao.png").convert('L'); a = np.asarray(sh, float); g = np.asarray(ao, float)[..., None] / 255
nm = np.asarray(Image.open(f"{PK}/proxies/clothes/male_casualsuit06/textures/male_casualsuit06_normal.png").convert('RGB'), float) / 127.5 - 1
nm /= np.linalg.norm(nm, axis=2, keepdims=True); fold = np.clip((nm @ np.array([-.25, .45, .86]))[..., None] / .86, .55, 1.25)       # záhyby látky z normálové mapy přímo do barvy
tee = np.zeros((512, 512, 1)); tee[:206] = 1; sat = a.max(2) - a.min(2); tee[206:240][(sat < 14)[206:240]] = 1
lum = a.mean(2) / 214
for x0, y0, x1, y1 in ((96, 52, 152, 88), (222, 54, 322, 108), (370, 72, 392, 94)): lum[y0:y1, x0:x1] = 1                                     # bez potisku
lum = np.asarray(Image.fromarray(np.clip(lum * 200, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), float)[..., None] / 200
jeans = a * np.array([.8, .84, .9]) * .86; o = (np.array([78., 98, 92]) * np.clip(lum, .5, 1.1) * tee + jeans * (1 - tee)) * fold * (.5 + .5 * g); put('odev', Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert('RGBA'), 512, 0)
put('boty', img(f"{PK}/proxies/clothes/shoes01/textures/shoes01_diffuse.png", 256), 0, 512); put('oci', img(f"{MH}/eyes/materials/brown_eye.png", 128), 0, 768); eb = np.asarray(img(f"{PK}/proxies/eyebrows/eyebrow001/textures/eyebrow001.png", 128), float).copy(); eb[..., :3] = [74, 54, 40]; eb[..., 3] = np.clip(eb[..., 3] * 1.7, 0, 255); put('oboci', Image.fromarray(eb.astype(np.uint8)), 128, 768)
put('vlasy', img(f"{PK}/proxies/hair/short02/textures/short02_diffuse.png", 512), 512, 512)
bA = io.BytesIO(); AT.save(bA, 'WEBP', quality=90, alpha_quality=95, method=6, exact=True)
# ---- sestavení ----
def build(ks):
    P = []; N = []; U = []; I = []; b = 0
    for k in ks:
        p = parts[k]; Q = skin(p); f = p['F']; T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); Tt = np.concatenate([p['T'][:, [0, 1, 2]], p['T'][:, [0, 2, 3]]])
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T = T[ok]; Tt = Tt[ok]
        fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); vn = np.zeros_like(Q); [np.add.at(vn, T[:, i], fn) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        pr = np.stack([T.ravel(), Tt.ravel()], 1); u, inv = np.unique(pr, axis=0, return_inverse=True); uv = p['UV'][u[:, 1]].copy(); uv = np.clip(uv, .002, .998); x, y, sz = C[k]
        uv = np.stack([(x + uv[:, 0] * sz) / 1024, (y + (1 - uv[:, 1]) * sz) / 1024], 1); P.append(Q[u[:, 0]]); N.append(vn[u[:, 0]]); U.append(uv); I.append(inv.reshape(-1, 3) + b); b += len(u)
    return [np.concatenate(z) for z in (P, N, U, I)]
A = build(['telo', 'odev', 'boty', 'oci']); Hh = build(['vlasy', 'oboci'])
bot = A[0][:, 1].min(); body = skin(parts['telo']); top = body[np.unique(parts['telo']['F'])][:, 1].max(); k = H / (top - bot); print('výška v jednotkách MakeHuman', top - bot, 'měřítko', k)
feet = A[0][A[0][:, 1] < bot + .6]; cx, cz = feet[:, 0].mean(), feet[:, 2].mean()
bufs = []; acc = []; views = []; off = 0
def view(raw, target=None):
    global off
    pad = -len(raw) % 4; bufs.append(raw + b'\0' * pad); v = dict(buffer=0, byteOffset=off, byteLength=len(raw))
    if target: v['target'] = target
    views.append(v); off += len(raw) + pad; return len(views) - 1
def accs(a, t, ct, target, mm=False):
    d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=t)
    if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
    acc.append(d); return len(acc) - 1
prim = []
for m, (P, N, U, I) in enumerate((A, Hh)):
    P = np.stack([(P[:, 0] - cx) * k, (P[:, 1] - bot) * k, (P[:, 2] - cz) * k], 1).astype(np.float32); print(['tělo', 'vlasy'][m], len(P), 'bodů', len(I), 'trojúhelníků', P.min(0), P.max(0))
    prim.append(dict(attributes=dict(POSITION=accs(P, 'VEC3', 5126, 34962, True), NORMAL=accs(N.astype(np.float32), 'VEC3', 5126, 34962), TEXCOORD_0=accs(U.astype(np.float32), 'VEC2', 5126, 34962)), indices=accs(I.ravel().astype(np.uint16 if len(P) < 65536 else np.uint32), 'SCALAR', 5123 if len(P) < 65536 else 5125, 34963), material=m))
iv = view(bA.getvalue())
g = dict(asset=dict(version='2.0', generator='clovek.py', copyright='MakeHuman, CC0 1.0'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0, 1])], nodes=[dict(name='clovek', mesh=0), dict(name='clovek_vlasy', mesh=1)], meshes=[dict(name='clovek', primitives=[prim[0]]), dict(name='clovek_vlasy', primitives=[prim[1]])],
         materials=[dict(name='clovek', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.72)), dict(name='clovek_vlasy', doubleSided=True, alphaMode='MASK', alphaCutoff=.42, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.62))],
         textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=0)))], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], images=[dict(bufferView=iv, mimeType='image/webp')], accessors=acc, bufferViews=views, buffers=[dict(byteLength=off)])
js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); bn = b''.join(bufs)
open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bn)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bn), b'BIN\0') + bn); print('hotovo', OUT, 28 + len(js) + len(bn))
