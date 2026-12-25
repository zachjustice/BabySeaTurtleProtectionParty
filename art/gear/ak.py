"""Automatic rifles that keep the banana-magazine silhouette. a: well-loved classic, b: golden beach party, c: mecha issue with a belt feed.
Gun space as in handgun.py: f forward, u up, s sideways, pistol grip at the origin."""
from handgun import *
B = .15 # bore height
def arcs(p0, a0, bend, L, w0, w1, n=10):
    """Curved strip: starts at p0 heading a0 (radians from straight down, + forward), turning by bend. Returns front and back edges."""
    p = np.array(p0, float); F, R, M = [], [], []
    for i in range(n + 1):
        t = i / n; a = a0 + bend * t; d = np.array([math.sin(a), -math.cos(a)]); q = np.array([math.cos(a), math.sin(a)]); w = (w0 + (w1 - w0) * t) / 2; F.append(p + q * w); R.append(p - q * w); M.append((p.copy(), a)); p = p + d * L / n
    return F, R, M
def magazine(main, rib, toe, W=.062, L=.42, p0=(.2, .06)):
    F, R, M = arcs(p0, .12, .95, L, .12, .115, 12); side(F + R[::-1], W, main, bevel=.01)
    for i in (3, 5, 7, 9): side([F[i], F[i] * .8 + F[i + 1] * .2, R[i] * .8 + R[i + 1] * .2, R[i]], W + .012, rib, bevel=.003)
    side([F[-2] + (F[-2] - R[-2]) * .1, F[-1] + (F[-1] - R[-1]) * .12, R[-1] - (F[-1] - R[-1]) * .12, R[-2] - (F[-2] - R[-2]) * .1], W + .02, toe, bevel=.006); return F, R, M
def action(met, dark, brass, W=.075):
    """Receiver, dust cover, bolt, sights, barrel and gas tube: the parts every version shares."""
    side([(-.1, .04), (.31, .04), (.33, .06), (.33, .15), (-.12, .15), (-.12, .07)], W, met, bevel=.006); hull([G(f, u, s) for f in (-.115, .27) for u, s in ((.145, W / 2 - .003), (.145, .003 - W / 2), (.185, W / 2 - .012), (.185, .012 - W / 2), (.2, .016), (.2, -.016))], met, .004); [side([(f, .148), (f + .012, .148), (f + .012, .19), (f, .19)], W - .004, dark, bevel=.002) for f in (-.06, .0, .06)]
    side([(.1, .125), (.24, .125), (.24, .16), (.1, .16)], .01, dark, -W / 2, .002); bar(.2, .225, .143, .012, brass, -W / 2 - .004, seg=10); rod(G(.225, .143, -W / 2), G(.225, .143, -W / 2 - .06), .0125, mat=met, bevel=.003, seg=14)
    side([(.03, .085), (.2, .06), (.205, .072), (.05, .102), (.03, .105)], .008, dark, -W / 2 - .004, .002); bolts([G(*p, -W / 2) for p in ((-.07, .07), (.29, .07), (-.08, .12))], (0, -1, 0), .009, dark); bolts([G(*p, W / 2) for p in ((-.07, .07), (.29, .07), (-.08, .12), (.1, .09))], (0, 1, 0), .009, dark)
    # barrel, gas tube, sights
    bar(.3, .98, B - .045, .029, met, seg=18); bar(.56, .82, B + .028, .024, met, seg=16); side([(.77, .08), (.82, .08), (.845, .13), (.84, .2), (.77, .2)], .052, met, bevel=.007); side([(.9, .07), (.96, .07), (.955, .18), (.95, .235), (.935, .235), (.915, .18)], .036, met, bevel=.005)
    for s in (1, -1): side([(.918, .22), (.952, .22), (.956, .27), (.946, .275), (.93, .25), (.918, .265)], .007, met, s * .018, .002)
    side([(.931, .225), (.941, .225), (.939, .262), (.933, .262)], .008, brass, bevel=.001); side([(.26, .19), (.34, .185), (.345, .205), (.33, .235), (.27, .215)], .04, met, bevel=.004)
    turned([(.028, .955), (.044, .965), (.046, 1.0), (.046, 1.05), (.036, 1.065), (.024, 1.065), (.018, 1.03), (0, 1.03)], B - .045, dark, 18); bar(.4, .95, B - .085, .007, met, seg=10)
    wire([(.115, .045), (.11, -.02), (.08, -.035), (.045, -.03)], .008, met); side([(.06, .05), (.082, .05), (.07, .02), (.078, -.012), (.066, -.016), (.054, .02)], .014, dark, bevel=.003)
