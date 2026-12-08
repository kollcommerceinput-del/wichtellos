# Onni-Motive ohne Spruch (Toni 05.12.): Figur aus onni-serie/*.png ausschneiden -> onni-ohne-text/<name>-ohne-text.png
# python marketing/merch/skripte/ohne-text.py
import os, numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(__file__), '..')
SRC, OUT = os.path.join(D, 'onni-serie'), os.path.join(D, 'onni-ohne-text')
NAMEN = ['bei-uns-wohnt-ein-wichtel','chef-wichtel','der-wichtel-wars','geheimer-wichtel','mein-wichtel-heisst-onni',
         'wichtel-geschenk','wichtel-gewinner','zuhause-ist-wo-der-wichtel-wohnt']
for n in NAMEN:
    im = Image.open(os.path.join(SRC, n + '.png')).convert('RGBA')
    a = np.array(im)[:, :, 3]
    rows = (a > 10).any(axis=1)
    # erste Leerzone >= 60 px unterhalb y=2000 = Grenze Figur/Text
    cut, run = None, 0
    for y in range(2000, a.shape[0]):
        run = run + 1 if not rows[y] else 0
        if run >= 60: cut = y - run + 1; break
    fig = im.crop((0, 0, im.width, cut))
    bb = fig.getbbox(); fig = fig.crop(bb)
    pad = 120
    c = Image.new('RGBA', (fig.width + 2*pad, fig.height + 2*pad), (0, 0, 0, 0)); c.paste(fig, (pad, pad))
    c.save(os.path.join(OUT, n + '-ohne-text.png'))
    print(n, 'Schnitt', cut, '->', c.size)
