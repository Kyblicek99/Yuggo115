"""Postavy v zahradě: obecný muž 175 cm, chlapec a holčička z volných podkladů MakeHuman (CC0) s animacemi.

python3 clovek.py <makehuman/data> <makehuman-data balíček/public/data> <složka s bvh> <výstup.glb> [muz|kluk|holka|pan1..3|pani1..3]
Základní tělo + tvar (muž, střední věk) → oblečení a vlasy podle těla → kostra a pohyb → výška 1,75 m → GLB s jedním atlasem.
Pohyb je skutečné postávání a přenášení váhy ze záznamů mocap.cs.cmu.edu (139_02.bvh, 113_21.bvh v převodu github.com/una-dinosauria/cmu-mocap).
Chůze 08_04 a 07_04, běh 16_35 (děti) a 09_01 (vlastní tělo), poskakování 49_02, radost 79_69. Animace chodí na místě, rychlost v m/s je v extras animace.
"""
import sys, json, struct, io, re, os
import numpy as np
from PIL import Image, ImageFilter
MH, PK, BV, OUT = sys.argv[1:5]
KDO = sys.argv[5] if len(sys.argv) > 5 else 'muz'
OS = dict(
    muz=dict(H=1.75, pohl='male', vek=(("young", .72), ("old", .28)), odev='male_casualsuit06', boty='shoes01', vlasy='short02', kuze='middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png', ton=[.96, .885, .84]),
    kluk=dict(H=1.20, pohl='male', vek=(("child", .72), ("baby", .28)), odev='male_casualsuit04', boty='shoes06', vlasy='short02', kuze='young_caucasian_male/textures/young_lightskinned_male_diffuse2.png', ton=[.97, .92, .89], tricko=[226., 168, 58], kalhoty=[.72, .8, .95], vlas=[1.35, 1.25, 1.1]),
    holka=dict(H=1.08, pohl='female', vek=(("child", .64), ("baby", .36)), odev='male_casualsuit04', boty='shoes05', vlasy='ponytail01', kuze='young_caucasian_male/textures/young_lightskinned_male_diffuse2.png', ton=[1., .95, .92], tricko=[214., 96, 92], kalhoty=[1.05, 1.08, 1.12], vlas=[1.02, 1.12, 1.12]),
    # kolemjdoucí na ulici: smyšlení lidé, menší atlas, jen chůze a postávání
    pan1=dict(K=1, H=1.81, pohl='male', vek=(("young", 1.),), odev='male_casualsuit01', boty='shoes01', bton=[.55, .6, .68], vlasy='short04', kuze='young_caucasian_male/textures/young_lightskinned_male_diffuse2.png', ton=[1., .97, .95], vlas=[2.2, 1.6, 1.1], barvy=[('kosile', [112., 128, 138])], chuze='07_04.bvh'),
    pan2=dict(K=1, H=1.77, pohl='male', vek=(("young", .5), ("old", .5)), odev='male_casualsuit05', boty='shoes06', vlasy='short02', kuze='middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png', ton=[1., .98, .96], vlas=[1., .95, .9], barvy=[('bunda', [92., 82, 66]), ('prouzky', [150., 150, 152])], chuze='08_04.bvh'),
    pan3=dict(K=1, H=1.73, pohl='male', vek=(("old", 1.),), odev='male_elegantsuit01', boty='shoes01', bton=[.28, .27, .28], vlasy='short01', kuze='old_caucasian_male/textures/old_lightskinned_male_diffuse.png', ton=[1., .98, .96], vlas=[5.5, 5.5, 5.4], barvy=[('oblek', [70., 74, 84])], chuze='07_04.bvh'),
    pani1=dict(K=1, H=1.68, pohl='female', vek=(("young", 1.),), odev='female_casualsuit01', boty='shoes05', vlasy='ponytail01', kuze='young_caucasian_female/textures/young_lightskinned_female_diffuse.png', ton=[1., .98, .96], vlas=[1.25, 1.4, 1.5], barvy=[('tricko', [212., 204, 190])], chuze='08_04.bvh'),
    pani2=dict(K=1, H=1.71, pohl='female', vek=(("young", .7), ("old", .3)), odev='female_elegantsuit01', boty='shoes03', vlasy='bob01', kuze='middleage_caucasian_female/textures/middleage_lightskinned_female_diffuse.png', ton=[1., .98, .96], vlas=[1.0, 1.2, 1.25], barvy=[('prouzky', [196., 188, 178]), ('sukne', [70., 60, 56])], chuze='07_04.bvh'),
    pani3=dict(K=1, H=1.63, pohl='female', vek=(("old", .8), ("young", .2)), odev='male_casualsuit05', boty='shoes06', vlasy='bob02', kuze='old_caucasian_female/textures/old_lightskinned_female_diffuse.png', ton=[1., .98, .96], vlas=[1., 1., 1.], barvy=[('bunda', [118., 54, 58]), ('prouzky', [190., 184, 170]), ('dziny', [.45, .45, .5])], chuze='08_04.bvh'))[KDO]