def furniture(wood, cap, belly=.0):
    """Grip, stock, lower and upper handguard."""
    side([(.04, .045), (.035, .01), (.004, -.09), (-.0, -.12), (-.05, -.128), (-.058, -.105), (-.045, -.04), (-.045, .045)], .056, wood, bevel=.014)
    st = [(-.1, .055), (-.1, .14), (-.22, .125), (-.44, .115), (-.5, .11), (-.51, -.075 - belly), (-.47, -.075 - belly), (-.32, -.01 - belly * .4), (-.18, .045)]; side(st, .062, wood, bevel=.017); side([(-.5, .122), (-.525, .118), (-.535, -.085 - belly), (-.505, -.09 - belly)], .068, cap, bevel=.006)
    side([(.335, .055), (.42, .04), (.6, .05), (.615, .065), (.615, .128), (.335, .128)], .088, wood, bevel=.02); hull([G(f, u, s) for f in (.35, .6) for u, s in ((.14, .036), (.14, -.036), (.19, .028), (.19, -.028), (.206, .012), (.206, -.012))], wood, .008)
    [side([(f, .036 + .012 * (f > .5)), (f + .022, .038 + .012 * (f > .5)), (f + .022, .2), (f, .2)], .096, cap, bevel=.006) for f in (.605, .326)]; box(.4, .56, .13, .139, .06, cap, bevel=.001)
def classic():
    wood, met, dark, brass, red, mag, patch = mat('worn wood', '#a4562a', 'wood', rough=.38), mat('gun steel', '#4b565e', 'steel', rough=.38, grime=.3), mat('dark steel', '#20262a', 'paint', chip=.7, grime=.3), mat('brass', '#f0ab3c', 'steel', rough=.35, grime=.15), mat('kerchief', '#ee5a45', 'cloth'), mat('mag', '#333c43', 'paint', chip=.8, grime=.4, edge=.006), mat('patch', '#fff2d8', 'paint', chip=.2, grime=.2)
    action(met, dark, brass); furniture(wood, dark); magazine(mag, met, dark)
    # neckerchief round the handguard: folded band, knot, two tails
    side([(.455, .024), (.515, .03), (.51, .215), (.45, .215)], .106, red, bevel=.012); side([(.468, .02), (.476, .02), (.476, .219), (.466, .219)], .11, mat('fold', '#b83a30', 'cloth'), bevel=.003)
    place(ball(.03, red, seg=16), G(.485, .055, -.06), (0, 0, 0), (1, .8, 1.1)); [side(o, .01, red, s, .003) for o, s in (([(.47, .055), (.5, .045), (.47, -.07), (.445, -.12), (.41, -.08)], -.064), ([(.48, .06), (.5, .04), (.56, -.04), (.565, -.085), (.515, -.075)], -.058))]
    side([(.485, -.01), (.492, -.01), (.54, -.07), (.53, -.072)], .004, patch, -.0645, 0)
    # raccoon tally cut into the stock, a repair plate and a ranger badge
    for s in (1, -1):
        for i in range(4): side([(-.29 - i * .02, .03), (-.283 - i * .02, .03), (-.28 - i * .02, .08), (-.287 - i * .02, .08)], .004, patch, s * .0315, 0)
        side([(-.365, .036), (-.36, .03), (-.275, .072), (-.28, .078)], .004, patch, s * .0335, 0); bolts([G(-.15, .1, s * .029), G(-.45, .06, s * .03), G(-.45, -.02, s * .03)], (0, s, 0), .008, met)
        q = [((.032 if i % 2 == 0 else .014) * math.sin(i * PI / 5), (.032 if i % 2 == 0 else .014) * math.cos(i * PI / 5)) for i in range(10)]; decal(q, -.02, .098, s * .0395, brass, 1, 0, .008)
    # sling ring and a strap of cloth tape
    wire([(-.36, -.005), (-.37, -.035), (-.4, -.035), (-.4, -.015)], .005, met, 14); [side([(-.2 - i * .022, .041 - i * .006), (-.219 - i * .022, .035 - i * .006), (-.219 - i * .022, .13), (-.2 - i * .022, .133)], .07, red if i == 1 else patch, bevel=.004) for i in range(3)]
