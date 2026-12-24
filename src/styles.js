// The style library. Data only: the engine does not use it yet.
// Positions are metres from the eyes: x to the fighter's right, y up, z forwards. `dir` is where the blade points.
// `cut` is the blade's travel as the fighter sees it: [right, up]. null is a thrust. Sword arm is the right.
// The positions are my reading of the written sources, not measurements. Have someone who practises check them.
// stance: lead foot, stance length in shoulder widths, share of weight on the front foot, knee bend 0-1, trunk upright 0-1.
// feel: windup and recover multiply the engine's times (under 1 is quicker); chain is the pull towards combinations; press is how far it advances.
const cut = (name, c, from, step, note) => ({ name, cut: c, from, step, note }), thrust = (name, from, step, note) => cut(name, null, from, step, note), ward = (name, hilt, dir, covers) => ({ name, hilt, dir, covers });
export const STYLES = {
  longsword: { name: 'German longsword', weapon: { hands: 2, blade: .95 }, status: 'historical', stance: { lead: 'left', length: 1.6, front: .5, bend: .35, upright: .9 }, steps: ['pass', 'gather', 'slope'],
    feel: { windup: 1, recover: .8, chain: .8, press: .9 },
    wards: [ward('Roof (vom Tag)', [.22, -.22, .16], [.15, 1, -.35], 'high right'), ward('Ox (Ochs)', [.24, .02, .22], [-.2, -.15, 1], 'high'), ward('Plough (Pflug)', [.16, -.72, .22], [-.15, .45, 1], 'low and centre'), ward('Fool (Alber)', [.02, -.7, .32], [0, -.55, 1], 'invites a high attack')],
    attacks: [cut('Wrath cut (Zornhau)', [-.72, -.69], 0, 'slope', 'Diagonal from the shoulder, stepping off the line'), cut('Cross cut (Zwerchhau)', [-1, .02], 0, 'slope', 'Flat, hands above the head'), cut('Crooked cut (Krumphau)', [.55, -.83], 0, 'slope', 'Wiper action at the hands'), cut('Squinting cut (Schielhau)', [-.2, -.98], 0, 'pass', 'Turns over to the back edge'), cut('Parting cut (Scheitelhau)', [0, -1], 0, 'gather', 'Straight down with long arms'), thrust('Thrust from the plough', 2, 'pass', 'Along the bind')] },
  katana: { name: 'Kendo and kata', weapon: { hands: 2, blade: .75 }, status: 'living', stance: { lead: 'right', length: 1.2, front: .5, bend: .15, upright: 1 }, steps: ['glide', 'stamp', 'glideBack'],
    feel: { windup: .8, recover: .7, chain: .45, press: 1.3 },
    wards: [ward('Middle (chudan)', [.02, -.66, .34], [0, .38, 1], 'centre line'), ward('High (jodan)', [.02, .14, .12], [0, .75, -.66], 'nothing: pure threat'), ward('Low (gedan)', [.02, -.72, .3], [0, -.45, 1], 'invites a high attack'), ward('Eight (hasso)', [.24, -.3, .12], [.1, 1, -.3], 'high right'), ward('Side (waki)', [.2, -.72, .04], [.3, -.35, -1], 'hides the blade length')],
    attacks: [cut('Head (men)', [0, -1], 0, 'stamp', 'Foot, blade and body arrive together'), cut('Wrist (kote)', [.1, -1], 0, 'stamp', 'The smallest and quickest'), cut('Body (do)', [-.85, -.52], 0, 'stamp', 'Diagonal through the flank'), thrust('Throat (tsuki)', 0, 'glide', 'From the hips, arms barely extend'), cut('Diagonal (kesa)', [-.7, -.72], 3, 'glide', 'From hasso')] },
  sabre: { name: 'Military sabre', weapon: { hands: 1, blade: .82 }, status: 'historical', stance: { lead: 'right', length: 1.5, front: .35, bend: .4, upright: 1 }, steps: ['advance', 'lunge', 'slip'],
    feel: { windup: .75, recover: .7, chain: .7, press: 1 },
    wards: [ward('Inside', [-.06, -.52, .42], [-.18, .9, .45], 'left side'), ward('Outside', [.24, -.52, .42], [.16, .9, .45], 'right side'), ward('Hanging', [.24, .06, .4], [-.8, -.55, .3], 'left side and head'), ward('St George', [.26, .12, .38], [-1, .06, .1], 'top of the head')],
    attacks: [cut('Cut 1', [-.7, -.71], 1, 'lunge', 'Down from the right'), cut('Cut 2', [.7, -.71], 0, 'lunge', 'Down from the left'), cut('Cut 3', [-.7, .71], 1, 'advance', 'Rising from the right'), cut('Cut 4', [.7, .71], 0, 'advance', 'Rising from the left'), cut('Cut 5', [-1, 0], 1, 'lunge', 'Flat from the right'), cut('Cut 6', [1, 0], 0, 'lunge', 'Flat from the left'), thrust('Point', 1, 'lunge', '')] },
  rapier: { name: 'Italian rapier', weapon: { hands: 1, blade: 1.05 }, status: 'historical', stance: { lead: 'right', length: 1.7, front: .3, bend: .5, upright: .8 }, steps: ['advance', 'lunge', 'pass'],
    feel: { windup: .6, recover: .65, chain: .3, press: .7 },
    wards: [ward('First (prima)', [.26, .02, .34], [-.1, -.2, 1], 'high'), ward('Second (seconda)', [.28, -.3, .5], [-.12, 0, 1], 'outside'), ward('Third (terza)', [.2, -.62, .4], [-.08, .12, 1], 'centre: the home guard'), ward('Fourth (quarta)', [-.02, -.38, .5], [.08, .02, 1], 'inside')],
    attacks: [thrust('Lunge in fourth', 3, 'lunge', 'Hand first, then body, then foot'), thrust('Lunge in second', 1, 'lunge', 'Over the outside line'), thrust('Passing thrust', 2, 'pass', 'When the lunge will not reach'), cut('Wrist cut', [-.7, -.71], 1, 'advance', 'Small, to open a line')] },
  jian: { name: 'Chinese straight sword', weapon: { hands: 1, blade: .75 }, status: 'living', stance: { lead: 'either', length: 1.8, front: .6, bend: .55, upright: 1 }, steps: ['bow', 'empty', 'cross', 'turn'],
    feel: { windup: .85, recover: .85, chain: .9, press: .8 },
    wards: [ward('Level point', [.1, -.5, .45], [-.05, .08, 1], 'centre'), ward('Hanging point', [.22, .04, .36], [-.35, -.6, .75], 'inside, blade falling away'), ward('Drawn back', [.26, -.6, .05], [-.12, .25, 1], 'invites, weight on the back leg')],
    attacks: [thrust('Stab (ci)', 2, 'bow', 'Power from the back leg'), cut('Chop (pi)', [0, -1], 0, 'bow', 'Top third of the blade'), cut('Point (dian)', [.1, -1], 0, 'empty', 'Wrist only, very quick'), cut('Scoop (liao)', [-.4, .92], 2, 'bow', 'Rising'), cut('Slice (mo)', [1, 0], 0, 'cross', 'Flat, turning from the waist'), cut('Intercept (jie)', [-.8, -.6], 1, 'empty', 'At the wrist')] },
  saber: { name: 'Sport light saber', weapon: { hands: 'either', blade: .81 }, status: 'living', stance: { lead: 'right', length: 1.2, front: .5, bend: .3, upright: 1 }, steps: ['advance', 'guardChange', 'side', 'lunge', 'volte'],
    feel: { windup: 1.15, recover: .7, chain: 1, press: 1 },
    wards: [ward('First (prime)', [-.18, -.14, .4], [-.05, -1, .2], 'inside, point down'), ward('Second (seconde)', [.3, -.32, .4], [.1, -1, .2], 'outside, point down'), ward('Third (tierce)', [.3, -.55, .4], [.1, 1, .2], 'outside, point up'), ward('Fourth (quarte)', [-.16, -.52, .36], [-.1, 1, .2], 'inside, point up'), ward('Fifth (quinte)', [.3, .12, .36], [-1, -.12, .12], 'head')],
    attacks: [cut('High from the right', [-.72, -.69], 2, 'guardChange', 'The point must first go back past the body'), cut('High from the left', [.72, -.69], 3, 'guardChange', 'Same'), cut('Head cut', [0, -1], 2, 'lunge', 'Same'), cut('Flat from the right', [-1, 0], 2, 'side', 'Same'), cut('Flat from the left', [1, 0], 3, 'side', 'Same'), cut('Rising sweep', [-.6, .8], 1, 'guardChange', 'Towards the knee')] }
};
// The seven film forms, as temperaments laid over a real style. The recipe is mine; only the character comes from the published lore.
export const FORMS = [
  { n: 1, base: 'longsword', plan: 'Big, simple sweeps', feel: { windup: 1.1, recover: 1, chain: .6, press: .9 } },
  { n: 2, base: 'rapier', plan: 'Precise, economical, one-handed', blend: 'sabre', feel: { windup: .65, recover: .6, chain: .35, press: .7 } },
  { n: 3, base: 'saber', plan: 'Waits, covers, answers', feel: { windup: 1, recover: .55, chain: .25, press: .3 } },
  { n: 4, base: 'jian', plan: 'Relentless flurry, always moving', feel: { windup: .7, recover: .6, chain: 1, press: 1.4 } },
  { n: 5, base: 'katana', plan: 'Takes the hit on the blade, returns it harder', blend: 'longsword', feel: { windup: 1.05, recover: .7, chain: .5, press: 1.2 } },
  { n: 6, base: 'saber', plan: 'A bit of everything', feel: { windup: 1, recover: .85, chain: .5, press: .7 } },
  { n: 7, base: 'longsword', plan: 'Broken rhythm, all attack', blend: 'jian', feel: { windup: .75, recover: .55, chain: 1, press: 1.5 }, broken: true }
];
