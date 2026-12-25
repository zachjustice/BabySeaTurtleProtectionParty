// Model slots. No DOM. file: null draws the placeholder in js/gear.js. See docs/CONTRACT.md for the format.
// kind: held (in the ranger's hands), shot (flies), body (stands on the sand), worn (on a turtle), prop (on the sand)
// grip: metres from the origin along +z where each hand holds. size: length or height in metres, for placeholders and checks.
// look: 'toon' uses the game's materials. 'own' keeps the file's.
const held = (size, left, right, o = {}) => ({ kind: 'held', file: null, look: 'toon', size, grip: { left, right }, ...o }), shot = (size, o = {}) => ({ kind: 'shot', file: null, look: 'toon', size, ...o }), body = (size, o = {}) => ({ kind: 'body', file: null, look: 'toon', size, ...o });
export const MODEL = {
  // swung: origin at the butt of the handle, business end toward +z
  shovel: held(1.46, .08, .4, { file: 'shovel.gltf.json' }), hammer: held(1.54, .06, .34, { file: 'hammer.gltf.json' }), ninja: held(1.72, .05, .2, { file: 'ninja.gltf.json' }), buster: held(2.44, .08, .36, { file: 'buster.gltf.json' }),
  // aimed: origin at the rear grip, barrel toward +z
  airhorn: held(.35, .06, 0), paintgun: held(.75, .3, 0), handgun: held(.3, .03, 0), ak47: held(.95, .38, 0), rocket: held(1.35, .35, 0),
  // thrown: also drawn in the hands until thrown
  ball: held(.55, 0, 0), spear: held(1.7, .5, .8), boomerang: held(.6, .05, .1), fireball: held(.4, 0, 0),
  shot_paint: shot(.16), shot_bullet: shot(.3), shot_rocket: shot(.6), shot_ball: shot(.55), shot_spear: shot(1.7), shot_boomerang: shot(.6), shot_fireball: shot(.5), shot_pellet: shot(.12), shot_laser: shot(.7), shot_demon: shot(.3),
  // js/god.js and js/mecha.js draw these two
  mecha: body(3.4, { look: 'own' }), god: body(9, { look: 'own' }), demon_melee: body(1.7), demon_ranged: body(1.5), demon_flying: body(1.2),
  turret_paint: { kind: 'worn', file: null, look: 'toon', size: .2 }, turret_pellet: { kind: 'worn', file: null, look: 'toon', size: .2 }, turret_laser: { kind: 'worn', file: null, look: 'toon', size: .22 }, jets: { kind: 'worn', file: null, look: 'toon', size: .22 }, gopro: { kind: 'worn', file: null, look: 'toon', size: .1 },
  snack: { kind: 'prop', file: null, look: 'toon', size: .5 }, snack_poison: { kind: 'prop', file: null, look: 'toon', size: .5 },
};
// what the ranger holds for a weapon at a level. null is the broom, which is part of the ranger file.
export const heldModel = (id, level = 1) => id === 'broom' ? null : id === 'gun' ? (level > 1 ? 'ak47' : 'handgun') : id;
