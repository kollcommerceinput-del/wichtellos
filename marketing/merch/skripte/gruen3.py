# Onni vom Greenscreen freistellen: 2 Fassungen (weich / hart für dunkle Textilien), lange Seite bis 4000 px, < 10 MB
import sys, os, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src, ziel, name = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
gr = g - np.maximum(r, b)
seed = gr > 28
# Hintergrundfarbe als weiches Feld schätzen (Verlauf, hellere Stellen)
w = nd.gaussian_filter(seed.astype(np.float32), 40) + 1e-4
feld = np.dstack([nd.gaussian_filter(a[..., c] * seed, 40) / w for c in range(3)])
d = np.abs(a - feld).max(2)
kand = (d < 26) | seed
lab, n = nd.label(kand); rand = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(rand))
li, ni = nd.label(kand & ~bg)
for k in range(1, ni + 1):
    m = li == k
    if m.sum() > 300 and gr[m].mean() > 28: bg |= m          # eingeschlossene Lücken (zwischen den Beinen)
if len(sys.argv) > 5:   # Bodenschatten unter den Stiefeln: unten jedes grünstichige Pixel = Hintergrund
    zone = np.zeros_like(bg); zone[int(a.shape[0] * float(sys.argv[5])):] = True
    bg |= zone & (gr > float(sys.argv[6]) if len(sys.argv) > 6 else gr > 8)
fig = nd.binary_opening(~bg, iterations=2)
l, n = nd.label(fig); s2 = nd.sum(fig, l, range(1, n + 1)); haupt = l == (1 + int(np.argmax(s2)))
nah = nd.binary_dilation(haupt, iterations=25)
fig = np.isin(l, [i + 1 for i in range(n) if (nah & (l == i + 1)).any() and s2[i] > 200]) | haupt
# Löcher in der Silhouette schließen (Grünstich auf Bart/Pulli), nur echtes Grün wieder frei
R = int(sys.argv[4]) if len(sys.argv) > 4 else 22
yy, xx = np.ogrid[-R:R + 1, -R:R + 1]; scheibe = (xx * xx + yy * yy) <= R * R
zu = nd.binary_closing(np.pad(fig, R + 8), structure=scheibe)[R + 8:-R - 8, R + 8:-R - 8] | fig
zu = nd.binary_fill_holes(zu)
echtgruen = nd.binary_opening(gr > 0.82 * np.median(gr[seed]), iterations=2)
fig = zu & ~(echtgruen & ~fig)
fig = nd.binary_opening(fig, iterations=2)
l4, n4 = nd.label(fig); s4 = nd.sum(fig, l4, range(1, n4 + 1)); fig = np.isin(l4, [i + 1 for i, v in enumerate(s4) if v > 200])
fig = nd.binary_erosion(fig, iterations=2)    # Kante 2 px nach innen: kein heller Saum
# Farben am Rand von innen nach außen nachziehen (kein Grün-/Weiß-Saum)
idx = nd.distance_transform_edt(~nd.binary_erosion(fig, iterations=3), return_distances=False, return_indices=True)
rand = fig & ~nd.binary_erosion(fig, iterations=3)
for c in range(3):
    ch = a[..., c]; ch[rand] = ch[idx[0][rand], idx[1][rand]]
a[..., 1] = np.minimum(a[..., 1], np.maximum(a[..., 0], a[..., 2]) + 4)   # Rest-Grünstich
hart = (fig * 255).astype(np.uint8)
weich = np.asarray(Image.fromarray(hart).filter(ImageFilter.GaussianBlur(1.0)))
weich = np.where(weich < 40, 0, weich).astype(np.uint8)
bb = Image.fromarray(hart).getbbox()
def speichern(alpha, datei, hartmaske):
    rgba = Image.fromarray(np.dstack([a.clip(0, 255).astype(np.uint8), alpha]), 'RGBA').crop(bb)
    for lang in (4000, 3600, 3200, 2800):
        w, h = rgba.size; f = lang / max(w, h)
        big = rgba.resize((round(w * f), round(h * f)), Image.LANCZOS)
        rgb = big.convert('RGB').filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=2))
        al = big.getchannel('A')
        if hartmaske:
            m = np.asarray(al) >= 128
            ll, nn = nd.label(~m); gr_ = nd.sum(~m, ll, range(1, nn + 1))
            rand_ = set(np.unique(np.concatenate([ll[0], ll[-1], ll[:, 0], ll[:, -1]])))
            m |= np.isin(ll, [i + 1 for i, v in enumerate(gr_) if v < 400 and (i + 1) not in rand_])   # kleine Löcher füllen
            yy, xx = np.ogrid[-5:6, -5:6]; k5 = (xx * xx + yy * yy) <= 25
            yy, xx = np.ogrid[-7:8, -7:8]; k3 = (xx * xx + yy * yy) <= 49
            m = nd.binary_closing(np.pad(m, 8), structure=k5)[8:-8, 8:-8]                       # Kerben glätten
            m = nd.binary_opening(m, structure=k3)                                              # Fransen weg
            lk, nk = nd.label(m); sk = nd.sum(m, lk, range(1, nk + 1)); m = np.isin(lk, [i + 1 for i, v in enumerate(sk) if v > 3000])
            alt_ok = np.asarray(big.getchannel('A')) >= 128
            neu_px = m & ~alt_ok                                                                # gefüllte Stellen: Farbe vom Nachbarn
            if neu_px.any():
                ix = nd.distance_transform_edt(~alt_ok, return_distances=False, return_indices=True)
                arr = np.asarray(rgb).copy(); arr[neu_px] = arr[ix[0][neu_px], ix[1][neu_px]]; rgb = Image.fromarray(arr)
            al = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))  # 1 px nach innen
            band = m & (nd.distance_transform_edt(m) <= 12)                                     # Grünsaum am Rand weg
            arr = np.asarray(rgb).astype(int); gmax = np.maximum(arr[..., 0], arr[..., 2])
            arr[..., 1] = np.where(band, np.minimum(arr[..., 1], gmax), arr[..., 1]); rgb = Image.fromarray(arr.astype(np.uint8))
        rgb.putalpha(al)
        pad = 40; can = Image.new('RGBA', (rgb.width + 2 * pad, rgb.height + 2 * pad), (0, 0, 0, 0)); can.paste(rgb, (pad, pad))
        can.save(datei, optimize=True)
        if os.path.getsize(datei) < 9.6e6: return can.size, os.path.getsize(datei)
    return can.size, os.path.getsize(datei)
print(name, 'weich', speichern(weich, f'{ziel}/onni-{name}.png', False), 'hart', speichern(hart, f'{ziel}/onni-{name}-dunkel.png', True))
