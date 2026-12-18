"""Pick parameters for the next Short, render it, compose it, write metadata.
Usage (from repo root):  python3 pipeline/make_short.py
Outputs: shorts/sNN.mp4 and shorts/sNN.json (title, description, concept)
If a rendered Short exists that is not in shorts/posted.json, it is reused (prints READY at once).
Rendering takes ~30-45 min on 2 CPUs; run it in the background and poll.
Selection (01/12): 2 of 3 Shorts = a winner format (perf.json) with a new POV, the 3rd explores (not in the last 6).
Force with CONCEPT=, POV=, SLOT=winner|explore; DRYRUN=1 only prints the choice. Concepts:
  fit     sliced wooden sphere / slotted block, "Angle X°" (3 clips)
  soft    0% / 50% / 100% SOFT ball on a gold obstacle (3 clips)
  nest    hollow squares / hexagons / circles dropping into each other, tops flush
  dice    colourful dice tumbling into a grid tray
  shapes  shape-sorter block, every piece slides into its hole
  domino  rainbow domino spiral / wave chain reaction
  cloth   gold / silver / silk cloth draping over an object in slow motion
  galton  bell-curve machine (balls through pegs into bins)
  pendulum rainbow pendulum wave (snakes / splits, all line up again at the end, marimba notes)
  sort    ball-sort puzzle solved in 3D (candy balls hop between glass tubes until each is one colour)
  xylo    rainbow xylophone staircase: balls bounce down the bars, every hit plays a note, all end in a gold tray
  boxfill rainbow ball rain filling a glass box / hexagon / jar in layers, MULTI-ANGLE (wide, top-down, close-up)  [24/11]
  funnel  striped balls spiral down a gravity-well funnel and stack into a glass tube, MULTI-ANGLE  [24/11]
  ring    ball bounces inside spinning neon rings with gaps, note on every bounce, rings pop as it escapes  [26/11]
  tetris  candy tetrominoes glide, rotate and drop into an upright board until it is filled with no gap, rows flash, MULTI-ANGLE  [26/11]
  stack   "Stack" game tower: slabs slide in faster and faster and stop PERFECTLY, note + flash each, isometric camera  [08/12]
  slice   ASMR soap / kinetic-sand cutting: layered rainbow block, chrome knife, slices topple (rigid body), crunch  [08/12]
  holewall a shape races through walls, twisting to each hole's angle; stops flush in the last wall, rider POV  [08/12]
  pinart  giant pin-art board: hidden shapes push ~1000 pins out (rainbow relief by height), click cascades, MULTI-ANGLE  [10/12]
  magnet  magnetic balls leap one by one and SNAP into a perfect pyramid / tetrahedron / heart, click + note each, MULTI-ANGLE  [11/12]
  spiral  rainbow marble run: balls roll down a conical spiral (bands light up + tick), drop into a glass tube that holds
          EXACTLY N balls -> the last one stops flush with the gold rim, MULTI-ANGLE  [12/12]
  lock    giant CLEAR padlock with candy pin stacks: wrong key(s) -> pins misaligned, red flash, rattle; the right key ->
          every pin on the shear line, pins light up one by one, the key TURNS, the shackle springs open, MULTI-ANGLE  [13/12]
  gears   clockwork: a gold crank gear turns, candy gears fly in and SNAP onto pegs exactly in mesh (clack + rising note),
          the chain climbs to a big still goal gear; the last gear meshes both -> the rainbow goal spins, chord, MULTI-ANGLE  [14/12]
  press   hydraulic press on a conveyor: candy balls in white moulds (circle, square, triangle, star, heart) are squashed
          until they fill their mould EXACTLY, flush with the top (volume kept), thock + squish + clack + rising note,
          faster and faster, heart finale with chord, MULTI-ANGLE  [16/12]
  stacker giant rainbow ring-stacking toy: donuts / discs drop onto a gold pole biggest first, each one WOBBLES like an
          Euler disk (accelerating clicks) then slams flat (thock + note + flash); the tiniest ring ends flush with the
          pole top, a gold cap pops on, chord + glow, MULTI-ANGLE (wide, wobble close-up, top-down, wide)  [17/12]
  cube    3D TETRIS: candy tetracubes tumble and drop into a clear gold-edged cube, faster and faster, until it is full
          with zero gaps; a glass lid drops on flush, layers glow bottom -> top, chord, MULTI-ANGLE  [18/12]
08/12 (user: "très redondant… innove, nouvelles couleurs / matières pour la boule qui tombe, du jamais vu"):
  - 1 Short out of 3 (idx % 3 == 0) is a winner (fit / tetris…) in a NEW SKIN (material / colours, SKIN_OPTIONS, least
    used first, never the same as that concept's previous Short); force with SKIN=
  - the 2 others are NEW: never-used concepts first, else the least-used concept not in the last 6 (no winners)
"""
import os, sys, json, random, subprocess, glob, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "pipeline")
os.chdir(P)
os.makedirs(os.path.join(ROOT, "shorts"), exist_ok=True)

existing = sorted(glob.glob(os.path.join(ROOT, "shorts", "s*.mp4")), key=lambda q: int(os.path.basename(q)[1:-4]))
try:
    posted = {p["name"] for p in json.load(open(os.path.join(ROOT, "shorts", "posted.json")))}
except Exception:
    posted = set()
if not os.environ.get("IDX"):
    for mp4 in existing:
        n = os.path.basename(mp4)[:-4]
        if n not in posted and os.path.exists(mp4[:-4] + ".json"):
            print("READY", n, json.load(open(mp4[:-4] + ".json"))["title"], "(already rendered)")
            sys.exit(0)

