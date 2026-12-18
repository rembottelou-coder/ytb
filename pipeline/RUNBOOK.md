# SatisFit 3D — daily Short runbook

Channel: **SatisFit 3D** (@SatisFit3D), YouTube Studio channel id `UCFs5CBPK9XgrcTTJwGlugGQ`,
signed in inside the Claude desktop app's built-in browser (account of the channel owner).

## Concepts
Selection (since **08/12**, see feedback below): **1 Short out of 3 (`idx % 3 == 0`, i.e. the 19:00 one) is a winner** —
the best formats in `shorts/perf.json` (fit + tetris on 08/12, ≥ 1.3× the channel, not in the last 4 → they alternate
day after day) — **always in a NEW SKIN** (new material / colours: `SKIN_OPTIONS` in make_short.py, least-used first,
never the same as that concept's previous Short). **The 2 other Shorts are NEW**: concepts never posted on the channel go
first (strictly), then the least-used concept not in the last 6 (winners excluded). The 3 Shorts of a day are 3
different concepts. Check the `concept … pov … skin … slot …` line in run.log; force with `CONCEPT=` / `POV=` / `SKIN=` /
`SLOT=winner|explore`; `DRYRUN=1` prints the choice without rendering (a dry run for idx+1/idx+2 cannot see Shorts not
rendered yet). `soft` (old pale look) is only used when forced.
Skins: fit `marble|gold|rainbow|watermelon|orange|holo|wood` (scene.py `SKIN`; watermelon / orange have fruit flesh on the
cut faces), tetris `ombre|wood|metal|neon|candy` (c_tetris.py `SKIN`; `marble` exists but looked weak), slice `soap|sand`.
POVs: fit `classic|low` (top dropped 08/12: 2.8k / 1k vs 35–40k), tetris `multi|front|multi2`, xylo `front|follow|multi|top`
(follow = "POV: you are the ball" ride-down camera), galton `front|multi|tilt`.
Concepts: fit, soft (3-clip "Angle" / "% SOFT" formats) and single-clip scenes `c_nest.py`, `c_dice.py`,
`c_shapes.py`, `c_domino.py`, `c_cloth.py`, `c_galton.py`, `c_pendulum.py` (rainbow pendulum wave, marimba note per swing),
`c_sort.py` (ball-sort puzzle in glass tubes; added 20/11 for more variety), `c_xylo.py` (rainbow xylophone staircase, balls bounce down playing notes; added 21/11),
`c_boxfill.py` (rainbow ball rain filling a glass box / hexagon / jar in layers, multi-angle; added 24/11),
`c_funnel.py` (striped balls spiral down a gravity-well "coin funnel" into a glass tube, multi-angle; added 24/11),
`c_ring.py` (ball bouncing inside spinning neon rings with gaps, a note + colour change on every bounce, rings pop as it escapes — the viral "will it escape?" format; added 26/11),
`c_tetris.py` (candy tetrominoes glide, spin and drop into an upright board until it is filled with no gap, rows flash bottom→top; random drop-valid tiling, multi-angle; added 26/11),
**new 08/12:** `c_stack.py` (the mobile "Stack" game: slabs slide in faster and faster and stop PERFECTLY, white flash + rising
note on every drop, isometric ortho camera rising with the tower, background hue drifting, final pull-back),
`c_slice.py` (ASMR soap / kinetic-sand cutting: layered rainbow block on a wooden board, brushed-steel knife, every slice
tips over onto the previous ones with rigid-body physics, new `crunch` sound; wide → close-up → other side → fanned slices),
`c_holewall.py` ("hole in the wall", built on fit's "only ONE angle fits" recipe: a star / heart / triangle / cross races
down a corridor of walls, twists to each hole's angle at the last moment, cleared walls sink into the floor, it stops
flush in the last dark wall, front view; rider POV),
**new 10/12:** `c_pinart.py` (giant pin-art board, 24x40 = 960 pins in a deep gold-framed case: hidden shapes — sphere /
cone / pyramid / star then heart / smiley / star — push the pins out from behind, pin heads coloured by protrusion
(silver flush → rainbow), click grains for every pin that starts / stops, rising plucks, ding per shape, chord + glow on
the last; pins snap back flush row by row; 3 camera angles cut during the resets; ends flat = seamless loop),
**new 11/12:** `c_magnet.py` (magnetic balls scattered on the floor twitch, leap one by one and SNAP into a perfect square
pyramid (55) / tetrahedron (56) / standing heart (68), faster and faster; metal click + rising note + colour-tinted flash
on every snap, bloop per layer, chord + bottom→top glow at the end; `SHAPE=pyramid|tetra|heart`, `PAL=rainbow|chrome|candy`;
4 camera angles: wide, low close-up, high 3/4, front),
**new 12/12:** `c_spiral.py` (rainbow marble run: 10–12 candy balls roll in one by one from behind down a white conical
spiral track held by a gold rod + spokes; rainbow bands on the track light up and tick (descending pitch) as each ball
passes; the balls tip off at the centre and drop into a glass tube that holds EXACTLY N balls, rising pluck per landing;
the last ball stops flush with the gold rim -> rim flash, ding + chord, column glows bottom -> top; `N=`, `PAL=rainbow|sunset|ocean`,
`TRACK=white|chrome`; 4 shots: wide 3/4 from above, spiral from above, front, rim close-up for the last ball)
**new 13/12:** `c_lock.py` ("only ONE key opens it": a giant CLEAR acrylic padlock hanging in the air with 5 candy key pins +
gold driver pins + springs visible inside; 1–2 wrong keys (red / blue / chrome) slide up from below, the pins bob on the
blade (click on every ridge) but stop misaligned -> red flash, plug rattles, buzz, key pulls out; then the right key
(`KEY=gold|rainbow|chrome`, `WRONG=1|2`) lifts every pin exactly to the shear line, pins light up one by one with rising
notes, the key TURNS a quarter turn, the shackle springs open, chord + sparkle; 3 shots: front wide, pin close-up, 3/4 for the
turn. Built hanging at `Z0 = 3.6` because the floor hid the key; aqua / lime / bubblegum backdrops dropped (gold looked
green, clear acrylic vanished on pink). Lesson 13/12: keyframe moving objects on EVERY frame (or CONSTANT) — sparse LINEAR
keys made the parked keys drift into view and overlap -> black z-fighting blades; scan frames for black pixels before posting)
**new 14/12:** `c_gears.py` (clockwork gear train on a navy / teal / dark board: a gold crank gear is already turning, empty
gold pegs with faint target outlines climb in a zig-zag to a big still goal gear with a rainbow face; 6–9 candy gears
(`PAL=rainbow|candy|chrome`) fly in from the sides, spin down and SNAP onto their pegs EXACTLY in mesh (tooth phase solved
per gear: `theta_from()`), clack + thock + rising pluck + flash each, faster and faster; clockwork ticks on every tooth of
the crank (louder as the chain grows); the last gear meshes with both its neighbour and the goal -> the goal spins, its
rainbow face lights up wedge by wedge, ding + chord + sparkle, gears flash bottom -> top. 4 shots: full front, 3/4 close-up
on the middle of the chain, low angle, full front for the finale. White board (blown out, pastel gears) and wood board (zebra stripes + glare) rejected, the gold-metal crank mirrored the backdrop (now gold plastic);
the board is oversized so its edges stay out of the front shots)
**new 16/12:** `c_press.py` (hydraulic press on a conveyor: glossy candy balls sit in white moulds with a shaped cavity
(circle, square, triangle, star, heart); the belt brings them one by one under a steel press that slams down and SQUASHES
each ball until it fills its mould EXACTLY, flush with the top — the flat shape has the ball's volume (cavity depth =
ball volume / shape area); done with 2 shape keys per ball (squashed bulge -> prism of the cavity, radial mapping of a
120-segment UV sphere, so the star / triangle / square corners land on vertices); thock + squish + crunch on contact,
clack + rising pluck when flush, flash on reveal, faster and faster, heart finale with chord + sparkle; `PAL=rainbow|candy|neon`,
`BG=`; 4 shots: 3/4 wide, low side view (the bulge between plate and mould), high view (filled shapes), wide finale.
Lessons 16/12: cavity outlines must be counter-clockwise or the boolean cutter is inside-out (the heart cavity vanished);
yellow backdrops (sunny / lime) and a yellow band on top of the plate turned the chrome yellow -> steel plate, band on its side)
**new 17/12:** `c_stacker.py` (giant rainbow ring-stacking toy: glossy donuts (`SHAPE=donut`) or flat discs (`disc`) drop
onto a gold pole on a white base, biggest first; each lands tilted and WOBBLES like an Euler disk — tilt decays, precession
accelerates, one `click` per half turn rising in pitch — then slams flat: thock + rising pluck + bloop + flash; faster and
faster; the tiniest ring ends EXACTLY flush with the pole top (ding), a gold cap ball drops on (pop), chord + sparkle, glow
bottom -> top. `N=7..9`, `PAL=rainbow|sunset|ocean`, `BG=violet|electric|coral|bubblegum`; 4 shots: wide 3/4, low close-up
on the wobble, top-down down the pole (concentric circles), front finale. Lesson 17/12: the base top at z = 0 coincided
with the backdrop floor and rendered BLACK -> base raised (`BASE`), everything stands on it)
**new 18/12:** `c_cube.py` (3D TETRIS, built on the tetris "zero gaps" recipe: the 8 free tetracubes (I O T L S + the 3
twisted ones) in glossy candy colours pop in above a CLEAR gold-edged 4x4x4 cube, tumble a quarter / half turn into their
orientation and drop straight in, faster and faster (stagger 15 -> 8 frames), thock + rising pluck + flash per landing;
the tiling is random but always drop-valid (filled in z,y,x order, each piece contiguous per column, resting on filled
cells, nothing above it). A gold-rimmed glass lid drops on flush (clink), layers glow bottom -> top with rising notes,
chord + sparkle. `PAL=rainbow|gradient|sunset`, `SIZE=`, `NZ=`, `BG=violet|coral|bubblegum` (electric / aqua dropped: blue
pieces melted into the backdrop); 4 shots: 3/4 from above, low close-up through the glass, top-down, 3/4 other side)
(helpers in `common.py` incl. `stained_wood()`, sounds in `sfx.py` incl. `crunch` / `bloop`,
composited by `compose_generic.py` with SFX synced to `events.json`). Quick preview of any scene:
`STEP=30 python3 pipeline/c_dice.py /tmp/x 1 0.2 4` renders every 30th frame at low quality (`FSTART=`/`FEND=` for one frame;
fit: `SKIN=gold NOSKIP=1 python3 pipeline/scene.py <dir> 0 1 0.25 12 84 5 oak 9 28 28`).
**Keep innovating (08/12):** when the DRYRUN shows that no never-posted concept is left for the "new" slots, build ONE new
`c_<name>.py` that day before rendering (at most one per day; ideas below), preview it with `STEP=`, fix what looks
wrong (camera hidden by objects, invisible materials, glare), register it in make_short.py (`ALL`, `WEIGHTS`, `HOOKS`,
`TITLE_HOOKS`, title/desc block) and the Concepts list here. If it can't be made to look good in time, skip it and use
the normal pick — never post something broken. Ideas never done yet (pin-art board done 10/12, magnetic balls done 11/12, spiral marble run done 12/12, lock & key done 13/12, gears clockwork done 14/12, hydraulic press done 16/12, ring stacker done 17/12, 3D tetris cube done 18/12): jelly cubes
squeezed through a grid (softbody), beads pouring into a heart-shaped mould, ball bouncing in a rotating hexagon,
combination lock dial, coin pusher, colour-sorting conveyor, origami fold.

