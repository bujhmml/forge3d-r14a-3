# Three.js reconstruction from prompt images

Each prompt image is drafted and rewritten by the newest supported models through the competition witness, within the
cost limit, and every round is checked against the photo on renders. The object gets the tilt that goes with the height
the photo was taken from, or the one whose renders look most like the photo.

Entry point: `main.py` -> `async generate(image, seed, witness) -> str | None`. The modules are written by `miner404/`,
which keeps its plans in `miner404/versions.py`; its sources are in the credits.

## What runs for one image

- The draft is written from the photo alone by gpt-6.3-astra at high effort, with a note on the underside the photo
  implies. gpt-6.2-sol at medium effort then lists up to six weaknesses of the draft against the photo, and the first
  round gets that list. When the draft call is recorded as failed twice, the photo goes through our longer schedule
  instead: a gpt-6.2-sol draft at high effort, then up to 14 rounds and two tail rounds.
- Two separate lines start from that draft. Each has three rounds on gpt-6.2-sol at high effort that edit the module by
  numbered lines. The first line follows our notes: materials and shape first, then what usually costs most in a
  comparison, then whatever differs most. The second line has no notes and fixes what it finds itself. Every round
  keeps its result only if a check by gpt-6.1-terra at medium effort on front views does not rate it worse.
- gpt-6.1-terra at medium effort then compares the two finished lines with the photo on the four front views, every view
  in both orders, and the better line goes on. Credits for these questions are held back before each round.
- The late edit: gpt-6.3-astra at high effort, or at medium effort when a high one does not fit, adds or sharpens small
  visible details that are left out or simplified, the most visible one first, by numbered lines. It is asked for at most
  12,000 tokens, and for less when the credits left would cut a longer reply. One such edit is made: the next one is tried
  only when the one before gave no module, and one edit of the same kind goes to gpt-6.2-sol at high effort when none did.
  An edit by gpt-6.3-astra stays unless a check by gpt-6.2-sol at high effort rates it worse by 1.5 points or more on
  average over the two front views, and an edit cut off by its cap keeps the blocks it finished. The credits for this edit,
  its check and the camera question below are set aside first: the second line starts, and goes on, only while they still
  fit. A line whose rounds were all turned down is not chosen over one that moved on.
- The other plans in `ABOVE_PLANS` are kept for comparison: `kuh` runs one line, one short gpt-6.3-astra edit and then up
  to six different last changes of the same module, and picks among them.
- A helper library (`miner404/factory.js`) is placed in front of every module; the writer is told how to call it for
  materials with procedural surfaces, rounded and turned parts, tubes, repeated parts and seams. The library has a
  built-in 5x8 pixel font: when the photo's text read finds text, the writer is told to draw each item with that font
  (other scripts by hand) on the part that carries it.
- The first text read also says whether the main object is soft or organic (plush toys, fabric, cushions, food, plants,
  animals). For such an object the helper library and its description are left out for the whole chain, and the
  writer builds every part, its text included, in plain THREE code.
- While the module is built, the wrapper tilts an object less than half as high as it is wide 15 degrees toward the
  cameras (30 degrees when it is under a fifth as high), and a very flat piece that the photo shows face-on is built
  standing on its edge. When the rounds end, a low object gets 15, 22 or 30 degrees by how well its level front outline
  matches the photo (`miner404/angle.py`), and a mid-height object seen clearly from above in the photo gets 15 to 30
  degrees (`miner404/tiltpick.py`).
- One gpt-6.2-sol call at high effort reads off a 1328 x 1328 photo by how many degrees the camera stands above the
  object, from the ellipses of round rims and the foreshortening of flat tops (`miner404/camera.py`). The module, stood
  level and measured from the front and the side, gets the tilt that goes with that height: an object less than half as
  high as it is wide the angle of the camera, out of 15, 22, 30 and 38; one up to 0.65 as high 8 degrees less,
  out of 8, 15 and 22; a taller one 8 degrees when the camera is above 12 degrees, 15 when it is above 19.5 and none
  otherwise.
  The question is asked before the last edit, so that edit compares the photo with the module as it ships.
- Pieces less than a quarter as deep as they are wide, photos without a readable answer and all other photos go by renders:
  the finished module is rendered from four fixed front cameras at a few angles: a low object at its
  own angle and every higher one of 15, 22 or 30 degrees, a tall object that is not long and thin at 0 or 8 degrees.
  For a 1328 x 1328 photo, a mid-height object that still stands level ships at 15 degrees without this pick.
  One gpt-6.2-sol call at high effort marks every view against the photo, and the angle with the lowest total ships
  (`miner404/lean.py`). A mid-height object keeps its angle. That call runs only on credits the rounds left unused.
  Tilting changes only the pose in the unit cube: shape, parts and materials stay the same, and the module is centered
  and scaled uniformly afterwards.
- A module that runs but shows nothing from any camera counts as broken and goes to the repair call.
- When the photo's outline cannot be cut cleanly (polished metal, glass, white parts), rounds 3-5 start with the parts:
  every distinct part the photo shows is added, moved or reshaped before any other change.

### Failed calls in `miner404/`

- Every call that is not on gpt-6.1-sol, and every call at max effort, has a spare: the same request on gpt-6.1-sol
  (at xhigh instead of max). When the witness records such a call as failed (a provider error, an unusable reply, or a
  capture that failed), the spare is sent in its place. A failed capture of such a call is first sent once more (at
  most once per image) before its spare.