H = OS['H']; KOLEM = OS.get('K'); DITE = KDO != 'muz' and not KOLEM; PO = OS['pohl']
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
for age, w in OS['vek']:
    target(f"macrodetails/caucasian-{PO}-{age}", w)
    target(f"macrodetails/universal-{PO}-{age}-averagemuscle-averageweight", w * .75); target(f"macrodetails/universal-{PO}-{age}-averagemuscle-maxweight", w * .1); target(f"macrodetails/universal-{PO}-{age}-maxmuscle-averageweight", w * .15)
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
parts['odev'] = proxy(f"clothes/{OS['odev']}/{OS['odev']}.json")
if OS['boty']: parts['boty'] = proxy(f"clothes/{OS['boty']}/{OS['boty']}.json")
parts['vlasy'] = proxy(f"hair/{OS['vlasy']}/{OS['vlasy']}.json")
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
for p in ('odev', 'boty'):
    if p in parts: hide |= parts[p]['dele'][:len(V)]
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
# x = vlevo postavy, y = nahoru, z = dopředu. Prsty jsou pokrčené už v základní síti, zbytek řídí animace
for sd in 'LR':                                   # prsty lehce pokrčené
    for k in range(2, 6):
        a, b = J[B[f'finger{k}-1.{sd}']['head']], J[B[f'finger{k}-3.{sd}']['tail']]; d = b - a; side = J[B[f'finger2-1.{sd}']['head']] - J[B[f'finger5-1.{sd}']['head']]
        for q, g in ((1, 14 + 4 * k), (2, 20 + 4 * k), (3, 14)): add(f'finger{k}-{q}.{sd}', side if sd == 'L' else -side, -g)
for sd in 'LR':
    t = J[B[f'finger1-3.{sd}']['tail']] - J[B[f'finger1-1.{sd}']['head']]; u = J[B[f'finger2-1.{sd}']['tail']] - J[B[f'finger2-1.{sd}']['head']]; ax = np.cross(t, u); add(f'finger1-1.{sd}', ax, 16); add(f'finger1-2.{sd}', ax, 12); add(f'finger1-3.{sd}', ax, 14)
G = {}
def glob(b):
    if b in G: return G[b]
    j = J[B[b]['head']]; R = pose.get(b, np.eye(3)); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = j - R @ j; p = B[b]['parent']; G[b] = glob(p) @ M if p else M; return G[b]
GM = np.stack([glob(b) for b in names])
def vahy(p):
    w = np.maximum((VW[p['R']] * p['W'][..., None]).sum(1), 0); return w / np.maximum(w.sum(1, keepdims=True), 1e-9)
def skin(p):                                       # základní síť (jen pokrčené prsty)
    return np.einsum('vij,vj->vi', np.einsum('vb,bij->vij', vahy(p), GM), np.c_[p['P'], np.ones(len(p['P']))])[:, :3]
# ---- pohyb: záznam CMU převedený na tuto kostru ----
from scipy.spatial.transform import Rotation as Ro
def bvh(path):
    L = open(path).read().split('\n'); N = []; st = []; i = 0
    while not L[i].startswith('MOTION'):
        w = L[i].split()
        if w and w[0] in ('ROOT', 'JOINT', 'End'): N.append(dict(n=w[1] if w[0] != 'End' else st[-1]['n'] + '_end', p=N.index(st[-1]) if st else -1, ch=[])); cur = N[-1]
        elif w and w[0] == '{': st.append(cur)
        elif w and w[0] == '}': st.pop(); cur = st[-1] if st else None
        elif w and w[0] == 'OFFSET': cur['o'] = np.array([float(x) for x in w[1:4]])
        elif w and w[0] == 'CHANNELS': cur['ch'] = w[2:]
        i += 1
    dt = float(L[i + 2].split()[2]); D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()]); c = 0; Gb = {}; Pb = {}; nm = [b['n'] for b in N]
    for b in N:
        k = len(b['ch']); d = D[:, c:c + k]; c += k; off = np.tile(b['o'], (len(D), 1)); rc = [j for j, q in enumerate(b['ch']) if q.endswith('rotation')]
        if k == 6: off = d[:, :3]
        q = Ro.from_euler(''.join(b['ch'][j][0] for j in rc), d[:, rc], degrees=True) if rc else Ro.identity(len(D))
        if b['p'] < 0: Gb[b['n']] = q; Pb[b['n']] = off
        else: a = nm[b['p']]; Pb[b['n']] = Pb[a] + Gb[a].apply(off); Gb[b['n']] = Gb[a] * q
    return dt, Gb, Pb
FPS = 15
LGM = 8.60512287                                         # délka nohy dospělé postavy v jednotkách MakeHuman
KO = ['root', 'spine05', 'spine03', 'spine01', 'neck01', 'head'] + [f'{b}.{sd}' for sd in 'LR' for b in ('clavicle', 'upperarm01', 'lowerarm01', 'lowerarm02', 'wrist', 'upperleg01', 'lowerleg01', 'foot')]
def nad(b):
    while b and b not in KO: b = B[b]['parent']
    return b or 'root'