idx = int(os.environ.get("IDX", len(existing) + 1))
name = "s%02d" % idx
rng = random.Random(idx * 7919)
# 01/12: first-frame hooks / titles that announce the new point of view
POV_HOOKS = {"follow": ["POV: you are the ball", "Ride it down..."], "top": ["From above...", "Top view"],
             "low": ["From down here...", "Watch closely..."]}
POV_TITLES = {
    ("xylo", "follow"): ["POV: you are the ball 🎵😳 #satisfying #asmr #shorts", "Riding down a xylophone 🎶🎢 #satisfying #shorts"],
    ("xylo", "top"): ["Xylophone stairs from above 🎶👀 #satisfying #asmr #shorts"],
    ("xylo", "multi"): ["Every note from every angle 🎵🎥 #satisfying #asmr #shorts"],
    ("fit", "top"): ["From above it looks impossible 🎯😳 #satisfying #shorts", "Top view: will it fit? 👀🪵 #satisfying #shorts"],
    ("fit", "low"): ["Watch the slots from down here 😳🪵 #satisfying #shorts"],
    ("tetris", "front"): ["Real-life Tetris, zero gaps 🧩😳 #satisfying #shorts"],
    ("tetris", "multi2"): ["Up close it's even better 🧩🤯 #satisfying #shorts"],
    ("galton", "multi"): ["Zoom in on the chaos… 🤯📈 #satisfying #physics #shorts"],
    ("galton", "tilt"): ["150 balls, zero plan… perfect curve 🤯 #satisfying #shorts"],
}
# 26/11 retention: the first frame carries a question / challenge (hits: "So close at 5°…", "Every bounce is a note",
# "Pure chaos becomes a perfect curve", "Every dice lands on SIX"); plain descriptions got swiped away. No emoji (font).
HOOKS = {
    "nest": ["Will the last one fit?", "Wait for the smallest one", "Perfect fit?"],
    "dice": ["Only sixes?", "Will they ALL fit?", "Wait for the last die"],
    "shapes": ["Will every shape fit?", "Wait for the heart...", "Which one won't fit?"],
    "domino": ["Will they ALL fall?", "Don't look away...", "Wait for the last one"],
    "cloth": ["Watch the cloth...", "So smooth...", "Wait for it..."],
    "galton": ["Chaos... or order?", "Watch the curve appear", "Pure chaos... or not?"],
    "pendulum": ["Wait for them to line up", "Chaos... then perfect order", "Watch closely..."],
    "sort": ["Can you solve it faster?", "Every colour goes home", "Wait for the last tube"],
    "xylo": ["Sound ON", "Every bounce is a note", "Listen to the melody..."],
    "boxfill": ["Will it fill to the top?", "Can it hold them all?", "Wait till it's full"],
    "funnel": ["Which colour lands last?", "Round and round...", "Wait for the last one"],
    "tetris": ["Zero gaps?", "Will the last piece fit?", "Perfect fit?"],
    "ring": ["Will it escape?", "Every bounce is a note", "Wait for it..."],
    "stack": ["Can it stay PERFECT?", "Don't miss one...", "Perfect every time?"],
    "slice": ["Sound ON", "So crunchy...", "Wait for the layers"],
    "holewall": ["Will it fit through?", "Only ONE angle works", "Wait for the last wall"],
    "pinart": ["Guess the shape...", "What will appear?", "Wait for the last one"],
    "magnet": ["Will the last one fit?", "Watch them SNAP...", "Wait for the last one"],
    "spiral": ["Will the tube fill PERFECTLY?", "Room for one more?", "Wait for the last ball"],
    "lock": ["Only ONE key opens it", "Which key fits?", "Will it open?"],
    "gears": ["Will the last gear fit?", "Will the big gear turn?", "Wait for the last gear"],
    "press": ["Will it fill the mould PERFECTLY?", "Perfect fit every time?", "Wait for the heart..."],
    "stacker": ["Wait for the tiniest one", "Will the last ring fit?", "Watch it wobble..."],
    "cube": ["Will it fill the cube PERFECTLY?", "3D Tetris: zero gaps?", "Wait for the last piece"],
}
ALL = ["fit", "soft", "nest", "dice", "shapes", "domino", "cloth", "galton", "pendulum", "sort", "xylo", "boxfill", "funnel", "tetris", "ring",
       "stack", "slice", "holewall", "pinart", "magnet", "spiral", "lock", "gears", "press", "stacker", "cube"]
WEIGHTS = {"fit": 1, "soft": 1, "nest": 1.2, "dice": 1.2, "shapes": 1.1, "domino": 1.1, "cloth": 1, "galton": 1, "pendulum": 1.2, "sort": 1.2, "xylo": 1.2, "boxfill": 1.4, "funnel": 1.4, "tetris": 1.4, "ring": 1.6,
           "stack": 1.6, "slice": 1.6, "holewall": 1.8, "pinart": 1.8, "magnet": 1.8, "spiral": 1.8, "lock": 1.8, "gears": 1.8, "press": 1.8, "stacker": 1.8, "cube": 1.8}
# 08/12: skins = new materials / colours for the winners (the look changes every time, the recipe that works stays)
SKIN_OPTIONS = {"fit": ["marble", "gold", "rainbow", "watermelon", "orange", "holo", "wood"],
                "tetris": ["ombre", "wood", "metal", "neon", "candy"],
                "slice": ["soap", "sand"]}
