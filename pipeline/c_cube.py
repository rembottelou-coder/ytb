"""Concept "cube" (18/12, never done on the channel): 3D TETRIS. Glossy candy tetracubes (the 8 free 3D tetris pieces:
I, O, T, L, S + the 3 twisted "tower" pieces) appear above a CLEAR acrylic cube with gold edges, tumble a quarter turn
into place and drop in, faster and faster, layer after layer, until the cube is filled PERFECTLY - not a single gap.
thock + rising pluck on every landing; then a gold-rimmed glass lid drops on flush (clink + ding), the layers light up
bottom -> top with rising notes, chord + sparkle. Built from the winners' recipe (tetris "zero gaps" + a perfect
ending), in 3D. Random drop-valid tiling (every piece can fall straight down when it arrives).
Multi-angle: 3/4 high wide, low close-up through the glass, top-down (the layers filling like a 2D tetris), front finale.
python3 c_cube.py <out_dir> [seed] [res] [samples]   env: SIZE=3|4  PAL=rainbow|gradient|sunset  BG=
"""
import sys, os, math, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion
from common import *

out = sys.argv[1]
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
res = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
spp = int(sys.argv[4]) if len(sys.argv) > 4 else 10
random.seed(seed)
SIZE = int(os.environ.get("SIZE", 4))
NX = NY = SIZE
NZ = int(os.environ.get("NZ", SIZE))
PAL = os.environ.get("PAL", random.choice(["rainbow", "rainbow", "gradient", "sunset"]))
BG = os.environ.get("BG", random.choice(["violet", "coral", "bubblegum"]))

# ---------------- the 8 free tetracubes, all 24 rotations ----------------
BASEP = {"I": [(0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)], "O": [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)],
         "T": [(0, 0, 0), (1, 0, 0), (2, 0, 0), (1, 1, 0)], "L": [(0, 0, 0), (1, 0, 0), (2, 0, 0), (2, 1, 0)],
         "S": [(0, 0, 0), (1, 0, 0), (1, 1, 0), (2, 1, 0)], "A": [(0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1)],
         "B": [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 0, 1)], "Y": [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]}
ROTS = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        M = [[0] * 3 for _ in range(3)]
        for i in range(3):
            M[i][perm[i]] = sg[i]
        det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
               + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
        if det == 1:
            ROTS.append(M)


def norm(cells):
    m = [min(c[i] for c in cells) for i in range(3)]
    return tuple(sorted((tuple(c[i] - m[i] for i in range(3)) for c in cells), key=lambda c: (c[2], c[1], c[0])))


ORIENTS = []
for k, cells in BASEP.items():
    seen = set()
    for M in ROTS:
        n = norm([tuple(sum(M[i][j] * c[j] for j in range(3)) for i in range(3)) for c in cells])
        if n not in seen:
            seen.add(n); ORIENTS.append((k, n))


def tile(rng):
    """fill NX x NY x NZ in (z, y, x) order; every placement must be droppable straight down right away:
    in each of its columns the piece is contiguous, sits on the floor / a filled cell, nothing filled above it."""
    grid = {}
    pieces = []
    order = [(x, y, z) for z in range(NZ) for y in range(NY) for x in range(NX)]
    budget = [40000]

    def first_empty():
        for c in order:
            if c not in grid:
                return c
        return None

    def droppable(pl):
        cols = {}
        for x, y, z in pl:
            cols.setdefault((x, y), []).append(z)
        for (x, y), zs in cols.items():
            zs.sort()
            if zs[-1] - zs[0] != len(zs) - 1:
                return False
            if zs[0] > 0 and (x, y, zs[0] - 1) not in grid:
                return False
            if any((x, y, zz) in grid for zz in range(zs[-1] + 1, NZ)):
                return False
        return True

    def rec():
        budget[0] -= 1
        if budget[0] < 0:
            return False
        fe = first_empty()
        if fe is None:
            return True
        opts = ORIENTS[:]
        rng.shuffle(opts)
        if pieces:   # variety: not the same letter twice in a row, planar "I" rarer (long thin sticks look dull)
            opts.sort(key=lambda o: (o[0] == pieces[-1][0]) + (0.5 if o[0] == "I" else 0) + rng.random() * 0.6)
        for kind, cells in opts:
            a = cells[0]
            pl = [(fe[0] + c[0] - a[0], fe[1] + c[1] - a[1], fe[2] + c[2] - a[2]) for c in cells]
            if all(0 <= x < NX and 0 <= y < NY and 0 <= z < NZ and (x, y, z) not in grid for x, y, z in pl) and droppable(pl):
                for c in pl:
                    grid[c] = len(pieces)
                pieces.append((kind, pl))
                if rec():
                    return True
                pieces.pop()
                for c in pl:
                    del grid[c]
        return False

    return pieces if rec() else None


