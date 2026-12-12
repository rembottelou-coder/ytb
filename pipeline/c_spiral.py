"""Concept "spiral" (12/12, never done on the channel): a rainbow marble run. Candy balls roll in one by one down a
conical spiral track (white with rainbow bands that light up + tick as each ball passes), leave the spiral at its centre
and drop into a glass tube below, stacking in rainbow order. The tube holds EXACTLY N balls: the last one stops flush
with the gold rim -> chord + the whole column lights up bottom -> top. Multi-angle (wide, spiral from above, tube
close-up, front).
python3 c_spiral.py <out_dir> [seed] [res] [samples]   env: N=12|14|16  PAL=rainbow|sunset|ocean  TRACK=white|chrome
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
N = int(os.environ.get("N", random.choice([10, 11, 12, 12])))
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "sunset", "ocean"]))
TRACK = os.environ.get("TRACK", random.choice(["white", "white", "chrome"]))
BG = os.environ.get("BG", random.choice(["violet", "electric", "bubblegum", "aqua", "coral", "sunny"]))
STACK_H = 2.3
D = STACK_H / N
R = D / 2
RC = R * 1.32                 # channel radius
TI = R * 1.12; TO = TI + 0.022   # tube inner / outer radius
ZB = 0.14                     # tube floor
ZT = ZB + N * D               # tube rim = top of the last ball (PERFECT fit)
ZC = ZT + R + 0.13            # ball centre at the chute end (above the tube centre)
ZJ = ZC + 0.03                # end of the helix
TURNS = 2.25
PITCH = 0.42
ZTOP = ZJ + TURNS * PITCH     # start of the helix
R0, R1 = 1.05, 0.42           # helix radius top -> bottom
TH0 = math.pi                 # start angle (left of the centre, the feeder comes from behind); turns counter-clockwise

# ---------------- ball centre-line path ----------------
pts = []
# feeder: straight, slightly sloped, coming from off-frame (right / behind)
S = Vector((R0 * math.cos(TH0), R0 * math.sin(TH0), ZTOP))
T0 = Vector((-math.sin(TH0), math.cos(TH0), 0))
T0 = (T0 * (2 * math.pi * R0) + Vector((0, 0, -PITCH))).normalized()
LF = 2.8
nf = 70
for i in range(nf):
    pts.append(S - T0 * LF * (1 - i / nf))
FEED_END = len(pts)
nh = 900
for i in range(nh + 1):
    u = i / nh
    th = TH0 + u * 2 * math.pi * TURNS
    r = R0 + (R1 - R0) * u
    pts.append(Vector((r * math.cos(th), r * math.sin(th), ZTOP - u * (ZTOP - ZJ))))
HEL_END = len(pts)
# hook into the centre: quadratic Bezier, nearly flat (the ball slows down and tips off at the centre)
PE = pts[-1]
TE = (pts[-1] - pts[-2]); TE.z = 0; TE.normalize()
C1 = PE + TE * 0.36
O = Vector((0, 0, ZC))
nb = 60
for i in range(1, nb + 1):
    t = i / nb
    p = (1 - t) ** 2 * PE + 2 * (1 - t) * t * C1 + t * t * O
    p.z = ZJ + (ZC - ZJ) * t
    pts.append(p)
cum = [0.0]
for i in range(1, len(pts)):
    cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
LTOT = cum[-1]
S_HEL0 = cum[FEED_END]

# speed profile: gravity-like (stylised), eased to a near stop at the centre
V0 = 0.16
G = 0.012
EASE = 0.55
vel = []
for i, s in enumerate(cum):
    v = math.sqrt(V0 * V0 + 2 * G * max(0.0, pts[0].z - pts[i].z))
    v = min(v, 0.36)
    if LTOT - s < EASE:
        v *= max(0.13, ((LTOT - s) / EASE) ** 0.8)
    vel.append(v)
tim = [0.0]
for i in range(1, len(pts)):
    tim.append(tim[-1] + (cum[i] - cum[i - 1]) / (0.5 * (vel[i] + vel[i - 1])))
TPATH = tim[-1]


def at_time(t):
    """ball centre at t frames after release (binary search over the sampled path)"""
    if t <= 0:
        return pts[0].copy()
    if t >= TPATH:
        return pts[-1].copy()
    lo, hi = 0, len(tim) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if tim[m] <= t:
            lo = m
        else:
            hi = m
    a = (t - tim[lo]) / max(1e-9, tim[hi] - tim[lo])
    return pts[lo].lerp(pts[hi], a)


def time_at_s(s):
    for i in range(1, len(cum)):
        if cum[i] >= s:
            a = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1])
            return tim[i - 1] + a * (tim[i] - tim[i - 1])
    return TPATH


# ---------------- timing ----------------
LEAD = 8
G_FALL = 9.81 * 1.3 / (FPS * FPS)
release = []
f = LEAD + 2 - time_at_s(S_HEL0 - 0.6)       # the first ball is already rolling onto the spiral after a few frames
for k in range(N):
    release.append(f)
    u = k / max(N - 1, 1)
    f += 11.0 - 4.0 * u                        # 11 frames between the first ones -> 7 at the end
drop = [r + TPATH for r in release]
zland = [ZB + R + k * D for k in range(N)]
tfall = [math.sqrt(2 * (ZC - zl) / G_FALL) for zl in zland]
land = [int(round(drop[k] + tfall[k])) for k in range(N)]
END = land[-1]
nframes = END + 60
scn = reset(nframes, seed)
random.seed(seed + 1)

# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.2, lights=False)
ZM = (ZTOP + 0.0) * 0.5
area("key", (-4.5, -5.5, 7.0), 1400, 4.5, tgt=(0, 0, ZM))
area("rim", (4.5, 2.0, 6.0), 800, 4.0, tgt=(0, 0, ZM + 0.5))
area("fill", (3.0, -7.0, 2.4), 420, 6.0, tgt=(0, 0, ZM))
area("top", (0.5, -1.5, ZTOP + 4.5), 450, 3.0, tgt=(0, 0, ZTOP - 0.5))

# palette (bottom ball -> top ball)
if PAL == "sunset":
    stops = [(1.0, 0.16, 0.36), (1.0, 0.42, 0.12), (1.0, 0.78, 0.10), (1.0, 0.30, 0.70), (0.62, 0.22, 1.0)]
elif PAL == "ocean":
    stops = [(0.10, 0.25, 1.0), (0.05, 0.62, 1.0), (0.05, 0.85, 0.80), (0.20, 0.90, 0.45), (0.85, 0.95, 0.15)]
else:
    stops = RAINBOW[:9]


def grad(u):
    x = u * (len(stops) - 1)
    i = min(int(x), len(stops) - 2)
    a = x - i
    return tuple(stops[i][j] * (1 - a) + stops[i + 1][j] * a for j in range(3))


track_m = (metal("track", (0.86, 0.88, 0.92), rough=0.16) if TRACK == "chrome"
           else plastic("track", (0.97, 0.97, 1.0), rough=0.22, coat=0.7))

# rainbow bands along the spiral (light up + tick when a ball passes)
BAND_SP = 0.55
BAND_W = 0.07
band_s = []
s = S_HEL0 + 0.25
while s < LTOT - 0.5:
    band_s.append(s)
    s += BAND_SP
NB = len(band_s)
band_m = []
for j in range(NB):
    c = RAINBOW[j % len(RAINBOW)]
    m = plastic(f"band{j}", c, rough=0.2, coat=0.8)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb_to_lin(c), 1)
    band_m.append(m)


def band_of(sv):
    for j, bs in enumerate(band_s):
        if abs(sv - bs) <= BAND_W / 2:
            return j
    return -1


# channel mesh: U profile swept along the path (from the start of the feeder to the centre)
PHI = [math.radians(a) for a in range(-80, 81, 10)]


def build_track(bm):
    rings = []
    step = 3
    idxs = list(range(0, len(pts), step))
    if idxs[-1] != len(pts) - 1:
        idxs.append(len(pts) - 1)
    for i in idxs:
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a).normalized()
        n = t.cross(Vector((0, 0, 1))).normalized()
        up = n.cross(t).normalized()
        ac = pts[i] + up * (RC - R)
        rings.append(([bm.verts.new(ac + RC * (math.sin(p) * n - math.cos(p) * up)) for p in PHI], cum[i]))
    for k in range(len(rings) - 1):
        (r0, s0), (r1, s1) = rings[k], rings[k + 1]
        j = band_of(0.5 * (s0 + s1))
        for q in range(len(PHI) - 1):
            fc = bm.faces.new((r0[q], r0[q + 1], r1[q + 1], r1[q]))
            fc.material_index = 0 if j < 0 else j + 1
            fc.smooth = True


trk = mesh_from_bm("track", build_track)
trk.data.materials.append(track_m)
for m in band_m:
    trk.data.materials.append(m)
so = trk.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.022; so.offset = 1
so.material_offset_rim = 0

# central rod + spokes holding the spiral
rod_m = metal("rod", (1.0, 0.74, 0.30), rough=0.2) if TRACK == "white" else plastic("rod", (0.97, 0.97, 1.0), rough=0.22, coat=0.7)
ROD_BOT = ZJ + 0.22
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.035, depth=ZTOP + 0.45 - ROD_BOT, location=(0, 0, (ZTOP + 0.45 + ROD_BOT) / 2))
rod = bpy.context.active_object; set_mat(rod, rod_m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.075, location=(0, 0, ZTOP + 0.47))
knob = bpy.context.active_object; set_mat(knob, rod_m)
for p in knob.data.polygons:
    p.use_smooth = True
for ang in (math.radians(30), math.radians(150), math.radians(270)):
    for mturn in range(-1, int(TURNS) + 2):
        u = (ang - TH0 + 2 * math.pi * mturn) / (2 * math.pi * TURNS)
        if not (0.02 <= u <= 0.98):
            continue
        rr = R0 + (R1 - R0) * u
        zs = ZTOP - u * (ZTOP - ZJ) - R - 0.045
        if zs < ROD_BOT + 0.02:
            continue
        px, py = rr * math.cos(ang), rr * math.sin(ang)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=rr, location=(px / 2, py / 2, zs),
                                            rotation=(0, math.pi / 2, ang))
        sp = bpy.context.active_object; set_mat(sp, rod_m)

# glass tube + gold rim + base
base_m = plastic("base", (0.05, 0.05, 0.07), rough=0.2, coat=0.8)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.42, depth=ZB, location=(0, 0, ZB / 2))
base = bpy.context.active_object; bevel(base, 0.02, 3); set_mat(base, base_m)
for p in base.data.polygons:
    p.use_smooth = True


def cyl(bm):
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=TO, radius2=TO, depth=ZT - ZB)
    top = [fc for fc in bm.faces if fc.normal.z > 0.5]
    bmesh.ops.delete(bm, geom=top, context="FACES")


tube = mesh_from_bm("tube", cyl)
tube.location = (0, 0, (ZT + ZB) / 2)
so2 = tube.modifiers.new("s", "SOLIDIFY"); so2.thickness = TO - TI; so2.offset = -1
for p in tube.data.polygons:
    p.use_smooth = True
apply_mods(tube)
set_mat(tube, display_glass("tubeglass"))
tube.visible_glossy = False
tube.visible_shadow = False
rim_m = metal("rim", (1.0, 0.74, 0.30), rough=0.15)
rim_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.75, 0.3, 1)
bpy.ops.mesh.primitive_torus_add(major_radius=(TI + TO) / 2 + 0.004, minor_radius=0.02, location=(0, 0, ZT),
                                 major_segments=64, minor_segments=12)
rim = bpy.context.active_object; set_mat(rim, rim_m)
for p in rim.data.polygons:
    p.use_smooth = True

# ---------------- balls ----------------
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R)
proto = bpy.context.active_object
for p in proto.data.polygons:
    p.use_smooth = True
proto_mesh = proto.data
bpy.data.objects.remove(proto)

events = []
mats = []
band_passes = [[] for _ in range(NB)]
for k in range(N):
    c = grad(k / max(N - 1, 1))
    m = plastic(f"ball{k}", c, rough=0.14, coat=0.9)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (*[0.25 + 0.75 * x for x in srgb_to_lin(c)], 1)
    mats.append(m)
    ob = link(bpy.data.objects.new(f"ball{k}", proto_mesh.copy()))
    set_mat(ob, m)
    r0 = release[k]
    fa = int(math.floor(r0))
    # hidden (and parked at the feeder start) until released
    ob.location = pts[0]
    if fa > 2:
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
        ob.keyframe_insert("hide_render", frame=fa - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=fa)
    fd = int(math.ceil(drop[k]))
    for fr in range(max(1, fa), fd + 1):
        key_loc(ob, fr, at_time(fr - r0))
    # free fall into the tube
    fl = land[k]
    for fr in range(fd + 1, fl):
        t = fr - drop[k]
        key_loc(ob, fr, Vector((0, 0, max(zland[k], ZC - 0.5 * G_FALL * t * t))))
    key_loc(ob, fl, Vector((0, 0, zland[k])))
    key_loc(ob, fl + 2, Vector((0, 0, zland[k] + 0.018)))
    key_loc(ob, fl + 4, Vector((0, 0, zland[k])))
    set_interp(ob, "LINEAR")
    for fc in (ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, "fcurves") else []):
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    # rolling spin
    ob.rotation_euler = (0, 0, 0); ob.keyframe_insert("rotation_euler", frame=max(1, fa))
    ob.rotation_euler = (LTOT / R * 0.9, 0.0, 0.0); ob.keyframe_insert("rotation_euler", frame=fd)
    # flash on landing
    es = bsdf.inputs["Emission Strength"]
    for ff, v in ((fl - 1, 0.0), (fl + 1, 0.9), (fl + 7, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    # sounds: ticks on the bands (descending pitch as it spirals down), pop when it tips off, landing
    for j, bs in enumerate(band_s):
        fb = int(round(r0 + time_at_s(bs)))
        band_passes[j].append(fb)
        p = at_time(fb - r0)
        events.append([fb, "click", 0.16, max(0, 4 - j * 5 // NB), max(-0.8, min(0.8, p.x * 0.8))])
    events.append([int(round(drop[k])), "pop", 0.35, 2, 0.0])
    events.append([fl, "clink", 0.5 + 0.3 * (k / N), 0, 0.0])
    events.append([fl, "thock", 0.3, 0, 0.0])
    events.append([fl, "pluck", 0.55 + 0.3 * (k / N), int(round(k * 13 / max(N - 1, 1))), 0.0])

for j in range(NB):
    es = band_m[j].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    es.default_value = 0.0; es.keyframe_insert("default_value", frame=1)
    for fb in band_passes[j]:
        for ff, v in ((fb - 1, 0.0), (fb + 1, 1.6), (fb + 6, 0.0)):
            es.default_value = v; es.keyframe_insert("default_value", frame=ff)

# finale: the gold rim flashes, the column lights up bottom -> top, chord + sparkle
es = rim_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for ff, v in ((1, 0.0), (END, 0.0), (END + 2, 3.0), (END + 18, 0.4), (END + 40, 0.0)):
    es.default_value = v; es.keyframe_insert("default_value", frame=ff)
for k in range(N):
    fk = END + 4 + int(16 * k / N)
    es = mats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((fk - 1, 0.0), (fk + 2, 0.9), (fk + 14, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
for j in range(NB):
    fk = END + 4 + int(16 * (NB - 1 - j) / NB)
    es = band_m[j].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((fk - 1, 0.0), (fk + 2, 1.4), (fk + 14, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
events.append([END + 1, "ding", 0.6])
events.append([END + 3, "chord", 1.0])
events.append([END + 5, "sparkle", 0.9])

# ---------------- cameras ----------------
POV = os.environ.get("POV", "multi")
ZMID = (ZTOP + 0.5) / 2
c1 = land[max(0, int(N * 0.2))] - 3
c2 = land[int(N * 0.5)] - 3
c3 = END - 22
shots = [(1, (-2.2, -6.3, 4.6), (0, 0, ZMID), 48),
         (c1, (1.7, -2.5, ZTOP + 1.9), (0, 0.05, ZJ + 0.2), 30),
         (c2, (0.3, -6.0, 2.9), (0, 0, ZMID), 46),
         (c3, (0.55, -2.1, ZT + 0.3), (0, 0, ZT - 0.4), 38)]
multi_camera(shots, push=1.05)
for sh in shots[1:]:
    events.append([sh[0], "whoosh_short", 0.2])
scn.render.use_motion_blur = False
caption = random.choice(["Will the tube fill PERFECTLY?", f"{N} balls, one tube", "Wait for the last ball"])
print("spiral N", N, PAL, TRACK, BG, "bands", NB, "path", round(LTOT, 2), "tpath", round(TPATH, 1), "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "spiral", "n": N, "pal": PAL, "track": TRACK, "bg": BG, "caption": caption, "root": 261.63})
