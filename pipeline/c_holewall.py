"""Concept "holewall" (08/12, user: "innove… du jamais vu sur la chaîne", built on the winning recipe of "fit": only ONE
angle fits). A glossy shape (star / heart / gear / cross) races down a corridor of colourful walls; every wall has its
hole at a different angle and the shape twists at the last moment to slip through (note + flash on every pass, faster
and faster). The last wall is as thick as the shape and the clearance is tiny: it stops exactly flush inside it
(perfect fit), cut to a front view, final chord. POV: camera rides right behind the shape.
python3 c_holewall.py <out_dir> [seed] [res] [samples]   env: SHAPE=star|heart|gear|cross  NW (walls)  BG
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
from common import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 10
random.seed(seed)
SHAPE = os.environ.get("SHAPE", random.choice(["star", "heart", "triangle", "cross"]))
NW = int(os.environ.get("NW", random.choice([6, 7])))
BG = os.environ.get("BG", random.choice(list(VIVID)))
OBJ = random.choice(["gold", "candy", "candy"])     # chrome / white vanished against the walls (tests 08/12)
ZC = 1.05            # shape centre height
TH = 0.34            # shape thickness (= last wall thickness)
SPACING = 3.0


def outline(kind, n=None):
    """2D outline (x, z) around the origin, radius ~0.6"""
    pts = []
    if kind == "star":
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            r = 0.62 if i % 2 == 0 else 0.27
            pts.append((r * math.cos(a), r * math.sin(a)))
    elif kind == "heart":
        for i in range(72):
            t = 2 * math.pi * i / 72
            x = 16 * math.sin(t) ** 3
            z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x * 0.036, z * 0.036 + 0.08))
    elif kind == "triangle":
        for i in range(3):
            a = math.pi / 2 + i * 2 * math.pi / 3
            pts.append((0.66 * math.cos(a), 0.66 * math.sin(a) - 0.06))
    else:  # cross / plus
        a, b = 0.2, 0.58
        pts = [(a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a), (-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a)]
    return pts


SYM = {"star": 72, "heart": 360, "triangle": 120, "cross": 90}[SHAPE]


def prism(name, pts, depth, scale=1.0):
    def build(bm):
        vs = [bm.verts.new((x * scale, -depth / 2, z * scale)) for x, z in pts]
        f = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        nv = [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, vec=(0, depth, 0), verts=nv)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_from_bm(name, build)


# ---------- timeline ----------
LEAD = 8
gaps = [max(14, int(round(27 - 13 * (k / max(NW - 1, 1)) ** 0.9))) for k in range(NW)]
gaps[-1] += 8                              # slow-in for the last, flush wall
TW = []
f = LEAD
for g in gaps:
    f += g; TW.append(f)
YW = [SPACING * (k + 1) for k in range(NW)]
END = TW[-1]
nframes = END + 62
scn = reset(nframes, seed)
random.seed(seed + 5)
scn.render.use_motion_blur = False

# angles: each hole at a new angle, never close to the previous one (mod the shape's symmetry)
ang = []
prev = random.uniform(0, SYM)
for k in range(NW):
    while True:
        a = random.uniform(0, SYM)
        d = abs((a - prev + SYM / 2) % SYM - SYM / 2)
        if d > SYM * 0.28 and d > 14:
            break
    ang.append(a); prev = a
if SHAPE == "heart":
    ang[-1] = 180.0                         # last one upside down: the big twist

# ---------- world, floor, light ----------
dark, light = VIVID[BG]
world = bpy.data.worlds.new("w"); scn.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb_to_lin(light), 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
floor = box("floor", 14, 60, 0.1, (0, 20, -0.05)); set_mat(floor, plastic("floor", dark, rough=0.35, coat=0.4))
sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 3.0; sd.angle = math.radians(20)
# sun from behind-left: no glare on the walls facing the camera
sun = link(bpy.data.objects.new("sun", sd)); sun.rotation_euler = (math.radians(-40), math.radians(-30), 0)

# ---------- walls ----------
off = random.randrange(len(RAINBOW))
events = []
wall_mats = []
for k in range(NW):
    last = k == NW - 1
    th = TH if last else 0.24
    w = box(f"wall{k}", 3.4, th, 3.2, (0, YW[k], 1.6)); bevel(w, 0.03, 2); apply_mods(w)
    cut = prism("cut", outline(SHAPE), 1.2, scale=1.022 if last else 1.07)
    cut.location = (0, YW[k], ZC); cut.rotation_euler = (0, math.radians(ang[k]), 0)
    boolean(w, cut)
    col = RAINBOW[(off + k * 3) % len(RAINBOW)] if not last else (1.0, 0.95, 0.9)
    m = plastic(f"w{k}", col, rough=0.55, coat=0.0) if not last else plastic("goal", (0.07, 0.07, 0.09), rough=0.3, coat=0.8)
    set_mat(w, m); smooth(w, 30); wall_mats.append(m)

# ---------- the shape ----------
obj = prism("shape", outline(SHAPE), TH); bevel(obj, 0.025, 3); smooth(obj, 35)
if OBJ == "gold":
    om = metal("obj", (1.0, 0.72, 0.30), 0.14)
elif OBJ == "candy":
    # the rainbow hue furthest from the backdrop, so the shape always pops
    import colorsys
    hb = colorsys.rgb_to_hsv(*dark)[0]
    oc = max(RAINBOW, key=lambda c: min(abs(colorsys.rgb_to_hsv(*c)[0] - hb), 1 - abs(colorsys.rgb_to_hsv(*c)[0] - hb)))
    om = plastic("obj", oc, rough=0.12, coat=1.0)
else:
    om = plastic("obj", (0.98, 0.98, 0.98), rough=0.12, coat=1.0)
set_mat(obj, om)


def y_at(f):
    """object y: linear between wall passes, ease-out into the last wall"""
    pts = [(LEAD, 0.0)] + list(zip(TW, YW))
    if f <= LEAD:
        return 0.0
    if f >= END:
        return YW[-1]
    for (f0, y0), (f1, y1) in zip(pts, pts[1:]):
        if f0 <= f <= f1:
            u = (f - f0) / (f1 - f0)
            if f1 == END:
                u = 1 - (1 - u) ** 2.2          # decelerate and stop flush
            return y0 + (y1 - y0) * u
    return YW[-1]


for fr in range(1, nframes + 1):
    key_loc(obj, fr, (0, y_at(fr), ZC))
set_interp(obj, "LINEAR")
# rotations: twist to the next hole's angle, finishing just before the wall (later walls: last-second)
key_rot(obj, 1, (0, math.radians(ang[0] + SYM * 0.45), 0))
key_rot(obj, LEAD + 4, (0, math.radians(ang[0] + SYM * 0.45), 0))
prev_end = LEAD + 4
for k in range(NW):
    done = TW[k] - max(3, 9 - k)
    start = max(prev_end + 2, done - 12)
    if k > 0:
        key_rot(obj, start, (0, math.radians(ang[k - 1]), 0))
    a_prev = ang[k - 1] if k > 0 else ang[0] + SYM * 0.45
    # choose the shorter way round (respecting symmetry), it still looks like a twist
    target = ang[k] + SYM * round((a_prev - ang[k]) / SYM) if SYM < 360 else ang[k]
    key_rot(obj, done, (0, math.radians(target), 0))
    ang[k] = target
    events.append([start, "whoosh_short", 0.3, None, 0.0])
    events.append([start + 1, "click", 0.4, None, 0.2])
    prev_end = done
    if k < NW - 1:
        # pass-through: note (rising) + bloop + wall flash
        f = TW[k]
        events.append([f, "pluck", 0.8, min(11, 2 * k), 0.0])
        events.append([f, "bloop", 0.5, k, 0.0])
        b = wall_mats[k].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        for ff, v in ((f - 1, 0.0), (f + 1, 0.8), (f + 8, 0.0)):
            b.inputs["Emission Strength"].default_value = v
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=ff)
        # cleared wall sinks into the floor (else the rider camera ends up behind it)
        w = bpy.data.objects[f"wall{k}"]
        key_loc(w, f + 1, (0, YW[k], 1.6))
        for j in range(1, 8):
            key_loc(w, f + 1 + j, (0, YW[k], 1.6 - 3.4 * (j / 7) ** 1.6))
        set_interp(w, "LINEAR")
        events.append([f + 3, "thud", 0.35, None, 0.0])
for fc in (obj.animation_data.action.fcurves if hasattr(obj.animation_data.action, "fcurves") else []):
    if fc.data_path == "rotation_euler":
        for kp in fc.keyframe_points:
            kp.interpolation = "SINE"
# final: flush stop
events.append([END, "thock", 1.0, None, 0.0])
events.append([END + 1, "ding", 0.6, None, 0.0])
events.append([END + 8, "chord", 1.0])
events.append([END + 10, "sparkle", 0.9])
events = [[e[0], e[1], e[2]] + ([e[3] if e[3] is not None else 0] if len(e) > 3 else []) + ([e[4]] if len(e) > 4 else [])
          for e in events]

# ---------- cameras: ride behind the shape, then cut to the front of the last wall ----------
cd = bpy.data.cameras.new("ride"); cd.lens = 30
ride = link(bpy.data.objects.new("ride", cd))
for fr in range(1, END + 6):
    y = y_at(fr)
    # far enough behind that the shape sits small in the lower half and the next hole is visible above it
    ride.location = (0.0, y - 4.2, ZC + 1.45)
    ride.rotation_euler = (Vector((0, y + 3.0, ZC + 0.15)) - Vector(ride.location)).to_track_quat("-Z", "Y").to_euler()
    ride.keyframe_insert("location", frame=fr); ride.keyframe_insert("rotation_euler", frame=fr)
set_interp(ride, "LINEAR")
cd2 = bpy.data.cameras.new("front"); cd2.lens = 42
front = link(bpy.data.objects.new("front", cd2))
front.location = (1.3, YW[-1] + 3.6, ZC + 0.9)
front.rotation_euler = (Vector((0, YW[-1], ZC)) - Vector(front.location)).to_track_quat("-Z", "Y").to_euler()
cd2.keyframe_insert("lens", frame=END + 6); cd2.lens = 50; cd2.keyframe_insert("lens", frame=nframes); cd2.lens = 42
scn.timeline_markers.new("ride", frame=1).camera = ride
scn.timeline_markers.new("front", frame=END + 6).camera = front
scn.camera = ride
events.append([END + 6, "whoosh_short", 0.3])
caption = random.choice(["Will it fit through?", "Only ONE angle works", "Wait for the last wall"])
print("holewall", SHAPE, OBJ, NW, "walls", [round(a) for a in ang], "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "holewall", "shape": SHAPE, "obj": OBJ, "walls": NW, "bg": BG, "caption": caption, "root": 261.63})