SKIN_DEFAULT = {"fit": "wood", "tetris": "candy"}       # look of every Short made before 08/12
def perf_factors():
    """concept -> multiplier from shorts/perf.json (views + 'stayed' %), clipped to [0.5, 2.5]; unknown -> 1."""
    import math
    try:
        st = json.load(open(os.path.join(ROOT, "shorts", "perf.json")))["shorts"]
    except Exception:
        return {}
    by = {}
    for v in st.values():
        if v.get("views"):
            sc = math.log(v["views"]) + (0.03 * (v["stayed"] - 40) if "stayed" in v else 0.0)
            by.setdefault(v["concept"], []).append(sc)
    if not by:
        return {}
    allv = [x for xs in by.values() for x in xs]
    mean = sum(allv) / len(allv)
    return {c: max(0.5, min(2.5, math.exp(0.6 * (sum(xs) / len(xs) - mean)))) for c, xs in by.items()}


allhist = []   # [(concept, pov)] oldest -> newest, excluding the Short being (re)rendered
for j in sorted(glob.glob(os.path.join(ROOT, "shorts", "s*.json")), key=lambda q: int(os.path.basename(q)[1:-5])):
    if os.path.basename(j) == name + ".json":
        continue
    try:
        d = json.load(open(j)); allhist.append((d.get("concept"), d.get("pov")))
    except Exception:
        pass
hist = [c for c, _ in allhist[-6:]]

# 01/12 (user: "appuie-toi sur ce qui fait le plus de vues… continue à diversifier, différents pov"):
# WINNERS = formats whose geometric-mean views are clearly above the channel (perf factor >= 1.3: fit, tetris, xylo,
# galton on 01/12). Two Shorts out of three (idx % 3 != 2) are a winner format seen from a NEW point of view / variant
# (a winner may come back after 4 Shorts); the third (idx % 3 == 2) explores another concept (old rule: not in the
# last 6, least used first). POV_OPTIONS rotate per concept so the same format never looks the same twice in a row.
# 08/12: fit "top" dropped (2.8k / 1k views vs 35-40k for classic / low)
POV_OPTIONS = {"fit": ["classic", "low"], "tetris": ["multi", "front", "multi2"],
               "xylo": ["front", "follow", "multi", "top"], "galton": ["front", "multi", "tilt"]}
perf = perf_factors()
WINNERS = [c for c in sorted(perf, key=lambda c: -perf[c]) if perf[c] >= 1.3 and c in ALL][:5] or ["fit", "tetris", "xylo", "galton"]
# 08/12: one winner per day (idx % 3 == 0, in a new skin), the two others are new / explore
slot_kind = os.environ.get("SLOT") or ("winner" if idx % 3 == 0 else "explore")
concept = os.environ.get("CONCEPT")
if not concept and slot_kind == "winner":
    recent4 = [c for c, _ in allhist[-4:]]
    cands = [c for c in WINNERS if c not in recent4]
    # 11/12: the winner Short must come in a NEW SKIN (user 08/12: "le format tetris et la boule qui tombe… nouvelles
    # couleurs, d'autres matières") -> only skinnable winners (fit / tetris) when one is available (xylo got picked)
    cands = [c for c in cands if c in SKIN_OPTIONS and c != "slice"] or cands
    if not cands:
        # 07/12: only fit + tetris were >= 1.3 and both were in the last 4 -> the slot fell back to the least-used
        # concept (sort, the channel's worst). Use the next-best performers instead ("near-winners").
        cands = [c for c in sorted(perf, key=lambda c: -perf[c]) if c in ALL and c != "soft" and c not in recent4][:2]
    if cands:
        last_seen = {c: max([i for i, (cc, _) in enumerate(allhist) if cc == c] or [-1]) for c in cands}
        # the format seen longest ago first, weighted by how well it performs
        concept = rng.choices(cands, weights=[perf.get(c, 1.0) * (2.0 if last_seen[c] == min(last_seen.values()) else 1.0)
                                              for c in cands])[0]
        print("winner slot", {c: round(perf.get(c, 1.0), 2) for c in cands}, flush=True)
if not concept:
    # "soft" keeps its old pale look (rejected 30/11) -> only when forced with CONCEPT=soft
    pool = [c for c in ALL if c != "soft"]
    cands = [c for c in pool if c not in hist and (slot_kind != "explore" or c not in WINNERS)] or [c for c in pool if c not in hist] or pool
    # prefer the concepts used least often overall (user request), then weighted random among them
    uses = {c: 0 for c in ALL}
    for j in glob.glob(os.path.join(ROOT, "shorts", "s*.json")):
        try:
            uses[json.load(open(j)).get("concept")] += 1
        except Exception:
            pass
    # 08/12 ("du jamais vu sur la chaîne"): concepts never posted go first, strictly
    never = [c for c in cands if uses[c] == 0]
    if never:
        cands = never
    low = min(uses[c] for c in cands)
    # 26/11: performance-aware. Concepts within 1 use of the least-used stay eligible, weighted by how well the
    # concept actually did on the channel (shorts/perf.json: geometric-mean views vs channel), so winners come back
    # more often while never-used / rarely-used concepts still go first.
    cands = [c for c in cands if uses[c] <= low + 1]
    concept = rng.choices(cands, weights=[WEIGHTS[c] * perf.get(c, 1.0) * (1.6 if uses[c] == low else 1.0) for c in cands])[0]
    print("weights", {c: round(WEIGHTS[c] * perf.get(c, 1.0) * (1.6 if uses[c] == low else 1.0), 2) for c in cands}, flush=True)
pov = os.environ.get("POV")
if not pov and concept in POV_OPTIONS:
    used = [p for c, p in allhist if c == concept]
    opts = POV_OPTIONS[concept]
    last = used[-1] if used else None
    if last is None and used:
        last = opts[0]                      # Shorts made before 01/12 all used the first (original) view
    # never the same POV as last time for this concept; prefer the POV used least for it
    cnt = {o: sum(1 for p in used if (p or opts[0]) == o) for o in opts}
    choices = [o for o in opts if o != last] or opts
    m = min(cnt[o] for o in choices)
    pov = rng.choice([o for o in choices if cnt[o] == m])
