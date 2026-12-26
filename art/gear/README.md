# Gear concepts

Three ideas for every weapon, ally and trap, drawn two ways: a big Blender picture, and the same shape in the real game. `gear.py` and `stage.mjs` say how to run them. The game uses four: Davy's Doorknocker, Night Patrol, Old Snapper and a plain shovel (`pack.py`).

**The rest are saved as possible other looks.** Zach picked the store board's models for everything else and wants these kept: players might unlock them later, for example with achievements. That is an idea, not a plan. Nothing in the game knows about it. `names.json` has every design's name and pitch.

- `<weapon>.py` builds the designs. `moves/<weapon>.js` has the attack for each one.
- `models/<design>.json` is written by `python3 <weapon>.py <design> game`. Don't edit it.
- Needs Python with `bpy` 5.3, `numba`, `scikit-image` and `pillow`, plus Playwright. The sky is `studio_small_08` from Poly Haven (CC0), at `/work/hdri/studio_small_08.hdr`.
