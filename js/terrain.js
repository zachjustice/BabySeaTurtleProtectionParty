// Beach height. x runs from the dunes (negative) to the sea, z along the shore.
export const shore = z => 1.0 * Math.sin(z * .22) + .4 * Math.sin(z * .55 + 1);
const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
export function h(x, z) {
  const s = x - shore(z);
  if (s > 0) return -s * .13;
  let y = -s * .035 * (1 - ss(-15, -26, s) * .3);
  const d = ss(-18.5, -25, s);
  y += d * (1.5 + .5 * Math.sin(z * .45 + .6) + .35 * Math.sin(z * .9 + x * .4) + .25 * Math.cos(x * .7));
  y += .05 * Math.sin(x * .8 + z * .3) * Math.sin(z * .6 - x * .2) * ss(-2, -6, s);
  return y;
}