## User feedback (keep applying every day)
- 08/12: "pour les vidéos à venir, diversifie, là ça devient très redondant, on poste tout le temps pareil. Ce qui marche
  le plus c'est le format tetris et la boule qui tombe (fit), donc tu peux rester autour de ça mais innove : nouvelles
  couleurs, d'autres matières pour la boule qui tombe, et ensuite innove pour d'autres vidéos, du jamais vu sur la chaîne".
  → winners down to 1 Short a day and always in a new skin (fit: marble / gold / rainbow / watermelon / orange / holo;
  tetris: ombre / wood / metal / neon), 2 Shorts a day are new formats (stack, slice, holewall added 08/12; keep adding
  one when none is left, see Concepts). Never post two days running with the same look.
- 01/12: "on peut faire mieux, continue de diversifier, appuie-toi sur ce qui fait le plus de vues sur la chaîne, des
  différents pov, en bref améliorer". Data (01/12): fit 38k / 35k, tetris 33k / 29k, xylo 30k / 28k, galton 27k; ring 9.6k;
  everything else 0.3–4k. → winner formats get 2 of 3 daily slots, always with a new POV / variant (see Concepts), the 3rd
  slot keeps exploring. Next steps proposed to the user: new formats built from the winners' recipe (a clear challenge +
  a note on every hit + a perfect ending), POV variants for more concepts, series titles.