if pov:
    os.environ["POV"] = pov                 # read by c_*.py / scene.py (inherited by the render subprocesses)
skin = os.environ.get("SKIN")
if not skin and concept in SKIN_OPTIONS:
    used_sk = []
    for j in sorted(glob.glob(os.path.join(ROOT, "shorts", "s*.json")), key=lambda q: int(os.path.basename(q)[1:-5])):
        if os.path.basename(j) == name + ".json":
            continue
        try:
            d = json.load(open(j))
        except Exception:
            continue
        if d.get("concept") == concept:
            used_sk.append(d.get("skin") or SKIN_DEFAULT.get(concept))
    opts = SKIN_OPTIONS[concept]
    cnt = {o: used_sk.count(o) for o in opts}
    choices = [o for o in opts if not used_sk or o != used_sk[-1]] or opts
    m = min(cnt[o] for o in choices)
    skin = [o for o in choices if cnt[o] == m][0]     # in SKIN_OPTIONS order: the newest looks first
if skin:
    os.environ["SKIN"] = skin
print("concept", concept, "pov", pov, "skin", skin, "slot", slot_kind, "history", hist, flush=True)
if os.environ.get("DRYRUN"):
    sys.exit(0)

if concept == "fit":
    pal = ["oak", "walnut", "maple", "cherry"][idx % 4]
    nslab = rng.choice([7, 9, 9, 11])
    a1 = rng.choice([25, 30, 35, 40, 45, 50, 60, 75]); a2 = rng.choice([2, 3, 5, 8, 10, 12, 15])
    seed = rng.randint(1, 999); angles = [a1, a2, 0]
    subprocess.run(["bash", "render_short.sh", name, pal, str(seed), str(nslab)] + [str(a) for a in angles], check=True)
    sd = os.path.join(P, "shorts", name)
    subprocess.run(["python3", "compose.py", sd, "Angle"] + [f"{a}°" for a in angles], check=True)
    wood = {"oak": "oak", "walnut": "walnut", "maple": "maple", "cherry": "cherry wood"}[pal]
    if skin and skin != "wood":
        wood = {"marble": "marble", "gold": "solid gold", "rainbow": "rainbow", "watermelon": "watermelon",
                "orange": "orange", "holo": "holographic"}[skin]
    SKIN_TITLES = {
        "marble": ["Marble sphere vs slots… only ONE angle 🤍😳 #satisfying #shorts", f"This marble sphere needs EXACTLY 0° 🎯 #satisfying #shorts"],
        "gold": ["Solid gold sphere, perfect fit? ✨😳 #satisfying #shorts", f"Gold sphere: {a1}°, {a2}°… or 0°? 🤯✨ #satisfying #shorts"],
        "rainbow": ["Rainbow sphere: only 0° fits 🌈😮‍💨 #satisfying #shorts", f"{nslab} rainbow slices, ONE perfect angle 🌈 #satisfying #shorts"],
        "watermelon": ["Watermelon perfect fit 🍉😮‍💨 #satisfying #shorts", "Sliced watermelon vs slots… wait for 0° 🍉 #satisfying #shorts"],
        "orange": ["Sliced orange, perfect fit? 🍊😳 #satisfying #shorts", "Only ONE angle for this orange 🍊🎯 #satisfying #shorts"],
        "holo": ["Holographic sphere vs slots 🔮😮‍💨 #satisfying #shorts", "This holo sphere needs the exact angle 🔮🎯 #satisfying #shorts"],
    }
    title = rng.choice([
        "Only ONE angle fits perfectly 🪵 #satisfying #3d #shorts",
        f"{a1}° vs {a2}° vs 0°… which one fits? 🤯 #satisfying #shorts",
        "Wait for the PERFECT FIT 😮‍💨 #satisfying #3danimation #shorts",
        f"This {wood} sphere needs the exact angle 🎯 #satisfying #shorts",
        f"So close at {a2}°… #satisfying #oddlysatisfying #shorts"])
    if skin in SKIN_TITLES:
        title = rng.choice(SKIN_TITLES[skin])
    desc = (f"{a1}°? Crash. {a2}°? Still no. 0°... PERFECT FIT ✅\n"
            f"A sliced {wood} sphere ({nslab} slices) dropped into a slotted block — 3D physics simulation.\n\n")
    meta = {"palette": pal, "angles": angles, "nslab": nslab}
elif concept == "soft":
    obst = rng.choice(["cone", "cone", "pipe", "spikes"])
    ball = rng.choice(["marble", "marble", "gold", "pink", "mint", "silver"])
    seed = rng.randint(1, 999)
    subprocess.run(["bash", "render_soft.sh", name, str(seed), obst, ball, "0", "50", "100"], check=True)
    sd = os.path.join(P, "shorts", name)
    subprocess.run(["python3", "compose_soft.py", sd, "SOFT"], check=True)
    obj = {"cone": "Cone", "pipe": "Pipe", "spikes": "Spikes"}[obst]
    title = rng.choice([
        f"0% vs 100% Soft Ball x {obj} 🫠 #satisfying #3d #shorts",
        f"Which one is the most satisfying? 0% vs 100% SOFT #shorts",
        f"Soft body vs gold {obst} 😳 #satisfying #softbody #shorts",
        f"Hard vs Soft ball on a {obst}… wait for 100% 🫠 #shorts"])
    desc = (f"0% SOFT, 50% SOFT, 100% SOFT — a {ball} ball dropped on a gold {obst}. Soft body 3D physics simulation.\n\n")
    meta = {"obstacle": obst, "ball": ball}

