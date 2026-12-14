"""Concept "gears" (14/12, never done on the channel): clockwork gear train. A gold crank gear at the bottom is already
turning; empty gold pegs climb a board in a zig-zag up to a big still "goal" gear with a rainbow face. Candy gears fly in
one by one, spin down and SNAP onto their peg EXACTLY in mesh (clack + rising note + flash), the chain starts turning
further and further up, faster and faster; the last gear has to mesh with BOTH its neighbour and the goal gear -> the
goal gear starts to spin, its rainbow face lights up, chord + sparkle, every gear flashes bottom -> top.
Meshing is exact (pitch radii touch, tooth phase solved per gear), clockwork ticks follow the crank's teeth.
python3 c_gears.py <out_dir> [seed] [res] [samples]   env: N=6..9  PAL=rainbow|candy|chrome  BOARD=navy|teal|dark (wood: zebra stripes + glare, white: blown out)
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
N = int(os.environ.get("N", random.choice([7, 8, 8, 9])))
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "candy", "chrome"]))
BOARD = os.environ.get("BOARD", random.choice(["navy", "navy", "teal", "dark"]))
BG = os.environ.get("BG", random.choice(["violet", "electric", "aqua", "coral", "sunny", "lime"]))
M = 0.055                     # module (tooth size)
TH = 0.13                     # gear thickness
XLIM = 1.35                   # |x| of gear centres (keeps the chain inside the 9:16 frame)

# ---------------- layout: drive gear, N gears, goal gear, chained upwards ----------------
def try_layout(rs):
    teeth = [26] + [rs.choice([10, 12, 13, 14, 16, 18, 20]) for _ in range(N)] + [30]
    rad = [M * t / 2 for t in teeth]
    pos = [Vector((rs.uniform(-0.45, 0.45), 0.0, 0.0))]
    dirs = [None]
    side = rs.choice([-1, 1])
    for k in range(1, N + 2):
        d = rad[k - 1] + rad[k]
        for _ in range(60):
            a = math.radians(90 + side * rs.uniform(42, 72))
            if k == N + 1:
                a = math.radians(90 + side * rs.uniform(10, 40))
            p = pos[-1] + Vector((math.cos(a) * d, 0, math.sin(a) * d))
            if abs(p.x) + (rad[k] if k > N else 0) > XLIM + (0.25 if k > N else 0):
                side = -side
                continue
            ok = all((p - pos[j]).length > rad[j] + rad[k] + 2.6 * M for j in range(k - 1))
            if ok:
                break
        else:
            return None
        pos.append(p); dirs.append(a)
        if rs.random() < 0.75:
            side = -side
    return teeth, rad, pos, dirs


rs = random.Random(seed * 31 + 7)
lay = None
while lay is None:
    lay = try_layout(rs)
teeth, rad, pos, dirs = lay
NG = len(teeth)               # drive + N + goal
Z0 = 0.95
for p in pos:
    p.z += Z0
ZTOP = max(p.z + r for p, r in zip(pos, rad))
XMIN = min(p.x - r for p, r in zip(pos, rad)); XMAX = max(p.x + r for p, r in zip(pos, rad))

# ---------------- timing ----------------
LEAD = 8
FLY = 14                      # frames of the fly-in
place = []
f = LEAD + 18
for k in range(1, N + 1):
    place.append(f)
    u = (k - 1) / max(N - 1, 1)
    f += int(round(24 - 10 * u))  # 24 frames between the first ones -> 14 at the end
place = [None] + place        # place[k] for gear k (1..N)
END = place[N]
nframes = END + 62
scn = reset(nframes, seed)
random.seed(seed + 1)
W0 = -2 * math.pi / 150       # drive gear angular speed (rad / frame), clockwise seen from the front


def theta_drive(t):
    return 0.3 + W0 * t


def theta_from(k, th_prev):
    """phase of gear k given gear k-1's angle (exact mesh along the line of centres)"""
    a = dirs[k]
    return a + math.pi - math.pi / teeth[k] + (a - th_prev) * teeth[k - 1] / teeth[k]


def theta(k, t):
    th = theta_drive(t)
    for j in range(1, k + 1):
        th = theta_from(j, th)
    return th


def started(k):                # frame when gear k starts turning (it is pushed by the chain)
    if k == 0:
        return 1
    if k <= N:
        return place[k]
    return END                 # goal gear: when the last gear snaps in


def theta_live(k, t):
    """gear k's angle at frame t: frozen before it is engaged (goal) / follows the chain after"""
    return theta(k, max(t, started(k)))


