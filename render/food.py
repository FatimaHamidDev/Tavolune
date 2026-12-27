"""Builds the food for Tavolune in Blender, from maths only (no downloaded models)."""
import math, random
import bpy
import numpy as np
from mathutils import Vector, noise
from PIL import Image, ImageDraw, ImageFilter

def srgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]
    return np.array([x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c])

def fbm(p, scale, octaves=4, seed=0):
    return noise.fractal(Vector(p)*scale + Vector((seed*7.1, seed*3.3, seed*1.7)), 1.0, 2.0, octaves)

def lerp(a, b, t): return a + (b-a)*t
def smooth(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------- materials ----------
def material(name, color=None, rough=.5, sss=0, radius=(1,.4,.2), scale=.06, coat=0, coat_rough=.15, bump=None, spec=.5, image=None, rough_noise=0, translucent=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = radius
    b.inputs["Subsurface Scale"].default_value = scale
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = coat_rough
    if image:
        t = n.new("ShaderNodeTexImage"); t.image = image; src = t.outputs["Color"]
        l.new(src, b.inputs["Base Color"])
    elif color is None:
        a = n.new("ShaderNodeVertexColor"); a.layer_name = "Col"; src = a.outputs["Color"]
        l.new(src, b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*srgb(color), 1); src = None
    coord = n.new("ShaderNodeTexCoord")
    if rough_noise:
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 9
        r = n.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = max(0, rough-rough_noise); r.inputs["To Max"].default_value = rough+rough_noise
        l.new(coord.outputs["Object"], t.inputs["Vector"]); l.new(t.outputs[0], r.inputs["Value"]); l.new(r.outputs[0], b.inputs["Roughness"])
    last = None
    for sc, strength, dist in (bump or []):
        t = n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = sc; t.inputs["Detail"].default_value = 6
        u = n.new("ShaderNodeBump"); u.inputs["Strength"].default_value = strength; u.inputs["Distance"].default_value = dist
        l.new(coord.outputs["Object"], t.inputs["Vector"]); l.new(t.outputs[0], u.inputs["Height"])
        if last: l.new(last.outputs[0], u.inputs["Normal"])
        last = u
    if last:
        l.new(last.outputs[0], b.inputs["Normal"]); l.new(last.outputs[0], b.inputs["Coat Normal"])
    if translucent and src:
        tr = n.new("ShaderNodeBsdfTranslucent"); mix = n.new("ShaderNodeMixShader"); mix.inputs[0].default_value = translucent
        l.new(src, tr.inputs["Color"]); l.new(b.outputs[0], mix.inputs[1]); l.new(tr.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], n["Material Output"].inputs["Surface"])
    return m

# ---------- mesh helpers ----------
def mesh(name, verts, faces, mat, colors=None, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces); me.update()
    me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    if colors is not None:
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.c_[np.array(colors), np.ones(len(colors))].astype("f").ravel())
    if uvs is not None:
        uv = me.uv_layers.new(name="UV"); idx = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", idx)
        uv.data.foreach_set("uv", np.array(uvs)[idx].astype("f").ravel())
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def lathe(name, profile, mat, seg=256, shape=None, color=None, uv=False):
    """Turn a list of (r, z) points around the z axis. shape(x,y,z,r,a) may move each point."""
    V, C, U, F = [], [], [], []
    n = len(profile)
    for j in range(seg):
        a = j/seg*2*math.pi; ca, sa = math.cos(a), math.sin(a)
        for r, z in profile:
            p = (r*ca, r*sa, z)
            if shape: p = shape(*p, r, a)
            V.append(p)
            if color: C.append(color(*p, r, a))
            if uv: U.append((p[0]/uv/2+.5, p[1]/uv/2+.5))
    for j in range(seg):
        k = (j+1) % seg
        for i in range(n-1): F.append((j*n+i, k*n+i, k*n+i+1, j*n+i+1))
    return mesh(name, V, F, mat, C or None, U or None)