else:
    seed = rng.randint(1, 999)
    sd = os.path.join(P, "shorts", name)
    os.makedirs(sd, exist_ok=True)
    subprocess.run(["python3", f"c_{concept}.py", sd, str(seed), os.environ.get("RES", "0.4"), os.environ.get("SAMPLES", "10")], check=True)
    meta = json.load(open(os.path.join(sd, "events.json")))["meta"]
    hook = rng.choice(HOOKS[concept]) if concept in HOOKS else ""
    if pov in POV_HOOKS and rng.random() < 0.7:
        hook = rng.choice(POV_HOOKS[pov])
    subprocess.run(["python3", "compose_generic.py", sd] + ([hook] if hook else []), check=True)
    if concept == "nest":
        what = {4: "Squares", 6: "Hexagons", 64: "Circles"}[meta["shape"]]
        title = rng.choice([f"{what} inside {what.lower()}… perfect fit 😮‍💨 #satisfying #shorts",
                            f"{meta['n']} {what.lower()}, ONE perfect stack 🌈 #satisfying #shorts",
                            f"Wait for the smallest one 🤏 #satisfying #perfectfit #shorts"])
        desc = f"{meta['n']} hollow {what.lower()} drop into each other and end perfectly flush. 3D animation.\n\n"
    elif concept == "dice":
        title = {"six": "Every dice lands on SIX 🎲 #satisfying #shorts",
                 "count": "1, 2, 3, 4, 5, 6… perfectly in order 🎲 #satisfying #shorts",
                 "random": rng.choice(["Dice fitting perfectly into the tray 🎲 #satisfying #shorts",
                                       "So satisfying: every dice finds its slot 🎲 #shorts"])}[meta["faces"]]
        desc = f"{meta['grid']}x{meta['grid']} colourful dice tumbling into a tray, one perfect fit after another. 3D animation.\n\n"
    elif concept == "shapes":
        title = rng.choice(["Every shape finds its hole ⭐❤️🔺 #satisfying #shorts",
                            "The most satisfying shape sorter 🧩 #satisfying #shorts",
                            "Star, heart, hexagon… all PERFECT FIT ✅ #shorts"])
        desc = "Square, circle, triangle, star, hexagon and heart pieces sliding into their holes. 3D animation.\n\n"
    elif concept == "domino":
        title = rng.choice([f"{meta['n']} rainbow dominoes 🌈 wait for it… #satisfying #shorts",
                            "Rainbow domino chain reaction 🌈 #satisfying #dominoes #shorts",
                            "The most satisfying domino spiral 🌀 #shorts"])
        desc = f"{meta['n']} rainbow dominoes in a {meta['path']} — 3D physics chain reaction.\n\n"
    elif concept == "cloth":
        cl = {"gold": "Gold", "silver": "Silver", "silk": "Silk", "rainbow": "Rainbow"}[meta["cloth"]]
        title = rng.choice([f"{cl} cloth vs {meta['obj']} ✨ #satisfying #clothsimulation #shorts",
                            f"Slow-motion {cl.lower()} cloth wrapping a {meta['obj']} 😍 #satisfying #shorts",
                            f"So smooth… {cl.lower()} cloth simulation ✨ #shorts"])
        desc = f"A {cl.lower()} cloth falls in slow motion and wraps a glossy {meta['obj']}. 3D cloth simulation.\n\n"
    elif concept == "pendulum":
        title = rng.choice([f"{meta['n']} balls, one perfect wave 🌈 #satisfying #physics #shorts",
                            "Wait for them to line up again… 😮‍💨 #satisfying #shorts",
                            "Pendulum wave hypnosis 🌀 #satisfying #physics #shorts"])
        desc = (f"{meta['n']} rainbow pendulums with tuned lengths drift into snakes, splits and swirls, "
                f"then line up perfectly again after {meta['cycle']:.0f} s. Every ball plays a note. 3D animation.\n\n")
    elif concept == "sort":
        title = rng.choice([f"Ball sort solved in {meta['moves']} moves 🧪 #satisfying #shorts",
                            "Every ball back to its colour 🌈 #satisfying #shorts",
                            "The most satisfying ball sort puzzle 🧪 #oddlysatisfying #shorts"])
        desc = (f"{meta['colors']} colours, {meta['colors'] + 2} glass tubes, {meta['moves']} moves — "
                "every candy ball hops home until each tube is one colour. 3D animation.\n\n")
    elif concept == "xylo":
        title = rng.choice([f"{meta['balls']} balls play a xylophone staircase 🎶 #satisfying #shorts",
                            "Every bounce is a note 🎵🌈 #satisfying #asmr #shorts",
                            "Rainbow xylophone stairs… turn the sound ON 🔊 #satisfying #shorts"])
        desc = (f"{meta['balls']} candy balls bounce down {meta['bars']} rainbow xylophone bars — every hit plays its note, "
                "the melodies overlap, and each ball lands in its slot. 3D animation with sound.\n\n")
    elif concept == "boxfill":
        what = {"box": "glass box", "hex": "hexagon jar", "jar": "glass jar"}[meta["shape"]]
        if meta["mode"] == "bands":
            title = rng.choice([f"{meta['n']} balls fill a {what} in rainbow layers 🌈 #satisfying #shorts",
                                f"Rainbow ball rain from every angle 🌈📦 #satisfying #shorts",
                                f"Filling a {what} to the brim… 😮‍💨🌈 #satisfying #asmr #shorts"])
        else:
            title = rng.choice([f"{meta['n']} candy balls vs one {what} 🍬 #satisfying #shorts",
                                f"Candy ball rain fills the {what} 🍬📦 #satisfying #asmr #shorts",
                                "Watch it fill up… from every angle 👀 #satisfying #shorts"])
        desc = (f"{meta['n']} glossy candy balls rain into a {what} and fill it to the brim — seen from above, "
                "from the side and up close through the glass. 3D physics simulation with sound.\n\n")
    elif concept == "funnel":
        title = rng.choice([f"{meta['n']} balls spiral down the funnel 🌀🌈 #satisfying #shorts",
                            "Round and round… into the tube 🌀 #satisfying #asmr #shorts",
                            "The most hypnotic coin-funnel ever 🌀😵‍💫 #satisfying #shorts"])
        desc = (f"{meta['n']} striped candy balls roll round and round a gravity-well funnel, faster and faster, "
                "then drop one by one into a glass tube that ends up perfectly full. 3D animation.\n\n")
    elif concept == "tetris":
        TSK = {"wood": ["Wooden Tetris, zero gaps 🪵🧩 #satisfying #shorts", "Rainbow wood blocks, PERFECT fit 🪵🌈 #satisfying #shorts"],
               "metal": ["Metal Tetris, not one gap 🧩✨ #satisfying #asmr #shorts", "Chrome Tetris pieces, perfect fit 🤯🧩 #satisfying #shorts"],
               "neon": ["Neon Tetris in the dark ⚡🧩 #satisfying #shorts", "Glowing Tetris, zero gaps 💡🧩 #satisfying #shorts"],
               "ombre": ["Sunset Tetris… perfect gradient 🌅🧩 #satisfying #shorts", "Tetris, but it's a perfect gradient 🌈🧩 #satisfying #shorts"]}
        title = rng.choice([f"{meta['n']} Tetris pieces, ZERO gaps 🧩🌈 #satisfying #shorts",
                            "The most satisfying Tetris ever… wait for the last piece 🧩 #satisfying #shorts",
                            f"Filling a {meta['cols']}x{meta['rows']} board perfectly 🧩✨ #satisfying #asmr #shorts"])
        sk = meta.get("skin", "candy")
        if sk in TSK:
            title = rng.choice(TSK[sk])
        what = {"wood": "rainbow wooden", "metal": "anodized metal", "neon": "glowing neon", "ombre": "sunset-gradient"}.get(sk, "glossy candy")
        desc = (f"{meta['n']} {what} Tetris pieces glide in, spin and drop into a{'n' if meta['cols'] == 8 else ''} {meta['cols']}x{meta['rows']} board "
                "until it is filled with not a single gap — then every row lights up. 3D animation with sound.\n\n")
    elif concept == "stack":
        title = rng.choice([f"{meta['n']} perfect drops in a row 🟪😮‍💨 #satisfying #shorts",
                            "The most perfect Stack tower ever 🌈 #satisfying #asmr #shorts",
                            "Not a single millimetre off… 😳🟧 #satisfying #shorts"])
        desc = (f"{meta['n']} glossy slabs slide in faster and faster and land PERFECTLY on top of each other — "
                "every perfect drop plays the next note. 3D animation with sound.\n\n")
    elif concept == "slice":
        what = {"soap": "soap", "sand": "kinetic sand"}[meta["skin"]]
        title = rng.choice([f"Cutting rainbow {what} 🌈🔪 sound ON #satisfying #asmr #shorts",
                            f"The crunchiest {what} cutting 😮‍💨🔊 #satisfying #asmr #shorts",
                            f"{meta['ns']} slices of rainbow {what} 🌈 #satisfying #shorts"])
        desc = (f"A block of layered rainbow {what} cut into {meta['ns']} slices — every slice tips over and shows its "
                "layers. ASMR 3D animation with crunchy sound.\n\n")
    elif concept == "holewall":
        sh = meta["shape"]
        title = rng.choice([f"Can the {sh} fit through every wall? 😳 #satisfying #shorts",
                            f"{meta['walls']} walls, {meta['walls']} angles, one {sh} 🎯 #satisfying #shorts",
                            f"The last wall is SO tight… 😮‍💨 #satisfying #shorts"])
        desc = (f"A glossy {sh} races through {meta['walls']} colourful walls — every hole is at a different angle and it "
                "twists at the last moment to slip through, then stops perfectly flush in the last one. 3D animation.\n\n")
    elif concept == "pinart":
        sh = meta["shapes"]
        nice = {"sphere": "sphere", "cone": "cone", "pyramid": "pyramid", "star": "star", "heart": "heart", "smiley": "smiley"}
        title = rng.choice([f"{meta['pins']} pins… guess the last shape 😳 #satisfying #shorts",
                            "Giant rainbow pin art 🌈📌 sound ON #satisfying #asmr #shorts",
                            f"Wait for the {nice[sh[-1]]}… 📌😮‍💨 #satisfying #shorts"])
        desc = (f"A giant pin-art board with {meta['pins']} pins: hidden shapes push from behind ("
                + ", ".join(nice[x] for x in sh) + ") and every pin lights up in rainbow colours by how far it sticks out, "
                "then they all snap back flush row by row. 3D animation with ASMR click sound.\n\n")
    elif concept == "magnet":
        what = {"pyramid": "pyramid", "tetra": "tetrahedron", "heart": "heart"}[meta["shape"]]
        mat = {"rainbow": "rainbow", "chrome": "chrome", "candy": "candy"}[meta["pal"]]
        title = rng.choice([f"{meta['n']} magnets snap into a perfect {what} 🧲😮‍💨 #satisfying #shorts",
                            f"Magnetic {mat} balls build a {what}… sound ON 🧲🔊 #satisfying #asmr #shorts",
                            f"Wait for the last magnet… 🧲{'❤️' if what == 'heart' else '😳'} #satisfying #shorts"])
        desc = (f"{meta['n']} magnetic {mat} balls twitch, leap one by one and SNAP into a perfect {what} — faster and "
                "faster, every snap plays the next note, then the whole shape lights up. 3D animation with sound.\n\n")
    elif concept == "spiral":
        pal = {"rainbow": "rainbow", "sunset": "sunset", "ocean": "ocean"}[meta["pal"]]
        title = rng.choice([f"{meta['n']} balls, one tube… PERFECT fit? 🌈😳 #satisfying #shorts",
                            f"Rainbow marble spiral, wait for the last ball 🌀😮‍💨 #satisfying #shorts",
                            f"The last marble fits EXACTLY 🌀🎯 #satisfying #asmr #shorts"])
        desc = (f"{meta['n']} {pal} marbles roll down a spiral track, every stripe ticks and lights up as they pass, then "
                f"they drop into a glass tube that holds exactly {meta['n']}. Does the last one fit? 3D animation with sound.\n\n")
    elif concept == "lock":
        kn = {"gold": "gold", "rainbow": "rainbow", "chrome": "chrome"}[meta["key"]]
        w = meta["wrong"]
        title = rng.choice([f"Only the {kn} key opens it 🔑😳 #satisfying #shorts",
                            f"{w + 1} keys, ONE lock… which fits? 🔐🤯 #satisfying #shorts",
                            f"Every pin lands PERFECTLY 🔑😮‍💨 #satisfying #asmr #shorts"])
        desc = (f"A giant see-through padlock with {meta['pins']} candy pin stacks: "
                + ("the wrong key leaves the pins misaligned" if w == 1 else f"{w} wrong keys leave the pins misaligned")
                + f"… then the {kn} key lifts every pin EXACTLY to the shear line, the key turns and the shackle "
                "springs open. 3D animation with ASMR clicks.\n\n")
    elif concept == "gears":
        pal = {"rainbow": "rainbow", "candy": "candy", "chrome": "chrome and gold"}[meta["pal"]]
        title = rng.choice([f"{meta['n']} gears, ONE chain… will it turn? ⚙️😳 #satisfying #shorts",
                            f"The last gear fits EXACTLY ⚙️🤯 #satisfying #asmr #shorts",
                            f"Rainbow clockwork, wait for the big gear ⚙️🌈 #satisfying #shorts"])
        desc = (f"{meta['n']} {pal} gears fly in one by one and snap onto their pegs perfectly in mesh, the clockwork "
                "ticks faster and faster up the board… and the last gear has to mesh with the big rainbow gear. "
                "3D animation with ASMR clockwork sound.\n\n")
    elif concept == "press":
        nice = {"circle": "circle", "square": "square", "triangle": "triangle", "star": "star", "heart": "heart"}
        shapes = ", ".join(nice[x] for x in meta["shapes"])
        title = rng.choice(["Hydraulic press vs candy balls… PERFECT fit? 😳🍬 #satisfying #shorts",
                            f"{meta['n']} balls, {meta['n']} moulds, zero gaps 🤯 #satisfying #asmr #shorts",
                            "Squished into a PERFECT heart 💗😮‍💨 #satisfying #shorts"])
        desc = (f"A hydraulic press squashes {meta['n']} glossy candy balls one by one into white moulds ({shapes}) — "
                "each ball spreads until it fills its mould EXACTLY, flush with the top. 3D animation with ASMR squish sound.\n\n")
    elif concept == "stacker":
        what = {"donut": "rings", "disc": "discs"}[meta["shape"]]
        pal = {"rainbow": "rainbow", "sunset": "sunset", "ocean": "ocean"}[meta["pal"]]
        title = rng.choice([f"{meta['n']} {pal} {what}, ONE perfect tower 🌈😮‍💨 #satisfying #shorts",
                            f"Wait for the wobble to stop… 🌀😳 #satisfying #asmr #shorts",
                            f"Giant {pal} ring stacker… sound ON 🔊🌈 #satisfying #asmr #shorts"])
        desc = (f"{meta['n']} glossy {pal} {what} drop onto a gold pole one by one, biggest first — each one wobbles like an "
                "Euler disk, faster and faster, until it slams flat with the next note. The tiniest one ends EXACTLY flush "
                "with the top of the pole. 3D animation with ASMR sound.\n\n")
    elif concept == "cube":
        n3 = f"{meta['size']}x{meta['size']}x{meta['nz']}"
        title = rng.choice([f"3D Tetris: {meta['n']} pieces, ZERO gaps 🧊🧩 #satisfying #shorts",
                            f"Filling a {n3} cube PERFECTLY 🧩😮‍💨 #satisfying #asmr #shorts",
                            "Tetris, but in 3D 🤯🧊 #satisfying #shorts"])
        desc = (f"{meta['n']} glossy 3D tetris pieces tumble into place and drop into a clear {n3} cube, faster and faster, "
                "layer after layer — until it is filled PERFECTLY, not a single gap. Then the lid clicks on. "
                "3D animation with ASMR sound.\n\n")
    elif concept == "ring":
        title = rng.choice([f"Escape {meta['rings']} rings… every bounce is a note 🎶 #satisfying #asmr #shorts",
                            f"{meta['bounces']} bounces to freedom 😳🎵 #satisfying #shorts",
                            "Can the ball escape? Sound ON 🔊 #satisfying #asmr #shorts"])
        desc = (f"A glossy ball bounces inside {meta['rings']} spinning neon rings — every bounce plays the next note and "
                "changes its colour. Will it slip through every gap? 3D physics animation with sound.\n\n")
    else:  # galton
        title = rng.choice(["The bell curve machine never fails 🎯 #satisfying #physics #shorts",
                            f"{meta['balls']} balls, one perfect bell curve 📈 #satisfying #shorts",
                            "Galton board: watch the curve appear 🤯 #shorts"])
        desc = f"{meta['balls']} balls bounce through a peg board and stack into a bell curve. 3D animation.\n\n"
    meta = {k: v for k, v in meta.items() if k not in ("caption",)}
    meta.pop("concept", None)

