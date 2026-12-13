"""Concept "lock" (13/12, never done on the channel): a giant CLEAR acrylic padlock (practice lock) with 5 candy pin
stacks visible inside. A wrong key slides in from below: the pins bob up and down (click on every peak), but they stop
at the wrong heights -> the misaligned pins flash red, the plug rattles, buzz, the key pulls out. Then the gold key:
every pin lands EXACTLY on the shear line, the pins light up one by one (rising notes), the key TURNS, the shackle
springs open (chord + sparkle). The "only ONE fits" recipe of the channel's winners (fit / holewall).
python3 c_lock.py <out_dir> [seed] [res] [samples]   env: KEY=gold|rainbow|chrome  WRONG=1|2 (wrong keys before)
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
KEY = os.environ.get("KEY", random.choice(["gold", "gold", "rainbow", "chrome"]))
NWRONG = int(os.environ.get("WRONG", random.choice([1, 1, 2])))
BG = os.environ.get("BG", random.choice(["violet", "electric", "violet", "electric", "coral"]))

# ---------------- lock geometry ("built" frame: plug axis = x, pins along +z, key enters from +x) ----------------
# the whole mechanism is parented to a root rotated +90 deg about y: built +x -> world -z (key comes from BELOW),
# built +z -> world +x (pins point to the right).  World: plug axis vertical at x = 0.
NP = 5
RP = 0.36                 # plug radius = shear line
U0, DU = 0.20, 0.27       # first cut / spacing along the blade (from the tip)
BL = U0 + (NP - 1) * DU + 0.22   # blade length tip -> shoulder
TIP_FULL = -1.06          # built x of the key tip when fully inserted
XP = [TIP_FULL + U0 + i * DU for i in range(NP)]   # built x of the pin stacks
ZFLOOR = -0.10            # key pins rest here with no key
LD = 0.26                 # driver pin length
ZTOP = 1.10               # top of the pin chambers (springs end here)
RPIN = 0.062
Z0 = 3.6                 # the padlock hangs high above the floor (the key comes from below)


def cuts_right():
    return [random.choice([-0.08, -0.02, 0.04, 0.10, 0.16]) for _ in range(NP)]


def cuts_wrong(right):
    while True:
        c = [random.choice([-0.08, -0.02, 0.04, 0.10, 0.16]) for _ in range(NP)]
        if sum(1 for a, b in zip(c, right) if abs(a - b) > 0.05) >= 3:
            return c


C_OK = cuts_right()
LK = [RP - c for c in C_OK]       # key-pin lengths: with the right key their tops sit exactly on the shear line


def profile(c):
    """bitting polyline [(u, z)] from the tip (u = 0) to the shoulder (u = BL)."""
    pts = [(0.0, -0.19)]
    for i in range(NP):
        u = U0 + i * DU
        pts += [(u - 0.035, c[i]), (u + 0.035, c[i])]
        if i < NP - 1:
            pts.append((u + DU / 2, min(0.22, max(c[i], c[i + 1]) + 0.075)))
    pts += [(BL - 0.06, 0.22), (BL, 0.22)]
    return pts


def bit(pts, u):
    if u < 0 or u > BL:
        return -9.0
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        if u0 <= u <= u1:
            return z0 + (z1 - z0) * (u - u0) / max(u1 - u0, 1e-9)
    return pts[-1][1]


# ---------------- timing ----------------
LEAD = 8
INS = 40                 # frames to slide a key in
TRAVEL = 1.95            # tip starts at TIP_FULL + TRAVEL (just below the keyway)
plan = []                # (key_index, start, ok)
f = LEAD + 2
for w in range(NWRONG):
    plan.append((w, f, False))
    f += INS + 20 + 14 + 4            # in, rattle, out, gap
plan.append((NWRONG, f, True))
F_OK_IN = f + INS + 4                 # right key fully in (eased)
F_GLOW = F_OK_IN + 4                  # pins light up one by one
F_TURN = F_GLOW + NP * 5 + 6
F_POP = F_TURN + 13
END = F_POP
nframes = END + 50
scn = reset(nframes, seed)
random.seed(seed + 1)


def ease_in_out(t):
    return t * t * (3 - 2 * t)


def ease_out(t):
    return 1 - (1 - t) ** 2.2


# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.0, lights=False)
area("key", (-4.5, -5.0, Z0 + 5.5), 1400, 4.5, tgt=(0.4, 0, Z0 + 0.2))
area("rim", (4.5, 2.5, Z0 + 4.5), 800, 4.0, tgt=(0.4, 0, Z0 + 0.2))
area("fill", (2.5, -6.5, Z0 - 1.5), 450, 6.0, tgt=(0.4, 0, Z0 - 0.5))

root = link(bpy.data.objects.new("root", None))
root.rotation_euler = (0, math.radians(90), 0); root.location = (0, 0, Z0)

acr = display_glass("acrylic", tint=(0.93, 0.97, 1.0), gloss=0.75)
acr_plug = display_glass("acrylic_plug", tint=(0.90, 0.97, 1.0), gloss=0.55)


def clear(ob):
    ob.visible_glossy = False; ob.visible_shadow = False


# padlock body: rounded clear acrylic block (world coords)
BX0, BX1, BZ0, BZ1 = -0.62, 1.42, -0.50, 1.30
body = box("body", BX1 - BX0, 0.9, BZ1 - BZ0, loc=((BX0 + BX1) / 2, 0, Z0 + (BZ0 + BZ1) / 2))
bevel(body, 0.14, 4); set_mat(body, acr); clear(body)
for p in body.data.polygons:
    p.use_smooth = True

# plug: clear cylinder along the built x axis
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=RP, depth=TIP_FULL * -1 + 0.47 + 0.06, location=(0, 0, 0))
plug = bpy.context.active_object; plug.name = "plug"
plug.rotation_euler = (0, math.radians(90), 0)
plug.location = ((TIP_FULL - 0.06 + 0.47) / 2, 0, 0)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=False)
bevel(plug, 0.02, 2); set_mat(plug, acr_plug); clear(plug)
for p in plug.data.polygons:
    p.use_smooth = True
plug.parent = root
# a thin coloured ring marks the front face of the plug (keyway end) so the turn reads
bpy.ops.mesh.primitive_torus_add(major_radius=RP, minor_radius=0.018, major_segments=64, minor_segments=8,
                                 location=(0.47, 0, 0), rotation=(0, math.radians(90), 0))
ring = bpy.context.active_object; ring.name = "plugring"
set_mat(ring, metal("ringm", (1.0, 0.72, 0.30), rough=0.2)); ring.parent = plug

# pins
pin_mats, key_pins, drivers, springs = [], [], [], []


def cyl(name, r, h, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=h, location=(0, 0, h / 2))
    ob = bpy.context.active_object; ob.name = name
    bpy.ops.object.transform_apply(location=True)
    bevel(ob, min(0.025, h * 0.2), 2); set_mat(ob, mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


for i in range(NP):
    col = RAINBOW[(i * 2 + random.randint(0, 1)) % len(RAINBOW)]
    m = plastic(f"kp{i}", col, rough=0.18, coat=0.9)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*[0.3 + 0.7 * x for x in srgb_to_lin(col)], 1)
    kp = cyl(f"keypin{i}", RPIN, LK[i], m); kp.parent = plug
    md = metal(f"dp{i}", (0.95, 0.80, 0.42), rough=0.16)
    md.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.08, 0.06, 1)
    dp = cyl(f"driver{i}", RPIN, LD, md); dp.parent = root
    # spring: helix wire (curve with bevel), origin at the chamber top, hanging down (-z built)
    cu = bpy.data.curves.new(f"spr{i}", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); turns, npt = 7, 7 * 16
    sp.points.add(npt)
    for k in range(npt + 1):
        a = 2 * math.pi * turns * k / npt
        sp.points[k].co = (RPIN * 0.85 * math.cos(a), RPIN * 0.85 * math.sin(a), -k / npt, 1)
    cu.bevel_depth = 0.011; cu.bevel_resolution = 2
    so = link(bpy.data.objects.new(f"spring{i}", cu)); so.parent = root
    so.data.materials.append(metal(f"sm{i}", (0.85, 0.87, 0.9), rough=0.2))
    key_pins.append(kp); drivers.append(dp); springs.append(so); pin_mats.append((m, md))


# keys
def make_key(name, cuts, mat):
    pts = profile(cuts)

    def b(bm):
        top = [(u, z) for u, z in pts]
        poly = [(0.0, -0.19), (0.08, -0.27), (BL, -0.27)] + [(u, z) for u, z in reversed(top)]
        # dedupe consecutive
        clean = []
        for q in poly:
            if not clean or abs(q[0] - clean[-1][0]) + abs(q[1] - clean[-1][1]) > 1e-6:
                clean.append(q)
        if abs(clean[0][0] - clean[-1][0]) + abs(clean[0][1] - clean[-1][1]) < 1e-6:
            clean.pop()
        vs = [bm.verts.new((u, -0.035, z)) for u, z in clean]
        f0 = bm.faces.new(vs)
        r = bmesh.ops.extrude_face_region(bm, geom=[f0])
        for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
            v.co.y += 0.07
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    blade = mesh_from_bm(name + "_blade", b)
    # shoulder + bow (ring) at u = BL .. BL + 0.75
    sh = box(name + "_sh", 0.12, 0.09, 0.62, loc=(BL + 0.06, 0, -0.02))
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.40, depth=0.11, location=(BL + 0.50, 0, -0.02),
                                        rotation=(math.radians(90), 0, 0))
    bow = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.13, depth=0.4, location=(BL + 0.66, 0, -0.02),
                                        rotation=(math.radians(90), 0, 0))
    boolean(bow, bpy.context.active_object)
    for ob in (sh, bow):
        ob.select_set(True)
    blade.select_set(True)
    bpy.context.view_layer.objects.active = blade
    bpy.ops.object.join()
    k = bpy.context.active_object; k.name = name
    bevel(k, 0.012, 2); set_mat(k, mat)
    smooth(k, 40)
    k.parent = plug
    return k, pts


def key_mat(kind, i):
    if kind == "gold":
        return metal(f"km{i}", (1.0, 0.74, 0.28), rough=0.26)
    if kind == "chrome":
        return metal(f"km{i}", (0.93, 0.94, 0.96), rough=0.22)
    if kind == "red":
        return metal(f"km{i}", (0.85, 0.12, 0.16), rough=0.3)
    if kind == "blue":
        return metal(f"km{i}", (0.15, 0.35, 0.95), rough=0.3)
    # rainbow anodised: gradient along the key
    m = bpy.data.materials.new(f"km{i}"); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; bsdf = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); sx = n.new("ShaderNodeSeparateXYZ"); mt = n.new("ShaderNodeMapRange")
    mt.inputs["From Min"].default_value = 0.0; mt.inputs["From Max"].default_value = BL + 0.9
    l.new(tc.outputs["Object"], sx.inputs[0]); l.new(sx.outputs["X"], mt.inputs["Value"])
    rp = n.new("ShaderNodeValToRGB"); els = rp.color_ramp.elements
    cols = [RAINBOW[j] for j in (0, 2, 4, 6, 8)]
    els[0].position, els[0].color = 0.0, (*srgb_to_lin(cols[0]), 1)
    els[1].position, els[1].color = 1.0, (*srgb_to_lin(cols[-1]), 1)
    for j, c in enumerate(cols[1:-1]):
        e = els.new((j + 1) / 4); e.color = (*srgb_to_lin(c), 1)
    l.new(mt.outputs["Result"], rp.inputs["Fac"]); l.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 1.0; bsdf.inputs["Roughness"].default_value = 0.28
    return m


wrong_kinds = random.sample(["red", "blue", "chrome"] if KEY != "chrome" else ["red", "blue"], NWRONG)
keys = []
for w in range(NWRONG):
    keys.append(make_key(f"wkey{w}", cuts_wrong(C_OK), key_mat(wrong_kinds[w], w)))
keys.append(make_key("okey", C_OK, key_mat(KEY, 9)))

# ---------------- animation ----------------
OUT_X = TIP_FULL + TRAVEL + 3.5         # parked far below the frame
tipx = {k: [OUT_X] * (nframes + 2) for k in range(len(keys))}
for k, f0, ok in plan:
    for f in range(nframes + 2):
        if f < f0:
            x = OUT_X if f < f0 - 1 else TIP_FULL + TRAVEL + 0.7
        elif f <= f0 + INS + (4 if ok else 0):
            t = (f - f0) / (INS + (4 if ok else 0))
            x = TIP_FULL + TRAVEL * (1 - (ease_out(t) if ok else ease_in_out(t)))
        elif ok:
            x = TIP_FULL
        else:
            fo = f0 + INS + 20
            if f <= fo:
                x = TIP_FULL
            elif f < fo + 14:          # (13/12: parked one frame earlier, it overlapped the next key -> black blade)
                t = (f - fo) / 14
                x = TIP_FULL + (TRAVEL + 1.4) * t * t
            else:
                x = OUT_X
        tipx[k][f] = x
    # the key slides up from below the frame: start a bit lower than the keyway
for k, f0, ok in plan:
    pre = 12 if k == 0 else 3          # later keys: only once the previous key has left the frame
    for f in range(max(1, f0 - pre), f0 + 1):
        t = (f - (f0 - pre)) / pre
        tipx[k][f] = TIP_FULL + TRAVEL + 0.7 * (1 - ease_out(t))
for k, (ko, pts) in enumerate(keys):
    # 13/12: a key on EVERY frame (sparse keys made the parked keys drift into view and overlap -> black blades)
    for f in range(1, nframes + 1):
        ko.location = (tipx[k][f], 0, 0); ko.keyframe_insert("location", frame=f)
    set_interp(ko, "CONSTANT")

events = []
zb = [[ZFLOOR] * (nframes + 2) for _ in range(NP)]
for f in range(1, nframes + 1):
    for i in range(NP):
        z = ZFLOOR
        for k, (ko, pts) in enumerate(keys):
            u = XP[i] - tipx[k][f]
            z = max(z, bit(pts, u))
        zb[i][f] = z
for i in range(NP):
    for f in range(1, nframes + 1):
        key_pins[i].location = (XP[i], 0, zb[i][f]); key_pins[i].keyframe_insert("location", frame=f)
        dz = zb[i][f] + LK[i]
        drivers[i].location = (XP[i], 0, dz); drivers[i].keyframe_insert("location", frame=f)
        top = dz + LD
        springs[i].location = (XP[i], 0, ZTOP); springs[i].scale = (1, 1, max(0.05, ZTOP - top))
        springs[i].keyframe_insert("location", frame=f); springs[i].keyframe_insert("scale", frame=f)
    for ob in (key_pins[i], drivers[i], springs[i]):
        set_interp(ob, "LINEAR")
    # click on every peak (the pin drops off a ridge of the blade)
    lastf = -9
    for f in range(2, nframes):
        a, b, c = zb[i][f - 1], zb[i][f], zb[i][f + 1]
        if b > a + 1e-4 and b >= c and b - min(a, c) > 1e-4 and f - lastf > 2:
            events.append([f, "click", 0.32 + 0.08 * random.random(), 0, 0.5 * (i / (NP - 1)) - 0.25])
            lastf = f
        if a > ZFLOOR + 0.01 and abs(b - ZFLOOR) < 1e-4 and f - lastf > 2:     # snaps back down when a key leaves
            events.append([f, "click", 0.25, 0]); lastf = f


def key_emit(m, frames_vals):
    es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in frames_vals:
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)


# wrong keys: misaligned stacks flash red, the plug rattles (tiny turn left/right), buzz
for k, f0, ok in plan:
    events.append([max(1, f0 - 10), "whoosh_short", 0.18])
    if ok:
        continue
    fr = f0 + INS + 2
    cuts = [None] * NP
    for i in range(NP):
        u = XP[i] - TIP_FULL
        if abs(bit(keys[k][1], u) - C_OK[i]) > 0.03:
            m, md = pin_mats[i]
            red = (1.0, 0.06, 0.05, 1)
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = red
            key_emit(m, [(fr - 1, 0.0), (fr + 1, 1.2), (fr + 16, 1.2), (fr + 20, 0.0)])
            key_emit(md, [(fr - 1, 0.0), (fr + 1, 1.0), (fr + 16, 1.0), (fr + 20, 0.0)])
    for ff, a in ((fr, 0), (fr + 3, 7), (fr + 6, -4), (fr + 9, 6), (fr + 12, -3), (fr + 15, 0)):
        plug.rotation_euler = (math.radians(a), 0, 0); plug.keyframe_insert("rotation_euler", frame=ff)
    events += [[fr + 3, "clack", 0.6, 0], [fr + 9, "clack", 0.55, 0], [fr + 1, "thud", 0.7, 0], [fr + 10, "thud", 0.5, 0]]

# the pin colours turn back to their own glow colour for the right key
for i in range(NP):
    m, md = pin_mats[i]
    col = m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    if NWRONG:
        last_wrong_end = plan[NWRONG - 1][1] + INS + 26
        col.default_value = (1.0, 0.06, 0.05, 1); col.keyframe_insert("default_value", frame=last_wrong_end)
    base = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]
    col.default_value = (*[0.3 + 0.7 * x for x in base], 1)
    col.keyframe_insert("default_value", frame=(plan[NWRONG - 1][1] + INS + 27) if NWRONG else 1)

# right key: every pin on the shear line -> light up one by one, rising notes
for i in range(NP):
    fg = F_GLOW + i * 5
    m, md = pin_mats[i]
    key_emit(m, [(fg - 1, 0.0), (fg + 1, 1.4), (fg + 8, 0.6), (F_POP + 2, 0.6), (F_POP + 4, 1.6), (F_POP + 22, 0.3)])
    pan = 0.5 * (i / (NP - 1)) - 0.25
    events += [[fg, "clink", 0.55 + 0.05 * i, 0, pan], [fg, "pluck", 0.6 + 0.05 * i, 2 * i + 3, pan]]
okey = keys[-1][0]
# turn: plug + key + key pins rotate a quarter turn (visible: the key bow goes edge-on)
plug.rotation_euler = (0, 0, 0); plug.keyframe_insert("rotation_euler", frame=F_TURN)
plug.rotation_euler = (math.radians(-95), 0, 0); plug.keyframe_insert("rotation_euler", frame=F_TURN + 9)
plug.rotation_euler = (math.radians(-90), 0, 0); plug.keyframe_insert("rotation_euler", frame=F_TURN + 12)
set_interp(plug, "BEZIER")
events += [[F_TURN + 1, "whoosh_short", 0.25], [F_TURN + 9, "clack", 0.8, 0], [F_TURN + 10, "thock", 0.6, 0]]

# shackle (world coords): chrome U, the left leg is long (stays in the body), springs up on unlock
SR, SRAD = 0.105, 0.55
SX0, SX1 = 0.4 - SRAD, 0.4 + SRAD
LEG = 0.55
shm = metal("shackle", (0.93, 0.94, 0.96), rough=0.07)


def tube(points, name):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(points) - 1)
    for k, p in enumerate(points):
        sp.points[k].co = (*p, 1)
    cu.bevel_depth = SR; cu.bevel_resolution = 6; cu.use_fill_caps = True
    ob = link(bpy.data.objects.new(name, cu)); ob.data.materials.append(shm)
    return ob


top0 = Z0 + BZ1 + LEG
pts = [(SX0, 0, Z0 + BZ1 - 0.75), (SX0, 0, top0)]
for k in range(1, 40):
    a = math.pi * k / 40
    pts.append((0.4 - SRAD * math.cos(a), 0, top0 + SRAD * math.sin(a)))
pts += [(SX1, 0, top0), (SX1, 0, Z0 + BZ1 - 0.30)]
shackle = tube(pts, "shackle")
POP = 0.42
for ff, dz in ((F_POP, 0.0), (F_POP + 4, POP + 0.08), (F_POP + 7, POP - 0.03), (F_POP + 10, POP)):
    shackle.location = (0, 0, dz); shackle.keyframe_insert("location", frame=ff)
set_interp(shackle, "BEZIER")
events += [[F_POP + 1, "pop", 0.8, 0], [F_POP + 2, "clink", 0.7, 0], [F_POP + 3, "chord", 1.0], [F_POP + 5, "sparkle", 0.9]]

# ---------------- cameras ----------------
ZC = Z0 + 0.15
fo = plan[-1][1]
shots = [(1, (-0.9, -7.6, Z0 + 0.4), (0.38, 0, ZC), 45),
         (fo + 16, (1.9, -3.3, Z0 + 0.9), (0.42, 0, Z0 + 0.18), 42),
         (F_TURN - 6, (-2.4, -5.8, Z0 + 1.9), (0.42, 0, Z0 + 0.55), 42)]
multi_camera(shots, push=1.05)
for s in shots[1:]:
    events.append([s[0], "whoosh_short", 0.15])
scn.render.use_motion_blur = False
scn.cycles.transparent_max_bounces = 16
caption = random.choice(["Only ONE key opens it", "Which key fits?", "Will it open?"])
print("lock", KEY, "wrong", NWRONG, wrong_kinds, BG, "cuts", C_OK, "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "lock", "key": KEY, "wrong": NWRONG, "bg": BG, "pins": NP, "caption": caption})