RO = {b: (nad(B[b]['parent']) if b != 'root' else None) for b in KO}; KO.sort(key=lambda b: (lambda f: f(f, b))(lambda f, x: 0 if RO[x] is None else 1 + f(f, RO[x])))
J0 = {b: J[B[b]['head']] for b in KO}
SL = np.zeros((len(names), len(KO)))
for i, b in enumerate(names): SL[i, KO.index(nad(b))] = 1
def mezi(a, b):                                    # nejkratší otočení směru a do směru b
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); c = np.cross(a, b); s_ = np.linalg.norm(c); return Ro.from_rotvec(c / max(s_, 1e-9) * np.arctan2(s_, a @ b))
def prumer(a, b, t): return a * Ro.from_rotvec((a.inv() * b).as_rotvec() * t)
def vyhlad(q, n):
    x = q.as_quat(); x *= np.where(np.cumsum(np.r_[0, (np.sum(x[1:] * x[:-1], 1) < 0)]) % 2, -1, 1)[:, None]; k = np.hanning(n + 2)[1:-1]; k /= k.sum(); p = np.pad(x, ((n // 2, n // 2), (0, 0)), 'edge'); return Ro.from_quat(np.stack([np.convolve(p[:, i], k, 'valid') for i in range(4)], 1))
def klip(f, t0, t1, tempo):
    dt, Gb, Pb = bvh(f"{BV}/{f}"); tt = np.arange(0, (t1 - t0) / tempo, 1 / FPS) * tempo + t0; ii = np.clip((tt / dt).astype(int), 1, None)
    R = {k: vyhlad(q, 25)[ii] * q[0].inv() for k, q in Gb.items()}
    P = {k: np.stack([np.convolve(np.pad(p[:, i], 20, 'edge'), np.ones(41) / 41, 'valid') for i in range(3)], 1)[ii] for k, p in Pb.items()}
    T0 = {k: p[0] for k, p in Pb.items()}
    nohy = (P['LeftFoot'] + P['RightFoot']) / 2; m = (P['LeftUpLeg'] - P['RightUpLeg']).mean(0); yaw = Ro.from_euler('y', np.arctan2(m[2], m[0])); lg = np.linalg.norm(T0['LeftUpLeg'] - T0['LeftLeg']) + np.linalg.norm(T0['LeftLeg'] - T0['LeftFoot'])
    O = {k: yaw * r for k, r in R.items()}; panev = yaw.apply((P['LeftUpLeg'] + P['RightUpLeg']) / 2 - nohy.mean(0)) / lg
    return dict(O=O, panev=panev, T0=T0, n=len(ii))
def prevod(K):
    n = K['n']; O = K['O']; T0 = K['T0']; Gt = {}
    Gt['root'] = O['Hips']; Gt['spine05'] = prumer(O['Hips'], O['LowerBack'], .6); Gt['spine03'] = prumer(O['LowerBack'], O['Spine'], .6); Gt['spine01'] = prumer(O['Spine'], O['Spine1'], .6)
    for b, k in (('root', .6), ('spine05', .6), ('spine03', .5), ('spine01', .45)):                      # vzpřímená záda: předklon herce pryč, drobné pohyby zůstávají
        e = Gt[b].as_euler('YXZ', degrees=True); e[:, 1] = (e[:, 1] - e[:, 1].mean()) * k + (0 if b != 'spine01' else -1.5); e[:, 2] *= .8; Gt[b] = Ro.from_euler('YXZ', e, degrees=True)
    e = (Gt['spine01'].inv() * O['Head']).as_euler('YXZ', degrees=True); st = e.mean(0); tr = Gt['spine01'].as_euler('YXZ', degrees=True)[:, 1].mean()                    # hlava: otočení, sklon a úklon zvlášť a tlumeně
    e = np.stack([(e[:, 0] - st[0]) * .7, (e[:, 1] - st[1]) * .3 - tr + 2, (e[:, 2] - st[2]) * .3], 1); e[:, 0] = 38 * np.tanh(e[:, 0] / 38); e[:, 1] = np.clip(e[:, 1], -tr - 5, -tr + 9)
    Gt['head'] = Gt['spine01'] * Ro.from_euler('YXZ', e, degrees=True); Gt['neck01'] = Gt['spine01'] * Ro.from_euler('YXZ', e * [.35, .45, .4], degrees=True)
    for sd, S in (('L', 'Left'), ('R', 'Right')):
        def A(a, b, u, v): return mezi(J[B[b]['head']] - J[B[a]['head']], T0[v] - T0[u])
        Gt[f'clavicle.{sd}'] = prumer(Gt['spine01'], O[S + 'Shoulder'], .6)
        ru = O[S + 'Arm'] * A(f'upperarm01.{sd}', f'lowerarm01.{sd}', S + 'Arm', S + 'ForeArm'); rf = O[S + 'ForeArm'] * A(f'lowerarm01.{sd}', f'wrist.{sd}', S + 'ForeArm', S + 'Hand'); rh = O[S + 'Hand'] * A(f'lowerarm01.{sd}', f'wrist.{sd}', S + 'ForeArm', S + 'Hand')
        rf = prumer(rf, ru * mezi(J[B[f'wrist.{sd}']['head']] - J[B[f'lowerarm01.{sd}']['head']], J[B[f'lowerarm01.{sd}']['head']] - J[B[f'upperarm01.{sd}']['head']]), .3)      # předloktí o něco volněji
        sg = 1 if sd == 'L' else -1; ven = Ro.from_euler('z', RUCE * sg, degrees=True)
        Gt[f'upperarm01.{sd}'] = ven * ru; Gt[f'lowerarm01.{sd}'] = ven * rf; osa = J[B[f'wrist.{sd}']['head']] - J[B[f'lowerarm01.{sd}']['head']]; Gt[f'wrist.{sd}'] = prumer(Gt[f'lowerarm01.{sd}'], ven * rh, .25) * Ro.from_rotvec(osa / np.linalg.norm(osa) * np.radians(TOC * sg)); Gt[f'lowerarm02.{sd}'] = prumer(Gt[f'lowerarm01.{sd}'], Gt[f'wrist.{sd}'], .5)
    return Gt, K['panev']
TOC = 14                                           # dlaně k stehnům
RUCE = 3                                            # ruce o pár stupňů dál od těla než v záznamu (tričko)
def spoj(a, b, m):                                  # navázání dvou úseků prolnutím m snímků
    (Ga, Pa), (Gb_, Pb_) = a, b; t = (lambda x: x * x * (3 - 2 * x))((np.arange(m) + 1) / (m + 1)); G2 = {}
    for k in Ga:
        mid = Ro.concatenate([prumer(Ga[k][len(Pa) - m + i], Gb_[k][i], t[i]) for i in range(m)]); G2[k] = Ro.concatenate([Ga[k][:len(Pa) - m], mid, Gb_[k][m:]])
    return G2, np.concatenate([Pa[:len(Pa) - m], Pa[len(Pa) - m:] * (1 - t[:, None]) + Pb_[:m] * t[:, None], Pb_[m:]])
def smycka(a, m):
    G1, P1 = a; n = len(P1); x = spoj(({k: q[n - m:] for k, q in G1.items()}, P1[n - m:]), ({k: q[:m] for k, q in G1.items()}, P1[:m]), m); return {k: Ro.concatenate([x[0][k], q[m:n - m]]) for k, q in G1.items()}, np.concatenate([x[1], P1[m:n - m]])
kl = [prevod(klip('139_02.bvh', .3, 7.7, .72)), prevod(klip('113_21.bvh', .4, 11.2, .85))]
kl[1] = (kl[1][0], kl[1][1] - kl[1][1].mean(0) + kl[0][1].mean(0)); GA, PAN = smycka(spoj(*kl, 24), 24); NF = len(PAN); print('animace', NF, 'snímků', NF / FPS, 's')
# nohy: chodidla stojí na místě, kolena se dopočítají z polohy pánve
KY = {}; LG = {sd: (np.linalg.norm(J0[f'lowerleg01.{sd}'] - J0[f'upperleg01.{sd}']), np.linalg.norm(J0[f'foot.{sd}'] - J0[f'lowerleg01.{sd}'])) for sd in 'LR'}; lgm = sum(LG['L']); SC = lgm / LGM; print('noha', lgm, 'poměr k dospělému', SC)
for sd, x, z, yaw in (('L', 1.08, .25, 11), ('R', -1.0, -.35, -14)): x *= SC; z *= SC; KY[sd] = (np.array([x, J0[f'foot.{sd}'][1], z + J0['foot.L'][2]]), Ro.from_euler('y', yaw, degrees=True))
stred = (J0['upperleg01.L'] + J0['upperleg01.R']) / 2; pan = PAN * lgm; pan = (pan - pan.mean(0)) * [1, 1, .6] + [0, 0, (KY['L'][0][2] + KY['R'][0][2]) / 2 + stred[2] - J0['foot.L'][2] + .2 * SC]
def kycle(sd): return pan + GA['root'].apply(J0[f'upperleg01.{sd}'] - stred)
dy = np.stack([KY[sd][0][1] + np.sqrt((.9985 * sum(LG[sd])) ** 2 - ((kycle(sd) - KY[sd][0])[:, [0, 2]] ** 2).sum(1)) - kycle(sd)[:, 1] for sd in 'LR'], 1); dy = np.minimum(dy.min(1), dy.mean(1) - .04 * SC)
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
dy = gaussian_filter1d(minimum_filter1d(dy, 9, mode='wrap'), 4, mode='wrap'); pan[:, 1] += dy; POHYB = pan - GA['root'].apply(stred - J0['root'])
def baze(d, f): d = d / np.linalg.norm(d, axis=-1, keepdims=True); x = np.cross(d, f); x /= np.linalg.norm(x, axis=-1, keepdims=True); return np.stack([x, d, np.cross(x, d)], -1)
for sd in 'LR':
    h = kycle(sd); a, nq = KY[sd]; l1, l2 = LG[sd]; v = a - h; d = np.linalg.norm(v, axis=1, keepdims=True); u = v / d; f = nq.apply([0, 0, 1.]); f = f - u * (u @ f)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); c = (l1 ** 2 + d ** 2 - l2 ** 2) / (2 * l1 * d); kn = h + u * l1 * c + f * l1 * np.sqrt(np.maximum(0, 1 - c * c))
    for b, p0, p1, t0, t1 in ((f'upperleg01.{sd}', h, kn, J0[f'upperleg01.{sd}'], J0[f'lowerleg01.{sd}']), (f'lowerleg01.{sd}', kn, a, J0[f'lowerleg01.{sd}'], J0[f'foot.{sd}'])): GA[b] = Ro.from_matrix(baze(p1 - p0, np.tile(nq.apply([0, 0, 1.]), (NF, 1))) @ baze((t1 - t0)[None], np.array([[0, 0, 1.]]))[0].T)
    GA[f'foot.{sd}'] = Ro.concatenate([nq] * NF)
dech = np.sin(np.arange(NF) / NF * 2 * np.pi * round(NF / FPS / 4.2))                                                     # dýchání asi čtrnáctkrát za minutu
GA['spine01'] = GA['spine01'] * Ro.from_euler('x', (-.9 * dech)[:, None], degrees=True)
for sd, sg in (('L', 1), ('R', -1)): GA[f'clavicle.{sd}'] = GA[f'clavicle.{sd}'] * Ro.from_euler('z', (1.3 * dech * sg)[:, None], degrees=True)
LOK = {b: (GA[b] if RO[b] is None else GA[RO[b]].inv() * GA[b]).as_quat() for b in KO}
for b, q in LOK.items(): q *= np.where(np.cumsum(np.r_[0, (np.sum(q[1:] * q[:-1], 1) < 0)]) % 2, -1, 1)[:, None]
# ---- pohyb na místě: chůze, běh, poskakování (nohy podle záznamu, výška pánve podle chodidel) ----
LOKO = [('postoj', FPS, LOK, POHYB, 0.)]
def pohyb(jm, f, t0, t1, fps=30, smyc=None, predklon=0., m=5, ruce=0.):
    dt, Gb, Pb = bvh(f"{BV}/{f}"); t1 = min(t1, (len(Pb['Hips']) - 1) * dt); tt = np.arange(t0, t1, 1 / fps); ii = np.clip((tt / dt).round().astype(int), 1, len(Pb['Hips']) - 1); T0 = {k: p[0] for k, p in Pb.items()}
    R = {k: vyhlad(q, 7)[ii] * q[0].inv() for k, q in Gb.items()}; P = {k: p[ii] for k, p in Pb.items()}
    if smyc:                                                              # délka jednoho cyklu: nejpodobnější snímek nohou a rukou
        a, b = int(smyc[0] * fps), int(smyc[1] * fps); K_ = ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftArm', 'RightArm'); best = min(((sum((R[k][i].inv() * R[k][i + n]).magnitude() for k in K_), i, n) for n in range(a, b) for i in range(0, len(ii) - n - m)), key=lambda x: x[0]); _, i0, n = best
        R = {k: q[i0:i0 + n + m] for k, q in R.items()}; P = {k: p[i0:i0 + n + m] for k, p in P.items()}; print(jm, 'cyklus', n / fps, 's, rozdíl', round(best[0], 2))
    N = len(P['Hips']); mv = (P['LeftUpLeg'] - P['RightUpLeg']).mean(0); yaw = Ro.from_euler('y', np.arctan2(mv[2], mv[0])); lg = np.linalg.norm(T0['LeftUpLeg'] - T0['LeftLeg']) + np.linalg.norm(T0['LeftLeg'] - T0['LeftFoot'])
    O = {k: yaw * q for k, q in R.items()}; Gt, _ = prevod(dict(n=N, O=O, T0=T0, panev=np.zeros((N, 3))))
    if predklon:
        for b, w in (('spine03', .5), ('spine01', 1.)): Gt[b] = Ro.from_euler('x', predklon * w, degrees=True) * Gt[b]
        for b in ('neck01', 'head'): Gt[b] = Ro.from_euler('x', predklon * .4, degrees=True) * Gt[b]
    kot = []
    for sd, S in (('L', 'Left'), ('R', 'Right')):
        for b, c, u, v in ((f'upperleg01.{sd}', f'lowerleg01.{sd}', 'UpLeg', 'Leg'), (f'lowerleg01.{sd}', f'foot.{sd}', 'Leg', 'Foot')): Gt[b] = O[S + u] * mezi(J0[c] - J0[b], T0[S + v] - T0[S + u])
        Gt[f'foot.{sd}'] = O[S + 'Foot']; h = Gt['root'].apply(J0[f'upperleg01.{sd}'] - J0['root']) + Gt[f'upperleg01.{sd}'].apply(J0[f'lowerleg01.{sd}'] - J0[f'upperleg01.{sd}']) + Gt[f'lowerleg01.{sd}'].apply(J0[f'foot.{sd}'] - J0[f'lowerleg01.{sd}'])
        an = J0[f'foot.{sd}']; pod = an[1] - ZEM
        for q in ([0, -pod, -.55 * SC], [0, -pod, 1.45 * SC]): kot.append((h + Gt[f'foot.{sd}'].apply(q))[:, 1])          # pata a špička
    dole = np.min(kot, 0); sc = lgm / lg; md = np.min([P[k][:, 1] - T0[k][1] for k in ('LeftFoot', 'LeftToeBase', 'RightFoot', 'RightToeBase')], 0) * sc; md = np.maximum(md - np.percentile(md, 25), 0); md[md < .1 * SC] = 0
    h = yaw.apply((P['LeftUpLeg'] + P['RightUpLeg']) / 2); t = np.arange(N); v = np.polyfit(t, h, 1)[0] * fps; hh = (h - np.stack([np.polyval(np.polyfit(t, h[:, i], 1), t) for i in range(3)], 1)) * sc * (.8 if smyc else .35)
    y = gaussian_filter1d(ZEM - dole + md, .8, mode='nearest'); st_ = (J0['upperleg01.L'] + J0['upperleg01.R']) / 2; pz = np.stack([hh[:, 0], y, hh[:, 2] + POS0Z], 1)
    G1, P1 = smycka((Gt, pz), m); L = {b: (G1[b] if RO[b] is None else G1[RO[b]].inv() * G1[b]).as_quat() for b in KO}
    for q in L.values(): q *= np.where(np.cumsum(np.r_[0, (np.sum(q[1:] * q[:-1], 1) < 0)]) % 2, -1, 1)[:, None]
    sp = float(np.hypot(v[0], v[2]) * sc); LOKO.append((jm, fps, L, P1, sp)); print(jm, len(P1) / fps, 's')
ZEM = min(parts.get('boty', parts['odev'])['P'][:, 1]); POS0Z = (KY['L'][0][2] + KY['R'][0][2]) / 2 + .4 * SC
if DITE: pohyb('chuze', '08_04.bvh', .2, 3.8, smyc=(.9, 1.4)); pohyb('beh', '16_35.bvh', 0, 1.3, smyc=(.55, .9), predklon=5, m=4); pohyb('skok', '49_02.bvh', 1., 4.2, smyc=(.6, 1.6)); pohyb('radost', '79_69.bvh', .3, 6.5, m=12)
else: pohyb('chuze', OS.get('chuze', '07_04.bvh'), .2, 3.6, smyc=(.9, 1.5))
if KDO == 'muz': pohyb('beh', '09_01.bvh', 0, 9, smyc=(.55, .95), m=4)      # běh vlastního těla (telo.js)
# ---- atlas 1024 ----
def img(p, s, m='RGBA'): return Image.open(p).convert(m).resize((s, s), Image.LANCZOS)
AT = Image.new('RGBA', (1024, 1024), (128, 110, 100, 255)); C = {}
def put(k, im, x, y): AT.paste(im, (x, y)); C[k] = (x, y, im.size[0])
import glob
ks = f"{PK}/skins/{OS['kuze']}"; ks = ks if ks.endswith('.png') else sorted(glob.glob(ks + '/textures/*diffuse*.png') + glob.glob(ks + '/textures/*.png'))[0]; sk = np.asarray(img(ks, 512), float).copy(); sk[..., :3] *= OS['ton']; put('telo', Image.fromarray(np.clip(sk, 0, 255).astype(np.uint8)), 0, 0)
sh = Image.open(f"{PK}/proxies/clothes/{OS['odev']}/textures/{OS['odev']}_diffuse.png").convert('RGB'); _ot = f"{PK}/proxies/clothes/{OS['odev']}/textures/{OS['odev']}_"; ao = (Image.open(_ot + 'ao.png') if os.path.exists(_ot + 'ao.png') else Image.new('L', (512, 512), 255)).convert('L'); a = np.asarray(sh, float); g = np.asarray(ao, float)[..., None] / 255
nm = np.asarray((Image.open(_ot + 'normal.png') if os.path.exists(_ot + 'normal.png') else Image.new('RGB', (512, 512), (128, 128, 255))).convert('RGB'), float) / 127.5 - 1
nm /= np.linalg.norm(nm, axis=2, keepdims=True); fold = np.clip((nm @ np.array([-.25, .45, .86]))[..., None] / .86, .55, 1.25)       # záhyby látky z normálové mapy přímo do barvy
if KOLEM:                                           # vlastní barvy oblečení: jas látky zůstane, odstín se vymění
    a = np.asarray(sh.resize((512, 512), Image.LANCZOS), float); g = np.asarray(ao.resize((512, 512)), float)[..., None] / 255; fold = np.asarray(Image.fromarray((fold[..., 0] * 200).clip(0, 255).astype(np.uint8)).resize((512, 512)), float)[..., None] / 200
    yy, xx = np.mgrid[:512, :512] / 512.; L_ = a.mean(2); st = a.max(2) - a.min(2); cer = a[..., 0] - a[..., 1]
    def obl(k):
        if k == 'kosile': return ~((xx > .36) & (xx < .72) & (yy < .97)) & ~((xx < .33) & (yy < .30)) & ~((xx > .70) & (yy < .22))
        if k == 'tricko': return (yy < .425) | ((xx > .72) & (yy > .57))
        bx = lambda *B: np.any([(xx > x0) & (xx < x1) & (yy > y0) & (yy < y1) for x0, y0, x1, y1 in B], 0)
        kal = (yy > .56) & (xx < .595); pr = bx((0, .11, .155, .168), (0, .168, .21, .23), (.555, 0, .705, .31), (.83, .27, 1, .55), (.595, .55, .80, .64)); suk = (((yy < .51) | ((yy < .55) & (xx > .17))) & (xx < .76)) | ((yy > .37) & (yy < .55) & (xx > .5) & (xx < .79))
        if k == 'bunda': return ~kal & ~pr
        if k == 'prouzky': return pr if OS['odev'] == 'male_casualsuit05' else ~suk
        if k == 'sukne': return suk
        if k == 'dziny': return (yy > .56) & (xx < .60)
        if k == 'oblek': return (L_ < 90)
    if OS['odev'] == 'female_casualsuit01': dz = (yy > .43) & ~obl('tricko'); a[dz & (st < 26) & (L_ > 120)] = np.median(a[dz & (st > 40)], 0) * .9      # roztřepený okraj nohavic bez podkladu
    o = a.copy()
    for k_, bar in OS['barvy']:
        m_ = obl(k_); bar = np.array(bar)
        if k_ == 'dziny': o[m_] = np.repeat(L_[m_][:, None], 3, 1) * bar * 1.5; continue
        jas = L_ / max(8., np.median(L_[m_ & (L_ > 6)]))
        if k_ == 'tricko': jas = np.where(st > 90, 1., 1.); jas = np.asarray(Image.fromarray((jas * 200).astype(np.uint8)), float) / 200
        if k_ == 'prouzky': jas = .80 + .20 * np.clip((L_ - 30) / 90, 0, 1)                   # jemný proužek
        o[m_] = (bar * np.clip(jas, .35, 1.45)[..., None])[m_]
    o = o * (fold if k_ != 'oblek' else 1.) * (.45 + .55 * g); put('odev', Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert('RGBA'), 512, 0)
else:
    tee = np.zeros((512, 512, 1)); tee[:206] = 1; sat = a.max(2) - a.min(2); tee[206:240][(sat < 14)[206:240]] = 1
    lum = a.mean(2) / 214
    for x0, y0, x1, y1 in ((96, 52, 152, 88), (222, 54, 322, 108), (370, 72, 392, 94)): lum[y0:y1, x0:x1] = 1                                     # bez potisku
    lum = np.asarray(Image.fromarray(np.clip(lum * 200, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), float)[..., None] / 200
    jeans = a * np.array([.8, .84, .9]) * .86
    if DITE:                                            # tričko přebarvené z modré, potisk pryč
        hs = a.max(2) - a.min(2); tee = np.zeros((512, 512)); tee[:212] = 1
        lum = np.full((512, 512, 1), 1.); lem = ((a[..., 0] > 190) & (a[..., 2] < 90)) | ((a[..., 2] > 100) & (a[..., 0] < 30)); lem[52:116, 250:320] = False
        lum[..., 0] = np.asarray(Image.fromarray((np.where(lem, .72, 1.) * 200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), float) / 200; tee = tee[..., None]; jeans = a * np.array(OS['kalhoty'])
    o = (np.array(OS.get('tricko', [78., 98, 92])) * np.clip(lum, .5, 1.1) * tee + jeans * (1 - tee)) * fold * (.5 + .5 * g); put('odev', Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).convert('RGBA'), 512, 0)
if OS['boty']: bt = np.asarray(img(f"{PK}/proxies/clothes/{OS['boty']}/textures/{OS['boty']}_diffuse.png", 256), float) * [*OS.get('bton', (1, 1, 1)), 1]; bt[212:, 192:, :3] = np.where(OS['odev'] == 'female_casualsuit01', [52., 82, 108], bt[212:, 192:, :3]); put('boty', Image.fromarray(np.clip(bt, 0, 255).astype(np.uint8)), 0, 512)
put('oci', img(f"{MH}/eyes/materials/brown_eye.png", 128), 0, 768); eb = np.asarray(img(f"{PK}/proxies/eyebrows/eyebrow001/textures/eyebrow001.png", 128), float).copy(); eb[..., :3] = [74, 54, 40]; eb[..., 3] = np.clip(eb[..., 3] * (1. if DITE else 1.7), 0, 255); eb[..., :3] = [118, 88, 62] if DITE else eb[..., :3]; put('oboci', Image.fromarray(eb.astype(np.uint8)), 128, 768)
vl = np.asarray(img(f"{PK}/proxies/hair/{OS['vlasy']}/textures/{OS['vlasy']}_diffuse.png", 512), float).copy(); vl[..., :3] = np.clip(vl[..., :3] * OS.get('vlas', [1, 1, 1]), 0, 255); put('vlasy', Image.fromarray(vl.astype(np.uint8)), 512, 512)
if KOLEM: AT = AT.resize((512, 512), Image.LANCZOS)
bA = io.BytesIO(); AT.save(bA, 'WEBP', quality=90, alpha_quality=95, method=6, exact=True)
# ---- sestavení ----
def build(ks):
    P = []; N = []; U = []; I = []; WW = []; b = 0
    for k in ks:
        p = parts[k]; Q = skin(p); f = p['F']; T = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); Tt = np.concatenate([p['T'][:, [0, 1, 2]], p['T'][:, [0, 2, 3]]])
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T = T[ok]; Tt = Tt[ok]
        fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); vn = np.zeros_like(Q); [np.add.at(vn, T[:, i], fn) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        pr = np.stack([T.ravel(), Tt.ravel()], 1); u, inv = np.unique(pr, axis=0, return_inverse=True); uv = p['UV'][u[:, 1]].copy(); uv = np.clip(uv, .002, .998); x, y, sz = C[k]
        uv = np.stack([(x + uv[:, 0] * sz) / 1024, (y + (1 - uv[:, 1]) * sz) / 1024], 1); P.append(Q[u[:, 0]]); WW.append((vahy(p) @ SL)[u[:, 0]]); N.append(vn[u[:, 0]]); U.append(uv); I.append(inv.reshape(-1, 3) + b); b += len(u)
    return [np.concatenate(z) for z in (P, N, U, I, WW)]
A = build([q for q in ('telo', 'odev', 'boty', 'oci') if q in parts]); Hh = build(['vlasy', 'oboci'])
bot = A[0][:, 1].min(); body = skin(parts['telo']); top = body[np.unique(parts['telo']['F'])][:, 1].max(); k = H / (top - bot); print('výška v jednotkách MakeHuman', top - bot, 'měřítko', k)
cx, cz = 0, (KY['L'][0][2] + KY['R'][0][2]) / 2 + .4 * SC; POS = np.array([cx, bot, cz])
bufs = []; acc = []; views = []; off = 0
def view(raw, target=None):
    global off
    pad = -len(raw) % 4; bufs.append(raw + b'\0' * pad); v = dict(buffer=0, byteOffset=off, byteLength=len(raw))
    if target: v['target'] = target
    views.append(v); off += len(raw) + pad; return len(views) - 1
def accs(a, t, ct, target, mm=False, nz=False):
    d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=t)
    if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
    if nz: d['normalized'] = True
    acc.append(d); return len(acc) - 1
prim = []
for m, (P, N, U, I, WW) in enumerate((A, Hh)):
    P = np.stack([(P[:, 0] - cx) * k, (P[:, 1] - bot) * k, (P[:, 2] - cz) * k], 1).astype(np.float32); print(['tělo', 'vlasy'][m], len(P), 'bodů', len(I), 'trojúhelníků', P.min(0), P.max(0))
    o4 = np.argsort(-WW, 1)[:, :4]; w4 = np.take_along_axis(WW, o4, 1); w4 /= w4.sum(1, keepdims=True); w8 = np.floor(w4 * 255 + .5); w8[:, 0] += 255 - w8.sum(1); o4 = np.where(w8 > 0, o4, 0)
    prim.append(dict(attributes=dict(JOINTS_0=accs(o4.astype(np.uint8), 'VEC4', 5121, 34962), WEIGHTS_0=accs(w8.astype(np.uint8), 'VEC4', 5121, 34962, nz=True), POSITION=accs(P, 'VEC3', 5126, 34962, True), NORMAL=accs(N.astype(np.float32), 'VEC3', 5126, 34962), TEXCOORD_0=accs(U.astype(np.float32), 'VEC2', 5126, 34962)), indices=accs(I.ravel().astype(np.uint16 if len(P) < 65536 else np.uint32), 'SCALAR', 5123 if len(P) < 65536 else 5125, 34963), material=m))
iv = view(bA.getvalue())
ibm = np.tile(np.eye(4, dtype=np.float32), (len(KO), 1, 1)); ibm[:, 3, :3] = [-(J0[b] - POS) * k for b in KO]                  # po sloupcích
sk0 = accs(ibm.reshape(-1, 16), 'MAT4', 5126, None); anim = []
nd = [dict(name='postava', children=[1, 2, 3]), dict(name='clovek', mesh=0, skin=0), dict(name='clovek_vlasy', mesh=1, skin=0)]
for b in KO: t = (J0[b] - (POS if RO[b] is None else J0[RO[b]])) * k; nd.append(dict(name='k_' + b.replace('.', '_'), translation=t.tolist(), rotation=LOK[b][0].tolist()))
for i, b in enumerate(KO):
    ch = [3 + j for j, c in enumerate(KO) if RO[c] == b]
    if ch: nd[3 + i]['children'] = ch
nd[3]['translation'] = ((POHYB[0] - POS) * k).tolist()
for jm, fps, L, Pz, sp in LOKO:
    n = len(Pz); tm = accs((np.arange(n + 1) / fps).astype(np.float32)[:, None], 'SCALAR', 5126, None, True); kan = []; vz = []
    for i, b in enumerate(KO):
        q = np.r_[L[b], L[b][:1]]; q[-1] *= np.sign(q[-1] @ q[-2])
        vz.append(dict(input=tm, output=accs(q.astype(np.float32), 'VEC4', 5126, None), interpolation='LINEAR')); kan.append(dict(sampler=len(vz) - 1, target=dict(node=3 + i, path='rotation')))
    vz.append(dict(input=tm, output=accs(((np.r_[Pz, Pz[:1]] - POS) * k).astype(np.float32), 'VEC3', 5126, None), interpolation='LINEAR')); kan.append(dict(sampler=len(vz) - 1, target=dict(node=3, path='translation')))
    anim.append(dict(name=jm, channels=kan, samplers=vz, extras=dict(rychlost=round(sp * k, 3)))); print(jm, 'rychlost', round(sp * k, 2), 'm/s')
g = dict(asset=dict(version='2.0', generator='clovek.py', copyright='MakeHuman, CC0 1.0; pohyb mocap.cs.cmu.edu'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0], extras=dict(rychlosti={a[0]: round(a[4] * k, 3) for a in LOKO}))], nodes=nd, skins=[dict(joints=list(range(3, 3 + len(KO))), skeleton=3, inverseBindMatrices=sk0)], animations=anim, meshes=[dict(name='clovek', primitives=[prim[0]]), dict(name='clovek_vlasy', primitives=[prim[1]])],
         materials=[dict(name='clovek', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.72)), dict(name='clovek_vlasy', doubleSided=True, alphaMode='MASK', alphaCutoff=.42, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.62))],
         textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=0)))], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], images=[dict(bufferView=iv, mimeType='image/webp')], accessors=acc, bufferViews=views, buffers=[dict(byteLength=off)])
js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); bn = b''.join(bufs)
open(OUT, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bn)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bn), b'BIN\0') + bn); print('hotovo', OUT, 28 + len(js) + len(bn))
