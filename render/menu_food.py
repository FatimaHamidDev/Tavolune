"""The rest of the menu: burgers, sides, coffee, shakes and the cookie.

Every dish is a list of layers from the bottom up. A layer is (closed, alone):
closed = the object as it looks in the finished dish, or None when it is hidden inside it
alone  = the object as it looks when the dish is taken apart
"""
from food import *
from mathutils import Euler

# ---------- helpers ----------
def group(name="group"):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o); return o

def copy(o, root, loc=(0, 0, 0), rot=(0, 0, 0), size=1):
    c = bpy.data.objects.new(o.name, o.data); bpy.context.collection.objects.link(c); c.parent = root
    c.location = loc; c.rotation_euler = rot; c.scale = (size,)*3 if isinstance(size, (int, float)) else size; return c

def drop(*objects):
    for o in objects: bpy.data.objects.remove(o)

def at(o, x=0, y=0, z=0):
    o.location = (x, y, z); return o

def made(build):
    """Run a function that adds objects and return the new ones."""
    before = set(bpy.data.objects); build(); return [o for o in bpy.data.objects if o not in before]

def curve(points, steps=10):
    """Smooth line through (r, z) points."""
    p = [Vector((r, z)) for r, z in points]; out = []
    for i in range(len(p)-1):
        a, b, c, d = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]
        for k in range(steps):
            t = k/steps; v = .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3); out.append((max(v.x, 1e-4), v.y))
    return out+[tuple(p[-1])]

