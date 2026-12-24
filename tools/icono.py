"""Makes the app icon: a pin on an open Bible, over the app's blue tiles. Writes the SVG to stdout.

The PNGs are screenshots of that SVG at 512 and 192 px. The drawing stays within about 210 px of the centre, because
Android crops the icon to a circle.
"""
import math
import random

AZ = ['#17485F', '#1A4D65', '#1D546F']
ROJ = '#8C2F20'


def mos(col, n=11, g=3, seed=3):
    r = random.Random(seed)
    c = 512 / n
    o = ['<path fill="#113A4D" d="M0 0h512v512H0z"/>']
    o += [f'<rect x="{i * c + g / 2:.1f}" y="{j * c + g / 2:.1f}" width="{c - g:.1f}" height="{c - g:.1f}" fill="{r.choice(col)}"/>'
          for j in range(n) for i in range(n)]
    return ''.join(o)


def pin(x,y,r,borde=14,hueco='#FBEFD6',fill=ROJ,bc='#FBEFD6'):
    # x, y is the tip; the head is a circle of radius r.
    h=r*2.35;cy=y-h;a=math.acos(r/h);dx=r*math.sin(a);dy=r*math.cos(a)
    d=f'M{x} {y}L{x-dx:.1f} {cy+dy:.1f}A{r} {r} 0 1 1 {x+dx:.1f} {cy+dy:.1f}Z'
    return f'<path d="{d}" fill="{bc}" stroke="{bc}" stroke-width="{borde*2}" stroke-linejoin="round"/><path d="{d}" fill="{fill}"/>',cy


def libro(cy,w,h):
    t=cy
    pag=lambda q:f'M256 {t+26}C{256+q*w*.3} {t-14} {256+q*w*.7} {t-14} {256+q*w} {t+8}V{t+h}C{256+q*w*.7} {t+h-22} {256+q*w*.3} {t+h-22} 256 {t+h+18}Z'
    tapa=f'M{256-w-18} {t+26}V{t+h+26}Q{256-w*.5} {t+h+6} 256 {t+h+44}Q{256+w*.5} {t+h+6} {256+w+18} {t+h+26}V{t+26}Z'
    return f'<path d="{tapa}" fill="#D9A441"/><path d="{pag(-1)}" fill="#FBEFD6"/><path d="{pag(1)}" fill="#F3DFB4"/><path d="M256 {t+26}V{t+h+18}" stroke="#B98A3A" stroke-width="7"/>'


p, cy = pin(256, 344, 86, 13)
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">' + mos(AZ) + libro(274, 158, 108) + p
      + f'<circle cx="256" cy="{cy:.0f}" r="35" fill="#FBEFD6"/></svg>')
