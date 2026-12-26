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

    { v: 1, rev: 2, money, level, rounds, owned: { shovel: 2 }, picks: { demon: ['melee'] }, slots: ['broom', 'shovel', null] }

All pure. They return a new player and never change the old one.

- `newPlayer()`, `load()`, `save(p)`, `erase()`, `clean(raw)` (repairs a bad save)
- `canBuy(p, id, option)` gives `{ ok: true, price, level }` or `{ ok: false, why, price }`. `why` is `unknown`, `max`, `closed` (with `needs`, the attacks to buy first), `locked` (with `needs`), `money` (with `short`) or `option` (the item has `options` and none was picked).
- `buy(p, id, option)` gives the same, plus `player`.
- `equip(p, id, slot)` puts an owned weapon in slot 0 to 2. `id` null empties it. A weapon already in another slot swaps. The broom is a weapon like any other. With all three empty the ranger holds the broom.
- `isOpen(p, branch)`: Attacks is always open. Every other branch opens once all five attacks are owned. Closed only stops buying: what is owned keeps working. `clean()` gives older saves the attacks they had and pays back Run faster.
- `rev` says which rules `clean()` last fitted a save to. `v` stays 1, so older code still reads newer saves. A save without `rev` that owns something nobody could buy without all five attacks, and lacks some, is from before Attacks: `clean()` lowers its level to 6 at most, because only attacks can be bought and failed high levels pay almost nothing. The player it returns has `rev`, so this happens once and levels won later stay.
- One level of an item unlocks what comes after it. All of `needs` are required.

## A level

    const sim = startLevel(player, seed, cfgOverride);   // same inputs, same round
    while (!sim.done) sim.step(1 / 60, inp);
    player = finishLevel(player, sim.result());          // a result pays once

`result()`: `{ round, level, passed, turtles, saved, lost, time, hits, defeated, by: { itemId: count }, pay: { lines: [{ id, label, note, amount }], total } }`. A failed level pays too, and is played again.

`inp`: `mx mz` move, `ax az` aim point, `down` attack held, `press` attack tapped. `slot` 0 to 2 changes weapon. `dash jump mecha god` are set true on the key press. The rules set `press`, `slot` and those four back.

Readable: `sim.arms.now`, `sim.arms.list[i]` = `{ id, level, cool, wait, range, area, away }`. `away` is true while a thrown weapon is not in the hand. `sim.powers.dials` = `{ dash: { cool, wait, on } }`, with `jump`, `god` and `mecha` when owned. `cool` 0 is ready. `sim.powers.god` and `.mecha` are described in `js/powers.js`.

A swing is `sim.ranger.act` = `{ k: 'swat'|'heavy'|'dash', t, side, id, combo }`, and `sim.arms.of(act)` has its numbers. `combo` is 0 to 2, and 2 is the big last hit. In the air `sim.ranger.air` is set, with `dive` during a jump attack. A dash in the air sets `air` to null while `y` is still above 0. `sim.ranger.dashT` is the dash time left.

Each melee weapon in `WEAPONS` has `combo` (three hits), `once` (its hit before Combo attack is owned), `dash`, `dive` and `heavy`. A press swings at once, and a press during a swing is kept for the next hit. A dash or jump cuts any swing short. Dash and jump numbers are in `POWERS`. `sim.ranger.shotAt` is `sim.t` at the last shot or horn.

In a script: `playLevel(player, seed, bot)` from `tools/bots.mjs`. In the browser on `#test`: set `game.player`, call `game.begin()`, then `game.tick(1/60)`.

## Events on `sim.ev`

Old ones stay. New: `defeat {kind, src}`, `hit` has `src light out`, `fire {kind, src, x, y, z, yaw}`, `shotend`, `boom {x, z, r, src}`, `caught`, `equip {id, slot}`, `crash {x, z}` (hammer), `horn {x, z, r}`. `src` is always the item id.

From attacks: `swing {combo, big}`, `dashattack {x, z, id}`, `jumpattack {x, z}`, `land {x, z, r, attack, id}` (`attack` is true after a jump attack), `warn {x, z, y, kind}` (an enemy is about to grab).

From powers: `dash {x, z}`, `jump {x, z}`, `bite {x, z}`, `eat {x, z, kind, poison}`, `god {state}`, `mecha {state}`. Enemies going to a bait are in state `lure`, then `eat`.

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
- `worn`: a mesh named `straps` stays with the shell when a turret turns, and is drawn once however much a turtle carries. One named `head` follows the head.
- `look: 'toon'`: vertex colours, 8-bit RGBA. Alpha is how much light and shadow apply (255 normal, 0 glows). No textures. `look: 'own'` keeps the file's materials.
- Animation clips by name if the model has them: `idle`, `move`, `attack`.
- Under 3,000 triangles for held, worn, shots and props. Under 8,000 for bodies in toon.

The turtle god and the mecha have their own drawing files, `js/god.js` and `js/mecha.js`, which also draw the wave, the water jet and the mecha's shots. They read `sim.powers.god` and `sim.powers.mecha` and never change them. `js/view.js` loads each when the player owns it.