def rounded_disc(R, h, edge, n_flat=40, n_edge=16):
    """Half outline of a disc with a rounded rim, from bottom centre to top centre."""
    pts = [(R-edge)*i/n_flat for i in range(n_flat)]
    out = [(max(r, 1e-4), 0) for r in pts]
    for i in range(n_edge*2+1):
        a = -math.pi/2 + math.pi*i/(n_edge*2)
        out.append((R-edge+edge*math.cos(a), h/2+h/2*math.sin(a)))
    return out + [(max(r, 1e-4), h) for r in reversed(pts)]

# ---------- buns ----------
def top_bun(style="brioche"):
    prof = [(1e-4+.96*i/30, 0) for i in range(30)]
    for i in range(141):
        a = -.5 + (math.pi/2+.5)*i/140
        c, s = max(math.cos(a), 0), math.sin(a)
        prof.append((1e-4+1.07*c**.78, .17+(.56*s**.93 if s > 0 else .35*s)))
    dark, gold, pale, crumb = {"brioche": ("#7c2f08", "#c8701c", "#f0bf74", "#f7dba6"), "dark": ("#1c100c", "#3a2018", "#6d4630", "#c9a27c")}[style]
    dark, gold, pale, crumb = map(srgb, (dark, gold, pale, crumb))
    def shape(x, y, z, r, a):
        k = 1 + .022*fbm((x, y, z), 1.1, 3, 2)
        dz = .022*fbm((x, y, z), 2.1, 3, 5)*smooth(z, .1, .3)
        return x*k, y*k, z*k+dz
    def color(x, y, z, r, a):
        t = z + .1*fbm((x, y, z), 2.2, 4, 3)
        c = lerp(pale, gold, smooth(t, .13, .33)); c = lerp(c, dark, smooth(t, .34, .8)*.8)
        c = c*(1+.16*fbm((x, y, z), 9, 4, 8))
        return lerp(crumb, c, smooth(z, .015, .1))
    bun = lathe("topbun", prof, material("bun", rough=.34, sss=.12, radius=(1,.45,.15), scale=.05, coat=.35, coat_rough=.22, rough_noise=.1, bump=[(5, .22, .05), (55, .12, .012)]), 280, shape, color)
    seed = material("seed", "#f6dfae" if style == "brioche" else "#f3e6cf", rough=.4, sss=.25, scale=.02, coat=.2)
    rng = random.Random(4); placed = []
    me = bpy.data.meshes.new("seedm")
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1)
    for v in bm.verts:
        taper = 1-.38*(v.co.x+1)/2*(1 if v.co.x > -.6 else .4); v.co = Vector((v.co.x*.05, v.co.y*.03*taper*1.25, v.co.z*.014))
    bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.materials.append(seed)
    bun.data.update(); vs, ns = bun.data.vertices, bun.data.vertices
    tries = 0
    while len(placed) < 190 and tries < 9000:
        tries += 1
        v = vs[rng.randrange(len(vs))]
        if v.co.z < .34 or rng.random() > smooth(v.co.z, .28, .58) or rng.random() > (v.co.x**2+v.co.y**2)**.5+.12: continue
        if any((v.co-q).length < .075 for q in placed): continue
        placed.append(v.co.copy())
        o = bpy.data.objects.new("seed", me); bpy.context.collection.objects.link(o); o.parent = bun
        o.rotation_mode = "QUATERNION"
        from mathutils import Quaternion
        nrm = Vector(v.normal); nrm = nrm if nrm.z > 0 else -nrm
        o.rotation_quaternion = nrm.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), rng.random()*6.28)
        o.location = v.co + nrm*.006; s = .85+rng.random()*.35; o.scale = (s, s, s)
    return bun