# 26/11: hook-style titles (curiosity / tension / impossible outcome / sound) win on this channel; use them most of the time
TITLE_HOOKS = {
    "nest": ["The last one barely fits… 😮‍💨 #satisfying #shorts", "Wait for the tiniest one 🤏😳 #satisfying #shorts"],
    "dice": ["They ALL land perfectly?! 🎲🤯 #satisfying #shorts", "Not a single die missed 🎲😳 #satisfying #shorts"],
    "shapes": ["The heart was the hardest… ❤️😮‍💨 #satisfying #shorts", "Every. Single. Shape. Fits. ✅🤯 #shorts"],
    "domino": ["I couldn't look away… 🌈😵‍💫 #satisfying #shorts", "Wait for the very last domino 👀 #satisfying #shorts"],
    "cloth": ["This cloth feels illegal to watch 😍 #satisfying #shorts", "Smoothest thing you'll see today ✨ #satisfying #shorts"],
    "galton": ["Random chaos… perfect curve?! 🤯📈 #satisfying #shorts", "Math is SO satisfying 🤯 #satisfying #physics #shorts"],
    "pendulum": ["Watch them line up again… 😮‍💨 #satisfying #physics #shorts", "Chaos… then PERFECT order 🤯 #satisfying #shorts"],
    "sort": ["Only 1% can solve this fast 🧪🧠 #satisfying #shorts", "My brain needed this 🧪😌 #satisfying #shorts"],
    "xylo": ["Turn the sound ON 🔊🎶 #satisfying #asmr #shorts", "Every bounce plays a note 🎵🤯 #satisfying #asmr #shorts"],
    "boxfill": ["Will it fill to the very top? 😳🌈 #satisfying #shorts", "It filled PERFECTLY… 🤯🌈 #satisfying #asmr #shorts"],
    "funnel": ["Which colour lands last? 🌀👀 #satisfying #shorts", "So hypnotic I watched it 10 times 🌀😵‍💫 #satisfying #shorts"],
    "tetris": ["Zero gaps. Not one. 🧩🤯 #satisfying #shorts", "The last piece was SO close… 🧩😮‍💨 #satisfying #shorts"],
    "ring": ["Will it escape? 😳🎶 #satisfying #asmr #shorts", "Every bounce is a note… wait for it 🎵 #satisfying #shorts"],
    "magnet": ["The last magnet was SO satisfying 🧲😮‍💨 #satisfying #shorts", "Click… click… PERFECT 🧲🤯 #satisfying #asmr #shorts"],
    "spiral": ["Room for exactly ONE more… 🌀😳 #satisfying #shorts", "This marble run ends PERFECTLY 🌈🤯 #satisfying #asmr #shorts"],
    "lock": ["Only ONE key opens it 🔑😳 #satisfying #shorts", "Wait for the click… 🔐😮‍💨 #satisfying #asmr #shorts"],
    "gears": ["One gear missing… ⚙️😳 #satisfying #shorts", "Wait for the big gear to turn ⚙️😮‍💨 #satisfying #asmr #shorts"],
    "press": ["The press made a PERFECT heart 💗🤯 #satisfying #shorts", "Every shape fits EXACTLY 😮‍💨🍬 #satisfying #asmr #shorts"],
    "stacker": ["The tiniest ring fits EXACTLY 🤏🌈 #satisfying #shorts", "Why is the wobble so satisfying? 🌀😮‍💨 #satisfying #asmr #shorts"],
    "cube": ["Not a single gap… in 3D 🧊🤯 #satisfying #shorts", "The last piece fits EXACTLY 🧩😮‍💨 #satisfying #asmr #shorts"],
}
# 08/12: a new skin IS the hook (title names the new material / look): keep the skin title
new_look = bool(skin) and skin != SKIN_DEFAULT.get(concept) and concept in ("fit", "tetris")
if concept in TITLE_HOOKS and rng.random() < 0.65 and not new_look:
    title = rng.choice(TITLE_HOOKS[concept])