rng = random.Random(seed)
seq = None
for _ in range(300):
    seq = tile(rng)
    if seq and len({p[0] for p in seq}) >= min(6, len(seq) // 2):
        break
assert seq, "no tiling"
NP = len(seq)

# ---------------- timing: faster and faster ----------------
S = 0.30                     # cell size
GAP = 0.012
BASE = 0.14                  # white base under the box; the box floor at z = BASE
LEAD = 8
G = 9.81 * 0.6
TOPZ = BASE + NZ * S
HOVER = TOPZ + 0.75          # where pieces tumble before dropping
TUMBLE = 9
starts, lands = [], []
f = LEAD + 1.0
for k in range(NP):
    u = k / max(NP - 1, 1)
    starts.append(int(round(f)))
    f += 15 - 7 * u ** 0.8   # stagger 15 -> 8 frames
cz = []
for k, (kind, pl) in enumerate(seq):
    z = BASE + (sum(c[2] for c in pl) / 4 + 0.5) * S
    cz.append(z)
    fall = math.sqrt(2 * (HOVER - z) / G) * FPS
    lands.append(int(math.ceil(starts[k] + TUMBLE + fall)))
END_FILL = max(lands)
LID0 = END_FILL + 12
LID_FALL = math.sqrt(2 * 0.9 / G) * FPS
LID_LAND = int(math.ceil(LID0 + LID_FALL))
GLOW0 = LID_LAND + 6
LSTEP = 5
nframes = GLOW0 + NZ * LSTEP + 58
scn = reset(nframes, seed)
scn.render.use_motion_blur = False

# ---------------- scene ----------------
studio(BG, strength=0.9, wall_y=4.2, lights=False)
ZM = TOPZ * 0.5
area("key", (-4.5, -5.5, 6.5), 1300, 4.5, tgt=(0, 0, ZM))
area("rim", (4.5, 3.0, 5.5), 800, 4.0, tgt=(0, 0, ZM))
area("fill", (3.0, -7.0, 2.4), 380, 6.0, tgt=(0, 0, ZM))
area("top", (0.0, -1.0, 7.0), 450, 3.0, tgt=(0, 0, 0))
BW, BD, BH = NX * S, NY * S, NZ * S
X0, Y0 = -BW / 2, -BD / 2
base = box("base", BW + 0.36, BD + 0.36, BASE, (0, 0, BASE / 2)); bevel(base, 0.035, 4)
set_mat(base, plastic("base", (0.96, 0.96, 0.97), rough=0.22, coat=0.8))
# clear acrylic walls (display glass: transparent + fresnel gloss, see RUNBOOK glass tip)
gl = display_glass("acrylic", gloss=0.12)
T = 0.012
walls = [box("wf", BW + 2 * T, T, BH, (0, Y0 - T / 2 - 0.004, BASE + BH / 2)),
         box("wb", BW + 2 * T, T, BH, (0, -Y0 + T / 2 + 0.004, BASE + BH / 2)),
         box("wl", T, BD, BH, (X0 - T / 2 - 0.004, 0, BASE + BH / 2)),
         box("wr", T, BD, BH, (-X0 + T / 2 + 0.004, 0, BASE + BH / 2))]
for w in walls:
    set_mat(w, gl); w.visible_glossy = False; w.visible_shadow = False
# gold edges (gold PLASTIC, metal mirrors the backdrop)
gold = plastic("gold", (1.0, 0.72, 0.18), rough=0.18, coat=1.0)
gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.45
R = 0.022
ex, ey = BW / 2 + T, BD / 2 + T
for sx in (-1, 1):
    for sy in (-1, 1):
        e = box("ev", 2 * R, 2 * R, BH, (sx * ex, sy * ey, BASE + BH / 2)); bevel(e, 0.008, 2); set_mat(e, gold)
for z in (BASE + R, TOPZ - R):
    for sy in (-1, 1):
        e = box("ex", 2 * ex + 2 * R, 2 * R, 2 * R, (0, sy * ey, z)); bevel(e, 0.008, 2); set_mat(e, gold)
    for sx in (-1, 1):
        e = box("ey", 2 * R, 2 * ey, 2 * R, (sx * ex, 0, z)); bevel(e, 0.008, 2); set_mat(e, gold)

# ---------------- colours ----------------
SUNSET = [(0.55, 0.05, 0.55), (0.85, 0.08, 0.45), (1.0, 0.22, 0.28), (1.0, 0.45, 0.12), (1.0, 0.68, 0.08), (1.0, 0.88, 0.25)]
OCEAN = [(0.10, 0.15, 0.75), (0.12, 0.35, 1.0), (0.05, 0.62, 1.0), (0.05, 0.82, 0.80), (0.35, 0.92, 0.45), (0.75, 0.95, 0.40)]


def grad(cols, u):
    u = min(0.999, max(0.0, u)) * (len(cols) - 1)
    i = int(u); t = u - i
    return tuple(cols[i][j] * (1 - t) + cols[i + 1][j] * t for j in range(3))


off = random.randrange(len(RAINBOW))
LET = list(BASEP); random.shuffle(LET)


def piece_col(k, kind, pl):
    zc = sum(c[2] for c in pl) / 4 / max(NZ - 1, 1)
    if PAL == "gradient":                      # rainbow by height: red at the bottom -> violet at the top
        return grad([RAINBOW[i] for i in range(9)], zc * 0.92 + 0.04 * (k % 2))
    if PAL == "sunset":
        return grad(SUNSET if seed % 2 else OCEAN, zc + 0.08 * ((k % 3) - 1))
    return RAINBOW[(off + k * 3) % len(RAINBOW)]          # neighbours always in different hues


def cell_mesh():
    me = bpy.data.meshes.new("cell")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=S - GAP); bm.to_mesh(me); bm.free()
    return me