def flower(f, u, s, size, pet, eye, k):
    for i in range(5): a = i / 5 * TAU + .3; decal([(x + .5, y) for x, y in oval(.52, .36, 9)], f, u, s, pet, size, a, .008)
    decal(oval(.27, .27, 9), f, u, s + k * .004, eye, size, 0, .01); decal([(0, -.05), (.62, -.05), (.7, .05), (0, .05)], f, u, s + k * .008, eye, size, .9, .008)
TAU = 2 * PI
def shellcharm(f, u, s, r, a, b): [side([(f, u), (f + r * math.sin(t - .22), u - r * math.cos(t - .22)), (f + 1.1 * r * math.sin(t), u - 1.1 * r * math.cos(t)), (f + r * math.sin(t + .22), u - r * math.cos(t + .22))], .016, a if i % 2 else b, s, .003) for i, t in enumerate(np.linspace(-.9, .9, 5))]
def party():
    gold, deep, teal, pink, leaf, white, yel, brown = mat('gold', '#f2a91f', 'steel', rough=.3, grime=.12), mat('old gold', '#b8690f', 'steel', rough=.35, grime=.2), mat('lagoon', '#0f8f98', 'plastic', rough=.2), mat('hibiscus', '#ff4f7b', 'plastic'), mat('palm', '#0b5a55', 'plastic'), mat('shell white', '#fff3df', 'bone', rough=.3), mat('peel', '#ffd732', 'plastic', rough=.35), mat('stem', '#5b3a1e', 'plastic', rough=.6)
    action(gold, deep, white); furniture(teal, gold, .02)
    # the magazine is a banana. Of course it is
    pts = [G(.2, .085), G(.215, -.03), G(.255, -.14), (.24, 0, .335), (.31, 0, .425)]; q = kit.spline(pts, 24)
    def ban(P): d, t = kit.limb(P * [1, 1.15, 1], pts, [.058, .068, .072, .062, .034, .014], 24); return d
    sculpt(ban, (-.12, -.09, .1), (.36, .09, .47), 150, 'banana', yel); e = np.array(pts[-1]); rod(e + [.0, 0, .0], e + [.042, 0, .046], .017, .013, mat=brown, seg=10); side([(.125, .02), (.275, .02), (.275, .06), (.125, .06)], .085, deep, bevel=.005)
    for s in (1, -1): cable([p + np.array([0, s * r, 0]) for p, r in zip(q[5:21:3], (.0555, .06, .0605, .056, .048, .036))], .0045, brown, 20); decal(oval(.022, .03, 14), .262, -.115, s * .0635, leaf, 1, .4, .006); decal(oval(.015, .022, 12), .262, -.115, s * .066, white, 1, .4, .006)
    # hibiscus and palm leaves on the furniture
    for s in (1, -1):
        for f, u, z, sz in ((-.42, .03, .031, .05), (-.26, .075, .031, .034), (.47, .09, .044, .038)):
            for a in (.5, 2.6, -.9): decal([(0, 0), (.7, .3), (1.5, 0), (.7, -.3)], f, u, s * z, leaf, sz * 1.1, a, .005)
            flower(f, u, s * (z + .004), sz, pink, yel, s)
    # paper umbrella on the gas block, just because
    p0, p1 = Vector(G(.7, .2)), Vector(G(.65, .37)); rod(p0, p1, .006, mat=brown, seg=8); T = Matrix.Translation(p1) @ (p1 - p0).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for i in range(10):
        a, b = i / 10 * TAU, (i + 1) / 10 * TAU; o = hull([(0, 0, .02), (0, 0, .012), (.135 * math.cos(a), .135 * math.sin(a), -.05), (.135 * math.cos(b), .135 * math.sin(b), -.05), (.135 * math.cos(a), .135 * math.sin(a), -.056), (.135 * math.cos(b), .135 * math.sin(b), -.056)], pink if i % 2 else white, .001); o.matrix_world = T @ o.matrix_world
    ball(.013, yel, p1 + Vector((0, 0, 0)) + (p1 - p0).normalized() * .025, seg=10); side([(.68, .185), (.73, .185), (.73, .212), (.68, .212)], .05, deep, bevel=.004)
    # string of shells under the barrel
    wire([(.65, .06), (.72, -.0), (.81, .0), (.88, .07)], .005, white); [(wire([(f, u), (f, u - .03)], .003, white, 4), shellcharm(f, u - .02, 0, .06, c, white)) for f, u, c in ((.7, .015, pink), (.766, -.004, teal), (.835, .02, pink))]
    turned([(.03, 1.0), (.042, 1.02), (.055, 1.07), (.062, 1.09), (.05, 1.092), (.03, 1.05), (0, 1.05)], B - .045, gold, 20); bar(1.04, 1.056, B - .045, .03, brown, seg=16)