# ---------------- scene ----------------
studio(BG, strength=0.85, wall_y=4.5, lights=False)
ZM = (Z0 + ZTOP) / 2
area("key", (-4.0, -6.0, ZM + 4.0), 1500, 4.5, tgt=(0, 0, ZM))
area("rim", (4.5, 1.5, ZM + 3.0), 700, 4.0, tgt=(0, 0, ZM))
area("fill", (3.5, -7.0, ZM - 0.5), 420, 6.0, tgt=(0, 0, ZM))
area("top", (0.3, -2.0, ZTOP + 4.0), 380, 3.0, tgt=(0, 0, ZTOP - 0.8))

# board (pegboard panel) behind the gears, standing on the floor
BW = (XMAX - XMIN) + 4.5; BH = ZTOP + 2.2
BY = TH / 2 + 0.07
board = box("board", BW, 0.12, BH, loc=((XMIN + XMAX) / 2, BY + 0.06, BH / 2))
bevel(board, 0.04, 3)
if BOARD == "wood":
    board_m = stained_wood("board", (0.82, 0.58, 0.36), scale=1.2, rough=0.4)
elif BOARD == "dark":
    board_m = plastic("board", (0.10, 0.10, 0.14), rough=0.55, coat=0.0)
elif BOARD == "teal":
    board_m = plastic("board", (0.04, 0.22, 0.26), rough=0.55, coat=0.0)
elif BOARD == "navy":
    board_m = plastic("board", (0.10, 0.14, 0.32), rough=0.55, coat=0.0)
else:
    board_m = plastic("board", (0.80, 0.80, 0.84), rough=0.4, coat=0.3)
set_mat(board, board_m)
for p in board.data.polygons:
    p.use_smooth = False

gold = metal("gold", (1.0, 0.74, 0.30), rough=0.16)
gold.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.75, 0.3, 1)
chrome = metal("chrome", (0.88, 0.90, 0.94), rough=0.12)
white = plastic("cap", (0.98, 0.98, 1.0), rough=0.2, coat=0.8)


def gear_mesh(name, nt, r, holes):
    ro = r + M; rr = r - 1.25 * M
    SUB = 12
    nseg = nt * SUB

    def rad_at(i):
        p = ((i / SUB) + 0.5) % 1.0 - 0.5          # tooth centred on angle 0
        q = abs(p)
        if q < 0.17:
            return ro
        if q > 0.33:
            return rr
        return ro + (rr - ro) * (q - 0.17) / 0.16

    def build(bm):
        ring = []
        for i in range(nseg):
            ph = 2 * math.pi * i / nseg
            rv = rad_at(i)
            ring.append(bm.verts.new((rv * math.cos(ph), -TH / 2, rv * math.sin(ph))))
        fc = bm.faces.new(ring)
        ex = bmesh.ops.extrude_face_region(bm, geom=[fc])
        for v in ex["geom"]:
            if isinstance(v, bmesh.types.BMVert):
                v.co.y += TH
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_from_bm(name, build)
    # lightening holes (big gears) + axle hole
    if holes:
        nh = 5 if nt >= 18 else 4
        rh = (rr - 0.12) * 0.36
        for h in range(nh):
            a = 2 * math.pi * (h + 0.5) / nh
            rc = (rr + 0.12) / 2 + 0.01
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=rh, depth=TH * 3,
                                                location=(rc * math.cos(a), 0, rc * math.sin(a)), rotation=(math.pi / 2, 0, 0))
            boolean(ob, bpy.context.active_object)
    bevel(ob, 0.012, 2)
    return ob


# palette
if PAL == "candy":
    cols = [(1.0, 0.35, 0.62), (0.30, 0.82, 1.0), (1.0, 0.82, 0.15), (0.55, 0.92, 0.30), (0.72, 0.42, 1.0),
            (1.0, 0.52, 0.25), (0.15, 0.85, 0.72), (1.0, 0.30, 0.40), (0.40, 0.55, 1.0)]
else:
    cols = [RAINBOW[int(round(i * 9 / max(N - 1, 1)))] for i in range(N)]

