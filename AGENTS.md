# AGENTS.md

Static site: plain JS modules, no build step. Pushing `main` deploys to GitHub Pages.

## Don't read
- `lib/` is Three.js 0.180. `art/node_modules/` is build tools.
- `models/` is base64 and images. One file can fill your context.
- Lines in `js/` are long. `grep -n` for the function, then read those lines.

## Where things are
- `js/sim.js`: rules. All balance numbers are in `CFG`. No DOM.
- `docs/CONTRACT.md`: items, saved player, starting a level, events, model slots. Read it before adding an upgrade, a level or a model.
- `js/flow.js`: what happens between levels (result, store, equip, undo). No DOM. Tests: `tests/flow.test.mjs`.
- `js/store.js`, `css/store.css`: the result clipboard and the pegboard store: buttons, tags, keys. They only draw `flow.js`.
- `js/truck.js`: the 3D scene behind them. `BOARDS` says where each item hangs. A new item needs a place there and `pictures/<id>.webp` (512 by 512, see-through).
- `js/view.js`: drawing, animals, effects, markers, camera.
- `js/gear.js`: weapons in the hands, shots, turtle gear, demons, god, mecha, and loading their models. `js/effects.js`: weapon and power effects. `js/signature.js`: the ninja sword's copies and the Buster Sword's fangs. `js/fx.js`: smoke and spray for the god and the mecha. `js/hud.js`: weapon bar and ability buttons.
- `js/people.js`: ranger and teen movement. `js/pose.js`: bones.
- `js/paint.js`: shaders, shadows, model loading.
- `js/main.js`: input, screens, prompts. `index.html`: all other text and CSS.

## Check your work
- Rules: `npm test`.
- Upgrades and later levels: `node tools/career.mjs` (`levels`, `worth 5`). Level 1 balance: `node tools/tune.mjs 100`. Threats at once: `node tools/one.mjs`.
- Browser: open `index.html#test`. The game stops running by itself and exposes `window.game`. Call `game.begin()`, then `game.tick(1/60)` per frame. The random seed is fixed.
- Result and store screens: `node tests/browser/flow.mjs [folder for screenshots]`. Lost 3D picture in a level: `node tests/browser/lost.mjs`. Both need Playwright on the machine.
- To time drawing, call `readPixels` after each frame. `finish()` returns too early.

## Keep
- Level 1 has one threat at a time.
- On-screen text is short and plain.
- Nothing loads from other sites. No `.glb` files. The Claude artifact viewer blocks both.

## Speed
- Use the materials in `paint.js`. Three's own lit materials are much slower.
- Things that move go on layer `LIVE`, things that don't go on `STILL`. `STILL` shadows are drawn once, at load.

## Change a weapon model
`models/shovel`, `hammer`, `ninja` and `buster` come from `art/gear/`. See its README, then run `python3 art/gear/pack.py`, and `python3 art/gear/picture.py` for the store pictures.

## Change another weapon, a demon, turtle gear or a snack
The store pictures and the game's models come from the same shapes, in `art/board/items.js`. See `art/board/README.md`. Change both together. The AK-47 is the exception: it is drawn by `STAND` in `js/gear.js`.

## Change models or the beach
Never edit `models/` by hand. Edit `art/src/`, then:

    cd art && npm i && npx playwright install chromium
    node build.mjs level turtle

- No names builds everything, in about a minute.
- `level.js` places props. `world.js` has their shapes. `characters.js` has the characters.
- `level` also repaints `ground.webp` and `sea.webp`. Prop and grass shadows are painted into the sand, so rebuild `level` after changing `grass()` in `view.js` or `js/terrain.js`.
- Triangle cuts are set by `ERR` in `pack.mjs`.