- 26/11: "continue d'améliorer, de varier, faire des trucs qui motivent à rester dessus car ça interpelle et apaise le
  cerveau… on fait des vues mais pas assez". Studio data (26/11) — views / % "Ont continué de regarder" (vs swiped):
  fit "So close at 5°…" 38k / 69 %, xylo "Every bounce is a note" 27k / 56 %, galton "Pure chaos becomes a perfect curve"
  26k / 55 %, dice "Every dice lands on SIX" 8.5k / 41 %; most others ~1–2k with 21–40 % (boxfill 23 %, dice-tray 21 %,
  domino 31 %). Shorts under ~45 % "stayed" never take off → the FIRST SECOND decides. What the pipeline now does:
  - `compose_generic.py`: drops the frozen lead-in frames and starts ~8 frames before the first action (TRIM, HOOK_PRE),
    ends ~1.2 s after the finale (TAIL) and crossfades the last 8 frames into the first one → seamless loop / rewatches;
  - `make_short.py`: a question / challenge caption burned in from frame 1 (`HOOKS`), hook-style titles 65 % of the time
    (`TITLE_HOOKS`: tension, impossible outcome, "sound ON"), concepts weighted by real performance (`shorts/perf.json`,
    `perf_factors()`: fit ×2.5, xylo ×2.2, galton ×1.6 …) while the variety rules (none of the last 6, least-used first) stay;
  - new concept `ring` (note on every bounce + suspense). fit (best performer) is fine to use with its current look.
  - Keep refreshing `shorts/perf.json` (step 0 below) so the weighting follows what works.