gears = []; gmats = []; pegs = []; gkids = []
outline_m = plastic("outline", (0.70, 0.74, 0.90) if BOARD != "wood" else (0.25, 0.15, 0.08), rough=0.5, coat=0.0)
outline_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 1, 1, 1)
outline_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
for k in range(NG):
    holes = teeth[k] >= 16
    g = gear_mesh(f"gear{k}", teeth[k], rad[k], holes)
    if k == 0:
        m = plastic("drive", (1.0, 0.70, 0.12), rough=0.2, coat=1.0)   # gold metal mirrored the backdrop (lilac / pink)
    elif k == NG - 1:
        m = chrome.copy() if PAL != "chrome" else gold.copy(); m.name = "goal"
    elif PAL == "chrome":
        m = metal(f"g{k}", (0.86, 0.88, 0.93) if k % 2 else (1.0, 0.74, 0.30), rough=0.14)
    else:
        c = cols[(k - 1) % len(cols)]
        m = plastic(f"g{k}", c, rough=0.18, coat=0.9)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb_to_lin(c), 1)
    if k > 0:
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value if PAL != "chrome" or k == NG - 1
            else (1.0, 0.85, 0.5, 1))
    set_mat(g, m)
    gears.append(g); gmats.append(m)
    # peg (gold axle) + white hub cap on the gear
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=BY + 0.12, location=(pos[k].x, (BY + 0.02 - 0.1) / 2, pos[k].z),
                                        rotation=(math.pi / 2, 0, 0))
    peg = bpy.context.active_object; set_mat(peg, gold); pegs.append(peg)
    for p in peg.data.polygons:
        p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=max(0.09, rad[k] * 0.22), depth=TH + 0.05, location=(0, 0, 0),
                                        rotation=(math.pi / 2, 0, 0))
    hub = bpy.context.active_object; bevel(hub, 0.015, 2); set_mat(hub, white if k not in (0, NG - 1) else gold)
    hub.parent = g
    kids = [hub]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.05, location=(0, -TH / 2 - 0.03, 0))
    dot = bpy.context.active_object; set_mat(dot, gold); dot.parent = g
    kids.append(dot); gkids.append(kids)
    if 1 <= k <= N:
        # target outline printed on the board (where the gear has to go)
        bpy.ops.mesh.primitive_torus_add(major_radius=rad[k] + M * 0.6, minor_radius=0.008, location=(pos[k].x, BY - 0.002, pos[k].z),
                                         rotation=(math.pi / 2, 0, 0), major_segments=72, minor_segments=8)
        ol = bpy.context.active_object; set_mat(ol, outline_m)
    for p in dot.data.polygons:
        p.use_smooth = True

# goal gear: rainbow face (wedges) that lights up when it starts turning
goal = gears[-1]
RF = rad[-1] - 1.25 * M - 0.05
face_ms = []
for w in range(10):
    c = RAINBOW[w]
    fm = plastic(f"face{w}", c, rough=0.2, coat=0.9)
    fm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*srgb_to_lin(c), 1)
    face_ms.append(fm)


def wedges(bm):
    c0 = bm.verts.new((0, 0, 0))
    for w in range(10):
        a0 = 2 * math.pi * w / 10; a1 = 2 * math.pi * (w + 1) / 10
        vs = [bm.verts.new((RF * math.cos(a0 + (a1 - a0) * s / 6), 0, RF * math.sin(a0 + (a1 - a0) * s / 6))) for s in range(7)]
        f_ = bm.faces.new([c0] + vs[::-1])
        f_.material_index = w


face = mesh_from_bm("face", wedges)
for fm in face_ms:
    face.data.materials.append(fm)
face.location = (0, -TH / 2 - 0.004, 0)
face.parent = goal
if teeth[-1] >= 16:
    # the holes would cut the face: keep the face but drop the holes on the goal (rebuild without holes)
    pass

# ---------------- animation ----------------
events = []
for k in range(NG):
    g = gears[k]
    home = Vector((pos[k].x, 0.0, pos[k].z))
    if 1 <= k <= N:
        P = place[k]
        side = 1 if pos[k].x >= 0 else -1
        start = home + Vector((side * 3.2, -0.9, 0.7))
        # hidden until it flies in
        for o in [g] + gkids[k]:
            o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
            o.keyframe_insert("hide_render", frame=P - FLY - 1)
            o.hide_render = False; o.keyframe_insert("hide_render", frame=P - FLY)
            if o is not g:
                set_interp(o, "CONSTANT")
        for fr in range(1, nframes + 1):
            if fr < P - FLY:
                loc = start; extra = 0.0
            elif fr < P:
                s = (fr - (P - FLY)) / FLY
                e = 1 - (1 - s) ** 3                      # ease-out
                loc = start.lerp(home, e)
                extra = 3.5 * math.pi * (1 - s) ** 3 * side
            else:
                loc = home; extra = 0.0
            th = theta(k, max(fr, P - FLY)) + extra if fr < P else theta(k, fr)
            g.location = loc; g.keyframe_insert("location", frame=fr)
            g.rotation_euler = (0, -th, 0); g.keyframe_insert("rotation_euler", frame=fr)
        # snap: tiny push into the board + bounce back
        for fr, dy in ((P, 0.0), (P + 2, 0.035), (P + 5, 0.0)):
            g.location = home + Vector((0, dy, 0)); g.keyframe_insert("location", frame=fr)
        set_interp(g, "LINEAR")
        for fc in (g.animation_data.action.fcurves if hasattr(g.animation_data.action, "fcurves") else []):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"
        pan = max(-0.8, min(0.8, pos[k].x * 0.7))
        events.append([P, "clack", 0.75, 1, pan])
        events.append([P, "thock", 0.45, 0, pan])
        events.append([P, "pluck", 0.6 + 0.3 * k / N, int(round((k - 1) * 12 / max(N - 1, 1))), pan])
        events.append([P - FLY + 2, "whoosh_short", 0.18, None, pan])
        # flash on snap
        es = gmats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        for ff, v in ((1, 0.0), (P - 1, 0.0), (P + 1, 0.55 if PAL != "chrome" else 0.35), (P + 8, 0.0)):
            es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    else:
        g.location = home
        for fr in range(1, nframes + 1):
            g.rotation_euler = (0, -theta_live(k, fr), 0); g.keyframe_insert("rotation_euler", frame=fr)
        set_interp(g, "LINEAR")

