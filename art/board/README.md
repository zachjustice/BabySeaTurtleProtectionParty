# Board items

The store's boards show pictures of these items, and the game uses the same shapes in the level.

- `items.js` builds each item as pictured. A piece marked `as('picture', …)` is only for the picture, such as sound lines.
- `export.js` turns an item into a game model: which pieces, which way it faces, how big, how many triangles.
- `moves.js` has the demons' joints and their `idle`, `move` and `attack`.
- `cd art && npm i && node board/build.mjs` writes `../models/`. Name some to build only those: `node board/build.mjs rocket jets`. Set `CHROME` to use a browser you already have.

- `node board/picture.mjs rocket jets` draws `../pictures/`, the store's pictures. `bite` can't be redrawn: its face was added by hand. `ball` looks rounder in the old picture, so keep that one.

If a grip, muzzle or size changes, change `js/slots.js` too. If a joint `worn` models sit on moves, the script prints the new spots for `SHELL` and `GOGGLES` in `js/gear.js`.

The board shows the turret the player has: `pictures/turret-paint.webp`, `turret.webp` (pellet) and `turret-laser.webp`. It is the same gun with purple, black or glowing red barrels.
