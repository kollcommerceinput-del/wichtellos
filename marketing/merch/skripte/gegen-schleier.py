# Spreadshop zeigt das Teaser-Bild mit 50 % Deckkraft über dem Seitenhintergrund (#F6EFE6) → alles wirkt blass.
# Gegensteuern: Bild vorab so verstärken, dass 0,5*Bild + 0,5*Hintergrund wieder die Zielfarbe ergibt.
# Wo das nicht ganz geht (sattes Rot/Grün), wird je Pixel nur die Stärke reduziert, der Farbton bleibt.
# python marketing/merch/skripte/gegen-schleier.py <roh.png> <ziel.jpg> [vergleich.jpg]
import sys
import numpy as np
from PIL import Image

BG = np.array([246, 239, 230], float)
src = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
d = src - BG
with np.errstate(divide='ignore', invalid='ignore'):
    lo = np.where(d < 0, (0 - BG) / (2 * d), np.inf)
    hi = np.where(d > 0, (255 - BG) / (2 * d), np.inf)
k = np.minimum(1, np.minimum(lo, hi).min(axis=2, keepdims=True))
comp = np.clip(BG + 2 * k * d, 0, 255).astype('uint8')
Image.fromarray(comp).save(sys.argv[2], quality=90, optimize=True)
if len(sys.argv) > 3:
    sim = lambda a: (0.5 * a + 0.5 * BG).astype('uint8')
    gap = np.full((16, src.shape[1], 3), 255, 'uint8')
    Image.fromarray(np.vstack([src.astype('uint8'), gap, sim(src), gap, sim(comp.astype(float))])).save(sys.argv[3], quality=85)