# clockwork ticks: one per tooth of the crank gear, louder as the chain grows
tpf = abs(W0) * teeth[0] / (2 * math.pi)        # teeth per frame
nt = 0
fr = 2.0
while fr < nframes - 4:
    nplaced = sum(1 for k in range(1, N + 1) if place[k] <= fr)
    events.append([int(round(fr)), "click", 0.07 + 0.012 * nplaced, 3 if nt % 2 else 4, -0.3 if nt % 2 else 0.3])
    fr += 1 / tpf; nt += 1
# goal engaged
es = gmats[-1].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for ff, v in ((1, 0.0), (END, 0.0), (END + 2, 0.6), (END + 16, 0.0)):
    es.default_value = v; es.keyframe_insert("default_value", frame=ff)
for w, fm in enumerate(face_ms):
    es = fm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    fk = END + 1 + w
    for ff, v in ((1, 0.0), (fk, 0.0), (fk + 2, 1.6), (END + 50, 0.7)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
# finale: every gear flashes bottom -> top
for k in range(1, N + 1):
    fk = END + 6 + int(18 * (k - 1) / N)
    es = gmats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((fk - 1, 0.0), (fk + 2, 0.55 if PAL != "chrome" else 0.35), (fk + 14, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
events.append([END + 1, "ding", 0.7])
events.append([END + 3, "chord", 1.0])
events.append([END + 5, "sparkle", 0.9])

# ---------------- cameras ----------------
POV = os.environ.get("POV", "multi")
XC = (XMIN + XMAX) / 2
h = (ZTOP - Z0 + 1.2)
dist = max(h / (2 * math.tan(math.atan(18 / 50))), (XMAX - XMIN + 0.8) / (2 * math.tan(math.atan(18 * 9 / 16 / 50)))) + 0.4
mid = N // 2
c1 = place[max(2, N // 3)] - FLY - 2
c2 = place[max(3, 2 * N // 3)] - FLY - 2
c3 = END - FLY - 8
lo = pos[mid]; hi = pos[N]
dist += 0.9
ks = list(range(max(1, N // 3 - 1), min(N, 2 * N // 3 + 1) + 1))
cx = sum(pos[k].x for k in ks) / len(ks); cz = sum(pos[k].z for k in ks) / len(ks)
shots = [(1, (XC - 0.5, -dist, ZM + 0.4), (XC, 0, ZM), 50),
         (c1, (cx + 1.6, -5.2, cz + 1.3), (cx, 0, cz), 42),
         (c2, (XC - 1.2, -dist * 0.8, Z0 - 0.3), (XC, 0, ZM + 0.2), 44),
         (c3, (XC + 0.5, -dist * 1.02, ZM + 0.6), (XC, 0, ZM + 0.05), 50)]
if POV == "front":
    shots = shots[:1]
multi_camera(shots, push=1.05)
for sh in shots[1:]:
    events.append([sh[0], "whoosh_short", 0.2])
scn.render.use_motion_blur = False
events = [e if e[3:4] != [None] else e[:3] + [0] + e[4:] for e in events]
caption = random.choice(["Will the last gear fit?", f"{N} gears, ONE chain", "Will the big gear turn?"])
print("gears N", N, PAL, BOARD, BG, "teeth", teeth, "nframes", nframes, "dist", round(dist, 2), flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "gears", "n": N, "pal": PAL, "board": BOARD, "bg": BG, "caption": caption, "root": 261.63})