- 24/11: "pense à varier, là c'est redondant — ce que tu fais est très bien, garde-le, mais varie : par ex. les boules sous
  différents angles qui rentrent dans une boîte… inspire-toi d'autres chaînes YouTube". Done: two new concepts inspired by
  the big satisfying-3D channels (ball rain into a container, coin-vortex funnel) and a **multi-angle** helper
  `multi_camera(shots)` in `common.py` (camera cuts wide → top-down → close-up → wide via timeline markers, a soft whoosh on
  each cut). Keep all existing concepts in rotation. Next ideas for more variety (add one `c_<name>.py` at a time): marble
  run / tube slide, softbody jelly cubes squeezed through a grid, beads pouring into a heart-shaped mould, (Tetris: done 26/11), balls in a rotating hexagon, kinetic-sand cutting; retrofitting `multi_camera` into dice/shapes/sort.
  Don't use motion blur together with `multi_camera` (black artefacts on the frame after each cut).
- 17/11: "à chaque fois ce sont toujours les mêmes vidéos, varie vraiment" → 3 different concepts per day, none from the previous 6 Shorts, titles never repeated.
- 20/11 (variety): with 8 concepts the "not in the last 6" rule left only fit/soft (old look) every other day, so two new
  concepts were added (pendulum, sort). Adding a new `c_<name>.py` scene is the best way to keep things fresh: register it in
  `make_short.py` (ALL, WEIGHTS, title/desc block); never-used concepts are picked first automatically.
  Glass tip: refractive glass renders black/dark at our bounce counts — use transparent+fresnel gloss and
  `ob.visible_glossy = ob.visible_shadow = False` (see `c_sort.py`).
- 18/11: "plus de couleurs, insister sur les bruitages satisfaisants, des trucs qui changent de ceux d'aujourd'hui, le but c'est vraiment *satisfaisant*, que ça stimule la tête".
  What the pipeline now does for this (concept scenes `c_*.py` + `compose_generic.py`):
  - colours: saturated candy `RAINBOW` (10 hues), vivid backdrops (`VIVID` / `pick_bg()`), "Standard" view transform
    with -0.5 exposure (AgX was washing colours to pastel), +18 % saturation in compositing (`SAT=`), rainbow-gradient cloth;
  - sound: stereo mix with per-event panning + light reverb + soft-clip (louder, headphone ASMR feel); new sounds
    `pop`, `sparkle`, `chord` (big final chord); every landing gets a rising pluck melody; finales are `chord` + `sparkle`;
  - motion: slow camera push-in over the clip (`PUSH=1.06`).
  When checking frames, reject a Short that looks pale/pastel or whose sound is only a few weak clicks.
  (fit / soft still use the older `scene.py` / `compose.py` look — upgrade them the same way before using them again.)

## 0. Refresh performance stats (once per daily run, ~1 min, read-only)
In the built-in browser open `https://studio.youtube.com/channel/UCFs5CBPK9XgrcTTJwGlugGQ/videos/short`, wait ~5 s, run:
```js
[...document.querySelectorAll('ytcp-video-row')].map(r => [r.querySelector('#video-title')?.innerText,
  (r.querySelector('.tablecell-views')?.innerText || '').replace(/\s/g, '')]).filter(x => x[0] && /^\d+$/.test(x[1]))
```
save the result as JSON in the scratchpad and run `python3 pipeline/update_perf.py <file>`; commit `shorts/perf.json` with the
first Short of the day. (Optional: a video's "% Ont continué de regarder" is on
`studio.youtube.com/video/<id>/analytics/tab-overview/period-default`; add it as a 3rd column.)
Skip this step if the browser is unreachable.

