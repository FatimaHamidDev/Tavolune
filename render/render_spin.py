"""Renders one full turn of every dish as a small video. Usage: python render_spin.py <output folder> [dish ...]

Blender draws 36 pictures per turn. OpenCV fills in the ones between them. The turn takes six
seconds and starts and ends gently. MP4 has no transparency, so the video holds two pictures: the colours on top and the
shape (white = visible) below. The website puts them together again."""
import sys, os, math, subprocess, tempfile
OUT, wanted = sys.argv[1], sys.argv[2:]; sys.argv = [sys.argv[0], OUT]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from menu_food import *
W, H, STEPS, FPS, LENGTH = 704, 640, 36, 30, 180
FAST = ("rings", "wings", "fries") # their dips move quickly across the picture, so these get 72 pictures
MARGIN = 1.15 # a little wider than the still pictures, so handles and dips stay in view while turning
MARGINS = dict(rings=1.4, wings=1.4) # these have a dip at the edge of the plate. Same numbers as "room" in menu.js
BURGERS = dict(double=.97, crispy=.83, dark=.82)

GLASS, CLEAR = ("iced", "shake", "malt"), 6
def steps(name): return STEPS*2 if name in FAST else STEPS

def turn(name, folder):
    if name in BURGERS:
        mid = BURGERS[name]; reset(W, H, 5); parts = [o for _, o in burger(name)]; lights(1); camera((0, -8.4, mid+1.5), (0, 0, mid), 108)
    else:
        layers = setup(name, W, H, 5); show(layers); parts = [closed for closed, _ in layers if closed]
    bpy.context.scene.camera.data.lens /= MARGINS.get(name, MARGIN)
    root = group("root")
    for o in parts: o.parent = root
    for f in range(steps(name)):
        path = f"{folder}/{f:02d}.png"
        if os.path.exists(path): continue
        root.rotation_euler.z = f/steps(name)*2*math.pi; render(path)
    for i in range(CLEAR if name in GLASS else 0):
        path = f"{folder}/clear-{i}.png"
        if os.path.exists(path): continue
        bpy.context.scene.cycles.samples = 48; root.rotation_euler.z = i/CLEAR*2*math.pi; render(path)

def load(path, smooth=True):
    """Blender cleans up the colours but not the outline, so smooth the outline here."""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32); alpha = im[..., 3:]/255
    if not smooth: return np.dstack([im[..., :3]*alpha, im[..., 3]])
    solid = im[..., :3]*alpha; near = cv2.GaussianBlur(solid, (0, 0), 1.5)/np.maximum(cv2.GaussianBlur(alpha, (0, 0), 1.5), 1e-3)[..., None]
    colour = np.where(alpha > .9, im[..., :3], near) # carry the colours a little past the edge
    alpha = cv2.GaussianBlur(cv2.medianBlur(im[..., 3], 3), (0, 0), .9)[..., None]
    return np.dstack([colour*alpha/255, alpha])

flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
def grey(im): return cv2.cvtColor(np.clip(im[..., :3]+(255-im[..., 3:])*.5, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
def move(im, way, t): return cv2.remap(im, xs-way[..., 0]*t, ys-way[..., 1]*t, cv2.INTER_LINEAR)
def between(a, b, ways, t):
    """A picture between a and b (t from 0 to 1), moving every pixel along its path."""
    w = min(1, max(0, t*2-.5)) # mostly the nearer picture, which keeps it sharp
    return a if t < .001 else move(a, ways[0], t)*(1-w)+move(b, ways[1], 1-t)*w
def ease(t, ramp=.25):
    """Speeds up during the first quarter and slows down during the last one."""
    if t > .5: return 1-ease(1-t)
    return (t*t/(2*ramp) if t < ramp else t-ramp/2)/(1-ramp)

def clear_glass(frames, folder):
    """Quick renders leave grain in clear glass. A round glass looks the same from every side, so take
    it from six careful renders. Their median leaves out the ice and the straw, which do move."""
    glass = np.median(np.stack([load(f"{folder}/clear-{i}.png", False) for i in range(CLEAR)]), 0)
    for im in frames:
        spot = (glass[..., 3] < 225) & (im[..., 3] < 225) & (cv2.erode(im[..., 3], np.ones((3, 3))) < 200)
        im[spot] = glass[spot]

def film(name, folder):
    frames = [load(f"{folder}/{f:02d}.png") for f in range(steps(name))]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H*2}", "-r", str(FPS), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:v", "libx264", "-preset", "veryslow", "-crf", "23", "-movflags", "+faststart", f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)
    if name in GLASS: clear_glass(frames, folder)
    frames.append(frames[0]); last = -1
    for i in range(LENGTH):
        spot = min(ease(i/(LENGTH-1))*steps(name), steps(name)-1e-4); f = int(spot); a, b = frames[f], frames[f+1]
        if f != last: ways = flow.calc(grey(a), grey(b), None), flow.calc(grey(b), grey(a), None); last = f
        im = np.clip(between(a, b, ways, spot-f), 0, 255).astype(np.uint8); shape = np.repeat(im[..., 3:], 3, 2)
        ff.stdin.write(np.vstack([im[..., 2::-1], shape]).tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); work = os.environ.get("SPIN_WORK") or tempfile.mkdtemp()
    for name in [*BURGERS, *dishes]:
        if (wanted and name not in wanted) or os.path.exists(f"{OUT}/{name}.mp4"): continue
        folder = f"{work}/{name}"; os.makedirs(folder, exist_ok=True)
        turn(name, folder); film(name, folder); print("done", name, flush=True)
