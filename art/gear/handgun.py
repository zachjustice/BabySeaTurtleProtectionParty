"""Handguns. a: engraved revolver, b: chunky ranger pistol with beach stickers, c: pirate hand cannon.
Also holds the helpers that ak.py uses. Gun space: f forward (muzzle), u up, s to the side; grip centre at the origin."""
from gear import *
PI = math.pi
G = lambda f, u, s=0: (-u, s, f)
def side(pts, thick, m, s=0, bevel=.006): return plate([(-u, f) for f, u in pts], thick, (0, s, 0), mat=m, bevel=bevel)
def bar(f0, f1, u, r, m, s=0, r2=None, seg=24, bevel=0): return rod(G(f0, u, s), G(f1, u, s), r, r2, mat=m, seg=seg, bevel=bevel)
def box(f0, f1, u0, u1, w, m, s=0, bevel=.006, taper=(1, 1)): return block((u1 - u0, w, f1 - f0), G((f0 + f1) / 2, (u0 + u1) / 2, s), mat=m, bevel=bevel, taper=taper)
def turned(prof, u, m, seg=32, bevel=0): return lathe([(r, f) for r, f in prof], G(0, u), mat=m, seg=seg, bevel=bevel)
def wire(pts, r, m, n=40): return cable([G(*p) for p in pts], r, m, n)
def turn2(pts, a): return [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in pts]
def oval(a, b, n=14, c=(0, 0)): return [(c[0] + a * math.cos(i / n * 2 * PI), c[1] + b * math.sin(i / n * 2 * PI)) for i in range(n)]
def decal(shape, f, u, s, m, size=1, rot=0, t=.006, bevel=.0015): return side([(f + x * size, u + y * size) for x, y in turn2(shape, rot)], t, m, s, bevel)
FLIP = [(.0, .0), (.35, .42), (.42, .95), (.2, 1.12), (.02, .7), (-.2, .35)]
def turtle(f, u, s, size, skin, shell, rot=0):
    """Small flat turtle seen from above, swimming forward, standing off a side face at s."""
    k = math.copysign(1, s)
    for q in (1, -1):
        decal([(x * .8 + .3, q * (y * .85 + .3)) for x, y in FLIP][::q], f, u, s, skin, size, rot); decal([(x * -.5 - .45, q * (y * .5 + .3)) for x, y in FLIP][::-q], f, u, s, skin, size, rot)
    decal(oval(.3, .24, 10, (.95, 0)), f, u, s, skin, size, rot); decal(oval(.8, .6), f, u, s + k * .003, shell, size, rot, .01)
    decal(oval(.3, .24, 6), f, u, s + k * .008, skin, size, rot, .006); [decal([(.4 * math.cos(a), .32 * math.sin(a)), (.72 * math.cos(a - .1), .54 * math.sin(a - .1)), (.72 * math.cos(a + .1), .54 * math.sin(a + .1))], f, u, s + k * .008, skin, size, rot, .006, 0) for a in np.arange(6) * PI / 3 + PI / 6]
def curl(f, u, s, size, m, k=1, r=.0035):
    """Engraved scroll."""
    wire([(f + size * (1 - t) * math.cos(t * 7.5) * k, u + size * (1 - t) * math.sin(t * 7.5), s) for t in np.linspace(0, .85, 16)], r, m, 36)

