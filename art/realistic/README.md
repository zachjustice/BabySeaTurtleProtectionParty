# Realistic prototypes

Concept pictures of the turtle god and the ranger mecha as if they came from a different game. The game doesn't use anything here.

Run `python3 <name>.py hero front side back contrast` (add `--draft` for a quick look). `contrast` puts the model inside the cartoon beach from `../concepts/contrast.js`.

Needs Python with `bpy` 5.3, `numba`, `scipy`, `scikit-image` and `pillow`, plus Playwright for `contrast`.
Pictures go to `/work/out/<name>/`. Textures and skies are CC0 files from [Poly Haven](https://polyhaven.com), kept outside the repo: `/work/tex/<asset>_<diff|rough|nor_gl|disp>.jpg` and `/work/hdri/<asset>.hdr`. The asset names are in the scripts.
