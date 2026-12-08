"""Concept "slice" (08/12, user: "innove… du jamais vu sur la chaîne"): ASMR soap / kinetic-sand cutting.
A block made of colourful layers sits on a wooden board; a chrome knife cuts it slice after slice (faster and faster),
every slice tips over and falls onto the previous ones (rigid-body physics) showing its rainbow layers. Crunch sound
on every cut, soft thud on every landing, a note per slice, final chord. Multi-angle: wide -> close-up -> top-down.
python3 c_slice.py <out_dir> [seed] [res] [samples]   env: SKIN=soap|sand  NS (slices)  BG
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
SKIN = os.environ.get("SKIN", random.choice(["soap", "sand"]))
NS = int(os.environ.get("NS", random.choice([9, 10, 11])))
NL = random.choice([4, 5, 6])
BG = os.environ.get("BG", pick_bg())
off = random.randrange(len(RAINBOW))
step = random.choice([1, 2, 3])
LAYERS = [RAINBOW[(off + i * step) % len(RAINBOW)] for i in range(NL)]

T = 0.14            # slice thickness
GAP = 0.006
HB, DB = 1.0, 1.0   # block height, depth
Z0 = 0.12           # board top
L = NS * T + (NS - 1) * GAP
X_RIGHT = 0.15 + L / 2 - 0.55     # block shifted left so the fallen slices fit on the right
LEAD = 10
# cut timing (frames): knife descends `dn`, slice tips over, knife rises / moves, faster and faster
cuts = []
f = LEAD
for i in range(NS - 1):
    dn = max(8, int(round(14 - 6 * i / max(NS - 2, 1))))
    cuts.append((f, dn))
    f += dn + max(6, int(round(12 - 6 * i / max(NS - 2, 1))))
END = f + 6
nframes = END + 66
scn = reset(nframes, seed)
random.seed(seed + 3)
studio(BG)
scn.render.use_motion_blur = False

# ---------- materials ----------
def layered(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0])
    # gentle wobble of the layer boundaries (hand-poured soap)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
    l.new(tc.outputs["Generated"], nz.inputs["Vector"])
    ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.06
    l.new(nz.outputs["Fac"], ad.inputs[0]); l.new(sp.outputs["Z"], ad.inputs[2])
    rp = n.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "CONSTANT"
    els = rp.color_ramp.elements
    while len(els) < NL:
        els.new(0.5)
    for i, e in enumerate(els):
        e.position = i / NL
        e.color = (*srgb_to_lin(LAYERS[i]), 1)
    l.new(ad.outputs[0], rp.inputs["Fac"]); l.new(rp.outputs["Color"], b.inputs["Base Color"])
    if SKIN == "sand":
        b.inputs["Roughness"].default_value = 0.95
        gr = n.new("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = 260; gr.inputs["Detail"].default_value = 2
        l.new(tc.outputs["Object"], gr.inputs["Vector"])
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.01
        l.new(gr.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Roughness"].default_value = 0.32
        if "Coat Weight" in b.inputs:
            b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.2
        if "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = 0.15
    return m

mat = layered("layers")
board = box("board", 3.6, 2.0, Z0, (0.35, 0, Z0 / 2)); bevel(board, 0.03, 3)
set_mat(board, stained_wood("board", (0.78, 0.55, 0.32), scale=3.0, rough=0.45))
rigid(board, "PASSIVE", "BOX", fr=0.8, rest=0.05)

slices = []
xc = []
for i in range(NS):
    x = X_RIGHT - T / 2 - i * (T + GAP)            # i = 0 is the rightmost slice (cut first)
    xc.append(x)
    s = box(f"slice{i}", T, DB, HB, (x, 0, Z0 + HB / 2)); bevel(s, 0.008, 2)
    set_mat(s, mat)
    rb = rigid(s, "ACTIVE", "BOX", mass=1.0, fr=0.8, rest=0.04, margin=0.001)
    rb.kinematic = True; s.keyframe_insert("rigid_body.kinematic", frame=1)
    slices.append(s)

# ---------- knife ----------
steel = metal("steel", (0.72, 0.74, 0.78), 0.26)     # brushed: reads as a blade, not a glass pane
knife = link(bpy.data.objects.new("knife", None))
blade = box("blade", 0.006, 1.5, 0.95, (0, -0.1, 0.475)); set_mat(blade, steel); blade.parent = knife
handle = box("handle", 0.12, 0.95, 0.16, (0, 1.05, 0.86)); bevel(handle, 0.04, 3)
set_mat(handle, plastic("handle", (0.08, 0.08, 0.1), rough=0.3, coat=0.5)); handle.parent = knife
TOPZ = Z0 + HB + 0.35
events = []
gx0 = xc[0] - T / 2 - GAP / 2
key_loc(knife, 1, (gx0 + 0.9, 0, TOPZ + 0.4))
key_loc(knife, LEAD - 4, (gx0, 0, TOPZ))
for i, (f0, dn) in enumerate(cuts):
    gx = xc[i] - T / 2 - GAP / 2                    # gap between slice i and i+1
    key_loc(knife, f0, (gx, 0, TOPZ))
    # push through: fast start, slow in the middle (resistance), quick finish
    for j in range(1, dn + 1):
        u = j / dn
        e = 0.5 - 0.5 * math.cos(math.pi * u)
        key_loc(knife, f0 + j, (gx, 0, TOPZ + (Z0 + 0.004 - TOPZ) * e))
    fb = f0 + dn
    nxt = xc[i + 1] - T / 2 - GAP / 2 if i + 1 < NS - 1 else gx - 0.4
    nf = cuts[i + 1][0] if i + 1 < len(cuts) else fb + 10
    key_loc(knife, fb + 1, (gx, 0, Z0 + 0.004))
    key_loc(knife, max(fb + 3, nf - 1), (nxt, 0, TOPZ if i + 1 < len(cuts) else TOPZ + 0.6))
    events.append([f0, "crunch", 0.85 if SKIN == "sand" else 0.7, None, 0.15])
    events.append([fb, "pluck", 0.45, min(11, i), 0.3])
    # release slice i: tip it past its balance point around its bottom-right edge, then hand it to physics
    s = slices[i]
    px, pz = xc[i] + T / 2, Z0
    v = Vector((-T / 2, 0, HB / 2))
    for j, a in enumerate((0.0, 4.0, 9.0, 14.0)):
        ar = math.radians(a)
        c = Vector((px + v.x * math.cos(ar) + v.z * math.sin(ar), 0, pz - v.x * math.sin(ar) + v.z * math.cos(ar)))
        s.location = c; s.rotation_euler = (0, ar, 0)
        s.keyframe_insert("location", frame=fb - 1 + j); s.keyframe_insert("rotation_euler", frame=fb - 1 + j)
    s.rigid_body.kinematic = True; s.keyframe_insert("rigid_body.kinematic", frame=fb + 2)
    s.rigid_body.kinematic = False; s.keyframe_insert("rigid_body.kinematic", frame=fb + 3)
    set_interp(s, "LINEAR")
set_interp(knife, "LINEAR")
bake_rigid(nframes, substeps=30, iters=30)
lands = impacts_from_motion(slices[:NS - 1], nframes, thr=0.025, min_gap=6, kind="thud")
for e in lands:
    events.append([e[0], "thud", 0.35 + 0.4 * e[2], None, 0.4])
events.append([END + 2, "chord", 1.0])
events.append([END + 4, "sparkle", 0.9])
events = [[e[0], e[1], e[2]] + ([e[3] if e[3] is not None else 0] if len(e) > 3 else []) + ([e[4]] if len(e) > 4 else [])
          for e in events]

# ---------- cameras: wide 3/4 -> close-up on the blade -> other side -> the fanned layered slices ----------
mid = X_RIGHT - L / 2
shots = [(1, (mid + 1.3, -3.4, 2.1), (mid + 0.6, 0, 0.65), 34),
         (cuts[len(cuts) // 3][0] - 1, (xc[len(cuts) // 3] + 0.9, -2.2, 1.55), (xc[len(cuts) // 3], 0, 0.75), 32),
         (cuts[2 * len(cuts) // 3][0] - 1, (mid - 0.9, -3.4, 2.0), (mid + 0.3, 0, 0.6), 30),
         (END - 4, (X_RIGHT - 0.6, -2.9, 2.5), (X_RIGHT + 0.5, 0, 0.45), 34)]   # the fanned layered slices
multi_camera(shots)
for f, *_ in shots[1:]:
    events.append([f, "whoosh_short", 0.25])
caption = random.choice(["Sound ON", "The last slice...", "So crunchy...", "Wait for the layers"])
print("slice", SKIN, NS, "slices", NL, "layers nframes", nframes, flush=True)
finish(out, events, nframes, res, spp, static_until=1,
       meta={"concept": "slice", "skin": SKIN, "ns": NS, "layers": NL, "bg": BG, "caption": caption, "root": 220.0})
