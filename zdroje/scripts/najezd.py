"""Podélný profil nájezdu do garáže a světlá výška pod autem (#320). Superb: rozvor 2,84 m, spodek podle modelu auta. Osa z ve scéně (m), ulice má záporné z; výšky od podlahy garáže."""
import numpy as np, sys
Z0, Z1, ZG, H = -5.28, -.75, -.30, .821            # hrana chodníku, konec sklonu před žlábkem, vrata a výška chodníku
STARY = np.array([(-9, .741), (-5.02, .821), (-4.95, .821), (-4.8, .817), (-4.65, .81), (-4.5, .794), (-4.35, .774), (-4.2, .745), (-4.05, .716), (-3.9, .685), (-3.75, .644), (-3.6, .602), (-3.45, .556), (-3.3, .503), (-3.15, .449), (-3, .395), (-2.85, .341), (-2.7, .29), (-2.55, .247), (-2.4, .203), (-2.25, .167), (-2.1, .134), (-1.95, .103), (-1.8, .079), (-1.65, .055), (-1.5, .038), (-1.35, .024), (-1.2, .011), (-1.05, .007), (-.9, .002), (-.75, 0), (6, 0)])
def profil(z0=Z0, z1=Z1, ru=None, rd=None):
    """nahoře vypouklý oblouk (parabola) délky ru, dole vydutý délky rd, mezi nimi rovný úsek; bez rovného úseku je ru + rd = celá délka"""
    L = z1 - z0; k = H / (L - ru / 2 - rd / 2)
    def f(z):
        s = np.clip(np.asarray(z, float) - z0, 0, L); t = L - s
        return np.where(s < ru, H - k * s * s / 2 / ru, np.where(t < rd, k * t * t / 2 / rd, H - k * (s - ru / 2))) - .02 * np.maximum(z0 - np.asarray(z, float), 0)       # chodník klesá 2 % k silnici
    return f, k
SPARY = np.linspace(-5.315, -.735, 12); SKLONY = np.array([.33, .67] + [1.] * 8 + [.75])       # 11 řad celých dlaždic a poměr jejich sklonů, stejně jako NAJ_Z a NAJ_W v build_house_v6.py
def rady():
    """každá řada dlažby je rovná, sklon se láme jen ve spárách"""
    y = H * (1 - np.concatenate([[0], np.cumsum(SKLONY)]) / SKLONY.sum()); return (lambda z: np.interp(z, SPARY, y) - .02 * np.maximum(SPARY[0] - np.asarray(z, float), 0)), float((-np.diff(y) / np.diff(SPARY)).max())
def auto(f, dolu=0., couva=False):
    """nejmenší mezera pod předním nárazníkem, mezi nápravami a pod zadním nárazníkem při průjezdu celým nájezdem; auto stojí kolmo na silnici, předek míří k domu, jako když auto stojí před domem"""
    r = .345; zz = np.arange(-12, 6, .005); y = f(zz)
    def kolo(z):                                   # střed kola nad terénem (kolo je kruh)
        d = zz[:, None] - z; m = np.abs(d) < r; return np.where(m, y[:, None] + np.sqrt(np.maximum(r * r - d * d, 0)), -9).max(0)
    s = np.arange(-6.5, 3.4, .02); a = kolo(s); b = kolo(s - 2.84); sk = np.arctan2(b - a, 2.84)            # náprava u domu a u ulice
    U = [('přední nárazník', [(-o, v) for o, v in ((.47, .185), (.59, .193), (.71, .206), (.83, .222), (.91, .25))]), ('mezi nápravami', [(u, .157) for u in np.arange(.35, 2.5, .1)]), ('zadní nárazník', [(2.84 + o, v) for o, v in ((.41, .195), (.53, .209), (.65, .228), (.77, .251), (.89, .282), (1.01, .339))])]
    if couva: U = [(n, [(2.84 - u, v) for u, v in P]) for n, P in U]          # do garáže zacouvá, předek míří do ulice
    o = {}
    for n, P in U:
        g = []
        for u, v in P:
            h = v - dolu - r; z = s - u * np.cos(sk) - h * 0 + h * np.sin(sk); yy = a + u * np.sin(sk) + h * np.cos(sk); g.append(yy - np.interp(z, zz, y))
        g = np.array(g); o[n] = round(float(g.min()) * 1000)
    return o
def nej(f, d): a, b = auto(f, d), auto(f, d, True); return {k: min(a[k], b[k]) for k in a}
if __name__ == '__main__':
    st = lambda z: np.interp(z, *STARY.T); R_, kr = profil(-5.02, Z1, 1., .5); P_, kp = profil(Z0, Z1, .7, .3); D_, kd = rady(); V = {'verze 1.0.76': (R_, 100 * kr, 'začátek 26 cm za hranou chodníku, nahoře oblouk 1 m, dole 0,5 m'), 'verze 1.0.79': (P_, 100 * kp, 'od hrany chodníku, nahoře oblouk 0,7 m, dole 0,3 m'), 'v modelu, rovné řady dlažby': (D_, 100 * kd, 'lomy jen ve spárách')}
    for n, z0, z1 in (('dlouhý oblouk, stejná délka', Z0, Z1), ('sklon až k vratům', Z0, ZG)):
        L = z1 - z0; q = []
        for a in np.arange(.2, .75, .06):
            for b in np.arange(.14, min(.5, 1.001 - a), .06): f, k = profil(z0, z1, a * L, b * L); q.append((min(auto(f, .045).values()), min(auto(f, .045, True).values()), a, b))
        m = max(q, key=lambda r: min(r[:2])); f, k = profil(z0, z1, m[2] * L, m[3] * L); V[n] = (f, 100 * k, 'nahoře oblouk %.2f m, dole %.2f m' % (m[2] * L, m[3] * L))
    for n, (f, k, t) in V.items(): print(n, '| sklon %.0f %%' % k, t, '| prázdné', nej(f, 0), '| o 4,5 cm nižší', nej(f, .045)); print('   výšky po 0,5 m od hrany chodníku', [round(float(f(z)), 2) for z in np.arange(Z0, 0, .5)])
    if len(sys.argv) > 1:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        z = np.arange(-7, 1, .01); fig, ax = plt.subplots(figsize=(11, 4.2), dpi=150, facecolor='#fbf7ef'); ax.set_facecolor('#fbf7ef')
        for (n, (f, k, t)), c in zip(V.items(), ('#a9a398', '#d9a441', '#e34948', '#2a78d6', '#1baf7a')): ax.plot(z - Z0, f(z) * 100, color=c, lw=2, label=f"{n} (nejvíc {k:.0f} %)")
        for x, t in ((0, 'hrana chodníku'), (Z1 - Z0, 'žlábek'), (ZG - Z0, 'vrata')): ax.axvline(x, color='#b9b2a4', lw=.8, zorder=0); ax.text(x + .04, 97 if x else 72, t, color='#6b655a', fontsize=9, va='top', rotation=90)
        ax.set(xlim=(-1.6, 5.7), ylim=(-5, 100), xlabel='vzdálenost od hrany chodníku (m)', ylabel='výška nad podlahou garáže (cm)'); ax.grid(color='#e8e1d3', lw=.6); ax.spines[['top', 'right']].set_visible(False); ax.legend(frameon=False, loc='lower left', fontsize=9); fig.tight_layout(); fig.savefig(sys.argv[1])