- A structured call (a check or a text read) is sent again after waits of 5, 10, 15 and 20 seconds when it meets an
  overload or an HTTP 5xx error. When such a call on gpt-6.2-sol is still recorded as failed, its spare decides and
  every later gpt-6.2-sol call of the image goes to gpt-6.1-sol instead.
- Every call planned on gpt-6.2-astra goes out on gpt-6.3-astra at the same effort and output cap. A gpt-6.3-astra call's spare is the same request on gpt-6.2-astra, whose own spare is on
  gpt-6.1-sol. The gpt-6.3-astra draft has no spare: when it is recorded as failed twice, the draft goes out on gpt-6.2-sol at high effort
  and round 1 is no longer left out. After two later gpt-6.3-astra calls of an image are recorded as failed, every later
  astra call of that image goes to gpt-6.2-astra.
- gpt-6.3-astra reasons at high effort where gpt-6.2-astra did not, so every gpt-6.3-astra call below xhigh effort
  gets its own output cap: 30,000 tokens for a draft or the round-1 rewrite, 1.15 times the module plus 6,500 tokens for
  a later rewrite (at least 18,000), 0.75 times the module plus 6,500 tokens for an edit (at least 14,000), never above
  30,000. Such a call is sent with its full cap or not at all. An edit by numbered lines gets 22,000 tokens at high
  effort and 11,000 at medium, and less, down to 11,500 and 6,000, when the credits left do not cover more. When the gpt-6.2-astra
  spare of a failed gpt-6.3-astra call no longer fits the limit, the gpt-6.1-sol spare goes out in its place.
- A spare of a call admitted at its exact price is admitted the same way.
- A preview the renderer does not save is treated as a time-out at most four times per image; the fifth ends the rounds
  and the latest module that rendered ships, unless it stretches its whole object.

## Budget

`miner404/pricing.json` holds the published price table, 3,000,000 credits and 60 calls per image. Every call is sent only if its worst case at its full output cap, with what the image has spent and holds for calls
in flight, stays under the limit (`miner404/budget.py`).

## Live run

```sh
uv venv --python 3.13 .venv-live
uv pip install --python .venv-live/bin/python -r requirements.txt
git clone --branch miner-runtime-v0.1.5 --depth 1 https://github.com/404-Repo/404-gen-subnet.git ../404-sdk
```

Create `witness.json` next to `main.py`, with `witness_url` set to `https://witness.subnet404.xyz` and
`proof_parameters` set to the absolute path of `404-sdk/witness-server/verifier/params`. Then:

```sh
.venv-live/bin/python main.py --prompts prompts.txt --seed PUBLISHED_SEED --wallet-name NAME --wallet-hotkey HOTKEY
```

## Credits

The pipeline is the public round-12 submission
[yzhang-master/sn17-miner-r12a](https://github.com/yzhang-master/sn17-miner-r12a) at b81e626, taken as published:
the plan, the draft review, the helper library, the checks, the budget lines and the tilt while building are its work.
It derives from bottleneck-earbud/wheatear-tarn-knowe (MIT License, see `NOTICE.md`).

The library's font and lettering calls, and the lettering lines added to the photo's text, are taken from the public
round-12 submission [admiral223/Cruiser](https://github.com/admiral223/Cruiser) at f578d40, whose library file is copied
as published.

The tilt pick at the end (`miner404/lean.py`) is taken from the public round-12 submission
[taohunter251/nightingale-ness-scar](https://github.com/taohunter251/nightingale-ness-scar) at acc53e6; we reworded the
angle call's request, keep mid-height objects as they are, offer low objects only their own and higher angles and tall
objects 0 or 8 degrees.

The spare calls on gpt-6.1-sol, the lost-model switch and shipping the latest rendered module after the fifth preview
give-up follow our own round-10 to round-13 submissions.

`miner404/patch.py` and the SEARCH/REPLACE edit format come from kaito0311/3d-gen-sub (MIT License, see `NOTICE.md`).

The gpt-6.2-astra edit of round 12 is switched on as in the public round-11 submission
[every523Thing/sorrel27](https://github.com/every523Thing/sorrel27) at 2a21851.

The parts-first line of rounds 3-5 is taken from the public round-12 submission
[taohunter251/nightingale-ness-scar](https://github.com/taohunter251/nightingale-ness-scar) at acc53e6.

The parts step of the last rounds, the late edits by parts on gpt-6.3-astra, the edits by numbered lines and the rescue
of an edit that breaks the module are taken from the public round-13 submission
[Olauge-Secret/knot-gill-scar](https://github.com/Olauge-Secret/knot-gill-scar) at 00b9214.

The check of the time a module needs to build its geometry (`miner404/geocost.py`), the step back to a lighter earlier module
and counting a texture that is built once only once come from the same submission.

Keeping an unfinished edit only when both close-up comparisons are at least as good and one is better is taken from the
public round-13 submission [bottleneck-earbud/sedgewarbler-tarn-wick](https://github.com/bottleneck-earbud/sedgewarbler-tarn-wick)
at 97dbca8; spending the late edits up to the hard limit is taken from
[bottleneck-earbud/plover-gill-brae](https://github.com/bottleneck-earbud/plover-gill-brae) at 44dc44e; the smallest reply
a full rewrite may be sent with is taken from [admiral223/Corvette-r13-v2](https://github.com/admiral223/Corvette-r13-v2)
at 92c71a8.

The late edits by small visible details, the "checked work" line of the round on maximum effort and the return to the
rest of the full schedule when not even the first late edit fits are taken from the public round-13 submission
[Olauge-Secret/redpoll-wath-scar](https://github.com/Olauge-Secret/redpoll-wath-scar) at 997840b.
