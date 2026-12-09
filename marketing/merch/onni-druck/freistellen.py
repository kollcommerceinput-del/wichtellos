"""Onni-Druckdatei aus dem Greenscreen-Foto (quelle-flow/*_2K.jpg):
sauber freistellen ohne Grünrand, Farben kräftiger, 4000 px lange Seite, PNG transparent.
Aufruf (in marketing/merch): py onni-druck/freistellen.py steht keks ...  -> onni-druck/onni-NAME.png"""
import sys, numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage
Q='onni-original/quelle-flow/'
def bauen(name, sat=1.45, kon=1.08, hell=1.03, quelle=None):
    rgb=np.asarray(Image.open(quelle or f'{Q}{name}_2K.jpg').convert('RGB')).astype(np.float32)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    gex=g-np.maximum(r,b)
    a=np.clip(1-(gex-8)/(30-8),0,1)
    a=ndimage.median_filter(a,3)
    if name=='psst':   # weißer Schneeboden unter den Schuhen gehört nicht zum Motiv
        weiss=(rgb.min(-1)>150)&((rgb.max(-1)-rgb.min(-1))<40)
        yy=np.arange(a.shape[0])[:,None]
        a[(yy>a.shape[0]*0.70)&weiss]=0
        a[(yy>a.shape[0]*0.83).repeat(a.shape[1],1)]=0
    # Silhouette: geschlossen + Löcher gefüllt, nur größtes Teil
    sil=ndimage.binary_closing(a>0.4,iterations=12)
    sil=ndimage.binary_fill_holes(sil)
    lab,n=ndimage.label(sil)
    if n>1: sil=lab==(np.bincount(lab.ravel())[1:].argmax()+1)
    innen=ndimage.binary_erosion(sil,iterations=4)
    a=np.where(innen,1.0,a*ndimage.binary_dilation(sil,iterations=3))
    # eingeschlossener Hintergrund (z. B. zwischen Bart und Schuhen) bleibt durchsichtig
    a[ndimage.binary_opening((gex>34)&(g>170),iterations=4)]=0
    # harte Druckkante: unter 40 % weg, ab 85 % voll
    a=np.where(a<0.4,0,np.where(a>0.85,1,(a-0.4)/0.45))
    # Rand 3 px nach innen ziehen (dort sitzt der Grün-Mischsaum)
    a=np.minimum(a,ndimage.grey_erosion(a,size=(7,7)))
    # Grünrand entfernen: Randpixel bekommen Farbe des nächsten Innenpixels
    voll=ndimage.binary_erosion(a>=1,iterations=6)
    _,(iy,ix)=ndimage.distance_transform_edt(~voll,return_indices=True)
    rand=(~voll)&(a>0)
    nah=rand&(ndimage.distance_transform_edt(~voll)<10)
    out=rgb.copy()
    # weiche Farbe aus der Umgebung statt Nachbarpixel kopieren (keine Streifen)
    w=ndimage.gaussian_filter(voll.astype(np.float32),5)+1e-4
    for k in range(3):
        sm=ndimage.gaussian_filter(rgb[...,k]*voll,5)/w
        out[...,k][nah]=sm[nah]*0.7+rgb[...,k][nah]*0.3
        out[...,k][nah]=np.where(w[nah]<0.02,rgb[...,k][nah],out[...,k][nah])
    # restliches Grün (Haare, Bart) neutralisieren
    R,G,B=out[...,0],out[...,1],out[...,2]
    out[...,1]=np.minimum(G,(R+B)/2+2)
    im=Image.fromarray(out.clip(0,255).astype(np.uint8))
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Contrast(im).enhance(kon); im=ImageEnhance.Brightness(im).enhance(hell)
    al=Image.fromarray((a*255).astype(np.uint8))
    im=im.convert('RGBA'); im.putalpha(al)
    im=im.crop(al.getbbox())
    s=4000/max(im.size); gr=(round(im.size[0]*s),round(im.size[1]*s))
    rgbp=im.convert('RGB').resize(gr,Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    alp=im.split()[3].resize(gr,Image.LANCZOS).point(lambda v:0 if v<90 else (255 if v>220 else v))
    im=rgbp.convert('RGBA'); im.putalpha(alp)
    # unsichtbare Pixel ohne Farbdaten (kleinere Datei), Limit Spreadshirt 10 MB
    arr=np.asarray(im).copy(); arr[arr[...,3]==0]=0; im=Image.fromarray(arr,'RGBA')
    import os
    f=f'onni-druck/onni-{name}.png'; im.save(f,optimize=True,compress_level=9)
    while os.path.getsize(f)>9.5e6:
        im=im.resize((round(im.size[0]*0.95),round(im.size[1]*0.95)),Image.LANCZOS); im.save(f,optimize=True,compress_level=9)
    return im
if __name__=='__main__':
    for n in sys.argv[1:]:
        name,_,q=n.partition('=')   # NAME oder NAME=Pfad/zur/quelle.jpg
        print(name, bauen(name, quelle=q or None).size)
