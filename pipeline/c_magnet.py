"""Concept "magnet" (11/12, never done on the channel): magnetic balls scattered on the floor twitch, leap one by one
and SNAP into a perfect shape (square pyramid / tetrahedron / standing heart), faster and faster. Every snap = metal
click + the next note of a rising scale + a flash; every finished layer = bloop; the last ball = chord, the whole
shape lights up bottom -> top. Multi-angle (wide, low close-up, high 3/4, wide).
python3 c_magnet.py <out_dir> [seed] [res] [samples]   env: SHAPE=pyramid|tetra|heart  PAL=rainbow|chrome|candy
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
SHAPE = os.environ.get("SHAPE", random.choice(["pyramid", "tetra", "heart"]))
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "chrome", "candy"]))
BG = os.environ.get("BG", random.choice(["violet", "electric", "bubblegum", "aqua", "coral"]))
R = 0.12
D = 2 * R

# ---------------- target positions (bottom -> top) ----------------
T = []          # (x, y, z, layer)
if SHAPE == "pyramid":
    L = 5
    for k in range(L):
        m = L - k
        for i in range(m):
            for j in range(m):
                T.append(((i - (m - 1) / 2) * D, (j - (m - 1) / 2) * D, R + k * D / math.sqrt(2), k))
elif SHAPE == "tetra":
    L = 6
    s3 = math.sqrt(3)
    for k in range(L):
        m = L - k
        ox, oy = k * D / 2, k * D * s3 / 6
        for j in range(m):
            for i in range(m - j):
                T.append((ox + (i + j / 2) * D, oy + j * s3 / 2 * D, R + k * D * math.sqrt(2 / 3), k))
    cx = sum(t[0] for t in T if t[3] == 0) / sum(1 for t in T if t[3] == 0)
    cy = sum(t[1] for t in T if t[3] == 0) / sum(1 for t in T if t[3] == 0)
    T = [(x - cx, y - cy, z, k) for x, y, z, k in T]
else:  # standing heart (one layer of balls in the x-z plane, facing the camera), hex packing
    W = 0.95
    rows = []
    zz = 0.0; row = 0
    while zz < 2.2:
        off = (D / 2) if row % 2 else 0.0
        xs = [off + i * D for i in range(-12, 13)]
        for x in xs:
            u, v = x / W, (zz - 1.25 * W) / W * 1.0 + 0.0
            # classic implicit heart (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0, y up, tip at y ~ -1
            yy = (zz / W) - 1.05
            if (u * u + yy * yy - 1) ** 3 - u * u * yy ** 3 <= 0:
                T.append((x, 0.0, R + zz, row))
        zz += D * math.sqrt(3) / 2; row += 1
    zmin = min(t[2] for t in T)
    T = [(x, y, z - zmin + R, k) for x, y, z, k in T]
    L = max(t[3] for t in T) + 1
T.sort(key=lambda t: (t[3], math.atan2(t[1], t[0])))
N = len(T)
TOP = max(t[2] for t in T)

# ---------------- timing: launches faster and faster ----------------
LEAD = 8
launch = []
f = LEAD + 4.0
for k in range(N):
    launch.append(int(round(f)))
    u = k / max(N - 1, 1)
    f += 7.5 - 5.2 * u ** 0.7          # 7.5 frames between the first ones -> ~2.3 at the end
FLY = [int(round(11 - 3 * (k / max(N - 1, 1)))) for k in range(N)]
land = [launch[k] + FLY[k] for k in range(N)]
END = land[-1]
nframes = END + 62
scn = reset(nframes, seed)
random.seed(seed + 1)

# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.2, lights=False)
ZC = TOP * 0.45
area("key", (-4.5, -5.5, 6.5), 1300, 4.5, tgt=(0, 0, ZC))
area("rim", (4.5, 2.0, 5.5), 750, 4.0, tgt=(0, 0, ZC))
area("fill", (3.0, -7.0, 2.2), 380, 6.0, tgt=(0, 0, ZC))
# a dark glossy round base plate where the shape is built
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.95 if SHAPE != "heart" else 0.75, depth=0.04, location=(0, 0, -0.019))
plate = bpy.context.active_object; plate.name = "plate"; bevel(plate, 0.008, 2)
for p in plate.data.polygons:
    p.use_smooth = True
set_mat(plate, plastic("plate", (0.04, 0.04, 0.06), rough=0.2, coat=0.8))


def ball_mat(k, layer):
    if PAL == "chrome":
        c = [(0.92, 0.93, 0.95), (1.0, 0.74, 0.32), (0.95, 0.55, 0.45)][layer % 3]
        m = metal(f"b{k}", c, rough=0.12)
        ec = c
    elif PAL == "candy":
        c = random.choice(RAINBOW)
        m = plastic(f"b{k}", c, rough=0.15, coat=0.9); ec = srgb_to_lin(c)
    else:
        c = RAINBOW[int(layer * len(RAINBOW) / max(L, 1)) % len(RAINBOW)]
        m = plastic(f"b{k}", c, rough=0.14, coat=0.9); ec = srgb_to_lin(c)
    b = m.node_tree.nodes["Principled BSDF"]
    # flash tinted with the ball's own colour (white emission washed the balls out to white)
    b.inputs["Emission Color"].default_value = (*[0.25 + 0.75 * x for x in ec], 1)
    return m


# start positions: scattered on the floor around the plate, not overlapping (front-heavy so they are in frame)
starts = []
tries = 0
while len(starts) < N and tries < 20000:
    tries += 1
    a = random.uniform(-math.pi, math.pi)
    rr = random.uniform(1.15, 2.1)
    x, y = rr * math.cos(a) * 0.62, rr * math.sin(a) - 0.25
    if math.hypot(x, y + 0.25) < 1.08:
        continue
    if all(math.hypot(x - sx, y - sy) > D * 1.15 for sx, sy in starts):
        starts.append((x, y))
# farthest-first: the balls nearest to their slot fly last (short hops at full speed)
random.shuffle(starts)

bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=R)
proto = bpy.context.active_object
for p in proto.data.polygons:
    p.use_smooth = True
proto_mesh = proto.data
bpy.data.objects.remove(proto)

events = []
mats = []
for k, (tx, ty, tz, layer) in enumerate(T):
    sx, sy = starts[k] if k < len(starts) else (random.uniform(-0.6, 0.6), -1.9)
    ob = link(bpy.data.objects.new(f"ball{k}", proto_mesh.copy()))
    m = ball_mat(k, layer); set_mat(ob, m); mats.append(m)
    f0, f1 = launch[k], land[k]
    p0 = Vector((sx, sy, R)); p1 = Vector((tx, ty, tz))
    key_loc(ob, 1, p0)
    # anticipation: the ball twitches towards its slot for a few frames (it "feels" the magnet)
    dirv = (p1 - p0); dirv.z = 0
    dirv = dirv.normalized() if dirv.length > 1e-6 else Vector((0, 1, 0))
    key_loc(ob, max(2, f0 - 5), p0)
    key_loc(ob, f0 - 3, p0 + dirv * 0.025)
    key_loc(ob, f0 - 2, p0 - dirv * 0.012)
    key_loc(ob, f0 - 1, p0 + dirv * 0.03)
    # flight: accelerating (magnet pull) parabolic hop
    h = 0.35 + 0.25 * random.random() + max(0.0, tz - R) * 0.4
    n = f1 - f0
    for i in range(n + 1):
        t = i / n
        s = t ** 1.45
        p = p0.lerp(p1, s)
        p.z += h * 4 * s * (1 - s)
        key_loc(ob, f0 + i, p)
    # snap: tiny recoil and settle
    key_loc(ob, f1 + 1, p1 + Vector((0, 0, 0.012)))
    key_loc(ob, f1 + 2, p1)
    set_interp(ob, "LINEAR")
    # spin while flying
    ob.rotation_euler = (0, 0, 0); ob.keyframe_insert("rotation_euler", frame=f0)
    ob.rotation_euler = (random.uniform(4, 9), random.uniform(-3, 3), 0); ob.keyframe_insert("rotation_euler", frame=f1)
    # flash on snap
    es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((f1 - 1, 0.0), (f1 + 1, 0.9), (f1 + 7, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
    pan = max(-0.8, min(0.8, tx * 1.2))
    events.append([f1, "clink", 0.55 + 0.25 * (k / N), 0, pan])
    events.append([f1, "thock", 0.28, 0, pan])
    events.append([f1, "pluck", 0.5 + 0.3 * (k / N), int(round(k * 13 / max(N - 1, 1))), pan])
    last_in_layer = k == N - 1 or T[k + 1][3] != layer
    if last_in_layer and k != N - 1 and (SHAPE != "heart" or layer % 3 == 2):
        events.append([f1 + 1, "bloop", 0.45, layer])

# finale: everything lights up bottom -> top, chord + sparkle
order = sorted(range(N), key=lambda k: T[k][2])
for rank, k in enumerate(order):
    f = END + 5 + int(14 * rank / N)
    es = mats[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for ff, v in ((f - 1, 0.0), (f + 2, 0.8), (f + 14, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=ff)
events.append([END + 3, "chord", 1.0])
events.append([END + 5, "sparkle", 0.9])

# ---------------- cameras ----------------
tgt = (0, -0.1, ZC)
shots = [(1, (-3.2, -6.6, 2.6), (0, -0.35, ZC * 0.5), 52),
         (launch[int(N * 0.33)] - 2, (2.0, -2.9, 0.45), (0, 0, ZC * 0.9), 45),
         (launch[int(N * 0.68)] - 2, (-1.9, -3.2, 3.6), (0, 0, ZC * 0.7), 54),
         (END - 14, (0.0, -4.3, 1.45), (0, 0, ZC + 0.1), 52)]
if SHAPE == "heart":
    shots = [(1, (-2.4, -6.8, 2.3), (0, -0.3, ZC * 0.7), 46),
             (launch[int(N * 0.33)] - 2, (1.6, -3.3, 0.6), (0, 0, ZC * 0.9), 33),   # 11/12: wider, 45/48 cropped the heart
             (launch[int(N * 0.68)] - 2, (-1.4, -3.6, 2.8), (0, 0, ZC), 37),
             (END - 14, (0.0, -4.6, 1.1), (0, 0, ZC + 0.05), 48)]
multi_camera(shots, push=1.05)
for s in shots[1:]:
    events.append([s[0], "whoosh_short", 0.2])
events = [[e[0], e[1], e[2]] + (list(e[3:]) if len(e) > 3 else []) for e in events]
scn.render.use_motion_blur = False
caption = random.choice(["Will the last one fit?", f"{N} magnets, one shape", "Wait for the last one"])
print("magnet", SHAPE, PAL, BG, "balls", N, "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "magnet", "shape": SHAPE, "pal": PAL, "bg": BG, "n": N, "caption": caption, "root": 261.63})
