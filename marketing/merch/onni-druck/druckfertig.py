"""Druck-Feinschliff für ein Onni-Motiv (Spreadshirt DTG/Tasse).
Eingang: onni-druck/onni-NAME.png (aus freistellen.py)
Ausgang: onni-druck/final/onni-NAME.png + final/test-NAME.jpg (Weiß / Dunkelgrün #1B4332 / Schwarz)
Aufruf (in marketing/merch): py onni-druck/druckfertig.py NAME"""
import sys, os, io, numpy as np
from PIL import Image, ImageCms, ImageDraw
from scipy import ndimage

def fertig(name):
    src = Image.open(f'onni-druck/onni-{name}.png').convert('RGBA')
    arr = np.asarray(src).astype(np.float32)
    rgb, a = arr[..., :3], arr[..., 3]
    vorher_halb = int(((a > 0) & (a < 255)).sum())

    # 1. Alpha hart (0 oder 255), Streupixel und kleine Inseln weg, kleine Löcher zu
    m = a >= 128
    lab, n = ndimage.label(m)
    if n > 1:
        groesse = np.bincount(lab.ravel()); groesse[0] = 0
        m = groesse[lab] >= 400
    m = ndimage.binary_opening(m, iterations=1)
    m = ndimage.binary_closing(m, iterations=1)
    lab, n = ndimage.label(~m)                     # Löcher < 300 px füllen
    if n > 1:
        g = np.bincount(lab.ravel()); rand = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        klein = np.isin(lab, [i for i in range(1, n + 1) if g[i] < 300 and i not in rand])
        m |= klein
    # Randband (6 px): letzter Grünstich raus
    band = m & ~ndimage.binary_erosion(m, iterations=6)
    R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    G[band] = np.minimum(G[band], np.maximum(R[band], B[band]))
    # Loch-Pixel ohne Farbe: Farbe vom Nachbarn
    leer = m & (a < 128)
    if leer.any():
        _, (iy, ix) = ndimage.distance_transform_edt(leer, return_indices=True)
        rgb[leer] = rgb[iy[leer], ix[leer]]

    # 2a. Weißabgleich am Bart: helle, wenig bunte Pixel neutral machen
    hell = m & (rgb.min(-1) > 170) & ((rgb.max(-1) - rgb.min(-1)) < 45)
    if hell.sum() > 2000:
        mittel = rgb[hell].mean(0)
        fak = mittel.mean() / mittel
        fak = np.clip(fak, 0.92, 1.08)
        rgb *= fak
    # 2b. Tiefen anheben (Druck ist 10–15 % dunkler): Schwarzpunkt 0 -> 22, sanft auslaufend
    x = rgb / 255.0
    x = x + (22 / 255) * (1 - x) ** 3
    # 2c. Kontrast +6 %, Sättigung +8 %
    x = (x - 0.5) * 1.06 + 0.5
    lum = (x * [0.299, 0.587, 0.114]).sum(-1, keepdims=True)
    x = lum + (x - lum) * 1.08
    rgb = (x.clip(0, 1) * 255).round()

    out = np.dstack([rgb, np.where(m, 255, 0)]).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    im = Image.fromarray(out, 'RGBA')

    # 3. eng zuschneiden + 40 px Puffer, max 4000 px, sRGB, 300 dpi, < 10 MB
    x0, y0, x1, y1 = im.getbbox(); p = 40
    can = Image.new('RGBA', (x1 - x0 + 2 * p, y1 - y0 + 2 * p), (0, 0, 0, 0))
    can.paste(im.crop((x0, y0, x1, y1)), (p, p)); im = can
    if max(im.size) > 4000:
        s = 4000 / max(im.size)
        rgbp = im.convert('RGB').resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
        al = im.split()[3].resize(rgbp.size, Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)
        im = rgbp.convert('RGBA'); im.putalpha(al)
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    os.makedirs('onni-druck/final', exist_ok=True)
    f = f'onni-druck/final/onni-{name}.png'
    im.save(f, optimize=True, compress_level=9, dpi=(300, 300), icc_profile=srgb)

    # Werte
    al = np.asarray(im)[..., 3]
    werte = dict(motiv=name, pixel=f'{im.size[0]} x {im.size[1]}', mb=round(os.path.getsize(f) / 1e6, 2),
                 halbtransparent_vorher=vorher_halb, halbtransparent_jetzt=int(((al > 0) & (al < 255)).sum()),
                 dpi=300, farbraum='sRGB')

    # 4. 3-Farben-Test
    H = 900; s = H / im.size[1]; t = im.resize((round(im.size[0] * s), H), Image.LANCZOS)
    bgs = [((255, 255, 255), 'Weiß'), ((0x1B, 0x43, 0x32), 'Dunkelgrün #1B4332'), ((0, 0, 0), 'Schwarz')]
    W = t.size[0] + 60
    test = Image.new('RGB', (3 * W + 40, H + 100), (235, 235, 235)); d = ImageDraw.Draw(test)
    from PIL import ImageFont; fnt = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 24)
    for i, (bg, lab_) in enumerate(bgs):
        b = Image.new('RGBA', (W, H + 40), bg + (255,)); b.alpha_composite(t, (30, 20))
        test.paste(b.convert('RGB'), (10 + i * (W + 10), 50)); d.text((10 + i * (W + 10), 20), lab_, fill=(0, 0, 0), font=fnt)
    test.save(f'onni-druck/final/test-{name}.jpg', quality=90)
    return werte

if __name__ == '__main__':
    for n in sys.argv[1:]:
        print(fertig(n))