def revolver():
    blue, nick, gold, pearl, dark, coral = mat('blued', '#1a5f86', 'plastic', rough=.13), mat('nickel', '#e4eef2', 'steel', rough=.3, grime=.1), mat('gold', '#f5b63a', 'steel', rough=.34, grime=.1), mat('pearl', '#fbeee2', 'bone', rough=.18), mat('dark', '#181d24', 'steel'), mat('coral', '#e8604c', 'cloth')
    U = .145
    # barrel, rib, ejector rod
    turned([(.03, .2), (.05, .205), (.05, .62), (.062, .63), (.064, .645), (.064, .69), (.058, .7), (.036, .7), (.034, .66), (0, .66)], U, blue); turned([(.0635, .636), (.068, .643), (.068, .655), (.0635, .662)], U, gold); turned([(.0495, .25), (.055, .256), (.055, .276), (.0495, .282)], U, gold); bar(.655, .664, U, .034, dark)
    box(.2, .66, U + .042, U + .07, .03, nick); [box(.23 + i * .045, .25 + i * .045, U + .068, U + .075, .026, blue, bevel=.002) for i in range(8)]; side([(.6, U + .066), (.665, U + .066), (.665, U + .115), (.65, U + .118)], .014, gold, bevel=.003)
    bar(.2, .56, U - .066, .021, nick, seg=16); turned([(.02, .54), (.03, .546), (.03, .57), (.016, .585), (0, .588)], U - .066, gold, 20); box(.2, .57, U - .06, U - .03, .024, blue)
    # cylinder with flutes
    cyl = turned([(0, .06), (.088, .06), (.098, .068), (.098, .195), (.088, .205), (0, .205)], U, nick, 48); tool = [rod(G(.115, U + .106 * math.cos(a), .106 * math.sin(a)), G(.26, U + .106 * math.cos(a), .106 * math.sin(a)), .023, mat=blue, seg=16) for a in np.arange(6) * PI / 3 + PI / 6]
    for t in tool: cut(cyl, t)
    for a in np.arange(6) * PI / 3: bar(.2, .2085, U + .062 * math.cos(a), .021, dark, .062 * math.sin(a), seg=14)
    turned([(.0975, .078), (.101, .082), (.101, .092), (.0975, .096)], U, gold, 48)
    # frame: strap over, strap under, shield behind
    box(.0, .235, U + .094, U + .125, .055, blue, bevel=.008); box(.0, .235, U - .13, U - .096, .055, blue, bevel=.008); side([(.205, U - .128), (.245, U - .11), (.25, U - .02), (.25, U + .1), (.235, U + .124), (.205, U + .124)], .062, blue); turned([(0, .012), (.07, .012), (.088, .024), (.09, .055), (0, .055)], U, blue, 32)
    side([(.03, U - .125), (.03, U + .125), (-.0, U + .12), (-.045, U + .03), (-.055, U - .05), (-.03, U - .13)], .058, blue, bevel=.012)
    side([(-.02, U + .05), (-.055, U + .06), (-.075, U + .12), (-.115, U + .13), (-.11, U + .148), (-.06, U + .15), (-.03, U + .11), (.005, U + .09)], .022, gold, bevel=.005)
    # guard and trigger
    wire([(.13, U - .125), (.135, U - .19), (.09, U - .225), (.045, U - .215), (.022, U - .165)], .0095, gold); side([(.07, U - .12), (.09, U - .12), (.07, U - .16), (.075, U - .195), (.062, U - .195), (.052, U - .16)], .014, nick, bevel=.003)
    # grip
    g = [(.03, .03), (.026, -.02), (.012, -.08), (.012, -.12), (.03, -.165), (-.02, -.185), (-.09, -.175), (-.082, -.12), (-.062, -.06), (-.055, .0), (-.055, .045)]; side(g, .034, blue, bevel=.006)
    side([(f * .84 - .003, u * .95 + .002) for f, u in g], .066, pearl, bevel=.018); side([(.032, .018), (-.058, .034), (-.058, .055), (.034, .045)], .072, gold, bevel=.004)
    side([(.034, -.16), (-.02, -.182), (-.096, -.17), (-.096, -.19), (-.02, -.203), (.037, -.18)], .075, gold, bevel=.005)
    for s in (1, -1):
        turtle(-.028, -.045, s * .0345, .024, gold, blue, PI / 2 + .2); decal(oval(.082, .046, 22), .44, U, s * .05, gold); decal(oval(.074, .039, 22), .44, U, s * .0525, pearl); turtle(.436, U, s * .057, .038, blue, gold, 0); box(.3, .56, U - .001, U + .001, .004, gold, s * .0495, 0)
        [curl(f, U + .012 * k, s * .049, .02, gold, k) for f, k in ((.325, 1), (.555, -1), (.3, -1), (.585, 1))]; bolts([G(-.02, U + .0, s * .028), G(.22, U - .07, s * .03)], (0, s, 0), .012, gold)
        curl(.0, U - .06, s * .029, .02, gold, 1)
    # her neckerchief's colour, tied round the butt
    wire([(-.03, -.2), (-.05, -.225), (-.03, -.25), (-.012, -.225), (-.03, -.2)], .005, gold, 24); [side([(-.03, -.24), (-.03 + d, -.33), (-.01 + d, -.345), (.004 + d, -.325), (-.018, -.24)], .008, coral, s, .002) for d, s in ((-.045, -.006), (.02, .006))]

