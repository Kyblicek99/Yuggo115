"""Akustika obýváku bytu č. 3 se soupravou Samsung HW-Q930D (#309): úhly reproduktorů, dozvuk podle Sabina a hluboké tóny z vlastních kmitů pravoúhlé místnosti.
Je to výpočet na zjednodušeném kvádru, ne měření. Míry z modelu domu (m): x od kuchyňské stěny ke knihovně, y od podlahy, z od ulice k televizi."""
import numpy as np, sys
L = np.array([6.01, 2.50, 6.35]); O = np.array([2.32, 8.60, -.06]); m = lambda x, y, z: np.array([x, y, z]) - O; c = 343.
UCHO = m(6.28, 9.66, 3.62); BAR = m(6.276, 9.13, 5.983); SAT = [m(5.50, 9.50, 3.00), m(7.677, 9.50, 3.01)]
SUB = {'původně: za pohovkou u knihovny': m(8.185, 8.80, 2.85), 'teď: roh za jídelním stolem u okna do ulice': m(8.195, 8.80, .28), 'vedle televizní skříňky, dál od knihovny': m(4.20, 8.80, 6.05), 'za středem pohovky': m(6.40, 8.80, 2.90)}
# plocha (m2) a pohltivost v pásmech 125, 250, 500, 1000, 2000, 4000 Hz (běžné tabulkové hodnoty)
PLO = [('malba na zdivu, bez panelů a skříní', 34, (.02, .02, .03, .03, .04, .05)), ('strop', 38, (.02, .02, .03, .03, .04, .05)), ('parkety', 32, (.04, .04, .07, .06, .06, .07)), ('koberec', 5.3, (.05, .10, .25, .40, .50, .55)), ('závěsy', 7.5, (.10, .30, .50, .60, .65, .65)),
       ('pohovka', 9, (.25, .45, .60, .65, .65, .60)), ('knihovna s knihami', 9, (.25, .25, .30, .30, .30, .30)), ('kuchyň a dřevěné plochy', 30, (.12, .10, .07, .06, .06, .07)), ('okna', 6, (.30, .20, .15, .10, .07, .05)), ('židle a dva lidé', 1, (.7, 1.1, 1.6, 1.8, 1.9, 1.9))]
def dozvuk(navic=()): V = L.prod() * .92; A = sum(s * np.array(a) for _, s, a in [*PLO, *navic]); return .161 * V / (A + 4 * V * np.array([0, 0, .0006, .001, .002, .006]))
def basy(zdroj, f, T=.65, kde=UCHO):
    """tlak v místě posluchače v dB proti průměru, součet vlastních kmitů do 260 Hz"""
    w = 2 * np.pi * f; p = np.zeros(len(f), complex); d = 6.91 / T; N = [int(260 * 2 * l / c) + 1 for l in L]
    for i in range(N[0] + 1):
        for j in range(N[1] + 1):
            for k in range(N[2] + 1):
                n = np.array([i, j, k]); w0 = np.pi * c * np.linalg.norm(n / L)
                if w0 > 2 * np.pi * 260: continue
                p += np.prod([1 if q == 0 else 2 for q in n]) * np.prod(np.cos(np.pi * n * zdroj / L)) * np.prod(np.cos(np.pi * n * kde / L)) / (w0 ** 2 - w ** 2 + 2j * d * w)
    return 20 * np.log10(np.abs(p) * w ** 2 / w ** 2 + 1e-12)
def uhel(q): v = q - UCHO; return np.degrees(np.arctan2(v[0], v[2])), np.hypot(v[0], v[2]), q[1]
if __name__ == '__main__':
    for n, q in (('soundbar', BAR), ('satelit dál od knihovny', SAT[0]), ('satelit u knihovny', SAT[1])): print(n, 'úhel %.0f°, vzdálenost %.2f m, výška %.2f m' % uhel(q))
    print('dozvuk 125–4000 Hz', dozvuk().round(2)); print('s kobercem 3 x 4 m a dvěma panely 1,2 x 0,6', dozvuk([('kob', 6.7, (.05, .10, .25, .40, .50, .55)), ('panely', 2.9, (.25, .7, .95, 1, 1, 1))]).round(2))
    print('Schroederova frekvence', round(2000 * (dozvuk()[2] / L.prod()) ** .5)); mody = sorted((c / 2 * np.linalg.norm(np.array([i, j, k]) / L), (i, j, k)) for i in range(4) for j in range(2) for k in range(4) if i + j + k)[:12]; print('kmity', [(round(float(a), 1), b) for a, b in mody])
    f = np.linspace(28, 120, 369); G = {}
    for n, s in SUB.items():
        # vyhlazení na 1/6 oktávy a průměr přes tři místa na pohovce
        P = np.mean([10 ** (basy(s, f, kde=UCHO + [dx, 0, 0]) / 10) for dx in (-.7, 0, .7)], 0); M = 10 ** (basy(s, f) / 10); g = lambda Q: 10 * np.log10(np.array([Q[np.abs(np.log2(f / a)) < 1 / 12].mean() for a in f])); G[n] = g(M); a = g(M); u = (f > 35) & (f < 110); print(f'{n}: střed pohovky kolísá {np.ptp(a[u]):.0f} dB, směrodatná odchylka {a[u].std():.1f} dB, nejhlubší díra {f[u][a[u].argmin()]:.0f} Hz, špička {f[u][a[u].argmax()]:.0f} Hz; průměr tří míst odch. {g(P)[u].std():.1f} dB; hlasitost {a[u].mean() - G[next(iter(SUB))][u].mean():+.1f} dB')
    if len(sys.argv) > 1:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 5), dpi=130); r = np.mean(G['původně: za pohovkou u knihovny'])
        for (n, a), b in zip(G.items(), ('#2a78d6', '#1baf7a', '#eda100', '#008300')): ax.plot(f, a - r, color=b, lw=2, label=n)
        ax.set(xscale='log', xticks=[30, 40, 50, 60, 80, 100, 120], xlim=(30, 120), xlabel='Hz', ylabel='dB proti průměru původního místa'); ax.set_xticklabels(['30', '40', '50', '60', '80', '100', '120']); ax.minorticks_off(); ax.grid(color='#e4e2dc', lw=.8); [s.set_visible(False) for s in ax.spines.values()]
        ax.set_title('Basy na středu pohovky podle místa subwooferu (výpočet)', loc='left', fontsize=11, pad=44); ax.legend(frameon=False, fontsize=9, loc='lower left', bbox_to_anchor=(-.01, 1.0), ncol=2); fig.tight_layout(); fig.savefig(sys.argv[1])
