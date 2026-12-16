"""Concept "press" (16/12, never done on the channel): a hydraulic press on a conveyor. Glossy candy balls sit in
white moulds with a shaped cavity (circle, square, triangle, star, heart); the belt brings them one by one under a
chrome press that slams down and SQUASHES each ball until it fills its mould EXACTLY, flush with the top (volume kept:
the flat shape has the ball's volume). Thock on contact, squish while it spreads, metal clack + rising note + flash when
it is flush; faster and faster; the last one (heart) gets the chord + sparkle and every filled shape lights up.
Multi-angle: 3/4 wide, low side close-up (the bulge), high view (the filled shapes), wide finale.
python3 c_press.py <out_dir> [seed] [res] [samples]   env: PAL=rainbow|candy|neon  BG=<vivid key>  N=4|5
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
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "candy", "neon"]))
BG = os.environ.get("BG", random.choice(["violet", "electric", "aqua", "coral", "bubblegum"]))
N = int(os.environ.get("N", 5))
SHAPES = ["circle", "square", "triangle", "star", "heart"][-N:]
PALS = {"rainbow": [(1.00, 0.18, 0.33), (1.00, 0.52, 0.08), (1.00, 0.82, 0.08), (0.10, 0.78, 0.45), (0.12, 0.52, 1.00)],
        "candy": [(1.0, 0.30, 0.60), (1.0, 0.55, 0.25), (0.45, 0.88, 0.55), (0.30, 0.65, 1.0), (0.70, 0.40, 1.0)],
        "neon": [(1.0, 0.10, 0.55), (0.10, 1.0, 0.55), (1.0, 0.85, 0.0), (0.0, 0.75, 1.0), (0.75, 0.20, 1.0)]}
COLS = PALS[PAL][-N:]
if SHAPES[-1] == "heart":
    COLS[-1] = (1.0, 0.16, 0.42)            # the heart is always pink-red

RB = 0.42                    # ball radius
VOL = 4.0 / 3.0 * math.pi * RB ** 3
MINR = 0.465                 # the ball must fit inside every cavity (min centre -> wall distance)
BT = 0.22                    # belt top
MT = BT + 0.46               # mould top
MW = 2.45                    # mould block width
DX = 2.9                     # spacing between moulds on the belt
SEG = 120                    # sphere segments: 3 deg steps hit every star / triangle / square corner


# ---------------- shape outlines (star-shaped polygons around the origin) ----------------
def outline(kind):
    if kind == "circle":
        return [(math.cos(a), math.sin(a)) for a in [2 * math.pi * i / 240 for i in range(240)]]
    if kind == "square":
        return [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    if kind == "triangle":
        return [(math.cos(math.radians(90 + 120 * i)), math.sin(math.radians(90 + 120 * i))) for i in range(3)]
    if kind == "star":
        pts = []
        for i in range(10):
            r = 1.0 if i % 2 == 0 else 0.5
            a = math.radians(90 + 36 * i)
            pts.append((r * math.cos(a), r * math.sin(a)))
        return pts
    # heart (classic parametric curve), centred so that it is star-shaped around the origin
    pts = []
    for i in range(400):
        t = 2 * math.pi * i / 400
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 16.0, (y + 3.5) / 16.0))
    return pts


def ray_r(poly, th):
    """distance from the origin to the polygon boundary along angle th (nearest hit)"""
    dx, dy = math.cos(th), math.sin(th)
    best = None
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        den = dx * ey - dy * ex
        if abs(den) < 1e-12:
            continue
        t = (x1 * ey - y1 * ex) / den
        u = (x1 * dy - y1 * dx) / den
        if t > 1e-9 and -1e-9 <= u <= 1 + 1e-9:
            best = t if best is None else min(best, t)
    return best


def seg_dist(poly):
    m = 1e9
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        L = ex * ex + ey * ey
        t = max(0, min(1, -(x1 * ex + y1 * ey) / L))
        m = min(m, math.hypot(x1 + t * ex, y1 + t * ey))
    return m


def poly_area(poly):
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                         for i in range(len(poly))))


SH = []
for kind in SHAPES:
    p = outline(kind)
    s = MINR / seg_dist(p)                        # just big enough for the ball
    A = poly_area(p) * s * s
    h = VOL / A
    if h > 0.36:                                  # too deep: widen
        s *= math.sqrt(h / 0.36)
    p = [(x * s, y * s) for x, y in p]
    if sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) < 0:
        p = p[::-1]                               # counter-clockwise, or the boolean cutter is inside-out (heart)
    A = poly_area(p)
    h = VOL / A
    ext = max(max(abs(x), abs(y)) for x, y in p)
    SH.append({"kind": kind, "poly": p, "h": h, "ext": ext})
    print("shape", kind, "area", round(A, 3), "depth", round(h, 3), "ext", round(ext, 3), flush=True)

# ---------------- timing ----------------
LEAD = 6
ZUP = MT + 1.75              # plate bottom when the press is up
arr, contact, flush, up = [], [], [], []
f = LEAD + 2                 # the first mould is already nearly under the press
for k in range(N):
    u = k / max(N - 1, 1)
    move = int(round(16 - 5 * u))       # belt move
    down = int(round(9 - 3 * u))         # plate travel to contact
    sq = int(round(14 - 4 * u))          # squash
    hold = 4
    lift = int(round(10 - 3 * u))
    a = f + move if k > 0 else f
    arr.append(a)
    c = a + down
    contact.append(c)
    fl = c + sq
    flush.append(fl)
    up.append(fl + hold + lift)
    f = fl + hold + 3                    # the belt starts moving while the plate lifts
END = flush[-1]
nframes = up[-1] + 46
scn = reset(nframes, seed)
random.seed(seed + 1)

# belt position per frame (x offset of the moulds): mould k under the press at arrival
belt = {}
moves = []
for k in range(1, N):
    m0 = flush[k - 1] + 4 + 3
    moves.append((m0, arr[k], (k - 1) * DX, k * DX))


def belt_x(fr):
    x = 0.0
    for (m0, m1, x0, x1) in moves:
        if fr >= m1:
            x = x1
        elif fr > m0:
            t = (fr - m0) / (m1 - m0)
            x = x0 + (x1 - x0) * (t * t * (3 - 2 * t))
            return x
    return x


# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.0, lights=False)
area("key", (-4.0, -5.0, 7.0), 1300, 4.5, tgt=(0, 0, MT))
area("rim", (4.5, 2.5, 6.0), 700, 4.0, tgt=(0, 0, MT + 0.5))
area("fill", (3.0, -7.0, 2.5), 420, 6.0, tgt=(0, 0, MT))
area("top", (0.3, -1.2, MT + 5.0), 380, 3.0, tgt=(0, 0, MT))

# conveyor: dark bed + moving slats + chrome rollers at the ends
bed = box("bed", 40, 2.7, BT - 0.04, loc=(0, 0, (BT - 0.04) / 2))
bevel(bed, 0.03, 2)
set_mat(bed, plastic("bed", (0.10, 0.10, 0.13), rough=0.5, coat=0.2))
side_m = metal("side", (0.80, 0.82, 0.86), rough=0.25)
for sy in (-1.42, 1.42):
    rail = box("rail", 40, 0.12, 0.16, loc=(0, sy, BT - 0.02))
    bevel(rail, 0.02, 2)
    set_mat(rail, side_m)
beltE = link(bpy.data.objects.new("belt", None))
slat_m = plastic("slat", (0.16, 0.16, 0.20), rough=0.45, coat=0.3)
SL = 0.36
nsl = int((N * DX + 24) / SL)
for i in range(nsl):
    x = -12 + i * SL
    sl = box(f"slat{i}", SL - 0.05, 2.6, 0.04, loc=(x, 0, BT - 0.02))
    set_mat(sl, slat_m)
    sl.parent = beltE

# press: big column behind, overhead arm, chrome cylinder + square plate
frame_m = plastic("frame", (0.10, 0.12, 0.22), rough=0.3, coat=0.6)
stripe_m = plastic("stripe", (1.0, 0.78, 0.05), rough=0.3, coat=0.6)
col = box("column", 1.1, 0.9, 5.2, loc=(0, 2.1, 2.6)); bevel(col, 0.05, 3); set_mat(col, frame_m)
arm = box("arm", 1.3, 3.0, 0.75, loc=(0, 0.9, MT + 3.45)); bevel(arm, 0.05, 3); set_mat(arm, frame_m)
band = box("band", 1.32, 3.02, 0.12, loc=(0, 0.9, MT + 3.1)); set_mat(band, stripe_m)
chrome = metal("chrome", (0.92, 0.93, 0.96), rough=0.08)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.38, depth=0.7, location=(0, 0, MT + 2.9))
sleeve = bpy.context.active_object; bevel(sleeve, 0.03, 2); set_mat(sleeve, frame_m)
plate = link(bpy.data.objects.new("plate", None))
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.26, depth=2.6, location=(0, 0, 1.3 + 0.2))
rod = bpy.context.active_object; set_mat(rod, chrome); rod.parent = plate
for p in rod.data.polygons:
    p.use_smooth = True
PW = MW + 0.05
steel = metal("steel", (0.55, 0.57, 0.62), rough=0.32)
pl = box("plateblock", PW, PW, 0.2, loc=(0, 0, 0.1)); bevel(pl, 0.03, 3); set_mat(pl, steel); pl.parent = plate
plb = box("plateband", PW + 0.02, PW + 0.02, 0.06, loc=(0, 0, 0.1)); set_mat(plb, stripe_m); plb.parent = plate

# moulds + balls
mould_m = plastic("mould", (0.96, 0.96, 0.98), rough=0.25, coat=0.6)
moulds, balls, bmats = [], [], []
for k, S in enumerate(SH):
    poly, h = S["poly"], S["h"]
    blk = box(f"mould{k}", MW, MW, MT - BT, loc=(0, 0, 0))
    for v in blk.data.vertices:
        v.co.z += (MT - BT) / 2 + BT
    bevel(blk, 0.04, 3); apply_mods(blk)

    def build_cut(bm, poly=poly, h=h):
        lo = [bm.verts.new((x, y, MT - h)) for x, y in poly]
        hi = [bm.verts.new((x, y, MT + 0.3)) for x, y in poly]
        bm.faces.new(lo[::-1]); bm.faces.new(hi)
        n = len(poly)
        for i in range(n):
            bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    cut = mesh_from_bm(f"cut{k}", build_cut)
    boolean(blk, cut)
    set_mat(blk, mould_m)
    smooth(blk, 30)
    blk.parent = beltE
    blk.location = (k * DX, 0, 0)
    moulds.append(blk)

    # ball mesh with shape keys: Basis (sphere) -> Mid (squashed, bulging) -> Flat (fills the cavity exactly)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=SEG, v_segments=60, radius=RB)
    bm.to_mesh(me := bpy.data.meshes.new(f"ball{k}"))
    bm.free()
    ob = link(bpy.data.objects.new(f"ball{k}", me))
    for p in me.polygons:
        p.use_smooth = True
    floor = MT - h
    base = []
    for v in me.vertices:
        n = v.co.normalized()
        base.append((n.x, n.y, n.z))
        v.co = Vector((v.co.x, v.co.y, v.co.z + RB))
    ob.shape_key_add(name="Basis")
    kmid = ob.shape_key_add(name="Mid", from_mix=False)
    kflat = ob.shape_key_add(name="Flat", from_mix=False)
    PHI0 = math.radians(58)
    ZM = 0.5 * (2 * RB + h) + 0.04
    cz = ZM / (2 * RB)
    for i, (nx, ny, nz) in enumerate(base):
        th = math.atan2(ny, nx)
        Rt = ray_r(poly, th) * 0.993
        phi = math.acos(max(-1, min(1, nz)))
        rho = math.sqrt(nx * nx + ny * ny)
        # mid: ellipsoid squashed to ZM (volume kept), radial clamped inside the cavity
        rm = min(RB * rho / math.sqrt(cz), Rt)
        zm = cz * (RB + RB * nz)
        kmid.data[i].co = Vector((rm * math.cos(th), rm * math.sin(th), zm))
        # flat: prism of the cavity, top flush with the mould top
        if phi < PHI0:
            rf, zf = Rt * phi / PHI0, h - 0.004
        elif phi > math.pi - PHI0:
            rf, zf = Rt * (math.pi - phi) / PHI0, 0.004
        else:
            rf = Rt
            zf = 0.004 + (h - 0.008) * (1 - (phi - PHI0) / (math.pi - 2 * PHI0))
        kflat.data[i].co = Vector((rf * math.cos(th), rf * math.sin(th), zf))
    m = plastic(f"ballm{k}", COLS[k], rough=0.16, coat=0.9)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = (*[0.3 + 0.7 * x for x in srgb_to_lin(COLS[k])], 1)
    set_mat(ob, m)
    ob.parent = beltE
    ob.location = (k * DX, 0, floor)
    balls.append(ob); bmats.append(m)
    S["zm"] = ZM

events = []


def kv(key, fr, val):
    key.value = val
    key.keyframe_insert("value", frame=fr)


# plate + shape keys, keyframed on EVERY frame (lesson 13/12)
plate_z = {}
for fr in range(1, nframes + 1):
    plate_z[fr] = ZUP
for k, S in enumerate(SH):
    h = S["h"]; floor = MT - h
    ztop0 = floor + 2 * RB
    kb = balls[k].data.shape_keys.key_blocks
    km, kf = kb["Mid"], kb["Flat"]
    c, fl = contact[k], flush[k]
    start_down = arr[k] if k == 0 else arr[k] - 2
    for fr in range(1, nframes + 1):
        if fr <= c:
            k1, k2 = 0.0, 0.0
        elif fr >= fl:
            k1, k2 = 0.0, 1.0
        else:
            t = (fr - c) / (fl - c)
            t = 1 - (1 - t) ** 2.2                   # fast squash, slows as it fills the corners
            if t < 0.5:
                k1, k2 = t / 0.5, 0.0
            else:
                k1, k2 = 1 - (t - 0.5) / 0.5, (t - 0.5) / 0.5
        kv(km, fr, k1); kv(kf, fr, k2)
        # plate rides on the pole of the ball while squashing
        pole = floor + (2 * RB) * (1 - k1 - k2) + S["zm"] * k1 + h * k2
        if start_down <= fr <= c:
            t = (fr - start_down) / max(1, c - start_down)
            plate_z[fr] = ZUP + (ztop0 - ZUP) * t * t      # accelerating slam
        elif c < fr <= fl + 4:
            plate_z[fr] = min(pole, ztop0) if fr <= fl else MT
        elif fl + 4 < fr <= up[k]:
            t = (fr - fl - 4) / max(1, up[k] - fl - 4)
            plate_z[fr] = MT + (ZUP - MT) * (t * t * (3 - 2 * t))
    for kb_ in (km, kf):
        pass
    # sounds + flash
    events.append([max(1, start_down), "whoosh_short", 0.25])
    events.append([c, "thock", 0.8, 0, 0.0])
    events.append([c, "squish", 0.9, 0, 0.0])
    events.append([c + 2, "crunch", 0.35, 0, 0.0])
    events.append([fl, "clack", 0.7, 0, 0.0])
    events.append([fl, "pluck", 0.75, int(round(k * 9 / max(N - 1, 1))), 0.0])
    if k < N - 1:
        events.append([fl + 1, "bloop", 0.35, k, 0.0])
    es = bmats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((1, 0.0), (fl + up[k] - fl - 1, 0.0), (up[k] + 1, 1.1), (up[k] + 9, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
for k in range(N - 1):
    m0, m1 = moves[k][0], moves[k][1]
    events.append([m1, "click", 0.35, 2, 0.0])

for fr in range(1, nframes + 1):
    key_loc(plate, fr, (0, 0, plate_z[fr]))
    key_loc(beltE, fr, (-belt_x(fr), 0, 0))
for ob in [plate, beltE] + balls:
    set_interp(ob, "LINEAR")
for ob in balls:
    sk = ob.data.shape_keys
    if sk and sk.animation_data and sk.animation_data.action:
        set_interp(sk, "LINEAR")

# finale: the heart is revealed -> gold flash, chord + sparkle; then every filled shape on screen glows again
FIN = up[-1]
events.append([FIN + 1, "ding", 0.6])
events.append([FIN + 2, "chord", 1.0])
events.append([FIN + 4, "sparkle", 0.9])
es = bmats[-1].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for ff, v in ((FIN + 12, 0.0), (FIN + 16, 0.8), (FIN + 30, 0.0)):
    es.default_value = v; es.keyframe_insert("default_value", frame=ff)
for k in range(N - 1):
    es = bmats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((FIN + 10 + 2 * (N - 1 - k), 0.0), (FIN + 14 + 2 * (N - 1 - k), 0.8), (FIN + 28, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)

# ---------------- cameras ----------------
c1 = contact[1] - 6
c2 = up[2] - 8 if N > 3 else up[1]
c3 = arr[-1] - 2
shots = [(1, (2.6, -6.4, 4.1), (0.5, 0, MT + 0.75), 36),
         (c1, (1.7, -5.4, MT + 0.55), (0.0, 0, MT + 0.45), 36),
         (c2, (0.5, -3.6, MT + 4.0), (-0.3, 0, MT), 30),
         (c3, (1.3, -5.6, MT + 3.4), (0.0, 0, MT + 0.4), 34)]
multi_camera(shots, push=1.05)
for sh in shots[1:]:
    events.append([sh[0], "whoosh_short", 0.15])
scn.render.use_motion_blur = False
caption = random.choice(["Will it fill the mould PERFECTLY?", "Perfect fit every time?", "Wait for the heart..."])
print("press N", N, PAL, BG, "contact", contact, "flush", flush, "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "press", "n": N, "pal": PAL, "bg": BG, "shapes": SHAPES, "caption": caption, "root": 261.63})