def mecha():
    ol, tan, rust, dark, gun, cy, yel, brass, tip = mat('olive', '#5b6b34', 'paint', chip=.7, grime=.5), mat('desert tan', '#c08d4e', 'paint', chip=.7, grime=.5), mat('rust', '#a34a20', 'paint', chip=.3, grime=.6), mat('dark', '#22282b', 'paint', chip=.6, grime=.3), mat('gun', '#56636b', 'steel', rough=.4), mat('cyan', '#3fe6ff', 'glow', strength=6), mat('hazard', '#f3b02a', 'paint', chip=.5), mat('case', '#f0ab3c', 'steel', rough=.35, grime=.15), mat('tip', '#d8502c', 'paint', chip=.1)
    # receiver: slab plates over a dark core
    side([(-.12, .035), (.33, .035), (.36, .07), (.36, .19), (-.12, .19)], .08, dark, bevel=.008); side([(-.13, .2), (.2, .215), (.24, .185), (.22, .16), (-.1, .16), (-.14, .18)], .1, ol, bevel=.01)
    for s in (1, -1):
        side([(-.11, .045), (.09, .045), (.12, .08), (.09, .145), (-.11, .145)], .022, tan, s * .046, .006); side([(.15, .1), (.33, .1), (.35, .13), (.33, .175), (.18, .175)], .02, ol, s * .046, .006); [side([(-.09 + i * .035, .055), (-.072 + i * .035, .055), (-.052 + i * .035, .085), (-.07 + i * .035, .085)], .006, yel if i % 2 == 0 else dark, s * .0585, .001) for i in range(4)]
        side([(-.02, .105), (.075, .105), (.08, .128), (-.02, .128)], .006, dark, s * .0585, .001); side([(-.012, .111), (.066, .111), (.07, .122), (-.012, .122)], .006, cy, s * .062, .001); bolts([G(*p, s * .055) for p in ((-.095, .13), (.2, .115), (.32, .115))], (0, s, 0), .009, gun); decal([(0, .5), (.45, -.3), (0, -.12), (-.45, -.3)], .25, .142, s * .057, yel, .035, -PI / 2, .006)
    # grip, skeleton stock with a piston
    side([(.045, .04), (.035, .0), (.005, -.1), (-.0, -.125), (-.055, -.13), (-.06, -.1), (-.045, -.03), (-.05, .04)], .056, dark, bevel=.01); [side([(-.05 - .002 * i, -.02 - i * .025), (.02 - .008 * i, -.018 - i * .025), (.017 - .008 * i, -.032 - i * .025), (-.053 - .002 * i, -.034 - i * .025)], .062, gun, bevel=.003) for i in range(4)]
    side([(-.12, .19), (-.12, .08), (-.2, .08), (-.44, .1), (-.44, .185)], .066, ol, bevel=.01); side([(-.41, .2), (-.52, .2), (-.535, .18), (-.535, -.1), (-.515, -.12), (-.46, -.12), (-.41, .06)], .076, tan, bevel=.01); side([(-.53, .185), (-.56, .175), (-.56, -.105), (-.53, -.11)], .07, rust, bevel=.008); kit.piston(G(-.13, .055), G(-.45, -.045), .02, gun, brass); [side([(-.17 - i * .05, .115), (-.195 - i * .05, .115), (-.18 - i * .05, .165), (-.155 - i * .05, .165)], .072, dark, bevel=.002) for i in range(4)]
    # shrouded barrel with glowing vents
    bar(.34, 1.02, .115, .032, gun, seg=16); hull([G(f, u, s) for f in (.37, .8) for u, s in ((.2, .025), (.2, -.025), (.165, .056), (.165, -.056), (.075, .056), (.075, -.056), (.045, .03), (.045, -.03))], ol, .008); side([(.36, .2), (.41, .2), (.43, .03), (.36, .03)], .125, dark, bevel=.007); side([(.76, .205), (.82, .19), (.82, .05), (.75, .035)], .124, tan, bevel=.008)
    for s in (1, -1):
        for i in range(5): f = .455 + i * .058; side([(f, .08), (f + .03, .08), (f + .048, .16), (f + .018, .16)], .008, dark, s * .056, .001); side([(f + .009, .088), (f + .022, .088), (f + .037, .152), (f + .024, .152)], .008, cy, s * .0585, .001)
    box(.44, .7, .195, .225, .036, dark, bevel=.004); [box(.45 + i * .05, .475 + i * .05, .22, .232, .042, gun, bevel=.002) for i in range(5)]
    # front sight, brake
    side([(.86, .1), (.92, .1), (.915, .2), (.9, .26), (.885, .26), (.87, .2)], .04, dark, bevel=.005); box(.885, .9, .25, .268, .02, cy, bevel=.001); box(.98, 1.12, .065, .165, .1, dark, bevel=.014)
    for s in (1, -1): [side([(1.0 + i * .036, .085), (1.02 + i * .036, .085), (1.028 + i * .036, .145), (1.008 + i * .036, .145)], .006, cy if i == 1 else tip, s * .05, .001) for i in range(3)]
    bar(1.115, 1.124, .115, .03, cy, seg=16)
    # banana-shaped feed chute down to the drum, belt running outside it
    F, R, M = arcs((.23, .06), .1, .85, .3, .12, .115, 10); side(F + R[::-1], .06, rust, bevel=.008); [side([F[i] + (F[i] - R[i]) * .06, F[i + 1] + (F[i] - R[i]) * .06, R[i + 1] - (F[i] - R[i]) * .06, R[i] - (F[i] - R[i]) * .06], .07, dark, bevel=.003) for i in (1, 4, 7)]
    c = M[-1][0] + np.array([.055, -.09]); rod(G(*c, -.075), G(*c, .075), .145, mat=ol, seg=28, bevel=.012); rod(G(*c, -.05), G(*c, .05), .151, mat=dark, seg=28, bevel=.004)
    for s in (1, -1):
        rod(G(*c, s * .06), G(*c, s * .086), .1, mat=tan, seg=24, bevel=.006); rod(G(*c, s * .08), G(*c, s * .092), .052, mat=dark, seg=20, bevel=.003); rod(G(*c, s * .085), G(*c, s * .096), .034, mat=cy, seg=16); [decal([(.066, -.008), (.09, -.008), (.09, .008), (.066, .008)], *c, s * .087, dark, 1, a, .006) for a in np.arange(8) * PI / 4]; bolts([G(c[0] + .123 * math.cos(a), c[1] + .123 * math.sin(a), s * .072) for a in np.arange(6) * PI / 3 + .3], (0, s, 0), .011, gun)
    # belt: from the top of the drum up into the receiver, on her left and the viewer's side
    path = kit.spline([(c[0] + .05, c[1] + .13), (c[0] + .085, c[1] + .22), (c[0] + .0, .0), (.3, .055), (.265, .115)], 10)
    for i, (p, n) in enumerate(zip(path[:-1], path[1:])):
        t = n - p; a = math.atan2(t[1], t[0]); s = -.078 + .012 * abs(i - 5) / 5
        rod(G(*p, s + .045), G(*p, s - .02), .0195, mat=brass, seg=10); rod(G(*p, s - .02), G(*p, s - .055), .016, .004, mat=tip, seg=10); decal([(-.018, -.006), (.018, -.006), (.018, .006), (-.018, .006)], *((p + n) / 2), s + .01, dark, 1, a, .02, .001)
    wire([(.12, .045), (.115, -.03), (.08, -.045), (.045, -.035)], .009, gun); side([(.06, .05), (.085, .05), (.07, .015), (.08, -.015), (.066, -.02), (.054, .02)], .016, yel, bevel=.003); [cable([G(-.1, .2, s * .03), G(-.05, .24, s * .05), G(.1, .235, s * .055), G(.17, .195, s * .04)], .009, rust) for s in (1, -1)]
RIFLE = dict(hero=(-.12, -1, .1), roll=40)
if __name__ == '__main__': main({'ak_a': (classic, RIFLE), 'ak_b': (party, RIFLE), 'ak_c': (mecha, RIFLE)})
