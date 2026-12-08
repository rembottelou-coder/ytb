"""Concept "stack" (08/12, user: "innove… du jamais vu sur la chaîne"): the mobile "Stack" game in glossy 3D.
Slabs slide in from alternating sides, faster and faster, and stop PERFECTLY on top of the tower: every perfect drop
flashes a white outline and plays the next note of a rising scale. Isometric (orthographic) camera that rises with the
tower, the background hue drifts with the layers; at the end the camera pulls back to show the whole rainbow tower.
python3 c_stack.py <out_dir> [seed] [res] [samples]   env: N (layers) PAL=rainbow|sunset|ocean|candy
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from common import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 10
random.seed(seed)
N = int(os.environ.get("N", random.choice([18, 20, 22])))
PAL = os.environ.get("PAL", random.choice(["rainbow", "sunset", "ocean", "candy"]))
PALS = {"rainbow": RAINBOW,
        "sunset": [(0.45, 0.05, 0.55), (0.80, 0.08, 0.50), (1.0, 0.20, 0.35), (1.0, 0.45, 0.15), (1.0, 0.72, 0.10), (1.0, 0.90, 0.35)],
        "ocean": [(0.05, 0.10, 0.50), (0.05, 0.35, 0.90), (0.05, 0.65, 0.95), (0.10, 0.85, 0.80), (0.40, 0.95, 0.55), (0.85, 1.0, 0.50)],
        "candy": [(1.0, 0.30, 0.60), (1.0, 0.55, 0.30), (1.0, 0.85, 0.25), (0.45, 0.90, 0.55), (0.30, 0.70, 1.0), (0.65, 0.45, 1.0)]}
cols = PALS[PAL]
if random.random() < 0.5:
    cols = cols[::-1]


def grad(u):
    u = min(0.999, max(0.0, u)) * (len(cols) - 1)
    i = int(u); t = u - i
    return tuple(cols[i][j] * (1 - t) + cols[i + 1][j] * t for j in range(3))


SIZE = 1.5          # slab width / depth
TH = 0.2            # slab thickness
LEAD = 8
# timing: each slab slides for `dur` frames, faster and faster (tension), then a short hold
durs = [max(6, int(round(13 - 7 * (k / max(N - 1, 1)) ** 0.8))) for k in range(N)]
starts = []
f = LEAD
for d in durs:
    starts.append(f); f += d + 1
END_BUILD = f
nframes = END_BUILD + 70
scn = reset(nframes, seed)
random.seed(seed + 1)

# world: background colour drifts with the layers (like the game)
world = bpy.data.worlds.new("w"); scn.world = world; world.use_nodes = True
bgn = world.node_tree.nodes["Background"]
def bgcol(u):
    c = grad(u)
    return tuple(0.18 + 0.55 * x for x in c)
for k in range(0, N + 1, 2):
    u = k / N
    bgn.inputs["Color"].default_value = (*srgb_to_lin(bgcol(u)), 1)
    bgn.inputs["Color"].keyframe_insert("default_value", frame=starts[min(k, N - 1)] if k < N else END_BUILD)
bgn.inputs["Strength"].default_value = 1.0

# lights: soft sun + key area so the slab tops are bright and the sides darker (game look)
sd = bpy.data.lights.new("sun", "SUN"); sd.energy = 3.2; sd.angle = math.radians(12)
sun = link(bpy.data.objects.new("sun", sd)); sun.rotation_euler = (math.radians(35), math.radians(10), math.radians(40))
area("key", (-4, -5, 8), 900, 5.0, tgt=(0, 0, 2))

# base pedestal (tall, goes below the frame)
base = box("base", SIZE, SIZE, 6.0, (0, 0, -3.0)); bevel(base, 0.02, 2)
set_mat(base, plastic("base", tuple(0.85 * x for x in grad(0.0)), rough=0.25, coat=0.5))

events = []
slab_mats = []
for k in range(N):
    z = k * TH + TH / 2
    col = grad((k + 1) / N)
    ob = box(f"slab{k}", SIZE, SIZE, TH, (0, 0, z)); bevel(ob, 0.012, 2)
    m = plastic(f"m{k}", col, rough=0.18, coat=0.8)
    set_mat(ob, m); slab_mats.append(m)
    axis = 0 if k % 2 == 0 else 1
    sign = random.choice([-1, 1])
    f0, d = starts[k], durs[k]
    p0 = [0.0, 0.0, z]; p0[axis] = sign * 2.6
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=f0)
    key_loc(ob, 1, tuple(p0)); key_loc(ob, f0, tuple(p0))
    # constant speed, abrupt stop exactly on the tower (the "tap")
    key_loc(ob, f0 + d, (0, 0, z))
    set_interp(ob, "LINEAR")
    fl = f0 + d
    events.append([fl, "thock", 0.55, None, 0.0])
    events.append([fl, "pluck", 0.75, int(round(k * 11 / max(N - 1, 1))), 0.25 * (1 if k % 2 else -1)])
    if k % 5 == 4:
        events.append([fl, "bloop", 0.5, k // 5, 0.0])
    events.append([f0 + 1, "whoosh_short", 0.12, None, -0.6 * sign if axis == 0 else 0.6 * sign])
    # "PERFECT" flash: white outline ring that grows and fades just above the slab
    ring = []
    rm = plastic(f"ring{k}", (1, 1, 1), rough=0.3, coat=0.0)
    rb = rm.node_tree.nodes["Principled BSDF"]
    rb.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    piv = link(bpy.data.objects.new(f"rp{k}", None)); piv.location = (0, 0, z + TH / 2 + 0.005)
    w = 0.035
    for sx, sy, lx, ly in ((SIZE + w, w, 0, SIZE / 2 + w / 2), (SIZE + w, w, 0, -SIZE / 2 - w / 2),
                           (w, SIZE + w, SIZE / 2 + w / 2, 0), (w, SIZE + w, -SIZE / 2 - w / 2, 0)):
        r = box(f"r{k}", sx, sy, 0.012, (lx, ly, 0)); set_mat(r, rm); r.parent = piv
        r.hide_render = True; r.keyframe_insert("hide_render", frame=1)
        r.hide_render = False; r.keyframe_insert("hide_render", frame=fl)
        r.hide_render = True; r.keyframe_insert("hide_render", frame=fl + 9)
    piv.scale = (1, 1, 1); piv.keyframe_insert("scale", frame=fl)
    piv.scale = (1.22, 1.22, 1); piv.keyframe_insert("scale", frame=fl + 8)
    es = rb.inputs["Emission Strength"]
    for ff, v in ((fl, 4.0), (fl + 8, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    # slab glows briefly on landing
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    for ff, v in ((fl - 1, 0.0), (fl + 1, 0.9), (fl + 7, 0.0)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=ff)

# finale: the whole tower lights up bottom -> top, chord
for k, m in enumerate(slab_mats):
    b = m.node_tree.nodes["Principled BSDF"]; f = END_BUILD + 4 + k
    for ff, v in ((f - 1, 0.0), (f + 2, 1.3), (f + 10, 0.0)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=ff)
events.append([END_BUILD + 4, "chord", 1.0])
events.append([END_BUILD + 6, "sparkle", 0.9])
events = [[e[0], e[1], e[2]] + ([e[3] if e[3] is not None else 0] if len(e) > 3 else []) + ([e[4]] if len(e) > 4 else [])
          for e in events]

# isometric orthographic camera rising with the top of the tower, then pulling back to show everything
cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"
cam = link(bpy.data.objects.new("cam", cd)); scn.camera = cam
DIR = Vector((1, -1, 0.95)).normalized()
def cam_at(f, zt, scale):
    cam.location = Vector((0, 0, zt)) + DIR * 20
    cam.rotation_euler = (-DIR).to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cd.ortho_scale = scale; cd.keyframe_insert("ortho_scale", frame=f)
cam_at(1, 0.2, 5.2)
for k in range(N):
    cam_at(starts[k] + durs[k], (k + 1) * TH - 0.1, 5.2)
H = N * TH
cam_at(END_BUILD + 8, (k + 1) * TH - 0.1, 5.2)
cam_at(END_BUILD + 40, H * 0.42, max(5.2, H * 1.35 + 1.4))
for fc in (cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []):
    for kp in fc.keyframe_points:
        kp.interpolation = "SINE"
caption = random.choice(["Can it stay PERFECT?", f"{N} perfect in a row?", "Don't miss one..."])
print("stack", N, PAL, "nframes", nframes, flush=True)
scn.render.use_motion_blur = False
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "stack", "n": N, "pal": PAL, "caption": caption, "root": 261.63})
