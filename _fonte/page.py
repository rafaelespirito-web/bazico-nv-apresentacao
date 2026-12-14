import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regions import R
A = sys.argv[1]; OUT = sys.argv[2]
b64 = lambda p, m: f"data:{m};base64," + base64.b64encode(open(p, "rb").read()).decode()

# (piece, animation, delay seconds)
SPEC = {
 1: [("t1","zoom",.35),("baz","left",1.0),("plus","pop",1.45),("nv","right",1.0),("pill","wipec",1.9)],
 2: [("logo","logo",.2),("title","wipe",.45),("photo","rise",.8),("photob","rise",.8),("p1","up",1.25),("p2","up",1.45),
     ("marcas","fade",1.75),("l1","pop2",1.95),("l2","pop2",2.05),("l3","pop2",2.15),("l4","pop2",2.25),("l5","pop2",2.35),("l6","pop2",2.45)],
 3: [("logo","logo",.2),("title","wipe",.45),("c1","up",.85),("a1","wipe",1.35),("c2","up",1.5),("a2","wipe",2.0),("c3","up",2.15)],
 4: [("logo","logo",.2),("title","wipe",.45),("sub","wipe",.7)]
    + sum([[(f"c{i+1}","up",1.0+i*.22)] + ([(f"a{i+1}","wipe",1.12+i*.22)] if i < 7 else []) for i in range(8)], [])
    + [("note","wipec",2.9)],
 5: [("logo","logo",.2),("title","wipe",.45),("c1","up",.85),("a1","wipe",1.3),("c2","up",1.45),("a2","wipe",1.9),("c3","up",2.05)],
 6: [("logo","logo",.2),("title","wipe",.45),("sub","up",.8),("i1","left",1.15),("i2","right",1.3),("i3","left",1.45),("i4","right",1.6),
     ("i5","up",1.8),("bar","bar",2.3)],
 7: [("obr","spread",1.4),("mark","zoom",1.9),("nv","up",2.4),("tag","up",2.7)],
}
PATHS = {
 "lineL": "M60,1085 L60,238 Q62,224 70,238 L228,515 Q245,541 272,541 L345,541",
 "lineR": "M1860,-5 L1860,840 Q1859,860 1848,843 L1690,570 Q1675,541 1645,541 L1578,541",
}
slides = []
for n in range(1, 8):
    regs = R[n]; parts = []
    if n == 7:
        svg = ['<svg class="lines" viewBox="0 0 1920 1080"><defs>']
        for i, (k, d) in enumerate(PATHS.items()):
            svg.append(f'<mask id="m{k}" maskUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><path class="draw" style="--d:{.2+i*.25}s" d="{d}" pathLength="1" fill="none" stroke="#fff" stroke-width="46" stroke-linecap="round" stroke-linejoin="round"/></mask>')
        svg.append('</defs>')
        for k in PATHS:
            x0, y0, x1, y1 = regs[k]
            svg.append(f'<image href="{b64(f"{A}/s7_{k}.webp","image/webp")}" x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" mask="url(#m{k})"/>')
        svg.append('</svg>')
        parts.append("".join(svg))
    for k, anim, d in SPEC[n]:
        x0, y0, x1, y1 = regs[k]
        parts.append(f'<img class="p {anim}" style="left:{x0}px;top:{y0}px;width:{x1-x0}px;height:{y1-y0}px;--d:{d}s" src="{b64(f"{A}/s{n}_{k}.webp","image/webp")}" alt="">')
    extra = '<div class="glow"></div>' if n == 1 else ('<div class="ember"></div>' if n == 7 else '')
    slides.append(f'<section class="slide s{n}"><img class="base" src="{b64(f"{A}/s{n}_base.jpg","image/jpeg")}" alt="">{"".join(parts)}{extra}</section>')

html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
open(OUT, "w").write(html.replace("<!--SLIDES-->", "\n".join(slides)))
print(os.path.getsize(OUT) // 1024, "KB")
