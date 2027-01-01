"""Vymění obrázky v modely/interier.glb za nově spočítané z textury.py, bez nového sestavení interiéru. Spustit po úpravě textury.py.
    python3 foto_vymena.py"""
import io, json, os, struct, sys
import textury as T
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'modely', 'interier.glb'); b = open(p, 'rb').read(); nj = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + nj]); B = b[28 + nj:]
def jpg(i, q=87): o = io.BytesIO(); i.convert('RGB').save(o, 'JPEG', quality=q, subsampling=1, optimize=True); return o.getvalue()
vym, pov, norm = {}, {}, {}
def pridej(d): J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d))); vym[len(J['bufferViews']) - 1] = d; J['images'].append(dict(bufferView=len(J['bufferViews']) - 1, mimeType='image/jpeg')); J['textures'].append({**J['textures'][0], 'source': len(J['images']) - 1}); return len(J['textures']) - 1
for m in J['materials']:
    n = m['name'].removeprefix('dup_'); r = m.get('pbrMetallicRoughness', {}); t = r.get('baseColorTexture')
    if not t or n not in T.VSE: continue
    bv = J['images'][J['textures'][t['index']]['source']]['bufferView']; kl = T.VSE[n][1]
    if kl not in ('vzor', 'obrazy', 'rohoz', 'zelene', 'kremove'):
        assert pov.setdefault(bv, kl) == kl, (n, kl, pov[bv])
        if bv not in vym: vym[bv] = jpg(T.tex(n)); print(n, B and J['bufferViews'][bv]['byteLength'], '->', len(vym[bv]))
    if n in T.NORM and 'normalTexture' not in m:
        if n not in norm: norm[n] = pridej(jpg(T.NORM[n](), 85))
        m['normalTexture'] = {**t, 'index': norm[n]}
us = []
for k, v in enumerate(J['bufferViews']):
    e = v.get('extensions', {}).get('EXT_meshopt_compression')
    for x in ([e] if e else []) + ([v] if v['buffer'] == 0 else []): us.append((x.get('byteOffset', 0), k, x))
o = bytearray()
for of, k, x in sorted(us, key=lambda q: (q[0], q[1])): d = vym.get(k) or B[of:of + x['byteLength']]; o += b'\0' * (-len(o) % 8); x['byteOffset'] = len(o); x['byteLength'] = len(d); o += d
o += b'\0' * (-len(o) % 4); J['buffers'][0]['byteLength'] = len(o); j = json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(o)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(o), b'BIN\0') + bytes(o)); print('normaly', list(norm), len(b), '->', 28 + len(j) + len(o))
