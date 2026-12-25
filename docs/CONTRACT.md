# How the parts fit

Rules, catalog and player have no DOM and run in Node. Tests: `npm test`.

| File | What it holds | Change here |
|---|---|---|
| `js/catalog.js` | every item: id, branch, needs, price per level, text, key, model | prices, item text |
| `js/levels.js` | what each level changes in `CFG` | difficulty |
| `js/sim.js` `CFG` | base numbers, enemy health, payouts (`CFG.pay`) | base balance |
| `js/player.js` | saved player, buying, equipping, starting and finishing a level | |
| `js/weapons.js` | weapon numbers and behaviour | weapon balance |
| `js/powers.js` | automatic upgrades and abilities | power balance |
| `js/shots.js` | anything that flies | |
| `js/slots.js` | model slot for each item | finished models |

## Player

    { v: 1, money, level, rounds, owned: { shovel: 2 }, picks: { demon: ['melee'] }, slots: ['broom', 'shovel', null] }

All pure. They return a new player and never change the old one.

- `newPlayer()`, `load()`, `save(p)`, `erase()`, `clean(raw)` (repairs a bad save)
- `canBuy(p, id, option)` gives `{ ok: true, price, level }` or `{ ok: false, why, price }`. `why` is `unknown`, `max`, `locked` (with `needs`), `money` (with `short`) or `option` (the item has `options` and none was picked).
- `buy(p, id, option)` gives the same, plus `player`.
- `equip(p, id, slot)` puts an owned weapon in slot 0 to 2. `id` null empties it. A weapon already in another slot swaps. The broom is a weapon like any other. With all three empty the ranger holds the broom.
- One level of an item unlocks what comes after it. All of `needs` are required.

## A level

    const sim = startLevel(player, seed, cfgOverride);   // same inputs, same round
    while (!sim.done) sim.step(1 / 60, inp);
    player = finishLevel(player, sim.result());          // a result pays once

`result()`: `{ round, level, passed, turtles, saved, lost, time, hits, defeated, by: { itemId: count }, pay: { lines: [{ id, label, note, amount }], total } }`. A failed level pays too, and is played again.

`inp`: `mx mz` move, `ax az` aim point, `down` attack held, `press` attack tapped. `slot` 0 to 2 changes weapon. `dash slam mecha god` are set true on the key press. The rules set `press`, `slot` and those four back.

Readable: `sim.arms.now`, `sim.arms.list[i]` = `{ id, level, cool, wait, range, area, away }`. `away` is true while a thrown weapon is not in the hand. `sim.powers.dials` = `{ dash: { cool, wait, on } }`. `cool` 0 is ready. `sim.powers.god` and `.mecha` are described in `js/powers.js`.

A swing is `sim.ranger.act` = `{ k: 'swat'|'heavy', t, side, id, combo }`, and `sim.arms.moves()` has its timings. `combo` 0 to 2 is only on the Buster Sword. `sim.ranger.shotAt` is `sim.t` at the last shot or horn.

In a script: `playLevel(player, seed, bot)` from `tools/bots.mjs`. In the browser on `#test`: set `game.player`, call `game.begin()`, then `game.tick(1/60)`.

## Events on `sim.ev`

Old ones stay. New: `defeat {kind, src}`, `hit` has `src light out`, `fire {kind, src, x, y, z, yaw}`, `shotend`, `boom {x, z, r, src}`, `caught`, `equip {id, slot}`, `crash {x, z}` (hammer), `horn {x, z, r}`. `src` is always the item id.

From powers: `dash {x, z}`, `jump {x, z}`, `land {x, z, r}`, `bite {x, z}`, `eat {x, z, kind, poison}`, `god {state}`, `mecha {state}`. Enemies going to a bait are in state `lure`, then `eat`.

`node tools/powers.mjs` compares each power on its own. `node tools/career.mjs worth 5` does it for every item.

## Models

Until a slot in `js/slots.js` has a `file`, the game draws a placeholder. To swap one in, put the file in `models/` and set `file: 'name.gltf.json'`. Nothing else changes.

- `.gltf.json` with one embedded base64 buffer, as `art/pack.mjs` writes. No `.glb`.
- Metres, +y up, +z forward. The game never rescales a finished model.
- `held`: +z is the business end or barrel. Origin at the butt of the handle, or at the rear grip for guns. The hands hold the z axis at `grip.left` and `grip.right` metres. Handle radius near .02.
- `shot`: origin at the centre, flying toward +z.
- `body`: origin on the ground between the feet.
- `worn`: origin where it touches the shell or head.
- `prop`: origin on the ground.
- An empty named `muzzle` sets where shots start on screen.
- `held`: a blade's cutting edge faces -y. A mesh or group named `food...` in a snack is hidden when the bowl is empty.
- `look: 'toon'`: vertex colours, 8-bit RGBA. Alpha is how much light and shadow apply (255 normal, 0 glows). No textures. `look: 'own'` keeps the file's materials.
- Animation clips by name if the model has them: `idle`, `move`, `attack`.
- Under 3,000 triangles for held, worn, shots and props. Under 8,000 for bodies in toon.

The turtle god and the mecha have their own drawing files, `js/god.js` and `js/mecha.js`. They read `sim.powers.god` and `sim.powers.mecha` and never change them. Hand them over with `setGod(draw)` and `setMecha(draw)` from `js/gear.js`, before `createView`. `draw(state, dt, time)` runs every frame, with `state` null when it is away, so hide the model then. The god's `draw` returns `[x, y, z]` of its mouth. The game marks the ranger when the god hides her. It uses rough sizes for that, in `hidden()` in `js/view.js`.

The mecha's `draw` returns where its guns are, in world space, after it has moved this frame:

    { gun: [x, y, z], pods: [[x, y, z], ...], covers: true }

- `gun`: the muzzle that fires now. `state.side` is 1 for the left arm (local +x) and -1 for the right. Muzzle flashes and bullets start here, then join the real path within a few metres. Hits don't change.
- `pods`: rockets start at these in turn. Without `pods` they start at `gun`.
- `covers`: true while it hides the ranger. She is not drawn then. Set it when the falling mecha reaches her head, and clear it when the leaving mecha is above her. Without it the game goes by time.
- All are optional. With nothing returned, shots start where the rules put them. You may return the same object every frame.

The wave, the water jet, the camera and the sounds are already in `js/fx.js`, `js/view.js` and `js/sound.js`.
