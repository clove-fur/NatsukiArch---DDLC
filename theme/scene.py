"""Produce a deterministic SVG scene at ISO build time."""
from pathlib import Path
import math
import random
import sys
rng = random.Random(72)
svg = Path(__file__).with_name('PetalHour.svg').read_text()
layers = dict(ripples=[],blossoms=[],drift=[])
for i in range(390):
    x,y = rng.randrange(1600),rng.randrange(555,900)
    color = rng.choice(['#fff1dd','#87609a','#ffcada'])
    layers['ripples'].append(f'<rect x="{x}" y="{y}" width="{rng.randrange(9,115)}" height="{rng.choice([1,2,3])}" fill="{color}" opacity=".28"/>')
for x,y in [(15,55),(93,83),(193,95),(263,68),(353,43),(435,9),(539,5),(197,165),(269,244),(370,179),(480,120),(577,108),(1091,91),(1180,58),(1306,82),(1400,124),(1501,54),(1567,21),(1290,240),(1365,190)]:
    for i in range(78):
        a = rng.gauss(x,44)
        b = rng.gauss(y,25)
        r = rng.randrange(6,23)
        if i<49:
            c = rng.choice(['#b95184','#cc5a8e','#ec76a3','#fe98b0'])
            layers['blossoms'].append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{c}"/>')
        else:
            layers['blossoms'].append(f'<use href="#flower" transform="translate({a:.1f} {b:.1f}) rotate({r*8}) scale({r/22:.2f})"/>')
for i in range(130):
    x,y = rng.randrange(1600),rng.randrange(890)
    shape = 'star' if y<300 and i%2 else 'petal'
    layers['drift'].append(f'<use href="#{shape}" transform="translate({x} {y}) rotate({rng.randrange(360)}) scale({rng.uniform(.24,1.05):.2f})" opacity=".88"/>')
for key,items in layers.items():
    svg=svg.replace(f'<g id="{key}"/>',''.join(items))
print(svg.replace('<svg ', '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ').replace(' href=', ' xlink:href='))