if (concept, pov) in POV_TITLES and rng.random() < 0.6 and not new_look:
    title = rng.choice(POV_TITLES[(concept, pov)])
# never reuse a title (user feedback 17/11): fall back to generic variants if the picked one already exists
prev_titles = set()
for j in glob.glob(os.path.join(ROOT, "shorts", "s*.json")):
    if os.path.basename(j) != name + ".json":
        try:
            prev_titles.add(json.load(open(j))["title"])
        except Exception:
            pass
if title in prev_titles:
    for alt in TITLE_HOOKS.get(concept, []) + ["Wait for the ending 😮‍💨 #satisfying #shorts", "Turn the sound ON 🔊✨ #satisfying #asmr #shorts",
                "Your brain will love this 🧠✨ #satisfying #shorts", "Watch till the end 👀🌈 #satisfying #shorts",
                f"Satisfying 3D {concept} #{idx} ✨ #shorts"]:
        if alt not in prev_titles:
            title = alt
            break
desc += "Subscribe to @SatisFit3D for more satisfying 3D simulations!\n#satisfying #oddlysatisfying #3danimation #physics #asmr #shorts"
shutil.copy(os.path.join(sd, "final.mp4"), os.path.join(ROOT, "shorts", name + ".mp4"))
if pov:
    meta["pov"] = pov
if skin:
    meta["skin"] = skin
json.dump(dict(name=name, concept=concept, title=title, description=desc, **meta),
          open(os.path.join(ROOT, "shorts", name + ".json"), "w"), ensure_ascii=False, indent=1)
print("READY", name, title)