def bottom_bun(style="brioche"):
    prof = rounded_disc(1.03, .33, .13)
    side, base, crumb, toast = map(srgb, ("#c57325", "#8d410f", "#f6d79c", "#c98336") if style == "brioche" else ("#3a2018", "#1c100c", "#c9a27c", "#7a4e30"))
    def shape(x, y, z, r, a):
        k = 1+.02*fbm((x, y, z), 1.3, 3, 6); return x*k, y*k, z+(.012*fbm((x, y, 0), 7, 4, 1) if z > .3 else 0)
    def color(x, y, z, r, a):
        c = lerp(base, side, smooth(z, 0, .14)); c = lerp(c, lerp(side, crumb, .5), smooth(z, .2, .3))
        top = lerp(crumb, toast, np.clip(.45+.9*fbm((x, y, 0), 4, 5, 2), 0, 1))
        return lerp(c, top, smooth(z, .315, .328))*(1+.12*fbm((x, y, z), 9, 4, 3))
    return lathe("bottombun", prof, material("bunb", rough=.55, sss=.12, scale=.05, coat=.08, bump=[(5, .2, .05), (60, .3, .015)]), 260, shape, color)

# ---------- fillings ----------
def patty(seed=1, crispy=False):
    R, h = 1.03, .27
    prof = rounded_disc(R, h, .13, 70, 34)
    lo, hi, char = map(srgb, ("#a8500f", "#f0a640", "#8a3a0a") if crispy else ("#1d0a04", "#7d3d1c", "#2a0f06"))
    amp = 1.5 if crispy else 1
    def field(x, y, z):
        d = noise.voronoi(Vector((x, y, z))*(6.5 if crispy else 8)+Vector((seed*3, 0, 0)))[0]
        return .5*fbm((x, y, z), 3, 3, seed) + (.75-1.5*d[0]) + .35*fbm((x, y, z), 17, 4, seed)
    cache = {}
    def shape(x, y, z, r, a):
        f = field(x, y, z); k = 1+.035*fbm((math.cos(a), math.sin(a), seed), 1.6, 3, seed)
        out = smooth(r, R-.2, R)*f*.055*amp; v = (1 if z > h/2 else -1)*(1-smooth(r, R-.12, R))*f*.03*amp
        p = (x*(k+out), y*(k+out), z+v); cache[p] = f; return p
    def color(x, y, z, r, a):
        f = cache[(x, y, z)]; c = lerp(lo, hi, smooth(f, -.45, .85))
        return lerp(c, char, np.clip(.8*fbm((x, y, z), 2.4, 3, seed+9), 0, .75))
    m = material("crispy" if crispy else "patty", rough=.5 if crispy else .36, sss=.08, radius=(1, .35, .15), scale=.03, coat=.12 if crispy else .3, coat_rough=.25, rough_noise=.14, bump=[(24, .5, .03), (90, .35, .01)])
    return lathe("patty", prof, m, 420, shape, color)

def cheese(turn=0, seed=1, color="#ff9d0a"):
    N, S, R = 150, 1.0, 1.0
    V, F = [], []
    for i in range(N+1):
        for j in range(N+1):
            x, y = (i/N*2-1)*S, (j/N*2-1)*S
            x, y = x*(1-.03*y*y), y*(1-.03*x*x)
            r, a = math.hypot(x, y), math.atan2(y, x)
            rim = R + .03*fbm((math.cos(a), math.sin(a), seed), 1.7, 2, seed)
            z = .008*fbm((x, y, 0), 4, 3, seed); d = r-rim
            if d > 0:
                b, t = .075, min(d/.075, math.pi/2*.93)
                rr = rim+b*math.sin(t); z -= b*(1-math.cos(t))
                rest = max(0, d-b*math.pi/2*.93)*1.12
                rr += rest*.07; z -= rest
                x, y = rr*math.cos(a), rr*math.sin(a)
            V.append((x, y, z))
    for i in range(N):
        for j in range(N):
            k = i*(N+1)+j; F.append((k, k+N+1, k+N+2, k+1))
    o = mesh("cheese", V, F, material("cheese", color, rough=.3, sss=.55, radius=(1, .5, .12), scale=.09, coat=.35, coat_rough=.18, bump=[(3, .12, .05)]))
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .042; s.offset = 1
    b = o.modifiers.new("b", "BEVEL"); b.width = .016; b.segments = 4; b.limit_method = "ANGLE"
    o.rotation_euler.z = turn; return o