def rand_tumble():
    ax = random.choice([Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 1, 0)).normalized(),
                        Vector((1, 0, 1)).normalized()])
    return Quaternion(ax, random.choice([1, -1]) * random.choice([math.pi / 2, math.pi / 2, math.pi]))


events = []
layer_mats = {z: [] for z in range(NZ)}
piece_mats = []
for k, (kind, pl) in enumerate(seq):
    cx = sum(c[0] for c in pl) / 4; cy = sum(c[1] for c in pl) / 4; czc = sum(c[2] for c in pl) / 4
    tgt = Vector((X0 + (cx + 0.5) * S, Y0 + (cy + 0.5) * S, cz[k]))
    piv = link(bpy.data.objects.new(f"p{k}", None))
    col = piece_col(k, kind, pl)
    m = plastic(f"m{k}", col, rough=0.13, coat=1.0)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*[0.35 + 0.65 * x for x in srgb_to_lin(col)], 1)
    piece_mats.append(m)
    for x, y, z in pl:
        c = link(bpy.data.objects.new(f"p{k}_{x}{y}{z}", cell_mesh()))
        bv = c.modifiers.new("bev", "BEVEL"); bv.width = 0.03; bv.segments = 3
        for p in c.data.polygons:
            p.use_smooth = True
        c.data.materials.append(m)
        c.parent = piv
        c.location = ((x - cx) * S, (y - cy) * S, (z - czc) * S)
        layer_mats[z].append(m)
    s, l = starts[k], lands[k]
    q0 = rand_tumble()
    side = Vector((random.uniform(-0.5, 0.5), random.uniform(-0.3, 0.3), 0))
    piv.rotation_mode = "QUATERNION"

    def key(ff, loc, q):
        piv.location = loc; piv.rotation_quaternion = q
        piv.keyframe_insert("location", frame=ff); piv.keyframe_insert("rotation_quaternion", frame=ff)

    # parked below the floor (keyed on EVERY frame: lesson 13/12)
    for ff in range(1, s):
        key(ff, (0, 0, -6.0), q0)
    # pops in high above, glides over its column while tumbling into its final orientation
    for i in range(TUMBLE + 1):
        u = i / TUMBLE; e = 1 - (1 - u) ** 3
        p = Vector((tgt.x, tgt.y, HOVER)) + side * (1 - e) + Vector((0, 0, 1.4 * (1 - u) ** 2))
        key(s + i, p, Quaternion((1, 0, 0, 0)).slerp(q0, 1 - e))
    # free fall straight down into the box
    ff = s + TUMBLE + 1
    while ff < l:
        t = (ff - s - TUMBLE) / FPS
        key(ff, (tgt.x, tgt.y, max(HOVER - 0.5 * G * t * t, tgt.z)), Quaternion((1, 0, 0, 0)))
        ff += 1
    key(l, tgt, Quaternion((1, 0, 0, 0)))
    key(l + 2, tgt + Vector((0, 0, 0.018)), Quaternion((1, 0, 0, 0)))
    key(l + 4, tgt, Quaternion((1, 0, 0, 0)))
    key(nframes, tgt, Quaternion((1, 0, 0, 0)))
    set_interp(piv, "LINEAR")
    es = b.inputs["Emission Strength"]
    for f2, v in ((l - 1, 0.0), (l + 1, 0.8), (l + 7, 0.0)):
        es.default_value = v; es.keyframe_insert("default_value", frame=f2)
    pan = max(-0.75, min(0.75, tgt.x / (BW / 2) * 0.6))
    u = k / max(NP - 1, 1)
    events.append([s + 1, "whoosh_short", 0.16, 0, pan])
    events.append([l, "thock", 0.75, int(round(2 * u)), pan])
    events.append([l, "pluck", 0.55 + 0.3 * u, int(round(u * 11)), pan])
    if k == NP - 1:
        events.append([l + 1, "pop", 0.7, 2, pan])
        events.append([l + 2, "ding", 0.45, 1])

