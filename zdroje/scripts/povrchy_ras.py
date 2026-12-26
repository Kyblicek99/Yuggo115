"""Vykreslí plochu (S-JTSK) do rastru 0,25 m, stejného jako výškové modely v geodata/."""
import numpy as np, shapely
from PIL import Image, ImageDraw
X0, Y1, PS, N = -597230.0, -1158535.0, .25, 2640
def ras(G):
    im = Image.new("L", (N, N)); d = ImageDraw.Draw(im); px = lambda r: [((x - X0) / PS, (Y1 - y) / PS) for x, y in r.coords]
    for p in shapely.get_parts(G):
        if p.geom_type != "Polygon" or p.is_empty: continue
        d.polygon(px(p.exterior), fill=1); [d.polygon(px(h), fill=0) for h in p.interiors]
    return np.array(im) > 0