def lettuce(seed=1):
    nr, na = 60, 1100
    V, F, C = [], [], []
    inner, mid, edge = srgb("#dcea9a"), srgb("#7fb52b"), srgb("#3f8a17")
    for j in range(na):
        a = j/na*2*math.pi; ca, sa = math.cos(a), math.sin(a)
        reach = 1.2+.1*fbm((ca, sa, seed), 2.6, 3, seed)+.03*fbm((ca, sa, seed), 14, 3, seed)
        ph1 = 4*fbm((ca, sa, 0), 1.2, 2, seed+3); ph2 = 5*fbm((ca, sa, 0), 2, 2, seed+4)
        for i in range(nr):
            t = i/(nr-1); r = lerp(.35, reach, t)
            w = smooth(t, .5, 1)
            wave = math.sin(a*13+ph1)*.085+math.sin(a*31+ph2)*.05*w+math.sin(a*63+ph1*2)*.018*w
            z = wave*w - .1*w*t + .012*fbm((r*ca, r*sa, 0), 6, 4, seed)
            rr = r + .055*w*math.cos(a*31+ph2)+.02*w*math.sin(a*57)
            V.append((rr*ca, rr*sa, z))
            vein = max(0, 1-abs(math.sin(a*11+ph1*.3+3*fbm((ca*r, sa*r, 0), 2, 2, seed)))*9)
            c = lerp(inner, mid, smooth(t, .2, .75)); c = lerp(c, edge, smooth(t, .75, 1)*.8)
            c = lerp(c, inner, vein*.4*(1-t*.5)); C.append(c*(1+.2*fbm((rr*ca, rr*sa, z), 7, 3, 2)))
    for j in range(na):
        k = (j+1) % na
        for i in range(nr-1): F.append((j*nr+i, k*nr+i, k*nr+i+1, j*nr+i+1))
    return mesh("lettuce", V, F, material("lettuce", rough=.34, coat=.25, coat_rough=.2, translucent=.38, bump=[(14, .35, .03), (40, .25, .01)]), C)