def pistol():
    olive, tan, coral, cor2, blk, wht, gun, yel, teal, glow = mat('olive', '#58653c', 'paint', chip=.3, grime=.3), mat('tan', '#b88d58', 'plastic', rough=.6), mat('coral', '#ee5f4a', 'paint', chip=.35, grime=.15, rough=.35), mat('coral2', '#b8392c', 'paint', chip=.2, grime=.2), mat('black', '#23272a', 'plastic', rough=.45), mat('white', '#fff6e2', 'plastic'), mat('gunmetal', '#59636a', 'steel'), mat('yellow', '#ffc93f', 'plastic'), mat('teal', '#1b9aa0', 'plastic'), mat('dot', '#8dffcb', 'glow', strength=4)
    # slide: chamfered along the top, thick
    sec = [(-.062, .075), (.062, .075), (.062, .175), (.04, .205), (-.04, .205), (-.062, .175)]; hull([G(f, u, s) for f in (-.085, .5) for s, u in sec], coral, .008); hull([G(.525, u * .98 + .003, s * .88) for s, u in sec] + [G(.49, u, s * .98) for s, u in sec], cor2, .006)
    for s in (1, -1):
        for i in range(5): side([(-.066 + i * .024, .088), (-.056 + i * .024, .088), (-.044 + i * .024, .17), (-.054 + i * .024, .17)], .01, cor2, s * .0615, .002)
        for i in range(3): side([(.41 + i * .024, .088), (.42 + i * .024, .088), (.432 + i * .024, .17), (.422 + i * .024, .17)], .01, cor2, s * .0615, .002)
    turned([(.03, .49), (.03, .53), (.043, .533), (.046, .54), (.046, .575), (.04, .582), (.025, .582), (.023, .555), (0, .555)], .137, gun, 28); bar(.55, .558, .137, .024, blk); bar(.5, .54, .09, .015, gun, seg=16)
    side([(.17, .165), (.27, .165), (.262, .2), (.178, .2)], .05, blk, .035, .003); bar(.185, .255, .186, .014, yel, .045, seg=12)
    # sights
    side([(-.07, .2), (-.025, .2), (-.03, .232), (-.07, .238)], .07, blk); box(-.072, -.025, .222, .242, .018, coral, bevel=.001); [ball(.007, glow, G(-.071, .226, s * .022), seg=8) for s in (1, -1)]; side([(.44, .2), (.49, .2), (.485, .24), (.47, .24)], .018, blk); ball(.008, glow, G(.471, .23), seg=8)
    # frame
    side([(-.075, .03), (-.1, .062), (-.085, .078), (.47, .078), (.47, .04), (.44, .022), (.16, .022), (.13, .0), (-.03, .0)], .104, olive, bevel=.009); [box(.24 + i * .045, .265 + i * .045, .012, .03, .08, blk, bevel=.003) for i in range(5)]
    g = [(.046, .03), (.04, -.03), (.026, -.13), (-.075, -.155), (-.062, -.06), (-.062, .0), (-.07, .04)]; side(g, .078, olive, bevel=.016); side([(-.056, -.0), (-.03, .008), (.027, -.012), (.014, -.115), (-.056, -.128)], .094, tan, bevel=.01)
    for s in (1, -1):
        for i in range(4): side([(-.042, -.028 - i * .024), (.014, -.02 - i * .024), (.013, -.03 - i * .024), (-.043, -.038 - i * .024)], .006, olive, s * .0465, .001)
    side([(.034, -.125), (-.08, -.155), (-.092, -.178), (.034, -.15)], .1, blk, bevel=.01); side([(.03, -.142), (-.09, -.172), (-.09, -.195), (.03, -.165)], .088, coral, bevel=.008)
    # squared guard, trigger, levers
    for a, b, c, d in (((.03, -.085), (.15, -.095), (.15, -.112), (.026, -.102)), ((.138, -.1), (.155, -.112), (.18, .02), (.16, .02))): side([a, b, c, d], .036, olive, bevel=.005)
    side([(.075, .004), (.1, .004), (.082, -.04), (.088, -.075), (.074, -.075), (.064, -.04)], .02, coral, bevel=.004); side([(-.09, .1), (-.12, .13), (-.115, .16), (-.095, .165), (-.08, .14)], .022, gun)
    for s in (1, -1): side([(.02, .045), (.1, .045), (.1, .058), (.03, .062)], .012, gun, s * .053, .003); bolts([G(.13, .045, s * .051), G(-.055, .02, s * .05)], (0, s, 0), .009, gun)
    # stickers on both cheeks: turtle on the sun, a wave, a no-raccoons sign, a star
    for s in (1, -1):
        q = s * .0625; k = s * .004; decal(oval(.056, .05, 18), .33, .127, q, yel, 1, 0, .006); turtle(.328, .127, q + k, .03, wht, teal, .25)
        decal(oval(.034, .034, 16), .115, .128, q, wht); decal(oval(.028, .028, 16), .115, .128, q + k * .6, cor2); decal(oval(.021, .021, 16), .115, .128, q + k * 1.2, wht); [decal([(x * .01, .016 * v) for x, v in ((-1.5 * e, 1), (-.5 * e, 1), (-1.1 * e, 0))][::e], .115, .128 + .004, q + k * 1.7, blk) for e in (1, -1)]; decal(oval(.014, .012, 8), .115, .125, q + k * 1.7, blk); decal([(-.004, -.027), (.004, -.027), (.004, .027), (-.004, .027)], .115, .128, q + k * 2.6, cor2, 1, .8)
        decal([(-.045, -.02), (.05, -.02), (.05, -.008), (.03, .0), (.02, .012), (.03, .02), (.01, .024), (-.012, .014), (-.03, -.002)], .222, .108, q, teal, .8); decal([(-.03, -.006), (-.008, .0), (.014, .003), (.02, .012), (.03, .02), (.01, .024), (-.012, .014)], .222, .1105, q + k * .7, wht, .8)
    # shell on a cord
    wire([(-.085, -.18), (-.12, -.2), (-.125, -.25), (-.115, -.275)], .0045, tan); [side([(-.115, -.27), (-.115 + .055 * math.sin(a - .16), -.27 - .06 * math.cos(a - .16)), (-.115 + .062 * math.sin(a), -.27 - .068 * math.cos(a)), (-.115 + .055 * math.sin(a + .16), -.27 - .06 * math.cos(a + .16))], .022, wht if i % 2 else coral, 0, .003) for i, a in enumerate(np.linspace(-.85, .85, 6))]