# gold-rimmed clear lid drops on flush
lid = link(bpy.data.objects.new("lid", None))
lp = box("lidp", BW + 2 * T, BD + 2 * T, 0.02, (0, 0, 0)); set_mat(lp, gl); lp.visible_glossy = False; lp.visible_shadow = False
lp.parent = lid
for sy in (-1, 1):
    e = box("lx", 2 * ex + 2 * R, 2 * R, 2 * R, (0, sy * ey, 0.012)); set_mat(e, gold); e.parent = lid
for sx in (-1, 1):
    e = box("ly", 2 * R, 2 * ey, 2 * R, (sx * ex, 0, 0.012)); set_mat(e, gold); e.parent = lid
zl = TOPZ + 0.012
for ff in range(1, LID0):
    key_loc(lid, ff, (0, 0, -6.0))
for ff in range(LID0, LID_LAND):
    t = (ff - LID0) / FPS
    key_loc(lid, ff, (0, 0, max(zl + 0.9 - 0.5 * G * t * t, zl)))
key_loc(lid, LID_LAND, (0, 0, zl)); key_loc(lid, LID_LAND + 2, (0, 0, zl + 0.02)); key_loc(lid, LID_LAND + 4, (0, 0, zl))
key_loc(lid, nframes, (0, 0, zl))
set_interp(lid, "LINEAR")
events.append([LID_LAND, "clink", 0.6, 1])
events.append([LID_LAND, "thock", 0.5, 2])

# finale: layers light up bottom -> top with rising notes, chord + sparkle
for z in range(NZ):
    f2 = GLOW0 + z * LSTEP
    for m in set(layer_mats[z]):
        es = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        es.default_value = 0.0; es.keyframe_insert("default_value", frame=f2 - 1)
        es.default_value = 0.9; es.keyframe_insert("default_value", frame=f2 + 2)
        es.default_value = 0.0; es.keyframe_insert("default_value", frame=f2 + 14)
    events.append([f2, "pluck", 0.7, 7 + z * 2])
events.append([GLOW0 + NZ * LSTEP + 2, "chord", 1.0])
events.append([GLOW0 + NZ * LSTEP + 4, "sparkle", 0.9])

# ---------------- cameras ----------------
H = TOPZ
s1 = starts[max(1, int(NP * 0.30))] - 1
s2 = starts[int(NP * 0.62)] - 1
s3 = LID0 - 6
SH = [(1, (-2.4, -4.5, H + 2.5), (0, 0, H * 0.75), 50),                 # 3/4 from above: you see into the box
      (s1, (2.0, -2.5, BASE + 0.55), (0, 0, BASE + BH * 0.45), 34),        # low close-up through the glass
      (s2, (0.25, -0.55, H + 5.6), (0, 0, BASE), 46),                       # top-down: layers fill like 2D tetris
      (s3, (2.0, -4.3, H + 1.45), (0, 0, H * 0.52), 50)]                      # 3/4 other side for the lid + glow
multi_camera(SH, push=1.05)
for sh in SH[1:]:
    events.append([sh[0], "whoosh_short", 0.22])
caption = random.choice(["Will it fill the cube PERFECTLY?", "3D Tetris: zero gaps?", "Wait for the last piece"])
print("cube", NX, NY, NZ, PAL, BG, NP, "pieces", "".join(p[0] for p in seq), "nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=LEAD,
       meta={"concept": "cube", "size": SIZE, "nz": NZ, "n": NP, "pal": PAL, "bg": BG, "caption": caption})