def tomato_image():
    S = 1024; im = Image.new("RGB", (S, S), "#b3140a"); d = ImageDraw.Draw(im); rng = random.Random(3); c = S/2
    d.ellipse([18, 18, S-18, S-18], fill="#d63420"); d.ellipse([60, 60, S-60, S-60], fill="#e2452c")
    for k in range(6):
        a0 = k/6*2*math.pi+.2
        pts = []
        for q in range(40):
            t = q/40*2*math.pi; rad = 265+122*math.cos(t); ang = a0+.36*math.sin(t)*(1.0+.12*math.sin(3*t+k))
            pts.append((c+rad*math.cos(ang), c+rad*math.sin(ang)))
        d.polygon(pts, fill="#b81d0c")
        for _ in range(13):
            rad = 265+rng.uniform(-85, 95); ang = a0+rng.uniform(-.24, .24); x, y = c+rad*math.cos(ang), c+rad*math.sin(ang)
            d.ellipse([x-23, y-15, x+23, y+15], fill="#cf4a1c"); d.ellipse([x-13, y-8, x+13, y+8], fill="#f0b55e")
    d.ellipse([c-95, c-95, c+95, c+95], fill="#ee7a58"); 
    im = im.filter(ImageFilter.GaussianBlur(3.2))
    arr = np.asarray(im).astype(float)/255; g = np.random.default_rng(1).normal(0, 1, (S//8, S//8))
    g = np.asarray(Image.fromarray(g.astype("f")).resize((S, S), Image.BICUBIC)); arr = np.clip(arr*(1+.05*g[..., None]), 0, 1)
    p = "/tmp/tomato.png"; Image.fromarray((arr*255).astype("uint8")).save(p); return bpy.data.images.load(p, check_existing=True)

def tomatoes(count=3, R=.56):
    img = tomato_image(); root = bpy.data.objects.new("tomatoes", None); bpy.context.collection.objects.link(root)
    m = material("tomato", image=img, rough=.17, sss=.35, radius=(1, .25, .1), scale=.08, coat=.7, coat_rough=.06, bump=[(9, .25, .03)])
    for i in range(count):
        a = i/count*2*math.pi+.5
        o = lathe("slice", rounded_disc(R, .1, .035), m, 128, lambda x, y, z, r, q: (x*(1+.02*math.sin(q*6)), y*(1+.02*math.sin(q*6)), z), uv=R*1.02)
        o.location = (.5*math.cos(a), .5*math.sin(a), .012*i); o.rotation_euler = (.05*math.sin(a+i), -.05*math.cos(a), i*1.3); o.parent = root
    return root

def onions(seed=2):
    root = bpy.data.objects.new("onions", None); bpy.context.collection.objects.link(root); rng = random.Random(seed)
    m = material("onion", rough=.2, sss=.4, radius=(1, .6, .8), scale=.05, coat=.5, coat_rough=.1)
    white, purple = srgb("#f3dfe8"), srgb("#8e1f5c")
    for k, (R, x, y) in enumerate([(.62, .3, .25), (.5, .32, .2), (.6, -.38, .2), (.45, -.36, .25), (.55, .05, -.45), (.4, .08, -.42)]):
        w, h = .05, .085
        prof = [(R+w*math.copysign(abs(math.cos(t))**.7, math.cos(t)), h/2+h/2*math.copysign(abs(math.sin(t))**.7, math.sin(t))) for t in [i/24*2*math.pi for i in range(25)]]
        o = lathe("ring", prof, m, 128, lambda x_, y_, z, r, q, s=k: (x_*(1+.04*math.sin(2*q+s)), y_*(1+.04*math.cos(3*q+s)), z+.02*math.sin(2*q+s)),
                  lambda x_, y_, z, r, q, R=R: lerp(white, purple, smooth(math.hypot(x_, y_)/R, 1.0, 1.09)))
        o.location = (x, y, .012*k); o.rotation_euler = (rng.uniform(-.05, .05), rng.uniform(-.05, .05), 0); o.parent = root
    return root

def pickles():
    root = bpy.data.objects.new("pickles", None); bpy.context.collection.objects.link(root)
    m = material("pickle", rough=.2, sss=.35, radius=(.6, 1, .2), scale=.06, coat=.6, coat_rough=.08, bump=[(18, .3, .02)])
    skin, flesh, core = srgb("#35590f"), srgb("#9fb53c"), srgb("#c3cd6a")
    for i in range(7):
        R = .3; a = i/7*2*math.pi if i else 0; d = .68 if i else 0
        o = lathe("pickle", rounded_disc(R, .075, .025), m, 160, lambda x, y, z, r, q: (x*(1+.03*math.cos(q*18)*(r/R)**3), y*(1+.03*math.cos(q*18)*(r/R)**3), z+.012*math.sin(x*28)),
            lambda x, y, z, r, q: lerp(lerp(core, flesh, smooth(r, .1, .2)*(.75+.25*math.sin(q*3))), skin, smooth(r, R*.86, R*.97)))
        o.location = (d*math.cos(a), d*math.sin(a), .01*(i % 2)); o.rotation_euler = (.06*math.sin(i), .06*math.cos(i*2), i); o.parent = root
    return root

def sauce(color="#f0a45a", seed=1, R=.98):
    """A layer of sauce with a few drips over the edge."""
    rng = random.Random(seed); drips = [(rng.uniform(0, 6.28), rng.uniform(.06, .11), rng.uniform(.1, .3)) for _ in range(9)]
    prof = rounded_disc(1, .06, .03, 40, 10)
    def shape(x, y, z, r, a):
        k = R*(1+.05*fbm((math.cos(a), math.sin(a), seed), 2, 3, seed)); x, y = x*k, y*k; drop = 0; bulge = 0
        for c, w, L in drips:
            d = (a-c+math.pi) % (2*math.pi)-math.pi; g = max(0, 1-(d/w)**2)**.5; g = max(g, .0)*.8+.2*math.exp(-(d/(w*1.8))**2); drop = max(drop, g*L); bulge = max(bulge, g)
        e = smooth(r, .86, 1); rr = 1+.07*bulge*e
        return x*rr, y*rr, z-drop*e**1.5
    return lathe("sauce", prof, material("sauce", color, rough=.2, sss=.35, radius=(1, .5, .25), scale=.05, coat=.8, coat_rough=.06), 700, shape)

# ---------- stage ----------
def reset(w, h, samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 7; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 6
    c.sample_clamp_indirect = 4
    s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = w, h
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.use_persistent_data = True
    s.view_settings.view_transform = "Khronos PBR Neutral"; s.view_settings.exposure = .0
    w_ = bpy.data.worlds.new("w"); s.world = w_; w_.use_nodes = True
    w_.node_tree.nodes["Background"].inputs[0].default_value = (1, .72, .5, 1); w_.node_tree.nodes["Background"].inputs[1].default_value = .22
    return s

def area(loc, target, size, power, color):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = color
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

def lights(z=1):
    area((-3.6, -3.4, z+3.4), (0, 0, z), 2.4, 360, (1, .93, .84))   # key, soft and warm
    area((4.4, 2.6, z+1.6), (0, 0, z), 1.8, 380, (1, .58, .28))       # warm rim from behind
    area((-4, 3.4, z+1.4), (0, 0, z), 1.8, 240, (1, .7, .45))         # second rim
    area((1.8, -5.5, z+.2), (0, 0, z), 3.5, 150, (1, .86, .74))       # fill from the front

def camera(loc, target, lens=70):
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = o; return o

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

# Each burger is a list of (height when stacked, part), from the bottom up.
def burger(kind="double"):
    if kind == "double":
        parts = [(0, bottom_bun()), (.38, lettuce(1)), (.40, patty(1)), (.675, cheese(.35, 1)), (.72, patty(2)), (.995, cheese(1.15, 2)), (1.045, tomatoes()), (1.17, onions()), (1.27, sauce()), (1.29, top_bun())]
    elif kind == "crispy":
        parts = [(0, bottom_bun()), (.36, sauce("#f4e6c4", 3)), (.42, patty(5, True)), (.695, cheese(.6, 3, "#ffc23a")), (.77, pickles()), (.93, lettuce(4)), (.97, sauce("#d8401a", 6)), (1.0, top_bun())]
    else:
        parts = [(0, bottom_bun("dark")), (.38, lettuce(7)), (.40, patty(8)), (.675, cheese(.2, 5, "#fff0c2")), (.75, tomatoes()), (.87, onions(5)), (.97, sauce("#f2c21a", 9)), (.99, top_bun("dark"))]
    for z, o in parts: o.location.z = z
    return parts

# ---------- coffee ----------
def latte_image(kind):
    S = 1200; c = S/2; im = Image.new("RGB", (S, S), "#8a4a1d"); d = ImageDraw.Draw(im)
    g = np.random.default_rng(4)
    if kind == "art":
        def heart(cx, cy, k, fill):
            pts = [(cx+k*16*math.sin(t)**3, cy-k*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in np.linspace(0, 2*math.pi, 200)]
            d.polygon(pts, fill=fill)
        for i, k in enumerate([24, 20.5, 16.5, 13, 9.5, 6.5]): heart(c, c-10+i*8, k, "#f8e6c8" if i % 2 == 0 else "#9a5524")
    if kind == "milk": d.rectangle([0, 0, S, S], fill="#f6e5ca")
    arr = np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float)/255
    y, x = np.mgrid[0:S, 0:S]; rad = np.hypot(x-c, y-c)/c
    n = sum(np.asarray(Image.fromarray(g.normal(0, 1, (q, q)).astype("f")).resize((S, S), Image.BICUBIC))*w for q, w in ((7, .05), (30, .03), (160, .025)))
    arr = arr*(1+n[..., None]*(.35 if kind == "milk" else 1)); arr = arr*(1-.3*smooth(rad, .86, 1)[..., None]*(0.4 if kind == "milk" else 1))
    p = f"/tmp/latte_{kind}.png"; Image.fromarray((np.clip(arr, 0, 1)*255).astype("uint8")).save(p); return bpy.data.images.load(p)

def cup(kind="art", glaze="#c8321a"):
    m = material("glaze", glaze, rough=.18, coat=1, coat_rough=.05, bump=[(3, .06, .05)])
    inner = [(1e-4, .1), (.5, .1), (.74, .3), (.9, .72), (.955, 1.02)]
    outer = [(1.0, 1.05), (1.02, 1.02), (.98, .72), (.83, .28), (.6, .02), (.56, -.04), (.5, -.04), (.48, .0), (1e-4, .0)]
    pts = [Vector((r, 0, z)) for r, z in inner+outer]; prof = []
    for i in range(len(pts)-1):
        p0, p1, p2, p3 = pts[max(i-1, 0)], pts[i], pts[i+1], pts[min(i+2, len(pts)-1)]
        for q in range(10):
            t = q/10; v = .5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3); prof.append((max(v.x, 1e-4), v.z))
    lathe("cup", prof, m, 160)
    lathe("saucer", [(1e-4, -.1), (.62, -.1), (.7, -.05), (1.2, .03), (1.62, .16), (1.68, .17), (1.66, .13), (1.25, -.03), (.75, -.13), (1e-4, -.13)], m, 160).location.z = .02
    V, F = [], []; n, k = 60, 20
    for i in range(n+1):
        t = i/n; a = -1.6+3.05*t; cx, cz = .93+.4*math.cos(a), .56+.34*math.sin(a)
        dx, dz = -math.sin(a)*.4, math.cos(a)*.34; L = math.hypot(dx, dz); nx, nz = dz/L, -dx/L
        for j in range(k):
            b = j/k*2*math.pi; o, w = .065*math.cos(b), .1*math.sin(b); V.append((cx+nx*o, w, cz+nz*o))
    for i in range(n):
        for j in range(k): F.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
    mesh("handle", V, F, m)
    lathe("coffee", [(1e-4+.94*i/60, .93+(.02*smooth(i/60, .93, 1))) for i in range(61)], material("latte", image=latte_image(kind), rough=.3, sss=.2, scale=.04, coat=.25, coat_rough=.2, bump=[(120, .06, .004)]), 160, uv=.94)

def bean():
    m = material("bean", rough=.34, coat=.35, coat_rough=.25, sss=.05, scale=.03, bump=[(16, .25, .03), (70, .2, .01)])
    dark, mid = srgb("#1e0c05"), srgb("#5c2c12"); V, F, C = [], [], []; n, k = 160, 160
    for i in range(n+1):
        t = i/n*math.pi
        for j in range(k):
            b = j/k*2*math.pi; x, y, z = math.cos(t)*1.35, math.sin(t)*math.cos(b)*.95, math.sin(t)*math.sin(b)*.75
            z = z if z < 0 else z*.42
            g = math.exp(-((y-.07*math.sin(x*2.4))/.085)**2)*(1 if z >= 0 else 0)*smooth(1.32-abs(x), 0, .25); z -= g*.24
            V.append((x, y, z)); C.append(lerp(mid, dark, min(1, g*1.2+.25))*(1+.4*fbm((x, y, z), 3, 4, 1)))
    for i in range(n):
        for j in range(k): F.append((i*k+j, (i+1)*k+j, (i+1)*k+(j+1) % k, i*k+(j+1) % k))
    return mesh("bean", V, F, m, C)
