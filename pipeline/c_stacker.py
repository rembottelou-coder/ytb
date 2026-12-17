"""Concept "stacker" (17/12, never done on the channel): a giant rainbow ring-stacking toy. Glossy rings (donuts or
flat discs), biggest first, drop onto a gold pole one by one; every ring lands tilted and WOBBLES like an Euler disk -
the wobble gets faster and faster (accelerating clicks, rising whirr) until it slams flat: thock + flash + the next note
of a rising scale. Faster and faster; the last (tiniest) ring stops EXACTLY flush with the top of the pole, then a gold
ball cap drops on top: pop + ding + chord, the tower glows bottom -> top. Multi-angle (wide, low close-up on the wobble,
top-down down the pole = concentric rainbow circles, wide finale).
python3 c_stacker.py <out_dir> [seed] [res] [samples]   env: SHAPE=donut|disc  PAL=rainbow|sunset|ocean  N=  BG=
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
from common import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 10
random.seed(seed)
SHAPE = os.environ.get("SHAPE", random.choice(["donut", "disc"]))
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "sunset", "ocean"]))
BG = os.environ.get("BG", random.choice(["violet", "electric", "coral", "bubblegum"]))
N = int(os.environ.get("N", random.choice([7, 8, 8, 9])))

RP = 0.075                       # pole radius
R_OUT = [0.78 - (0.78 - 0.30) * k / (N - 1) for k in range(N)]     # outer radius, biggest at the bottom
if SHAPE == "donut":
    TUBE = 0.095                 # tube radius (ring height = 2 * TUBE)
    RM = [ro - TUBE for ro in R_OUT]       # major radius
    # resting height of each ring's centre: torus k sits on torus k-1 (contact of the two tube circles)
    ZC = [TUBE]
    for k in range(1, N):
        dr = RM[k - 1] - RM[k]
        ZC.append(ZC[-1] + math.sqrt(max((2 * TUBE) ** 2 - dr * dr, 0.01)))
    HALF = TUBE
else:
    TH = 0.13                    # disc thickness
    ZC = [TH / 2 + k * TH for k in range(N)]
    HALF = TH / 2
BASE = 0.12                      # the rings stand on a white base (its top at z = BASE)
ZC = [z + BASE for z in ZC]
POLE_TOP = ZC[-1] + HALF         # the last ring ends EXACTLY flush with the top of the pole
CAP_R = 0.11

if PAL == "sunset":
    COLS = [(0.55, 0.10, 0.85), (0.85, 0.12, 0.65), (1.0, 0.18, 0.40), (1.0, 0.36, 0.20), (1.0, 0.55, 0.10),
            (1.0, 0.72, 0.10), (1.0, 0.86, 0.20), (1.0, 0.95, 0.45)]
elif PAL == "ocean":
    COLS = [(0.10, 0.15, 0.75), (0.12, 0.35, 1.0), (0.05, 0.55, 1.0), (0.02, 0.72, 0.95), (0.05, 0.82, 0.80),
            (0.10, 0.88, 0.60), (0.40, 0.92, 0.45), (0.70, 0.95, 0.40)]
else:
    COLS = [RAINBOW[i] for i in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9)]


def col(k):
    u = k / max(N - 1, 1) * (len(COLS) - 1)
    i = int(u); f = u - i
    a = COLS[i]; b = COLS[min(i + 1, len(COLS) - 1)]
    return tuple(a[j] * (1 - f) + b[j] * f for j in range(3))


# ---------------- timing: faster and faster ----------------
LEAD = 8
G = 9.81 * 0.55
Z_START = POLE_TOP + 1.25
starts, lands, settles = [], [], []
f = LEAD + 2.0
for k in range(N):
    u = k / max(N - 1, 1)
    fall = math.sqrt(2 * (Z_START - ZC[k]) / G) * FPS
    wob = int(round(44 - 24 * u ** 0.8))          # wobble length: 44 frames -> 20
    s = int(round(f)); l = int(round(f + fall)); e = l + wob
    starts.append(s); lands.append(l); settles.append(e)
    f = e - fall - (2 if k < N - 1 else 0) + 3 - 4 * u   # next ring arrives right as this one settles
END_RING = settles[-1]
CAP_START = END_RING + 10
CAP_FALL = math.sqrt(2 * 1.0 / G) * FPS
CAP_LAND = int(round(CAP_START + CAP_FALL))
END = CAP_LAND
nframes = END + 60
scn = reset(nframes, seed)
random.seed(seed + 1)

# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.2, lights=False)
ZM = POLE_TOP * 0.5
area("key", (-4.5, -5.5, 6.5), 1300, 4.5, tgt=(0, 0, ZM))
area("rim", (4.5, 2.5, 5.5), 800, 4.0, tgt=(0, 0, ZM))
area("fill", (3.0, -7.0, 2.4), 380, 6.0, tgt=(0, 0, ZM))
# round white base + gold pole (gold PLASTIC: metal mirrored the backdrop on the gears concept)
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=1.05, depth=BASE, location=(0, 0, BASE / 2))
base = bpy.context.active_object; base.name = "base"; bevel(base, 0.03, 4)
for p in base.data.polygons:
    p.use_smooth = True
set_mat(base, plastic("base", (0.95, 0.95, 0.97), rough=0.22, coat=0.8))
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=RP, depth=POLE_TOP - BASE + 0.01, location=(0, 0, (POLE_TOP + BASE) / 2))
pole = bpy.context.active_object; pole.name = "pole"; bevel(pole, 0.012, 3)
for p in pole.data.polygons:
    p.use_smooth = True
gold = plastic("gold", (1.0, 0.72, 0.18), rough=0.18, coat=1.0)
gb = gold.node_tree.nodes["Principled BSDF"]
gb.inputs["Metallic"].default_value = 0.45
set_mat(pole, gold)


def make_ring(k):
    if SHAPE == "donut":
        bpy.ops.mesh.primitive_torus_add(major_radius=RM[k], minor_radius=TUBE, major_segments=96, minor_segments=28)
        ob = bpy.context.active_object
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R_OUT[k], depth=TH)
        ob = bpy.context.active_object
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=RP + 0.035, depth=TH * 3)
        cut = bpy.context.active_object
        boolean(ob, cut)
        bevel(ob, 0.022, 4)
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.name = f"ring{k}"
    c = col(k)
    m = plastic(f"r{k}", c, rough=0.13, coat=1.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*[0.3 + 0.7 * x for x in srgb_to_lin(c)], 1)
    set_mat(ob, m)
    return ob, m


def pose(ob, f, z, tilt, phi, spin):
    """ring centre on the pole axis at height z, tilted by `tilt` around the horizontal axis at angle `phi`"""
    ax = Vector((math.cos(phi), math.sin(phi), 0.0))
    M = Matrix.Rotation(tilt, 4, ax) @ Matrix.Rotation(spin, 4, "Z")
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = M.to_quaternion()
    ob.location = (0, 0, z)
    ob.keyframe_insert("location", frame=f)
    ob.keyframe_insert("rotation_quaternion", frame=f)


events = []
mats = []
rings = []
for k in range(N):
    ob, m = make_ring(k); rings.append(ob); mats.append(m)
    s, l, e = starts[k], lands[k], settles[k]
    u = k / max(N - 1, 1)
    spin0 = random.uniform(0, 6.28)
    phi0 = random.uniform(0, 6.28)
    # parked far below the floor until it starts (keyed on EVERY frame -> no drift between sparse keys, lesson 13/12)
    for ff in range(1, s):
        pose(ob, ff, -5.0, 0.0, 0.0, spin0)
    # free fall onto the pole, slight tilt + slow spin while falling
    tilt_in = math.radians(random.uniform(5, 9))
    for ff in range(s, l):
        t = (ff - s) / FPS
        z = max(Z_START - 0.5 * G * t * t, ZC[k] + 0.02)
        pose(ob, ff, z, tilt_in, phi0, spin0 + 0.8 * t)
    # Euler-disk wobble: tilt decays, precession accelerates (omega ~ 1/sqrt(tilt)), centre lifted on its low edge
    T0 = math.radians(14 - 4 * u)
    n = e - l
    phi = phi0
    rr = RM[k] + TUBE * 0.4 if SHAPE == "donut" else R_OUT[k]
    last_click = -99
    acc = 0.0
    for i in range(n + 1):
        x = i / n
        tilt = T0 * (1 - x) ** 1.6
        w = 0.55 / math.sqrt(max(tilt / T0, 0.02))          # rad / frame, grows as it flattens
        w = min(w, 2.6)
        phi += w
        acc += w
        z = ZC[k] + rr * math.sin(tilt) * 0.85
        pose(ob, l + i, z, tilt, phi, spin0 + 0.8 * (l - s) / FPS + 0.02 * i)
        # one click per half precession turn (the low edge taps the ring below), faster and quieter, pitch rising
        if acc >= math.pi and i < n - 1:
            acc -= math.pi
            if l + i - last_click >= 1:
                pan = max(-0.7, min(0.7, math.cos(phi) * 0.6))
                events.append([l + i, "click", 0.22 + 0.35 * (1 - x), int(round(-2 + 6 * x)), pan])
                last_click = l + i
    # first impact + final slam
    events.append([l, "clack", 0.55, int(round(3 * u))])
    events.append([e, "thock", 0.75, int(round(2 * u))])
    events.append([e, "pluck", 0.55 + 0.3 * u, int(round(k * 9 / max(N - 1, 1)))])
    events.append([e + 1, "bloop", 0.25, int(round(2 * u))])
    for ff in range(e + 1, nframes + 1, 6):
        pose(ob, ff, ZC[k], 0.0, phi, spin0 + 0.8 * (l - s) / FPS + 0.02 * n)
    # flash on the slam
    es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((e - 1, 0.0), (e + 1, 0.9), (e + 8, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    set_interp(ob, "LINEAR")
events.append([settles[-1] + 1, "ding", 0.5, 2])          # flush with the pole top

# gold cap ball drops onto the pole
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=CAP_R)
cap = bpy.context.active_object; cap.name = "cap"
for p in cap.data.polygons:
    p.use_smooth = True
capm = plastic("cap", (1.0, 0.78, 0.25), rough=0.12, coat=1.0)
capm.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.5
capm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.85, 0.5, 1)
set_mat(cap, capm)
for ff in range(1, CAP_START):
    key_loc(cap, ff, (0, 0, -5.0))
for ff in range(CAP_START, CAP_LAND):
    t = (ff - CAP_START) / FPS
    key_loc(cap, ff, (0, 0, max(POLE_TOP + CAP_R + 1.0 - 0.5 * G * t * t, POLE_TOP + CAP_R)))
key_loc(cap, CAP_LAND, (0, 0, POLE_TOP + CAP_R - 0.012))
key_loc(cap, CAP_LAND + 2, (0, 0, POLE_TOP + CAP_R + 0.03))
key_loc(cap, CAP_LAND + 5, (0, 0, POLE_TOP + CAP_R))
key_loc(cap, nframes, (0, 0, POLE_TOP + CAP_R))
set_interp(cap, "LINEAR")
events.append([CAP_LAND, "pop", 0.8, 0])
events.append([CAP_LAND, "clink", 0.5, 1])

# finale: everything lights up bottom -> top, chord + sparkle
for k in range(N):
    f = END + 3 + int(16 * k / N)
    es = mats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((f - 1, 0.0), (f + 2, 0.85), (f + 16, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
es = capm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for ff, v in ((END + 18, 0.0), (END + 21, 1.2), (END + 36, 0.0)):
    es.default_value = v; es.keyframe_insert("default_value", frame=ff)
events.append([END + 2, "chord", 1.0])
events.append([END + 4, "sparkle", 0.9])

# ---------------- cameras ----------------
H = POLE_TOP
shots = [(1, (-2.6, -6.4, H + 1.6), (0, 0, H * 0.66), 46),
         (starts[min(2, N - 1)] + 2, (2.2, -2.6, ZC[3] + 0.35), (0, 0, ZC[3] + 0.12), 36),
         (starts[int(N * 0.6)] + 1, (0.35, -0.45, H + 6.2), (0, 0, 0.0), 42),
         (CAP_START - 6, (0.0, -5.6, H * 0.75 + 0.9), (0, 0, H * 0.6), 54)]
multi_camera(shots, push=1.05)
for sh in shots[1:]:
    events.append([sh[0], "whoosh_short", 0.2])
scn.render.use_motion_blur = False
caption = random.choice(["Wait for the tiniest one", "Will the last ring fit?", "Watch it wobble..."])
print("stacker", SHAPE, PAL, BG, "rings", N, "nframes", nframes, "pole", round(POLE_TOP, 3), flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "stacker", "shape": SHAPE, "pal": PAL, "bg": BG, "n": N, "caption": caption, "root": 261.63})
