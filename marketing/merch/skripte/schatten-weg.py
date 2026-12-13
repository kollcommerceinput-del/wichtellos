# Bodenschatten (grünlich-grau) im unteren Bereich entfernen, harte Maske bleibt 0/255
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
src, dst, ab = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(src).convert('RGBA'); a = np.asarray(im).astype(int)
r, g, b, al = a[...,0], a[...,1], a[...,2], a[...,3] > 0
h, w = a.shape[:2]; zone = np.zeros_like(al); x0, x1, y1 = (float(v) for v in sys.argv[4:7]) if len(sys.argv) > 6 else (0, 1, 1)
zone[int(h*ab):int(h*y1), int(w*x0):int(w*x1)] = True
weg = zone & al & (g >= r - 3) & (g - b > 12)
m = al & ~weg
m = nd.binary_opening(m, structure=np.ones((5,5)))
lk, nk = nd.label(m); sk = nd.sum(m, lk, range(1, nk+1)); m = np.isin(lk, [i+1 for i,v in enumerate(sk) if v > 3000])
ll, nn = nd.label(~m); gr = nd.sum(~m, ll, range(1, nn+1)); rand = set(np.unique(np.concatenate([ll[0], ll[-1], ll[:,0], ll[:,-1]])))
m |= np.isin(ll, [i+1 for i,v in enumerate(gr) if v < 400 and (i+1) not in rand]) & al
out = np.asarray(im).copy(); out[...,3] = np.where(m, 255, 0)
Image.fromarray(out, 'RGBA').save(dst, optimize=True)
print('entfernt px', int((al & ~m).sum()))
