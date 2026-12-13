# Heller Saum an der Mütze: Randband mit Farbe aus dem Mützen-Inneren füllen (nur wo innen rot ist)
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, dst, B = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 12
im = np.asarray(Image.open(src).convert('RGBA')).copy(); m = im[..., 3] > 0
d = nd.distance_transform_edt(m)
innen = d > B
idx = nd.distance_transform_edt(~innen, return_distances=False, return_indices=True)
band = m & ~innen
q = im[idx[0], idx[1], :3].astype(int)
rot = (q[..., 0] > q[..., 1] + 15) & (q[..., 0] > q[..., 2] + 10)
ziel = band & rot
# Textur halten: Helligkeit des Originals leicht mitnehmen, aber Farbe von innen
orig = im[..., :3].astype(float); qq = q.astype(float)
lum_o = orig.mean(2, keepdims=True); lum_q = qq.mean(2, keepdims=True) + 1
neu = np.clip(qq * np.clip(lum_o / lum_q, 0.9, 1.0), 0, 255)
for c in range(3): im[..., c] = np.where(ziel, neu[..., c], im[..., c])
E = int(sys.argv[4]) if len(sys.argv) > 4 else 0
if E:   # an der Mütze Kante E px nach innen
    yy, xx = np.ogrid[-E:E+1, -E:E+1]; k = (xx*xx + yy*yy) <= E*E
    m2 = nd.binary_erosion(np.pad(m, E+2), structure=k)[E+2:-E-2, E+2:-E-2]
    weg = m & ~m2 & rot
    im[..., 3] = np.where(weg, 0, im[..., 3])
    print('Kante weg px', int(weg.sum()))
Image.fromarray(im, 'RGBA').save(dst, optimize=True)
print('ersetzt px', int(ziel.sum()))
