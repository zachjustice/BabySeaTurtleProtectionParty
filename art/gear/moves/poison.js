// The same bait gone bad: one bite too many, the raccoon turns green and totters off. The scenes are in snack.js.
import { bait, SPOT } from './snack.js';
const ILL = { smell: ['#7fd42a', '#8a3fd1'], bits: ['#9cf02c', '#8a3fd1', '#d6ff6e', '#5f2a96'] };
export default Object.fromEntries(['a', 'b', 'c'].map(k => ['poison_' + k, bait('poison_' + k, true, { ...SPOT[k], ...ILL })]));
