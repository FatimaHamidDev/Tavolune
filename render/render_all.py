"""Renders every picture used on the site. Usage: python render_all.py <output folder>"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from food import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); TMP = "/tmp/frame.png"

def save(name, trim=True, size=None):
    """Trim the empty border, save as WebP and return where the picture sits in the frame (in %)."""
    im = Image.open(TMP); W, H = im.size
    if size: im = im.resize(size, Image.LANCZOS); W, H = im.size
    a = im.getchannel("A").point(lambda v: 255 if v > 3 else 0); x0, y0, x1, y1 = a.getbbox() if trim else (0, 0, W, H)
    im.crop((x0, y0, x1, y1)).save(f"{OUT}/{name}.webp", quality=84, method=6)
    print("done", name, flush=True)
    return dict(src=name, x=round(x0/W*100, 2), y=round(y0/H*100, 2), w=round((x1-x0)/W*100, 2), h=round((y1-y0)/H*100, 2))

def tree(o): return [o]+[c for k in o.children for c in tree(k)]
data_file = f"{OUT}/frames.json"
data = json.load(open(data_file)) if os.path.exists(data_file) else {}
def keep(): json.dump(data, open(data_file, "w"), indent=1)
mid = dict(double=.97, crispy=.83, dark=.82)

for kind in mid:                                   # whole burger, then each layer alone
    if kind in data: continue
    reset(1100, 1000, 44); parts = burger(kind); lights(1); camera((0, -8.4, mid[kind]+1.5), (0, 0, mid[kind]), 108)
    render(TMP); d = dict(whole=save(f"{kind}-whole"), layers=[])
    for i, (z, o) in enumerate(parts):
        for j, (_, q) in enumerate(parts):
            for t in tree(q): t.hide_render = j != i
        render(TMP); d["layers"].append(save(f"{kind}-{i}"))
    data[kind] = d; keep()

if "cups" not in data:
    reset(1200, 1000, 48); cup(); lights(.6); camera((-1.2, -6.6, 4.6), (0, 0, .36), 76); render(TMP); a = save("cup")
    c = {}
    for k in ("crema", "milk"):
        reset(1000, 1000, 48); cup(k); lights(.6); camera((0, -.001, 9), (0, 0, .5), 88); render(TMP); c[k] = save(f"moon-{k}", trim=False)
    data["cups"] = dict(cup=a, **c); keep()

if "bits" not in data:
    def bit(name, make, rot, dist):
        reset(420, 420, 40); o = make(); o.rotation_euler = rot; lights(0); camera((0, -dist, dist*.35), (0, 0, 0), 80); render(TMP); return save(name)
    def slice_():
        r = tomatoes(1, .9); r.children[0].location = (0, 0, -.05); return r
    def ring():
        r = onions(); 
        for c in list(r.children)[1:]: bpy.data.objects.remove(c)
        r.children[0].location = (0, 0, 0); return r
    def pickle():
        r = pickles()
        for c in list(r.children)[1:]: bpy.data.objects.remove(c)
        return r
    data["bits"] = [bit("bean-1", bean, (.5, .2, .5), 8.5), bit("bean-2", bean, (1.2, -.5, 1.3), 8.5), bit("bean-3", bean, (.2, .6, 2.3), 8.5),
        bit("tomato", slice_, (.9, .3, 0), 5.6), bit("onion", ring, (.8, -.4, 0), 4.4), bit("pickle", pickle, (1, .35, 0), 2.1)]; keep()

print("ALL DONE")
