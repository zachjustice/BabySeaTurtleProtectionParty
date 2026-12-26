// Model slots. No DOM. file: null draws the placeholder in js/gear.js. See docs/CONTRACT.md for the format.
// kind: held (in the ranger's hands), shot (flies), body (stands on the sand), worn (on a turtle), prop (on the sand)
// grip: metres from the origin along +z where each hand holds. size: length or height in metres, for placeholders and checks.
// look: 'toon' uses the game's materials. 'own' keeps the file's.
const held = (size, left, right, o = {}) => ({ kind: 'held', file: null, look: 'toon', size, grip: { left, right }, ...o }), shot = (size, o = {}) => ({ kind: 'shot', file: null, look: 'toon', size, ...o }), body = (size, o = {}) => ({ kind: 'body', file: null, look: 'toon', size, ...o });
export const MODEL = {
  // swung: origin at the butt of the handle, business end toward +z
  shovel: held(1.46, .08, .4, { file: 'shovel.gltf.json' }), hammer: held(1.54, .06, .34, { file: 'hammer.gltf.json' }), ninja: held(1.72, .05, .2, { file: 'ninja.gltf.json' }), buster: held(2.44, .08, .36, { file: 'buster.gltf.json' }),
  // aimed: origin at the rear grip, barrel toward +z
  airhorn: held(.21, .06, 0, { file: 'airhorn.gltf.json' }), paintgun: held(.61, .28, 0, { file: 'paintgun.gltf.json' }), handgun: held(.42, .03, 0, { file: 'handgun.gltf.json' }), ak47: held(.95, .38, 0, { file: 'ak47.gltf.json' }), rocket: held(.74, .2, 0, { file: 'rocket.gltf.json' }),
  // thrown: also drawn in the hands until thrown
  ball: held(.55, 0, 0, { file: 'ball.gltf.json' }), spear: held(1.73, .55, .85, { file: 'spear.gltf.json' }), boomerang: held(.6, .05, .1, { file: 'boomerang.gltf.json' }), fireball: held(.4, 0, 0, { file: 'fireball.gltf.json' }),
  shot_paint: shot(.16), shot_bullet: shot(.3), shot_rocket: shot(.46, { file: 'shot_rocket.gltf.json' }), shot_ball: shot(.55, { file: 'ball.gltf.json' }), shot_spear: shot(1.7, { file: 'shot_spear.gltf.json' }), shot_boomerang: shot(.6, { file: 'shot_boomerang.gltf.json' }), shot_fireball: shot(.6, { file: 'shot_fireball.gltf.json' }), shot_pellet: shot(.12), shot_laser: shot(.7), shot_demon: shot(.45, { file: 'shot_demon.gltf.json' }),
  // js/god.js and js/mecha.js draw these two
  mecha: body(3.4, { look: 'own' }), god: body(9, { look: 'own' }), demon_melee: body(1.7, { file: 'demon_melee.gltf.json' }), demon_ranged: body(1.8, { file: 'demon_ranged.gltf.json' }), demon_flying: body(1, { file: 'demon_flying.gltf.json' }),
  turret_paint: { kind: 'worn', file: 'turret_paint.gltf.json', look: 'toon', size: 0.5 }, turret_pellet: { kind: 'worn', file: 'turret_pellet.gltf.json', look: 'toon', size: 0.5 }, turret_laser: { kind: 'worn', file: 'turret_laser.gltf.json', look: 'toon', size: 0.5 }, jets: { kind: 'worn', file: 'jets.gltf.json', look: 'toon', size: 0.4 }, gopro: { kind: 'worn', file: 'gopro.gltf.json', look: 'toon', size: 0.38 },
  snack: { kind: 'prop', file: 'snack.gltf.json', look: 'toon', size: 0.6 }, snack_poison: { kind: 'prop', file: 'snack_poison.gltf.json', look: 'toon', size: 0.75 },
};
// what the ranger holds for a weapon at a level. null is the broom, which is part of the ranger file.
export const heldModel = (id, level = 1) => id === 'broom' ? null : id === 'gun' ? (level > 1 ? 'ak47' : 'handgun') : id;
export const TURRET = ['turret_paint', 'turret_pellet', 'turret_laser'];
// every slot a level draws for this loadout() from js/player.js. Loaded ahead, so a level doesn't start with stand-ins.
// The god and the mecha load in js/view.js.
export function needed({ weapons = [], powers = {}, demons = [] }) {
  const out = new Set(), add = n => { if (MODEL[n]) out.add(n); };
  for (const { id, level } of weapons) { add(heldModel(id, level)); add('shot_' + ({ paintgun: 'paint', gun: 'bullet' }[id] || id)); }
  for (let i = 0; i < (powers.demon || 0); i++) { const t = demons[i] || 'melee'; add('demon_' + t); if (t === 'ranged') add('shot_demon'); }
  if (powers.turret) { const n = TURRET[powers.turret - 1]; add(n); add(n.replace('turret', 'shot')); }
  for (const id of ['jets', 'gopro', 'snack']) if (powers[id]) add(id); if (powers.poison) add('snack_poison'); return [...out];
}