## 1. Render the next Short (cloud workspace)

```bash
pip install --break-system-packages bpy numpy pillow   # bpy ~ Blender 5.x, CPU Cycles
cd <repo> && nohup python3 pipeline/make_short.py > pipeline/run.log 2>&1 &
```
Takes ~25–35 min on 2 CPUs. Poll `tail pipeline/run.log` until it prints `READY sNN <title>`.
Output: `shorts/sNN.mp4` (1080x1920, ~8 s, with synthesized SFX) and `shorts/sNN.json` (title + description).
Look at a few frames before publishing (e.g. `ffmpeg -i shorts/sNN.mp4 -vf "select='eq(n\,60)+eq(n\,200)',scale=270:480,tile=2x1" -frames:v 1 /tmp/x.jpg`).

## 2. Push the files to GitHub (they are fetched by the browser from raw.githubusercontent.com)

```bash
git add shorts/sNN.mp4 shorts/sNN.json && git commit -m "Add short sNN" && git -c push.negotiate=true push origin HEAD
```

## 3. Upload in YouTube Studio (built-in browser, no native file dialog needed)

1. Navigate to `https://studio.youtube.com/channel/UCFs5CBPK9XgrcTTJwGlugGQ/videos/upload?d=ud`, wait ~4 s.
2. Inject the file with javascript:
   ```js
   const b = await (await fetch('https://raw.githubusercontent.com/rembottelou-coder/ytb/main/shorts/sNN.mp4')).blob();
   const dt = new DataTransfer(); dt.items.add(new File([b], 'sNN.mp4', {type:'video/mp4'}));
   const inp = document.querySelector('ytcp-uploads-file-picker input[type=file]');
   inp.files = dt.files; inp.dispatchEvent(new Event('change', {bubbles:true}));
   ```
3. Set title + description (contenteditable boxes): for each of
   `document.querySelectorAll('ytcp-uploads-dialog #textbox')` [0]=title, [1]=description:
   `el.focus(); document.execCommand('selectAll'); document.execCommand('insertText', false, TEXT)`.
   Verify with `.innerText`.
4. Audience: click the radio "Non, elle n'est pas conçue pour les enfants"
   (`find` it by that text and click it, or in JS: the `tp-yt-paper-radio-button` whose innerText contains "pas conçue").
5. Click `#next-button` three times (2 s apart). On the Visibility step, SCHEDULE for 18:00 (Paris) the same day:
   - click the "Programmer" section header (find "Programmer") to expand it;
   - date: `document.querySelector('ytcp-uploads-dialog #datepicker-trigger').click()`, then focus
     `ytcp-date-picker input`, select it, `execCommand('insertText', false, '<D> <mois abrégé>. <YYYY>')`
     (format shown, e.g. "17 nov. 2026"), then press Return with the browser `computer` key tool (a JS keydown is ignored);
     check `#datepicker-trigger` innerText shows the new date;
   - time: focus `ytcp-uploads-dialog #time-of-day-container input`, select, insertText "18:00", press Return (computer key);
   - click `#done-button` (label "Programmer"). The dialog then says "Vidéo programmée ... à 18:00".
   If it's already past 17:50 when you reach this step, publish immediately instead (radio `name="PUBLIC"`, then `#done-button`).
   **If the browser pane is hidden** (`document.hasFocus()` false), `execCommand`/typed keys do nothing. What works then:
   - title/description: `find` "Ajoutez un titre" / "Présentez votre vidéo" and use `form_input` on those refs (verify `.innerText`);
   - schedule: `find` "Programmer" and click that ref (the JS `#visibility-title` click doesn't expand it); click `#datepicker-trigger`,
     screenshot, click the day number in the calendar; click the time input (opens a list of 15-min slots), `scroll_to` the
     `find "18:00"` option ref, take a NEW screenshot and click the option by coordinate; verify the fields show the right values.
6. Read the share link from the dialog (`[...document.querySelectorAll('a')].map(a=>a.href).find(h=>h.includes('youtube.com/shorts'))`), close it.
7. Append `{name, url, date, scheduled}` to `shorts/posted.json`, commit, push.
