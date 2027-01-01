"""Fotografie povrchů z Poly Haven (licence CC0) jako podklad textur: stažení, skládání na dlaždici a převod na barvu, která už v modelu je.
Stažené soubory jsou v zdroje/foto (mimo repozitář), chybějící se stáhnou samy."""
import io, json, os, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage
Z = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'foto'); f32 = np.float32
def _get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'texture-tool'}), timeout=120).read()
def soubor(n, mapa='Diffuse', r='1k'):
    o = f'{Z}/{n}_{mapa}_{r}.jpg'
    if not os.path.exists(o):
        os.makedirs(Z, exist_ok=True); q = f'{Z}/{n}.json'
        if not os.path.exists(q): open(q, 'wb').write(_get('https://api.polyhaven.com/files/' + n))
        open(o, 'wb').write(_get(json.load(open(q))[mapa][r]['jpg']['url']))
    return o
def lin(a): a = np.asarray(a, f32); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(f32)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055).astype(f32)
def obraz(n, mapa='Diffuse', r='1k', vel=None, otoc=False, vyrez=None):
    """Pole 0–1 (barva zůstává v sRGB). otoc = o 90° proti směru hodin, vyrez = (x0, y0, x1, y1) v podílech, okraje výřezu se prolnou, aby navazoval."""
    a = np.asarray(Image.open(soubor(n, mapa, r)).convert('RGB'), f32) / 255
    if vyrez:
        h, w = a.shape[:2]; x0, y0, x1, y1 = vyrez; a = navaz(a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)])
    if otoc:
        a = np.rot90(a).copy()
        if mapa.startswith('nor'): x, y = a[..., 0].copy(), a[..., 1].copy(); a[..., 0], a[..., 1] = 1 - y, x
    if vel: a = zmen(a, vel)
    return a
def zmen(a, vel): return np.stack([np.asarray(Image.fromarray(a[..., k]).resize((vel[1], vel[0]), Image.LANCZOS)) for k in range(a.shape[2])], -1).clip(0, 1)
def navaz(a, p=.18):
    """Ze souvislého výřezu udělá dlaždici: protější okraje se přes pruh p prolnou."""
    for o in (0, 1):
        a = np.swapaxes(a, 0, o); k = int(len(a) * p); t = np.linspace(0, 1, k, dtype=f32)[:, None, None]; t = t * t * (3 - 2 * t); b = a[:-k].copy(); b[:k] = a[:k] * t + a[-k:] * (1 - t); a = np.swapaxes(b, 0, o)
    return a
def poskladej(a, n):
    n = (n, n) if np.isscalar(n) else n; return np.tile(a, (n[0], n[1], 1))
def rozmaz(a, s):
    """Gaussovo rozostření přes okraj dlaždice, počítané přes spektrum (rychlé i pro velké s)."""
    h, w = a.shape[:2]; G = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2)).astype(f32); f = lambda q: np.fft.irfft2(np.fft.rfft2(q) * G, s=(h, w)).astype(f32)
    return np.stack([f(a[..., k]) for k in range(a.shape[2])], -1) if a.ndim == 3 else f(a)
def kresba(a, barevnost=.5, sila=1., hrubka=None):
    """Poměr fotografie k vlastnímu průměru (lineárně): kresba, zrno a stíny bez základní barvy. hrubka = vlny delší než tento podíl dlaždice se potlačí, aby nebylo vidět opakování."""
    L = lin(a); L = np.maximum(L, 1e-4); d = L / L.mean((0, 1)); j = (d @ np.array([.2126, .7152, .0722], f32))[..., None]; d = j * (d / j) ** barevnost
    if hrubka: d = d / np.maximum(rozmaz(d, hrubka * len(d)), .05) 
    return d ** sila
def obarvi(d, zaklad, prumer):
    """Kresbu d přenese na základ (barva nebo obrázek, lineárně) a celek srovná na přesný průměr."""
    o = d * zaklad
    for _ in range(4): o = np.clip(o * (prumer / np.maximum(o.mean((0, 1)), 1e-5)), 0, 1)
    return o
def normala(a, sila=1.): v = a[..., :3] * 2 - 1; v = np.stack([v[..., 0] * sila, v[..., 1] * sila, np.maximum(v[..., 2], .05)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True)
def sluc(a, b): v = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True)
def z_vysky(h, k): x = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; y = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-x, y, np.ones_like(h)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True)
