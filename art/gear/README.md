# Gear concepts

Three ideas for every weapon, ally and trap, drawn two ways: a big Blender picture, and the same shape in the real game. `gear.py` and `stage.mjs` say how to run them. Nothing here is used by the game until a design is picked.

- `<weapon>.py` builds the designs. `moves/<weapon>.js` has the attack for each one.
- `models/<design>.json` is written by `python3 <weapon>.py <design> game`. Don't edit it.
- Needs Python with `bpy` 5.3, `numba`, `scikit-image` and `pillow`, plus Playwright. The sky is `studio_small_08` from Poly Haven (CC0), at `/work/hdri/studio_small_08.hdr`.
