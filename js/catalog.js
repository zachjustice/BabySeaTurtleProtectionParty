// Everything a player can buy. No DOM. Ids are saved in browsers: never rename one.
// slot: 'weapon' goes in one of three weapon slots. 'auto' always applies once bought.
// needs: every id listed must be owned (any level) first. price: one number per level.
// text: one line per level when levels differ, or one line for all.
// options: the buyer picks one at each purchase. key: button that uses it in a level.
// model: slot in js/slots.js.
export const SLOTS = 3;
export const BRANCHES = [{ id: 'weapons', name: 'Weapons' }, { id: 'sorcery', name: 'Sorcery' }, { id: 'turtles', name: 'Turtles' }, { id: 'legs', name: 'Legs' }, { id: 'beach', name: 'Beach' }];
const W = (id, name, needs, price, text, o = {}) => ({ id, name, branch: 'weapons', slot: 'weapon', needs, price, text, model: id, ...o });
const A = (id, branch, name, needs, price, text, o = {}) => ({ id, name, branch, slot: 'auto', needs, price, text, model: null, ...o });
export const ITEMS = [
  W('broom', 'Broom', [], [0], ['Click to swat, hold for a heavy hit'], { free: true }),
  // melee
  W('shovel', 'Shovel', [], [150, 250, 400], ['Hits harder than the broom', 'Hits even harder', 'Hits hardest']),
  W('hammer', 'Two-handed hammer', ['shovel'], [350], ['Enemies you hit crash into others']),
  W('ninja', 'Ninja sword', ['hammer'], [500], ['Cuts through a crowd']),
  W('buster', 'Giant Buster Sword', ['ninja'], [750], ['Huge swings in a three-hit combo']),
  // the rest
  W('airhorn', 'Air horn', [], [150, 250, 400], ['Stuns everyone close to you', 'Reaches further, stuns longer', 'Reaches furthest, stuns longest']),
  W('paintgun', 'Paint gun', [], [200], ['Slows enemies down']),
  W('gun', 'Real gun', ['paintgun'], [300, 500], ['Handgun', 'AK-47']),
  W('rocket', 'Rocket launcher', ['gun'], [750], ['Big blast, slow reload']),
  W('ball', 'Beach ball', [], [150], ['Bounces between enemies']),
  W('spear', 'Umbrella spear', ['ball'], [300], ['Goes through a whole line']),
  W('boomerang', 'Boomerang', ['spear'], [500], ['Hits going out and coming back']),
  A('mecha', 'weapons', 'Mecha suit', ['buster', 'rocket'], [1200], ['Fly with guns and rockets for a short time'], { key: 'E', model: 'mecha' }),
  // sorcery
  W('fireball', 'Fireball', [], [250], ['Bursts into flame where it lands'], { branch: 'sorcery' }),
  A('demon', 'sorcery', 'Demon', ['fireball'], [400, 600, 850], ['A demon fights beside you', 'A second demon, and both hit harder', 'A third demon, and all hit harder'], { model: 'demon_melee', options: [{ id: 'melee', name: 'Melee', model: 'demon_melee' }, { id: 'ranged', name: 'Ranged', model: 'demon_ranged' }, { id: 'flying', name: 'Flying', model: 'demon_flying' }] }),
  A('god', 'sorcery', 'Eldritch turtle god', ['demon'], [1500], ['A tsunami hits every enemy'], { key: 'R', model: 'god' }),
  // turtles
  A('faster', 'turtles', 'Faster turtles', [], [125, 200, 325], ['Less time on the sand']),
  A('sprint', 'turtles', 'Turtle dash', ['faster'], [300], ['Turtles sprint when an enemy is close']),
  A('heavier', 'turtles', 'Heavier turtles', [], [200, 350, 550], ['Whoever grabs one gets away slower']),
  A('bite', 'turtles', 'Bite', ['faster', 'heavier'], [350], ['Each turtle can bite itself free once']),
  A('turret', 'turtles', 'Little turrets', ['bite'], [400, 600, 850], ['Paint turrets slow nearby enemies', 'Pellet turrets hurt them', 'Laser turrets hurt them more'], { model: 'turret_paint', models: ['turret_paint', 'turret_pellet', 'turret_laser'] }),
  A('jets', 'turtles', 'Jet boosters', ['turret'], [700], ['Turtles blast off when an enemy is close'], { model: 'jets' }),
  // legs
  A('run', 'legs', 'Run faster', [], [100, 175, 275], ['Get there in time']),
  A('dash', 'legs', 'Dash', ['run'], [300], ['Short burst of speed'], { key: 'Space' }),
  A('slam', 'legs', 'Jump slam', ['dash'], [600], ['Jump, then dive where you aim'], { key: 'F' }),
  // beach
  A('headstart', 'beach', 'Head start', [], [200], ['Turtles start closer to the sea']),
  A('gopro', 'beach', 'GoPro', [], [150, 275, 425], ['Live-stream for more money per turtle'], { model: 'gopro' }),
  A('snack', 'beach', 'Snack trap', [], [200, 350], ['Holds raccoons', 'Holds gulls too'], { model: 'snack' }),
  A('poison', 'beach', 'Poison snack', ['snack'], [350, 500], ['Raccoons that eat one leave', 'Gulls that eat one leave too'], { model: 'snack_poison' }),
];
export const ITEM = Object.fromEntries(ITEMS.map(i => [i.id, i]));
export const maxLevel = id => ITEM[id].price.length;
export const isWeapon = id => ITEM[id]?.slot === 'weapon';
export const textFor = (id, level) => { const t = ITEM[id].text; return t[Math.min(Math.max(level, 1), t.length) - 1]; };
