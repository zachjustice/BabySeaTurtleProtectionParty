# AGENTS.md

Static site: plain JS modules, no build, no npm. Pushing `main` deploys to GitHub Pages.

## Don't read
- `lib/` is Three.js 0.180.
- `models/` is base64 and images. One file can fill your context.
- Lines in `js/` are long. `grep -n` for the function, then read those lines.

## Where things are
- `js/sim.js`: rules. All balance numbers are in `CFG`. No DOM.
- `js/view.js`: drawing, animals, effects, markers, camera.
- `js/people.js`: ranger and teen movement. `js/pose.js`: bones.
- `js/paint.js`: shaders, shadows, model loading.
- `js/main.js`: input, screens, prompts. `index.html`: all other text and CSS.

## Check your work
- Balance: `node tools/tune.mjs 100`. Threats at once: `node tools/one.mjs`.
- Browser: open `index.html#test`. The game stops running by itself and exposes `window.game`. Call `game.begin()`, then `game.tick(1/60)` per frame. The random seed is fixed.
- To time drawing, call `readPixels` after each frame. `finish()` returns too early.

## Keep
- Level 1 has one threat at a time.
- On-screen text is short and plain.
- Nothing loads from other sites. No `.glb` files. The Claude artifact viewer blocks both.

## Speed
- Use the materials in `paint.js`. Three's own lit materials are much slower.
- Things that move go on layer `LIVE`, things that don't go on `STILL`. `STILL` shadows are drawn once, at load.
- `ground.webp` has the props' and grass's shadows painted in. If you move a prop, its old shadow stays until you bake a new picture.
- Characters have about a sixth of their original triangles. Commit 5a3d1ea has the originals. The scripts that built, cut and baked them are not in this repo.