def flintlock():
    wood, brass, iron, dark, flint, red, bone = mat('walnut', '#6a3520', 'wood', rough=.35), mat('brass', '#f0ab3c', 'steel', rough=.36, grime=.15), mat('iron', '#8b979e', 'steel', grime=.15), mat('soot', '#1b1816', 'paint', chip=.1), mat('flint', '#8fa3a4', 'bone'), mat('sash', '#c9332c', 'cloth'), mat('ivory', '#f3e3c0', 'bone')
    U = .165
    # barrel: eight-sided breech, rings, wide bell
    turned([(0, -.02), (.05, -.02), (.062, -.01), (.06, .3)], U, brass, 8); turned([(.052, .28), (.05, .5), (.06, .58), (.085, .65), (.118, .7), (.128, .712), (.128, .73), (.116, .738), (.1, .728), (.07, .66), (.045, .58), (.04, .4), (0, .4)], U, brass, 36); bar(.55, .56, U, .06, dark)
    [turned([(r, f - .016), (r + .012, f - .01), (r + .014, f), (r + .012, f + .01), (r, f + .016)], U, brass, 36) for r, f in ((.058, .3), (.05, .52))]; turned([(.0, -.05), (.018, -.046), (.022, -.034), (.014, -.022), (.05, -.018)], U, brass, 20); ball(.011, bone, G(.7, U + .124), seg=12)
    for a in np.arange(10) * PI / 5: ball(.009, iron, G(.72, U + .127 * math.cos(a), .127 * math.sin(a)), seg=8)
    # stock: one carved piece, curling down into a bird's-head butt
    pts = [G(.47, U - .058), G(.3, U - .066), G(.12, U - .062), G(.035, .06), G(-.005, -.01), G(-.055, -.09), G(-.12, -.145)]
    def st(P):
        d, t = kit.limb(P * [1, 1.0, 1], pts, [.03, .036, .042, .05, .038, .036, .045], 36); f, u = P[:, 2], -P[:, 0]; body = np.maximum(np.maximum(np.abs(P[:, 1]) - .054, np.abs(u - U + .035) - .05), np.maximum(-.03 - f, f - .28)); d = kit.smin(d, body, .05); return kit.smax(d, .057 - np.hypot(P[:, 1], u - U), .008) - .0012 * np.sin(kit.fbm(P * [30, 30, 5], 1, 3) * 9)
    sculpt(st, (-.24, -.09, -.2), (.22, .09, .54), 230, 'stock', wood)
    # butt cap with a ring of beads, ramrod, bands
    c, ax = G(-.128, -.152), Vector(G(-.65, -.55)).normalized(); q = lathe([(.044, -.018), (.054, -.012), (.056, .0), (.054, .012), (.045, .03), (.026, .044), (.012, .047), (.014, .058), (0, .064)], mat=brass, seg=32); q.matrix_world = Matrix.Translation(c) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bar(.1, .62, U - .105, .011, wood, seg=14); turned([(.012, .6), (.02, .604), (.02, .63), (.012, .64), (0, .64)], U - .105, brass, 16); [side([(f - .014, U - .13), (f + .014, U - .13), (f + .014, U - .01), (f - .014, U - .01)], .092, brass, bevel=.02) for f in (.22, .43)]
    # guard and trigger
    wire([(.16, .058), (.15, -.0), (.11, -.04), (.07, -.035), (.045, -.0), (.03, -.03), (.035, -.05)], .0085, brass); side([(.075, .06), (.095, .06), (.085, .03), (.095, .0), (.083, -.005), (.07, .03)], .012, iron, bevel=.003); [ball(.013, brass, G(*p), seg=14) for p in ((.036, -.05),)]
    # lock on her right side (toward the viewer), carved plate on the other
    s = -1; lock = [(-.03, .1), (.0, .075), (.1, .09), (.2, .085), (.235, .11), (.2, .14), (.1, .145), (.0, .15)]
    for e in (1, -1): side(lock, .012, iron if e < 0 else brass, e * .059, .004); bolts([G(.0, .115, e * .064), G(.2, .113, e * .064)], (0, e, 0), .009, brass if e < 0 else iron); 
    turtle(.1, .115, .066, .03, iron, wood, .0)
    side([(.028, .115), (.05, .135), (.036, .175), (.03, .2), (.05, .225), (.085, .232), (.1, .252), (.06, .262), (.02, .248), (-.0, .21), (.004, .17), (.014, .14)], .018, iron, -.078, .004); rod(G(.034, .13, -.066), G(.034, .13, -.094), .018, mat=brass, seg=16); side([(.075, .234), (.092, .22), (.122, .232), (.12, .243), (.098, .25)], .03, flint, -.08, .002); box(.055, .1, .25, .262, .03, red, -.08, .003); side([(-.0, .235), (-.03, .262), (-.035, .285), (-.018, .29), (.02, .25)], .014, iron, -.078, .003)
    side([(.13, .145), (.155, .145), (.165, .19), (.155, .232), (.142, .23), (.146, .19)], .03, brass, -.08, .003); box(.1, .18, .13, .15, .036, brass, -.078, .004)
    # red sash tied round the wrist of the butt, brass tacks
    a = Vector(G(-.09, -.12)); q = lathe([(.039, -.016), (.05, -.012), (.052, 0), (.05, .012), (.039, .016)], mat=red, seg=24); q.matrix_world = Matrix.Translation(a) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4(); ball(.02, red, G(-.055, -.155), (1, .9, 1), 14); [side([(-.05, -.15), (-.06 + d, -.25), (-.04 + d, -.29), (-.018 + d, -.245), (-.04, -.15)], .008, red, e, .002) for d, e in ((-.04, -.008), (.02, .008))]
    [ball(.007, brass, G(.04 - i * .016, .075 - i * .032, e * (.048 - .002 * i)), seg=8) for i in range(3) for e in (1, -1)]
def cannonball():
    iron, hot = mat('ball iron', '#2c333a', 'steel'), mat('ball grin', '#fff0c9', 'plastic'); ball(.15, iron, seg=20)
    # a grin and two cross eyebrows, painted on by someone who enjoys this
    for s in (1, -1): place(ball(.034, hot, seg=10), (s * .052, -.03, .132), (0, 0, 0)); place(ball(.016, iron, seg=8), (s * .048, -.034, .163)); block((.075, .02, .02), (s * .055, -.075, .128), (0, 0, -s * .5), iron, .004)
    [ball(.02, hot, (x, .055 - 6 * x * x, .137 - 2 * x * x), seg=8) for x in np.linspace(-.075, .075, 6)]
GUN = dict(hero=(-.12, -1, .1), roll=52)
if __name__ == '__main__': main({'handgun_a': (revolver, GUN), 'handgun_b': (pistol, GUN), 'handgun_c': (flintlock, GUN)})
if __name__ == '__main__' and (len(sys.argv) < 2 or 'game' in sys.argv): shoot('handgun_c_shot', cannonball, ['game'], budget=700)
