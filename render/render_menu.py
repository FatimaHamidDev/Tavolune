"""Renders the rest of the menu. Usage: python render_menu.py <output folder> [dish ...]"""
import sys, os, json
OUT, wanted = sys.argv[1], sys.argv[2:]; sys.argv = [sys.argv[0], OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from menu_food import *
TMP = "/tmp/menu_frame.png"; os.makedirs(OUT, exist_ok=True); data_file = f"{OUT}/menu-frames.json"
data = json.load(open(data_file)) if os.path.exists(data_file) else {}

def save(name):
    im = Image.open(TMP); W, H = im.size; x0, y0, x1, y1 = im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    im.crop((x0, y0, x1, y1)).save(f"{OUT}/{name}.webp", quality=82, method=6); print("done", name, flush=True)
    return dict(src=name, x=round(x0/W*100, 2), y=round(y0/H*100, 2), w=round((x1-x0)/W*100, 2), h=round((y1-y0)/H*100, 2))

for name in dishes:
    if name in data or (wanted and name not in wanted): continue
    layers = setup(name, 1100, 1000, 40); show(layers); render(TMP); d = dict(whole=save(f"{name}-whole"), layers=[])
    for i, (closed, alone) in enumerate(layers):
        show(layers, i); render(TMP); f = save(f"{name}-{i}"); f.update({} if closed else dict(inside=True)); d["layers"].append(f)
    data[name] = d; json.dump(data, open(data_file, "w"), indent=1)

bits = {"fry": (lambda: at(fry_items()[1]), (.6, .9, .3), 4.6), "jalapeno": (lambda: jalapenos(1, .001), (.9, .3, 0), 1.9), "batter": (lambda: batter_ring(6), (.9, .35, 0), 5), "ice": (lambda: ice_cubes([(0, 0, 0)], .3), (.3, .2, 0), 3.2),
        "chunk": (lambda: at(chunk_items(4, .3)[0]), (.6, .3, .4), 3), "cardamom": (lambda: cardamom(1, .01), (.3, .2, 0), 1.4), "mint": (lambda: leaves(3, .3, .8), (.7, .2, 0), 4.6), "drop": (lambda: blob("d", (.4, .4, .44), material("m", "#fff3df", rough=.12, sss=.4, coat=1), 2, .08), (0, 0, 0), 4)}
if not wanted and "bits" not in data:
    for name, (make, rot, dist) in bits.items():
        s = reset(420, 420, 40); s.cycles.film_transparent_glass = True; o = make()
        if name in ("fry", "chunk"):
            for q in [q for q in bpy.data.objects if q != o]: q.hide_render = True
        o.rotation_euler = rot; o.location = (0, 0, 0); lights(0); camera((0, -dist, dist*.35), (0, 0, 0), 80); render(TMP); save(name)
    data["bits"] = list(bits); json.dump(data, open(data_file, "w"), indent=1)
print("ALL DONE")
