"""Concept "pinart" (10/12, daily "jamais vu sur la chaîne" rule): a giant 3D PIN-ART board (the desk toy with ~1000
sliding pins). A hidden object pushes from behind and the pins slide out to reveal it: the tips appear first, then the
whole shape, each pin head coloured by how far it sticks out (rainbow relief). Every pin that starts to move rattles
(metallic click grains), a rising marimba melody follows the push, a ding on each completed shape; between shapes the
pins snap back flush row by row (top -> bottom click cascade). 3 shapes per Short, last one gets the chord + glow.
Multi-angle: 3/4 view (shows the depth), grazing side view, near-front view. Ends flat = seamless loop.
python3 c_pinart.py <out_dir> [seed] [res] [samples]   env: SHAPES=heart,star,smiley  BG
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
from common import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 10
random.seed(seed)
BG = os.environ.get("BG", random.choice(["electric", "violet", "aqua", "bubblegum", "coral"]))
if os.environ.get("SHAPES"):
    SHAPES = os.environ["SHAPES"].split(",")
else:
    first = random.sample(["sphere", "pyramid", "cone", "star"], 2)
    SHAPES = first + [random.choice([s for s in ["heart", "smiley", "star"] if s not in first])]

PITCH = 0.15
NX, NZ = 24, 40
HW, HH = (NX - 1) * PITCH / 2, (NZ - 1) * PITCH / 2      # half extents of the pin grid
ZC = 0.55 + HH + 0.25                                     # board centre height
HMAX = 1.15                                               # max protrusion
HEAD_R = 0.071

# ---------------- height fields (pins' protrusion when the object is fully pushed in) ----------------
gx, gz = np.meshgrid(np.arange(NX) * PITCH - HW, np.arange(NZ) * PITCH - HH)   # [row(z), col(x)]


def poly_field(pts, depth):
    """rounded plateau inside a polygon: 0 at the edge -> 1 at `depth` inside."""
    P = np.array(pts)
    px, pz = gx[..., None], gz[..., None]
    a, b = P, np.roll(P, -1, axis=0)
    # inside test (even-odd)
    cond = ((a[:, 1] > pz) != (b[:, 1] > pz))
    xint = a[:, 0] + (pz - a[:, 1]) * (b[:, 0] - a[:, 0]) / (b[:, 1] - a[:, 1] + 1e-12)
    inside = (np.sum(cond & (px < xint), axis=-1) % 2) == 1
    # distance to edges
    ab = b - a
    t = np.clip(((px - a[:, 0]) * ab[:, 0] + (pz - a[:, 1]) * ab[:, 1]) / (ab ** 2).sum(1), 0, 1)
    dx = px - (a[:, 0] + t * ab[:, 0]); dz = pz - (a[:, 1] + t * ab[:, 1])
    d = np.sqrt(dx ** 2 + dz ** 2).min(-1)
    u = np.clip(d / depth, 0, 1)
    return np.where(inside, 1 - (1 - u) ** 2.2, 0.0)


def shape_field(kind):
    r = np.sqrt(gx ** 2 + gz ** 2)
    if kind == "sphere":
        R = 1.62
        return np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1))
    if kind == "cone":
        return np.clip(1 - r / 1.7, 0, 1)
    if kind == "pyramid":
        return np.clip(1 - np.maximum(np.abs(gx), np.abs(gz)) / 1.6, 0, 1)
    if kind == "star":
        pts = []
        for i in range(10):
            a = math.pi / 2 + i * math.pi / 5
            rr = 1.72 if i % 2 == 0 else 0.72
            pts.append((rr * math.cos(a), rr * math.sin(a) - 0.05))
        return poly_field(pts, 0.42)
    if kind == "heart":
        pts = []
        for i in range(90):
            t = 2 * math.pi * i / 90
            x = 16 * math.sin(t) ** 3
            z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x * 0.105, z * 0.105 + 0.25))
        return poly_field(pts, 0.75)
    if kind == "smiley":
        R = 1.72
        f = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1)) ** 0.6
        eye = (np.sqrt((np.abs(gx) - 0.58) ** 2 + (gz - 0.48) ** 2) < 0.26)
        ang = np.arctan2(gz + 0.05, gx)
        mouth = (r > 0.78) & (r < 1.12) & (ang < -0.45) & (ang > -math.pi + 0.45)
        return np.where(eye | mouth, f * 0.28, f)
    raise ValueError(kind)


FIELDS = [shape_field(s) * HMAX for s in SHAPES]
rng = np.random.default_rng(seed)
JIT = rng.normal(0, 0.006, (NZ, NX))

# ---------------- timeline ----------------
LEAD = 4
PUSH, HOLD, RESET = 40, 16, 22
segs = []
f = LEAD
for k in range(len(SHAPES)):
    hold = HOLD + (14 if k == len(SHAPES) - 1 else 0)
    segs.append((f, f + PUSH, f + PUSH + hold, f + PUSH + hold + RESET))
    f = f + PUSH + hold + RESET + 2
END = f
nframes = END + 40


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


ROW_DELAY = (RESET - 7) / NZ
P = np.zeros((nframes + 1, NZ, NX))
for k, (f0, f1, f2, f3) in enumerate(segs):
    F = FIELDS[k]
    for fr in range(f0, f2 + 1):
        depth = HMAX * (1 - smooth01((fr - f0) / (f1 - f0))) * 1.02
        P[fr] = np.clip(F - depth, 0, None)
    # snap back flush row by row, top -> bottom
    for fr in range(f2 + 1, f3 + 1):
        for row in range(NZ):
            st = f2 + (NZ - 1 - row) * ROW_DELAY
            u = np.clip((fr - st) / 6.0, 0, 1)
            P[fr, row] = F[row] * (1 - u * u)
P = np.where(P > 0.004, P + JIT * (P > 0.004), 0)

scn = reset(nframes, seed)
random.seed(seed + 1)

# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.5, lights=False)
area("key", (-5.5, -7.0, 8.5), 1500, 5.0, tgt=(0, 0, ZC))
area("rim", (5.5, -1.0, 7.0), 700, 4.0, tgt=(0, 0, ZC))
area("fill", (3.0, -9.0, 2.5), 450, 6.0, tgt=(0, 0, ZC))

# board: dark glossy plate + gold frame + little feet
bw, bh = 2 * HW + 0.36, 2 * HH + 0.36
plate = box("plate", bw, 1.6, bh, (0, 0.8, ZC)); bevel(plate, 0.01, 2)      # deep case: hides the pin shafts
set_mat(plate, plastic("plate", (0.05, 0.05, 0.08), rough=0.35, coat=0.4))
gold = metal("gold", (1.0, 0.74, 0.32), rough=0.2)
FR = 0.16
for nm, sx, sz, lx, lz in (("ft", bw + 2 * FR, FR, 0, ZC + bh / 2 + FR / 2), ("fb", bw + 2 * FR, FR, 0, ZC - bh / 2 - FR / 2),
                           ("fl", FR, bh, -bw / 2 - FR / 2, ZC), ("fr", FR, bh, bw / 2 + FR / 2, ZC)):
    fo = box(nm, sx, 1.75, sz, (lx, 0.75, lz)); bevel(fo, 0.03, 3); set_mat(fo, gold)
for sx in (-1, 1):
    ft = box("foot", 0.3, 2.4, 0.12, (sx * (bw / 2 - 0.4), 0.75, 0.06)); bevel(ft, 0.03, 2); set_mat(ft, gold)
    lg = box("leg", 0.2, 0.2, ZC - bh / 2 - FR, (sx * (bw / 2 - 0.4), 0.75, (ZC - bh / 2 - FR) / 2)); set_mat(lg, gold)

# pin material: head colour from how far the pin sticks out (object location y), silver when flush
pm = bpy.data.materials.new("pin"); pm.use_nodes = True
nt = pm.node_tree; n = nt.nodes; l = nt.links; bsdf = n["Principled BSDF"]
oi = n.new("ShaderNodeObjectInfo"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(oi.outputs["Location"], sp.inputs[0])
mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.03; mr.inputs["From Max"].default_value = -0.03 - HMAX
l.new(sp.outputs["Y"], mr.inputs["Value"])
cr = n.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
stops = [(0.0, (0.62, 0.64, 0.72)), (0.05, (0.38, 0.30, 1.00))] + \
        [(0.12 + 0.88 * i / 7, c) for i, c in enumerate([(0.12, 0.52, 1.00), (0.05, 0.80, 0.85), (0.10, 0.82, 0.45),
                                                          (0.62, 0.90, 0.10), (1.00, 0.80, 0.08), (1.00, 0.48, 0.10),
                                                          (1.00, 0.18, 0.33), (1.00, 0.25, 0.75)])]
el[0].position, el[0].color = stops[0][0], (*srgb_to_lin(stops[0][1]), 1)
el[1].position, el[1].color = stops[1][0], (*srgb_to_lin(stops[1][1]), 1)
for pos, c in stops[2:]:
    e = el.new(min(pos, 1.0)); e.color = (*srgb_to_lin(c), 1)
l.new(mr.outputs["Result"], cr.inputs["Fac"]); l.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
# flush pins are metallic silver, protruding ones glossy candy
mt = n.new("ShaderNodeMapRange"); mt.inputs["From Min"].default_value = 0.02; mt.inputs["From Max"].default_value = 0.10
mt.inputs["To Min"].default_value = 0.85; mt.inputs["To Max"].default_value = 0.0
l.new(mr.outputs["Result"], mt.inputs["Value"]); l.new(mt.outputs["Result"], bsdf.inputs["Metallic"])
bsdf.inputs["Roughness"].default_value = 0.22
bsdf.inputs["Coat Weight"].default_value = 0.6; bsdf.inputs["Coat Roughness"].default_value = 0.1
bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
l.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
es = bsdf.inputs["Emission Strength"]; es.default_value = 0.0
shaft_m = metal("chrome", (0.92, 0.93, 0.96), rough=0.12)


def build_pin(bm):
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=HEAD_R)
    for v in bm.verts:
        v.co.y *= 0.6
    for fc in bm.faces:
        fc.material_index = 0
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.02, radius2=0.02, depth=1.5)
    for v in r["verts"]:
        v.co = Vector((v.co.x, v.co.z + 0.75, v.co.y))     # along +y (behind the head, through the board)
    for fc in bm.faces:
        if fc.material_index == 0 and all(v in r["verts"] for v in fc.verts):
            fc.material_index = 1


proto = mesh_from_bm("pin", build_pin)
proto.data.materials.append(pm); proto.data.materials.append(shaft_m)
for p in proto.data.polygons:
    p.use_smooth = True
pme = proto.data
bpy.data.objects.remove(proto)

frames = np.arange(1, nframes + 1, dtype=np.float32)
for row in range(NZ):
    for col in range(NX):
        ob = link(bpy.data.objects.new(f"p{row}_{col}", pme))
        x, z = gx[row, col], ZC + gz[row, col]
        ob.location = (x, -0.03, z)
        ob.animation_data_create()
        act = bpy.data.actions.new(f"a{row}_{col}"); ob.animation_data.action = act
        fc = act.fcurve_ensure_for_datablock(ob, "location", index=1)
        ys = (-0.03 - P[1:, row, col]).astype(np.float32)
        # keep only frames where the value changes (plus neighbours) to stay light
        keep = np.ones(nframes, bool)
        d = np.abs(np.diff(ys)) > 1e-5
        keep[1:-1] = d[:-1] | d[1:]
        idx = np.nonzero(keep)[0]
        fc.keyframe_points.add(len(idx))
        co = np.empty(2 * len(idx), np.float32); co[0::2] = frames[idx]; co[1::2] = ys[idx]
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(idx))   # LINEAR
        fc.update()

# ---------------- sound events ----------------
events = []
moving = (P > 0.02)
for fr in range(2, nframes + 1):
    started = int(np.sum(moving[fr] & ~moving[fr - 1]))
    stopped = int(np.sum(~moving[fr] & moving[fr - 1]))
    if started:
        events.append([fr, "click", min(0.75, 0.18 + started / 60), random.randint(2, 6), random.uniform(-0.6, 0.6)])
        if started > 25:
            events.append([fr, "clink", min(0.5, started / 160), random.randint(0, 3), random.uniform(-0.5, 0.5)])
    if stopped:
        events.append([fr, "click", min(0.7, 0.2 + stopped / 40), random.randint(0, 4), random.uniform(-0.6, 0.6)])
for k, (f0, f1, f2, f3) in enumerate(segs):
    base = 2 * k
    for j in range(5):
        events.append([int(f0 + 6 + j * (f1 - f0 - 6) / 5), "pluck", 0.6 + 0.06 * j, base + j, 0.3 * (1 if j % 2 else -1)])
    last = k == len(SHAPES) - 1
    if last:
        events.append([f1 + 1, "chord", 1.0]); events.append([f1 + 3, "sparkle", 0.9])
        for ff, v in ((f1 - 1, 0.0), (f1 + 3, 0.9), (f1 + 20, 0.0)):
            es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    else:
        events.append([f1 + 1, "ding", 0.55]); events.append([f1 + 1, "bloop", 0.45, k])
        for ff, v in ((f1 - 1, 0.0), (f1 + 2, 0.45), (f1 + 10, 0.0)):
            es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    events.append([f2 + 1, "whoosh_short", 0.18])

# ---------------- cameras (cut during the resets) ----------------
tgt = (0, -0.35, ZC)
shots = [(1, (-6.4, -10.6, ZC + 1.1), tgt, 50)]
if len(segs) > 1:
    shots.append((segs[0][3] - 6, (7.4, -8.2, ZC - 1.0), (0.2, -0.4, ZC + 0.1), 52))
if len(segs) > 2:
    shots.append((segs[1][3] - 6, (-2.2, -12.8, ZC + 0.6), tgt, 50))
multi_camera(shots, push=1.05)
for s in shots[1:]:
    events.append([s[0], "whoosh_short", 0.25])
events = [[e[0], e[1], e[2]] + (list(e[3:]) if len(e) > 3 else []) for e in events]
scn.render.use_motion_blur = False
caption = random.choice(["Guess the shape...", "What will appear?", "Wait for the last one"])
print("pinart", SHAPES, BG, "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "pinart", "shapes": SHAPES, "bg": BG, "pins": NX * NZ, "caption": caption, "root": 261.63})