def blob(name, size, mat, seed=1, rough=.1, scale=2, color=None, power=1, seg=96):
    """A lumpy ball. power below 1 makes it boxier."""
    prof = [(max(math.cos(a), 0)**power, math.copysign(abs(math.sin(a))**power, math.sin(a))) for a in np.linspace(-math.pi/2, math.pi/2, seg//2)]
    def shape(x, y, z, r, a):
        c, s = math.cos(a), math.sin(a); c, s = math.copysign(abs(c)**power, c), math.copysign(abs(s)**power, s)
        k = 1+rough*fbm((r*c, r*s, z), scale, 4, seed); return r*c*k*size[0], r*s*k*size[1], z*k*size[2]
    return lathe(name, [(max(r, 1e-4), z) for r, z in prof], mat, seg, shape, color)

# ---------- plates, pots and glasses ----------
def plate(R=1.35, glaze="#fbeed8", rim="#c8321a"):
    m = material("plate", rough=.2, coat=1, coat_rough=.06); base, edge = srgb(glaze), srgb(rim)
    p = curve([(1e-4, .02), (.6, .02), (.82, .04), (1, .15), (1.02, .16), (1, .12), (.8, -.02), (.6, -.05), (.55, -.08), (.5, -.05), (1e-4, -.05)])
    return lathe("plate", [(r*R, z*R) for r, z in p], m, 200, color=lambda x, y, z, r, a: edge if r > .955*R else base)

def pot(color="#f0a45a", R=.36, swirl=.03):
    root = group("pot"); g = material("potglaze", "#fbeed8", rough=.2, coat=1, coat_rough=.06)
    lathe("pot", curve([(1e-4, .06), (R*.7, .06), (R*.88, .42), (R*.93, .46), (R, .44), (R*.96, .36), (R*.78, .02), (R*.7, 0), (1e-4, 0)]), g, 120).parent = root
    m = material("dip", color, rough=.25, sss=.35, radius=(1, .6, .3), scale=.05, coat=.6, coat_rough=.1)
    lathe("dip", [(1e-4+R*.87*i/50, .39) for i in range(51)], m, 120, lambda x, y, z, r, a: (x, y, z+swirl*math.sin(r/R*13-a*1.0)*(1-r/R)+.03*(1-r/R))).parent = root
    return root

def thin_glass():
    """Clear glass: see-through from the front, shiny towards the edges. Cheaper and cleaner than real refraction."""
    m = bpy.data.materials.new("thin"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"])
    see, shine, mix, f = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeMixShader"), n.new("ShaderNodeLayerWeight")
    see.inputs[0].default_value = (.96, .97, .97, 1); shine.inputs["Roughness"].default_value = .03; f.inputs["Blend"].default_value = .22
    p = n.new("ShaderNodeMath"); p.operation = "MULTIPLY_ADD"; p.inputs[1].default_value = .55; p.inputs[2].default_value = .05; l.new(f.outputs["Facing"], p.inputs[0]); l.new(p.outputs[0], mix.inputs[0]); l.new(see.outputs[0], mix.inputs[1]); l.new(shine.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], n["Material Output"].inputs["Surface"]); return m

def ice_material():
    m = material("icem", "#f1faff", rough=.12, coat=.6, coat_rough=.05, bump=[(7, .25, .03)]); n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = .82; b.inputs["IOR"].default_value = 1.2
    path, see, mix = n.new("ShaderNodeLightPath"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")     # let light through to what is behind
    l.new(path.outputs["Is Shadow Ray"], mix.inputs[0]); l.new(b.outputs[0], mix.inputs[1]); l.new(see.outputs[0], mix.inputs[2]); l.new(mix.outputs[0], n["Material Output"].inputs["Surface"]); return m

def tall_glass(R=.62, H=2.0, foot=False):
    o = [(R, H), (R*1.0, H-.03), (R*.9, H*.45), (R*.8, .06), (R*.74, 0), (1e-4, 0)]
    if foot: o = [(R, H), (R, H-.03), (R*.94, H*.6), (R*.66, H*.24), (R*.24, H*.13), (R*.22, H*.09), (R*.8, .05), (R*.82, 0), (1e-4, 0)]
    floor = H*.2 if foot else .12
    i = [(1e-4, floor), (R*(.42 if foot else .72), floor+.01), (R*(.62 if foot else .79), floor+.1)]+([(R*.905, H*.6)] if foot else [(R*.87, H*.45)])+[(R*.955, H-.03), (R*.97, H)]
    return lathe("glass", curve(i+o, 8), thin_glass(), 160)

def fill(R=.62, H=2.0, top=1.75, color=None, foot=False, mat=None):
    """The drink inside a tall glass."""
    floor = H*.2 if foot else .12
    p = [(1e-4, floor+.02), (R*(.41 if foot else .71), floor+.03), (R*(.6 if foot else .78), floor+.11)]+([(R*.89, H*.6)] if foot else [(R*.86, H*.45)])
    p += [(R*(.855+.085*(top/H-.45)/.55), top-.02), (R*(.83+.085*(top/H-.45)/.55), top), (1e-4, top)]
    prof = []
    for (r0, z0), (r1, z1) in zip(p, p[1:]): prof += [(r0+(r1-r0)*k/14, z0+(z1-z0)*k/14) for k in range(14)]
    return lathe("fill", prof+[p[-1]], mat or material("fill", rough=.3, sss=.3, radius=(1, .6, .35), scale=.05, coat=.2), 180, color=color)

# ---------- liquids that float on their own ----------
def liquid(color, R=.92, h=.17, seed=1, image=None, gloss=1, drops=9, swirl=None):
    """A floating pool with a wavy edge and a few drops around it."""
    root = group("liquid"); rng = random.Random(seed)
    m = material("liquid", None if swirl else color, rough=.14 if gloss else .4, sss=.3, radius=(1, .6, .35), scale=.06, coat=gloss, coat_rough=.05, image=image)
    if not image and srgb(color).sum() > 1.9:                 # milk glows a little, or it looks grey
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*srgb(color), 1); b.inputs["Emission Strength"].default_value = .13
    a0, b0 = (srgb(color), srgb(swirl)) if swirl else (None, None)
    def shape(x, y, z, r, a):
        n = fbm((math.cos(a), math.sin(a), seed), 1.5, 3, seed); k = 1+.13*n*smooth(r, .2*R, R)
        lift = .09*fbm((x, y, seed), 1.4, 2, seed+2)*smooth(r, .3*R, R); return x*k, y*k, z+lift
    col = (lambda x, y, z, r, a: lerp(a0, b0, smooth(.5+.9*fbm((x*1.0, y*2.2, z), 1.7, 4, seed)+.25*math.sin(a*2+r*7), .3, .75))) if swirl else None
    lathe("pool", rounded_disc(R, h, h*.48, 46, 14), m, 240, shape, col, uv=R*1.02 if image else False).parent = root
    ball = blob("drop", (1, 1, 1), m if not (image or swirl) else material("drop", color, rough=.14, sss=.3, coat=1, coat_rough=.05), 1, .03, seg=36)
    for i in range(drops):
        a = rng.uniform(0, 6.28); d = R*rng.uniform(1.06, 1.24)
        copy(ball, root, (d*math.cos(a), d*math.sin(a), h/2+rng.uniform(-.1, .22)), size=rng.uniform(.022, .06))
    drop(ball); return root

# ---------- things you scatter ----------
def sprinkle(items, count, R, z=0, spread=.12, size=(.7, 1.2), seed=1, dome=0, flat=False, ring=0):
    """Copies of the given objects, spread over a disc. dome lifts the middle."""
    root = group("sprinkle"); rng = random.Random(seed)
    for i in range(count):
        a = rng.uniform(0, 6.28); d = R*(ring+(1-ring)*math.sqrt(rng.random()))
        rot = (rng.uniform(-.35, .35), rng.uniform(-.35, .35), rng.uniform(0, 6.28)) if flat else tuple(rng.uniform(0, 6.28) for _ in range(3))
        copy(rng.choice(items), root, (d*math.cos(a), d*math.sin(a), z+dome*(1-(d/R)**2)+rng.uniform(-spread, spread)), rot, rng.uniform(*size))
    drop(*items); return root

def salt(count=130, R=.85, **k):
    m = material("salt", "#ffffff", rough=.25, sss=.4, scale=.02, coat=.3)
    return sprinkle([blob("salt", s, m, i, .25, 3, seg=10, power=.5) for i, s in enumerate([(.03, .026, .012), (.02, .02, .02), (.038, .018, .014)])], count, R, **k)

def beans(count=16, R=.85, **k):
    b = bean(); b.scale = (1, 1, 1); k = {"size": (.15, .19), "spread": .16, "seed": 3, **k}; return sprinkle([b], count, R, **k)

def chunk_items(seed=1, size=.13, color="#2c1007"):
    m = material("choc", color, rough=.3, coat=.35, coat_rough=.2, sss=.05, scale=.03, bump=[(14, .25, .03)])
    return [blob("choc", (size*a, size*b, size*c), m, seed+i, .14, 1.3, seg=40, power=.6) for i, (a, b, c) in enumerate([(1, .8, .55), (.8, .9, .7), (1.2, .7, .5)])]

def mound(color, dark, R=.8, h=.36, seed=1, grain=.05):
    """A heap of something ground: coffee, sugar, malt."""
    a, b = srgb(dark), srgb(color)
    prof = [(1e-4+R*i/110, 0) for i in range(20)]+[(R*(1-i/150)+1e-4, h*(1-(1-i/150)**1.6)) for i in range(151)]
    def shape(x, y, z, r, q):
        k = 1+.07*fbm((math.cos(q), math.sin(q), seed), 2, 3, seed); n = fbm((x, y, z), 13, 5, seed)
        return x*k*(1+grain*n), y*k*(1+grain*n), z+grain*.9*n*(1 if z > 0 else 0)
    return lathe("mound", prof, material("mound", rough=.85, bump=[(60, .9, .03), (140, .7, .015)]), 260, shape, lambda x, y, z, r, q: lerp(a, b, smooth(fbm((x, y, z), 16, 4, seed), -.5, .5)))

# ---------- fries and sides ----------
def fry_items():
    m = material("fry", rough=.42, sss=.15, radius=(1, .6, .2), scale=.05, coat=.18, coat_rough=.25, bump=[(26, .25, .015)])
    gold, pale, brown, skin = map(srgb, ("#e79a22", "#f7cf6e", "#b05e10", "#6d3a14")); out = []
    for s in range(7):
        rng = random.Random(s); L = rng.uniform(.95, 1.45); w = rng.uniform(.062, .078); bend = rng.uniform(-.09, .09); V, F, C = [], [], []; n, k = 46, 24
        for i in range(n+1):
            t = i/n; e = min(1, (min(t, 1-t)*L/.03)); e = math.sqrt(max(1-(1-e)**2, .0004))
            for j in range(k):
                a = j/k*2*math.pi; c, q = math.cos(a), math.sin(a)
                x = math.copysign(abs(c)**.45, c)*w*e; y = math.copysign(abs(q)**.45, q)*w*e; z = (t-.5)*L; f = fbm((x*4, y*4, z*2), 2.4, 3, s)
                V.append((x*(1+.12*f)+bend*math.sin(t*math.pi), y*(1+.12*f), z))
                col = lerp(pale, gold, smooth(f, -.4, .35)); col = lerp(col, brown, smooth(abs(t-.5), .4, .5)*.75+smooth(f, .25, .7)*.4)
                if s % 3 == 0 and c > .8: col = lerp(col, skin, .85)
                C.append(col)
        for i in range(n):
            for j in range(k): F.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
        out.append(mesh("fry", V, F, m, C))
    return out

def inside_box(o):
    """Moves a fry towards the middle until no part of it goes through the paper box."""
    turn = o.rotation_euler.to_matrix(); points = [turn @ v.co for v in o.data.vertices]
    for _ in range(80):
        out = False
        for q in points:
            x, y, z = q+o.location; w = .62+.24*z/1.1
            if 0 < z < 1.46 and abs(x/(w*.95))**2.78+abs(y/(w*.46*.92))**2.78 > 1: out = True; break
        if not out: return
        o.location.x *= .97; o.location.y = (o.location.y-.03)*.95+.03

def standing_fries(back, seed):
    items = fry_items(); root = group("fries"); rng = random.Random(seed)
    for i in range(24):
        x = -.56+1.12*((i % 12)+rng.uniform(.1, .9))/12; y = rng.uniform(.04, .19) if back else rng.uniform(-.13, .03)
        copy(rng.choice(items), root, (x, y, (1.4 if back else 1.2)+rng.uniform(-.2, .24)-.3*x*x), (rng.uniform(-.05, .07), x*.46+rng.uniform(-.11, .11), rng.uniform(0, 6)))
    for o in root.children: inside_box(o)
    drop(*items); return root

def fries_pile(seed=1, count=70, R=.86, h=.62):
    items = fry_items(); root = group("pile"); rng = random.Random(seed)
    for i in range(count):
        t = i/count; a = rng.uniform(0, 6.28); d = R*(1-t*.75)*math.sqrt(rng.random())*.75
        copy(rng.choice(items), root, (d*math.cos(a), d*math.sin(a)*.8, .16+h*t+rng.uniform(-.03, .03)), (math.pi/2+rng.uniform(-.3, .3), rng.uniform(-.25, .25), rng.uniform(0, 6.28)), .82)
    drop(*items); return root

def carton():
    red, dark, moon, paper = map(srgb, ("#cf2512", "#a3170a", "#ffb51c", "#f7e6c6"))
    prof = [(1, i/90) for i in range(91)]+[(.975, 1-i/90) for i in range(91)]+[(1e-3, .02)]
    def shape(x, y, z, r, a):
        c, s = math.cos(a), math.sin(a); c, s = math.copysign(abs(c)**.72, c), math.copysign(abs(s)**.72, s)
        top = 1.12-.3*max(-s, 0)**1.5*(1-abs(c)**2.2)+.32*max(s, 0); w = .62+.24*z
        return r*c*w, r*s*w*.46, z*top
    def color(x, y, z, r, a):
        if r < .99: return paper
        d, e = math.hypot(x, z-.42), math.hypot(x-.11, z-.46)
        return moon if y < 0 and d < .235 and e > .2 else lerp(dark, red, smooth(z, 0, .25))
    return lathe("carton", prof, material("carton", rough=.45, coat=.15), 420, shape, color)

def potatoes():
    root = group("potatoes"); skin, spot, cut = map(srgb, ("#b9853f", "#7c5222", "#f8e29a"))
    m = material("potato", rough=.55, sss=.15, scale=.05, coat=.1, bump=[(22, .3, .02)])
    for i, (x, y, rot) in enumerate([(-.52, .05, (1.05, 0, .35)), (.5, -.05, (.95, .1, -.5)), (.02, .42, (-.4, .2, 1.2))]):
        def shape(x_, y_, z_, r, a, s=i):
            k = 1+.13*fbm((x_, y_, z_), 1.2, 3, s+3); return x_*.56*k, y_*.38*k, min(z_*.36*k, .1 if s < 2 else 9)
        prof = [(max(math.cos(a), 1e-4), math.sin(a)) for a in np.linspace(-math.pi/2, math.pi/2, 90)]
        lathe("potato", prof, m, 150, shape, lambda x_, y_, z_, r, a: cut if z_ > .0995 and math.hypot(x_/.56, y_/.38) < .96 and i < 2 else lerp(skin, spot, smooth(fbm((x_, y_, z_), 6, 4, 2), .1, .6))).parent = root
        o = root.children[-1]; o.location = (x, y, .3); o.rotation_euler = rot
    return root

def batter_ring(seed, R=.56, w=.155):
    lo, hi, dark = map(srgb, ("#b9620f", "#f4b04a", "#8a400b"))
    prof = [(R+w*math.cos(t), w*.95*math.sin(t)) for t in np.linspace(0, 2*math.pi, 61)]; cache = {}
    def shape(x, y, z, r, a):
        d = noise.voronoi(Vector((x, y, z))*7+Vector((seed*4, 0, 0)))[0]; f = .5*fbm((x, y, z), 3.4, 3, seed)+.7-1.4*d[0]+.35*fbm((x, y, z), 15, 4, seed)
        o = 1+.07*fbm((math.cos(a), math.sin(a), seed), 1.2, 2, seed); q = Vector((x*o, y*o, z)); c = Vector((math.cos(a)*R*o, math.sin(a)*R*o, 0)); q += (q-c)*f*.3; p = tuple(q); cache[p] = f; return p
    return lathe("batter", prof, material("batter", rough=.5, sss=.1, radius=(1, .5, .2), scale=.04, coat=.15, coat_rough=.3, bump=[(26, .5, .03), (90, .35, .01)]), 260, shape,
                 lambda x, y, z, r, a: lerp(lerp(lo, hi, smooth(cache[(x, y, z)], -.4, .8)), dark, np.clip(.7*fbm((x, y, z), 2.2, 3, seed+5), 0, .6)))

def ring_set(places):
    root = group("rings")
    for s, x, y, z, rx, ry in places:
        o = batter_ring(s); o.parent = root; o.location = (x, y, z); o.rotation_euler = (rx, ry, s)
    return root

def jalapenos(count=9, R=.6, seed=2, **k):
    skin, flesh, core = map(srgb, ("#2f7a12", "#a9d05a", "#dcebaa")); m = material("jal", rough=.2, sss=.3, radius=(.6, 1, .3), scale=.04, coat=.6, coat_rough=.08)
    def make(s):
        prof = [(.17+.065*math.copysign(abs(math.cos(t))**.6, math.cos(t)), .03*math.copysign(abs(math.sin(t))**.6, math.sin(t))) for t in np.linspace(0, 2*math.pi, 31)]
        o = lathe("jal", prof, m, 90, lambda x, y, z, r, a: (x*(1+.05*math.sin(3*a+s)), y*(1+.05*math.sin(3*a+s)), z+.015*math.sin(2*a)), lambda x, y, z, r, a: lerp(flesh, skin, smooth(math.hypot(x, y), .205, .222)))
        w = blob("web", (.12, .025, .02), material("jalw", "#dcebaa", rough=.3, sss=.3), s, .2, seg=24); w.parent = o; w2 = blob("web", (.025, .12, .02), w.data.materials[0], s, .2, seg=24); w2.parent = o; return o
    root = group("jals"); rng = random.Random(seed)
    for i in range(count):
        a = i/count*6.28*2.4; d = R*math.sqrt((i+.5)/count); o = make(i); o.parent = root
        o.location = (d*math.cos(a), d*math.sin(a)*.85, k.get("dome", 0)*(1-(d/R)**2)); o.rotation_euler = (.35+rng.uniform(-.3, .3), rng.uniform(-.35, .35), a)
    return root

def crumbs(color="#c9741a", count=110, R=.7, size=.06, **k):
    m = material("crumb", color, rough=.55, coat=.1, sss=.1, scale=.03, bump=[(30, .5, .02)])
    return sprinkle([blob("crumb", (size*a, size*b, size*c), m, i, .5, 1.8, seg=22) for i, (a, b, c) in enumerate([(1.5, .5, .35), (.8, .7, .5), (2, .4, .3), (1, .5, .6)])], count, R, **k)

def herbs(count=70, R=.7, **k):
    m = material("herb", "#4c9a22", rough=.4, sss=.2, coat=.2); root_items = []
    for i in range(2): root_items.append(lathe("herb", [(.036, -.012), (.046, -.012), (.046, .012), (.036, .012), (.036, -.012)], m, 20))
    return sprinkle(root_items, count, R, **k)

def cheese_sauce(R=.86, lift=.5, color="#ffa812", seed=4):
    o = sauce(color, seed, R); me = o.data
    for v in me.vertices:
        d = math.hypot(v.co.x, v.co.y)/R; v.co.z += lift*(1-min(d, 1)**2)+.05*fbm((v.co.x, v.co.y, 0), 2.4, 3, seed); v.co.y *= .85
    return o

def wing(seed):
    lo, hi, char = map(srgb, ("#8f1f06", "#e8560f", "#3d0d04")); n, k = 150, 110; V, F, C = [], [], []
    for i in range(n+1):
        t = i/n; r = .27*math.sin(math.pi*min(t*1.18, 1)**.72)**.8*(1-.42*t)+.052*smooth(t, .6, .82); r *= min(1, math.sqrt(max(1-(max(t-.965, 0)/.035)**2, .0001)))
        for j in range(k):
            a = j/k*2*math.pi; x = (t-.45)*1.15; y, z = r*math.cos(a)*1.05, r*math.sin(a)*.9+.07*math.sin(t*3); meat = 1-smooth(t, .72, .8)
            f = fbm((x, y, z), 3.2, 4, seed)*.6+fbm((x, y, z), 11, 4, seed)*.4; q = 1+meat*.24*f
            V.append((x, y*q, z*q)); c = lerp(lerp(lo, hi, smooth(f, -.4, .4)), char, smooth(fbm((x, y, z), 2.6, 3, seed+4), .15, .6)*.75); C.append(lerp(srgb("#f3dfb8"), c, meat))
    for i in range(n):
        for j in range(k): F.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
    return mesh("wing", V, F, material("wing", rough=.24, sss=.12, radius=(1, .3, .1), scale=.04, coat=.9, coat_rough=.08, bump=[(20, .35, .02)]), C)

def wing_set(places):
    root = group("wings")
    for s, x, y, z, turn, lean in places:
        o = wing(s); o.parent = root; o.location = (x, y, z); o.rotation_euler = (s, lean, turn); o.scale = (1.14,)*3
    return root

def celery():
    root = group("celery"); a, b = srgb("#b9d86a"), srgb("#6fa52c"); m = material("celery", rough=.3, sss=.3, radius=(.6, 1, .3), scale=.05, coat=.4, coat_rough=.12)
    for i in range(7):
        L = 1.25; V, F, C = [], [], []; n, k = 30, 40
        for p in range(n+1):
            t = p/n
            for j in range(k):
                q = j/k*2*math.pi; c, s = math.cos(q), math.sin(q); w = .1*(1+.06*math.cos(q*9)*(s < .2)); y, z = c*w, s*w*.75
                if s > 0: z = s*w*.75-.075*max(0, 1-(c/.75)**2)
                V.append(((t-.5)*L, y, z+.05*math.sin(t*3))); C.append(lerp(b, a, smooth(s, -.6, .8)))
        for p in range(n):
            for j in range(k): F.append((p*k+j, p*k+(j+1) % k, (p+1)*k+(j+1) % k, (p+1)*k+j))
        F += [tuple(range(k-1, -1, -1)), tuple(n*k+j for j in range(k))]
        o = mesh("stick", V, F, m, C); o.parent = root; o.location = (.05*(i % 3), (i-3)*.2, .1+.07*(i % 2)); o.rotation_euler = (0, .05*(i % 3-1), .12*math.sin(i*2.1))
    return root

def halloumi():
    root = group("halloumi"); base, mark, gold = map(srgb, ("#fff3d2", "#8a4a16", "#edbf6c")); m = material("halloumi", rough=.4, sss=.35, radius=(1, .7, .4), scale=.07, coat=.3, bump=[(16, .2, .02)])
    for i, (x, y, r) in enumerate([(-.42, -.18, .1), (.42, -.16, -.12), (0, .4, 1.5)]):
        def shape(x_, y_, z_, rr, a, s=i):
            c, q = math.cos(a), math.sin(a); c, q = math.copysign(abs(c)**.35, c), math.copysign(abs(q)**.35, q); k = 1+.03*fbm((c, q, z_), 1.5, 3, s); return rr*c*.5*k, rr*q*.36*k, z_
        o = lathe("slab", rounded_disc(1, .2, .1, 60, 14), m, 200, shape, lambda x_, y_, z_, rr, a: lerp(lerp(base, gold, smooth(fbm((x_, y_, z_), 4, 3, i), 0, .5)*.7), mark, smooth(math.sin((x_+y_*.35)*27), .55, .85)*(.9 if z_ > .1 else .55)))
        o.parent = root; o.location = (x*1.15, y*1.15, .012*i); o.rotation_euler = (0, 0, r)
    return root

def leaves(count=5, R=.4, size=.4, seed=1):
    root = group("leaves"); dark, light = srgb("#2f7d22"), srgb("#9fd055"); m = material("mint", rough=.4, sss=.15, coat=.2, translucent=.25)
    V, F, C = [], [], []; n, k = 50, 30
    for i in range(n+1):
        u = i/n; w = .42*max(math.sin(math.pi*u**.8), 0)**.8*(1+.05*math.sin(u*70))
        for j in range(k+1):
            v = j/k*2-1; vein = abs(math.sin((u*9-abs(v)*2)*math.pi))**.5; V.append((u, v*w, .12*abs(v)**1.4-.32*(u-.3)**2+.02*vein)); C.append(lerp(light, dark, min(1, abs(v)*12, .35+vein)))
    for i in range(n):
        for j in range(k): q = i*(k+1)+j; F.append((q, q+k+1, q+k+2, q+1))
    leaf = mesh("leaf", V, F, m, C)
    for i in range(count): a = i/count*6.28+seed; copy(leaf, root, (math.cos(a)*R*.3, math.sin(a)*R*.3, .06*(i % 2)), (0, -.35-.2*(i % 2), a), size*(1-.1*(i % 3)))
    drop(leaf); return root

# ---------- coffee ----------
def cup_layers(kind, glaze, size=1.0):
    """Returns saucer, cup and the drink's surface as separate objects."""
    parts = {o.name.split(".")[0]: o for o in made(lambda: cup(kind, glaze))}
    parts["handle"].parent = parts["cup"]
    for k in ("cup", "coffee"): parts[k].scale = (size,)*3
    parts["saucer"].scale = (min(1, size*1.12),)*3
    return parts["saucer"], parts["cup"], parts["coffee"]

def rosetta_image():
    S = 1200; c = S/2; im = Image.new("RGB", (S, S), "#8a4a1d"); d = ImageDraw.Draw(im)
    d.ellipse([c-410, c-410, c+410, c+410], outline="#c98a4e", width=26)
    for i in range(7):                                        # stacked leaves, then a stem pulled through
        y = c-250+i*78; w = 150+38*i if i < 4 else 264-62*(i-3)
        d.polygon([(c+w*math.cos(t), y+92*math.sin(t)-70*abs(math.cos(t))**1.6) for t in np.linspace(0, 2*math.pi, 90)], fill="#f8e6c8")
        d.polygon([(c+w*.93*math.cos(t), y+30+66*math.sin(t)-62*abs(math.cos(t))**1.6) for t in np.linspace(0, 2*math.pi, 90)], fill="#9a5524")
    d.polygon([(c-9, c-330), (c+9, c-330), (c+20, c+330), (c-20, c+330)], fill="#f8e6c8"); d.ellipse([c-70, c-400, c+70, c-290], fill="#f8e6c8")
    im.filter(ImageFilter.GaussianBlur(6)).save("/tmp/rosetta.png"); return bpy.data.images.load("/tmp/rosetta.png", check_existing=True)

def crema_image():
    g = np.random.default_rng(8); S = 900; y, x = np.mgrid[0:S, 0:S]; rad = np.hypot(x-S/2, y-S/2)/(S/2)
    n = sum(np.asarray(Image.fromarray(g.normal(0, 1, (q, q)).astype("f")).resize((S, S), Image.BICUBIC))*w for q, w in ((5, .14), (14, .1), (60, .06), (220, .05)))
    t = np.clip(.5+n+.25*np.cos(rad*9), 0, 1)[..., None]; a = np.array([110, 52, 16])*(1-t)+np.array([205, 132, 58])*t
    Image.fromarray(a.astype("uint8")).save("/tmp/crema.png"); return bpy.data.images.load("/tmp/crema.png", check_existing=True)

def art(kind): return {"rosetta": rosetta_image, "crema2": crema_image}[kind]() if kind in ("rosetta", "crema2") else latte_image(kind)

def set_image(o, img):
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == "TEX_IMAGE": n.image = img

def ice_cubes(places, size=.27):
    root = group("ice"); m = ice_material()
    for i, (x, y, z) in enumerate(places):
        o = blob("ice", (size, size*.95, size*.9), m, i, .06, 1.6, power=.34, seg=80); o.parent = root; o.location = (x, y, z); o.rotation_euler = (i*1.3, i*.8, i*2.1)
    return root

def clay_cup():
    a, b = srgb("#c4703c"), srgb("#8e4520"); H = 1.25
    o = [(.86, H), (.9, H-.05), (.84, H*.72), (.72, H*.4), (.56, .06), (.5, 0), (1e-4, 0)]; i = [(1e-4, .1), (.46, .1), (.64, H*.4), (.76, H*.72), (.8, H-.04)]
    return lathe("clay", curve(i+o), material("clay", rough=.85, bump=[(9, .3, .03), (70, .4, .01)]), 200, lambda x, y, z, r, q: (x*(1+.008*math.sin(z*52)), y*(1+.008*math.sin(z*52)), z),
                 lambda x, y, z, r, q: lerp(a, b, np.clip(.5+.8*fbm((x, y, z*3), 2.4, 4, 3), 0, 1)*.8))

def tea_leaves(count=240, R=.75):
    m = material("tea", "#22100a", rough=.6, coat=.15); return sprinkle([blob("tea", s, m, i, .5, 1.5, seg=14) for i, s in enumerate([(.07, .018, .016), (.045, .022, .02), (.09, .014, .014)])], count, R, z=.12, spread=.09, dome=.1)

def cardamom(count=9, R=.7):
    a, b = srgb("#b5c96a"), srgb("#6d8f34"); m = material("card", rough=.5, sss=.2, coat=.1)
    prof = [(max(math.cos(q), 1e-4), math.sin(q)) for q in np.linspace(-math.pi/2, math.pi/2, 40)]
    o = lathe("card", prof, m, 72, lambda x, y, z, r, q: (x*.085*(1+.09*math.cos(q*9))*(1-.25*z), y*.085*(1+.09*math.cos(q*9))*(1-.25*z), z*.17), lambda x, y, z, r, q: lerp(b, a, .5+.5*math.cos(q*9)))
    return sprinkle([o], count, R, z=.15, spread=.1, size=(.85, 1.15), seed=5)

# ---------- shakes and the cookie ----------
def whipped_cream(R=.6, h=.75, color="#fff8ea"):
    p = [(1e-4, 0)]+[(R*(1-t)**.62*(1+.13*math.sin(t*math.pi*5.2)), t*h) for t in np.linspace(0, .985, 130)]+[(1e-4, h*1.02)]
    return lathe("cream", p, material("cream", color, rough=.42, sss=.5, radius=(1, .8, .6), scale=.07, coat=.15), 260, lambda x, y, z, r, a: (x*(1+.1*math.cos(a*8+z*9)), y*(1+.1*math.cos(a*8+z*9)), z))

def straw(x=.2, y=.12, z=1.2, L=2.0, lean=.2):
    a, b = srgb("#d3260f"), srgb("#fff5e2"); p = [(.075, i/80*L) for i in range(81)]+[(.063, L-i/80*L) for i in range(81)]
    o = lathe("straw", p, material("straw", rough=.45, coat=.2), 48, color=lambda x_, y_, z_, r, q: a if (z_*4.2+q/6.283) % 1 < .5 else b); o.location = (x, y, z); o.rotation_euler = (.05, lean, 0); return o

def scoops(color="#fff0c9", specks="#6b4a2a", places=((-.42, 0, .42, .46), (.42, -.08, .42, .46), (0, .3, .62, .44))):
    root = group("scoops"); a, b = srgb(color), srgb(specks); m = material("icecream", rough=.45, sss=.5, radius=(1, .8, .5), scale=.06, coat=.1, bump=[(10, .3, .04)])
    for i, (x, y, z, R) in enumerate(places):
        o = blob("scoop", (R, R, R), m, i, .1, 3.2, lambda x_, y_, z_, r, q: lerp(a, b, smooth(noise.noise(Vector((x_, y_, z_))*38), .52, .6)*.7), seg=170)
        for v in o.data.vertices:
            k = smooth(-v.co.z/R, .25, .7)*.22*(1+.7*fbm(tuple(v.co), 5, 3, i)); v.co.x *= 1+k; v.co.y *= 1+k; v.co.z = max(v.co.z, -.72*R)
        o.parent = root; o.location = (x, y, z-.1)
    return root

def cookie(seed=1, R=1.05, h=.3):
    gold, brown, crack = map(srgb, ("#d99a4e", "#8f4f1c", "#6b3510")); cache = {}
    def shape(x, y, z, r, a):
        k = 1+.035*fbm((math.cos(a), math.sin(a), seed), 1.8, 3, seed); d = noise.voronoi(Vector((x*2.3+seed*3, y*2.3, 0)))[0]; edge = d[1]-d[0]
        c = (1-smooth(edge, 0, .1))*(1 if z > h*.5 else 0)*(1-smooth(r, .8*R, R)); f = fbm((x, y, z), 9, 5, seed)
        p = (x*k*(1+.015*f), y*k*(1+.015*f), z*(1+.18*(1-(r/R)**2))-.05*c+.025*f*(1 if z > .02 else 0)+.04*fbm((x, y, 0), 2.5, 3, seed)*(1 if z > h*.5 else 0)); cache[p] = (c, f); return p
    def color(x, y, z, r, a):
        c, f = cache[(x, y, z)]; q = lerp(gold, brown, np.clip(smooth(r, .55*R, R)*.8+.5*f, 0, 1)); return lerp(q, crack, c*.5)
    return lathe("cookie", rounded_disc(R, h, .15, 110, 22), material("cookie", rough=.7, sss=.1, scale=.04, bump=[(30, .5, .02), (90, .4, .008)]), 360, shape, color)

def melted_chunks(R=.8, z=.34, count=15, seed=2):
    items = chunk_items(seed, .2); return sprinkle(items, count, R, z=z, spread=.015, size=(.75, 1.15), seed=seed, flat=True)

def butter():
    root = group("butter"); m = material("butter", "#ffd968", rough=.3, sss=.5, radius=(1, .7, .2), scale=.08, coat=.3, coat_rough=.12, bump=[(4, .15, .04)])
    for i, (x, y, r) in enumerate([(-.38, 0, .3), (.36, -.1, -.25), (.02, .36, .9)]):
        o = blob("pat", (.36, .3, .13), m, i, .05, 1.4, power=.3, seg=90); o.parent = root; o.location = (x, y, .13+.02*i); o.rotation_euler = (.03, .05*(i-1), r)
    return root

def brown_onions():
    o = onions(4)
    white, brown = srgb("#c98a3e"), srgb("#7a3a10")
    for c in o.children:
        a = c.data.color_attributes["Col"]; n = len(c.data.vertices); buf = np.empty(n*4, "f"); a.data.foreach_get("color", buf); buf = buf.reshape(n, 4)
        k = np.array([smooth(fbm(tuple(v.co), 5, 3, 2), -.4, .4) for v in c.data.vertices])[:, None]; buf[:, :3] = white*(1-k)+brown*k; a.data.foreach_set("color", buf.ravel())
    return o

# ---------- the dishes ----------
def same(z, o): o.location.z += z; return (o, o)
def hidden(z, o): o.location.z += z; return (None, o)
def swap(closed, z, alone): alone.location.z += z; return (closed, alone)

def half():
    return [same(0, bottom_bun()), same(.36, sauce("#c9200c", 5)), same(.42, patty(3)), same(.695, cheese(.75, 6)), same(.76, brown_onions()), same(.87, top_bun())]

def green():
    return [same(0, bottom_bun()), same(.38, lettuce(11)), same(.42, halloumi()), same(.64, tomatoes()), same(.77, sauce("#e6f0c8", 12)), hidden(.84, leaves(6, .5, .55)), same(.8, top_bun())]

def fries():
    p = pot(); at(p, .78, -.62, 0); both = group("both"); standing_fries(True, 1).parent = both; standing_fries(False, 2).parent = both
    return [hidden(0, potatoes()), same(0, carton()), same(0, both), hidden(1.75, salt(150, .8)), same(0, p)]

def loaded():
    return [same(0, plate(1.4, "#2b1a16", "#ffb51c")), same(0, fries_pile(3, 110, 1.12, .62)), same(.42, cheese_sauce(1.02, .5)), same(.6, jalapenos(12, .78, dome=.38)), same(.62, crumbs(count=90, R=.86, dome=.38, spread=.02, flat=True, seed=4)), same(.66, herbs(60, .85, dome=.38, spread=.02, flat=True, seed=6))]

def rings():
    p = pot("#e4481b"); at(p, .98, -1.16, -.08)
    return [same(0, plate(1.4)), same(0, ring_set([(1, -.52, .1, .2, .08, 0), (2, .5, .22, .2, 0, .1), (3, -.02, -.5, .2, -.08, .1)])), hidden(.5, onions(6)), same(0, ring_set([(4, -.2, .2, .5, .1, .12), (5, .3, -.16, .52, -.1, .06)])), same(0, ring_set([(6, .02, .06, .82, .14, -.12)])), hidden(.95, salt(110, .7)), same(0, p)]

def settle(root, name):
    """Lays loose pieces on the object below them and removes the ones that miss it."""
    bpy.context.view_layer.update(); graph = bpy.context.evaluated_depsgraph_get()
    for o in list(root.children):
        start = o.matrix_world.translation.copy(); start.z = 4; found = False
        for _ in range(60):
            hit, spot, normal, _, target, _ = bpy.context.scene.ray_cast(graph, start, (0, 0, -1))
            found = hit and target.name.startswith(name)
            if found or not hit: break
            start.z = spot.z-.001
        if not found or normal.z < .35: bpy.data.objects.remove(o); continue
        o.location = spot+normal*.008-root.location
        o.rotation_euler = normal.to_track_quat("Z", "Y").to_euler()
    return root

def wings():
    p = pot("#f3ecd4"); at(p, .98, -1.18, -.08)
    chives = lambda count: herbs(count, .6, z=.12, dome=.3, spread=.02, flat=True, seed=8)
    layers = [same(0, plate(1.45)), swap(None, .1, celery()), same(0, wing_set([(1, -.62, .3, .3, .4, .05), (2, .5, .42, .3, 2.6, 0), (3, -.5, -.42, .3, 3.5, .05), (7, .62, -.2, .3, -.5, .05), (9, .05, -.55, .3, -.15, .05), (11, .0, .1, .3, 1.7, 0)])),
            same(0, wing_set([(4, -.34, -.05, .74, .5, .05), (5, .36, .1, .74, 2.7, .08), (13, .04, -.1, 1.06, -.5, .12)])), hidden(.85, sauce("#d62a08", 8, .72)), swap(chives(60), .72, chives(34)), same(0, p)]
    settle(layers[5][0], "wing"); return layers

def coffee_dish(kind, glaze, size, drink, bottom):
    s, c, top = cup_layers(kind if kind in ("art",) else "crema", glaze, size)
    img = art(kind); set_image(top, img); R = .9*size; z = .95*size
    layers = [same(0, s), bottom, same(0, c)]+[hidden(z+.1*i, liquid(col, R, .2*size, 3+i)) for i, col in enumerate(drink)]
    return layers+[swap(top, z-.05, liquid("#e9cfa4" if kind != "crema2" else "#a8642a", R, .15*size, 9, img, .3, 6))]

def latte(): return coffee_dish("art", "#c8321a", 1, ["#38140a", "#fff3df"], hidden(.1, beans()))
def flat(): return coffee_dish("rosetta", "#f8ead2", .86, ["#38140a", "#fff3df"], hidden(.1, beans(15, .8, seed=6)))

def iced():
    R, H = .66, 2.0; a, b, c = srgb("#fff0cf"), srgb("#d9a263"), srgb("#5a2509")
    def col(x, y, z, r, q): t = z/H+.12*fbm((x*1.6, y*1.6, z*.9), 1.8, 4, 4); return lerp(lerp(a, b, smooth(t, .2, .5)), c, smooth(t, .48, .82))
    f = fill(R, H, 1.72, col); ice = [(-.2, -.18, 1.74), (.24, -.05, 1.78), (-.02, .24, 1.76)]
    return [same(0, tall_glass(R, H)), swap(f, .3, liquid("#f6dca2", .72, .2, 2)), hidden(.9, liquid("#fff5e4", .78, .2, 5)), swap(ice_cubes(ice, .24), .2, ice_cubes([(-.42, -.1, 1.1), (.3, -.28, 1.12), (.02, .3, 1.24), (.5, .24, 1.1)], .25)), hidden(1.4, liquid("#3a1408", .74, .19, 7)), hidden(1.5, beans(9, .6, seed=4))]

def chai():
    m = material("tea", rough=.25, sss=.4, radius=(1, .6, .3), scale=.05, coat=.5, coat_rough=.1); x, y_ = srgb("#c07a40"), srgb("#e0a869")
    top = lathe("chai", [(1e-4+.79*i/50, 1.08+.015*smooth(i/50, .9, 1)) for i in range(51)], m, 140, color=lambda x_, y, z, r, a: lerp(x, y_, smooth(fbm((x_, y, 0), 3, 5, 2)+.35*smooth(r, .6, .78), -.1, .6)))
    return [hidden(0, tea_leaves()), hidden(.1, cardamom()), same(0, clay_cup()), hidden(1.0, liquid("#fff3df", .78, .19, 4)), swap(top, 1.1, liquid("#c07a40", .78, .19, 6, swirl="#e6b57c"))]

def shake(kind):
    R, H = .68, 1.9; choc = kind == "choc"; a, b = (srgb("#7a4426"), srgb("#5a2c16")) if choc else (srgb("#d9b088"), srgb("#a8713f"))
    f = fill(R, H, 1.78, lambda x, y, z, r, q: lerp(a, b, smooth(math.sin(q*2+z*5)+1.3*fbm((x, y, z), 2, 3, 2), .55, .9)), True)
    cream = whipped_cream(.57, .8); cream.location.z = 1.76
    base = [same(0, tall_glass(R, H, True))]
    if choc: base += [hidden(.2, mound("#f0d3a0", "#d3a767", .78, .32, 4, .035)), hidden(.7, scoops("#6b3a20", "#3a1a0c")), swap(f, 1.2, liquid("#6d3a20", .8, .2, 5, swirl="#3a180b"))]
    else: base += [hidden(.2, beans(15, .8, seed=12)), hidden(.7, scoops()), swap(f, 1.2, liquid("#d9b088", .8, .2, 5, swirl="#8a5227"))]
    base += [swap(straw(.2, .12, .9, 2.05, .16), 0, straw(-.95, 0, 1.5, 2.05, 1.38)), same(0, cream)]
    top = sprinkle(chunk_items(3, .075), 16, .42, z=2.05, dome=.42, spread=.03, size=(.6, 1.1), seed=5) if choc else sprinkle([bean()], 7, .36, z=2.1, dome=.4, spread=.02, size=(.085, .1), seed=5)
    return base+[same(0, top)]

def cookies():
    low = cookie(1); low.location = (-.04, .05, .06); hi = cookie(2); hi.location = (.05, -.03, .44); hi.rotation_euler = (.03, -.05, 1)
    lo = group("low"); low.parent = lo; a = melted_chunks(.95, .37, 9, 5); a.parent = lo
    return [same(0, plate(1.45)), hidden(.1, mound("#c98a45", "#8a5220", .85, .34, 3)), hidden(.2, butter()), same(0, lo), same(0, hi), same(0, at(melted_chunks(.8, .77, 11, 2))), same(.86, salt(60, .8, spread=.02, flat=True))]

def espresso():
    layers = coffee_dish("crema2", "#1f1512", .7, ["#2a0d05"], hidden(.1, beans(16, .85, seed=9)))
    return layers[:2]+[hidden(.3, mound("#5a2c14", "#241006", .8))]+layers[2:]

# name: (build, middle height, camera height above the middle, lens)
dishes = {
    "half": (half, .76, 1.5, 108), "green": (green, .74, 1.5, 108), "fries": (fries, .98, 1.7, 98), "loaded": (loaded, .5, 2.6, 98), "rings": (rings, .42, 2.6, 96), "wings": (wings, .48, 2.7, 96),
    "latte": (latte, .42, 3.6, 94), "flat": (flat, .38, 3.6, 100), "espresso": (espresso, .3, 3.4, 118), "iced": (iced, 1.0, 1.9, 112), "chai": (chai, .62, 2.6, 118),
    "shake": (lambda: shake("coffee"), 1.42, 1.4, 80), "malt": (lambda: shake("choc"), 1.42, 1.4, 80), "cookie": (cookies, .45, 3.1, 100)
}

def tree(o): return [o]+[c for k in o.children for c in tree(k)]
def show(layers, only=None):
    """only=None shows the finished dish. A number shows that layer alone."""
    for closed, alone in layers:
        for o in filter(None, (closed, alone)):
            for t in tree(o): t.hide_render = True
    for i, (closed, alone) in enumerate(layers):
        o = closed if only is None else alone if i == only else None
        if o:
            for t in tree(o): t.hide_render = False

def setup(name, w, h, samples):
    build, mid, up, lens = dishes[name]; s = reset(w, h, samples); s.cycles.film_transparent_glass = True; s.cycles.transmission_bounces = 8; s.cycles.max_bounces = 10
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    layers = build(); lights(mid); camera((0, -8.4, mid+up), (0, 0, mid), lens); return layers
