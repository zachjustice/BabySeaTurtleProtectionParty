"""Fireballs, thrown by hand. a: a smug little sun, b: a cracked turtle-shell meteor, c: a ghost-fire sea turtle.
Origin at the centre. The face, eye or shell looks toward -y. b trails its fire toward +z, c swims toward +z."""
from gear import *
PI = math.pi
def tongues(P, L, flat=1.0, k=.012):
    """Union of tapered flame tongues. L: (points, radii). flat > 1 squashes them front to back."""
    d = np.full(len(P), 9.); Q = P * [1, flat, 1]
    for pts, r in L: q = np.array(pts, float) * [1, flat, 1]; d = kit.smin(d, kit.limb(Q, q, r, 10)[0], k)
    return d / max(1, flat ** .5)
def corona(n, r0, r1, w, bend, off, alt=0, y=0):
    """Ring of licking flames in the x-z plane."""
    o = []
    for i in range(n):
        a = (i + off) / n * 2 * PI; R = r1 - alt * (i % 2); at = lambda r, da: (r * math.sin(a + da), y, r * math.cos(a + da)); o.append(([at(r0, -bend * .2), at(r0 + (R - r0) * .4, bend * .25), at(r0 + (R - r0) * .75, bend * .9), at(R, bend * .55)], [w, w * .9, w * .45, .004]))
    return o
def lit(name, c, s=1.2): m = mat(name, c, 'glow', strength=s); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .4; return m
def sun():
    red, org, yel, gold, ink, hot, blush = lit('flame red', '#d62f16', .5), lit('flame orange', '#ff7d12', .7), lit('flame yellow', '#ffc22b', .8), lit('sun gold', '#ffab17', .55), mat('sun ink', '#8f2410', 'plastic', rough=.4), lit('hot', '#fff0b0', 1.1), mat('blush', '#ff6a3c', 'plastic')
    sculpt(lambda P: tongues(P, corona(11, .13, .335, .05, .62, 0, .055), 1.5), (-.36, -.09, -.36), (.36, .09, .36), 190, 'corona red', red)
    for s in (1, -1): sculpt(lambda P, s=s: tongues(P, corona(11, .12, .262, .036, .62, .45, .03, s * .035), 1.5), (-.29, -.1, -.29), (.29, .1, .29), 170, 'corona orange', org)
    for s in (1, -1): sculpt(lambda P, s=s: tongues(P, corona(14, .12, .205, .024, .7, .2, .012, s * .075), 1.4), (-.23, -.12, -.23), (.23, .12, .23), 150, 'corona yellow', yel)
    # body: round, with a spiral pressed into each cheek side
    ball(.158, gold, seg=48)
    R = .158; on = lambda x, z, s, h=0: ((R + h) * x, s * math.sqrt(max(1e-4, 1 - x * x - z * z)) * (R + h), (R + h) * z)
    for s in (1, -1):
        for e in (1, -1):
            cx, cz = e * .38, .2; cable([on(cx + e * .2 * (1 - t) * math.cos(t * 9.5 + 1.2), cz + .2 * (1 - t) * math.sin(t * 9.5 + 1.2), s, .003) for t in np.linspace(0, .9, 26)], .0085, ink, 60)
            place(ball(.026, blush, seg=12), on(e * .62, -.2, s, -.012)); cable([on(e * x, z, s, .004) for x, z in ((.12, .5), (.32, .64), (.58, .56))], .009, ink, 14)
        cable([on(x, z, s, .003) for x, z in ((-.48, -.2), (-.3, -.42), (0, -.5), (.3, -.42), (.5, -.16))], .0095, ink, 30); cable([on(x, z, s, .003) for x, z in ((.42, -.1), (.5, -.16), (.58, -.13))], .0085, ink, 10)
        hull([on(x, z, s, h) for x, z in ((-.3, -.41), (0, -.49), (.3, -.41), (.2, -.36), (-.2, -.36)) for h in (-.01, .006)], hot, .002)
        cable([on(x, z, s, .006) for x, z in ((.0, .2), (-.03, .02), (-.02, -.08), (.05, -.08))], .011, gold, 14)
    for i in range(7): a = i * 2.4; r = .3 + .03 * (i % 3); ball(.011 + .005 * (i % 3), yel if i % 2 else org, (r * math.sin(a), .05 * (-1) ** i, r * math.cos(a) + .02), seg=10)
def meteor():
    blk, edge, ember, red, dred, bone, eye, slit = mat('basalt', '#23202a', 'bone', rough=.5), mat('shell edge', '#4a3f4c', 'bone', rough=.45), lit('ember', '#ff5a1a', 3.), lit('blood fire', '#b3121b', .5), lit('deep fire', '#5e0a18', .25), mat('claw bone', '#d9c8a4', 'bone'), lit('eye', '#ffc533', 1.6), mat('slit', '#120a0c', 'plastic', rough=.2)
    # hot inside, seen between the scutes
    E = np.array([.2, .2, .18]); sculpt(lambda P: kit.ell(P, (0, 0, 0), E * .955), (-.24,) * 3, (.24,) * 3, 60, 'inside', ember)
    pts = [(0, -1, .0)] + [(math.sin(i / 6 * 2 * PI) * .86, -.62, math.cos(i / 6 * 2 * PI) * .86) for i in range(6)] + [(math.sin((i + .5) / 9 * 2 * PI), .12, math.cos((i + .5) / 9 * 2 * PI)) for i in range(9)] + [(math.sin(i / 5 * 2 * PI) * .75, .8, math.cos(i / 5 * 2 * PI) * .75) for i in range(5)] + [(0, 1, 0)]
    C = np.array(pts); C /= np.linalg.norm(C, axis=1)[:, None]
    def scutes(P):
        n = P / E; n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9); D = np.sort(np.linalg.norm(n[:, None] - C[None], axis=2), 1); gap = (D[:, 1] - D[:, 0]) * .11; j = .004 * kit.fbm(P, 22, 3); d = kit.ell(P, (0, 0, 0), E * 1.06); dome = -.024 * np.clip(D[:, 0] / .6, 0, 1) ** 2 + .017; ring = .0022 * np.sin(D[:, 0] * 48); return kit.smax(np.maximum(d - dome - ring - j, -(d + .03)), .0085 - gap + j * .6, .012)
    sculpt(scutes, (-.27,) * 3, (.27,) * 3, 210, 'scutes', blk)
    # eye in the middle scute, bone claws round the rim
    place(ball(.08, eye, seg=28), (0, -.208, .0), scale=(1.15, .72, .86)); place(ball(.02, slit, seg=14), (0, -.262, 0), scale=(.62, .5, 2.5)); L = lathe([(.082, -.03), (.108, -.024), (.112, .008), (.09, .016), (.08, .014)], (0, -.205, 0), (PI / 2, 0, 0), edge, 24); L.scale = (1.15, .9, .86)
    for i in range(9):
        a = (i + .5) / 9 * 2 * PI
        if math.cos(a) > .8: continue
        u = Vector((math.sin(a), 0, math.cos(a))); p = u * .19; lathe([(.03, -.02), (.034, 0), (.026, .03), (.012, .07), (0, .098 + .02 * (i % 2))], mat=bone if i % 2 else edge, seg=10).matrix_world = Matrix.Translation(p) @ (u + Vector((0, -.25, 0))).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    # fire streaming off the back
    def tail(n, r, l, w, seed, out=.0):
        o = []
        for i in range(n):
            a = (i + seed * .37) / n * 2 * PI; k = .55 + .5 * ((i * 5 + seed * 3) % 7) / 6; at = lambda q, da, z: (r * q * math.sin(a + da), r * q * math.cos(a + da), z); L = l * k
            o.append(([at(1, 0, .06), at(1.16, .12, .16), at(.95, .42, .16 + L * .42), at(.62, .5, .16 + L * .74), at(.8 + out, .32, .16 + L)], [w * .7, w, w * .8, w * .42, .003])); o.append(([at(1.1, .15, .17), at(1.4, .0, .2 + L * .28), at(1.42 + out, -.16, .22 + L * .46)], [w * .55, w * .4, .003]))
        return o
    sculpt(lambda P: tongues(P, tail(8, .175, .4, .042, 1, .3), k=.02), (-.34, -.34, -.02), (.34, .34, .62), 210, 'fire deep', dred); sculpt(lambda P: tongues(P, tail(7, .135, .44, .046, 2, .2), k=.025), (-.28, -.28, -.02), (.28, .28, .66), 190, 'fire red', red); sculpt(lambda P: tongues(P, tail(5, .075, .36, .042, 3, .2), k=.025), (-.2, -.2, .0), (.2, .2, .6), 150, 'fire core', ember)
    for i in range(6): a = i * 2.4; ball(.012 + .005 * (i % 3), ember if i % 2 else red, (.15 * math.sin(a), .15 * math.cos(a), .5 + .03 * i), seg=8)
def ghost():
    deep, teal, mint, pale, ink = lit('ghost deep', '#07616e', .3), lit('ghost teal', '#0fa89f', .5), lit('ghost mint', '#4fe8b0', .7), lit('ghost pale', '#dcfff0', 1.3), mat('hollow', '#043039', 'plastic', rough=.3)
    m = lambda L: L + [([(-x, y, z) for x, y, z in p], r) for p, r in L]
    # body and long flippers that fray into flame
    fl = m([([(.1, .0, .13), (.24, -.01, .19), (.37, .015, .08), (.44, .035, -.08)], [.05, .055, .036, .004]), ([(.27, .0, .15), (.31, .02, .04), (.33, .035, -.08)], [.03, .026, .003]), ([(.18, .0, .12), (.21, .015, .03), (.215, .03, -.04)], [.03, .022, .003]), ([(.09, .01, -.12), (.17, .01, -.21), (.2, .03, -.33)], [.036, .034, .003]), ([(.08, .01, -.14), (.1, .02, -.26), (.09, .035, -.38)], [.03, .024, .003])])
    def body(P):
        d = kit.ell(P, (0, .012, 0), (.17, .062, .2)); d = kit.smin(d, kit.cap(P, (0, -.005, .15), (0, -.02, .25), .045, .05), .05); d = kit.smin(d, kit.ell(P, (0, -.022, .285), (.066, .058, .078)), .03); return kit.smin(d, tongues(P, fl, 1.7), .03)
    sculpt(body, (-.48, -.12, -.42), (.48, .11, .4), 250, 'body', mint)
    # shell: dark plates with light between
    E = np.array([.172, .105, .2]); c0 = np.array((0, -.02, -.005)); C = np.array([(0, z) for z in (.13, .03, -.075, -.16)] + [(s * .092, z) for s in (1, -1) for z in (.085, -.02, -.115)] + [(s * .165, z) for s in (1, -1) for z in (.13, .05, -.04, -.13)])
    sculpt(lambda P: np.maximum(kit.ell(P, c0, E * .965), P[:, 1] - .015), (-.2, -.15, -.24), (.2, .05, .24), 80, 'glow', pale)
    def plates(P):
        D = np.sort(np.linalg.norm(P[:, [0, 2]][:, None] - C[None], axis=2), 1); d = kit.ell(P, c0, E * 1.03); return kit.smax(np.maximum(d + .16 * np.minimum(D[:, 0], .06) - .008, P[:, 1] - .012), .006 - (D[:, 1] - D[:, 0]) * .5, .008)
    sculpt(plates, (-.21, -.17, -.24), (.21, .04, .24), 190, 'plates', deep)
    rim = [(.182 * math.sin(a), .008, -.005 + .21 * math.cos(a)) for a in np.linspace(0, 2 * PI, 41)]; cable(rim, .017, teal, 60)
    [place(ball(.05, teal, seg=16), (s * .056, .062, z), scale=(1.0, .34, w)) for s in (1, -1) for z, w in ((.1, .85), (.015, .85), (-.07, .8))]
    for s in (1, -1): place(ball(.021, ink, seg=14), (s * .045, -.057, .302), scale=(.85, .8, 1.25)); ball(.007, pale, (s * .047, -.073, .31), seg=8)
    cable([(-.03, -.04, .357), (0, -.032, .365), (.03, -.04, .357)], .004, ink, 10)
    # spirit flames streaming from the shell and tail
    back = [([(x, -.05 + abs(x) * .3, -.1), (x * 1.25, -.09, -.23), (x * .9 + .02, -.07, -.36), (x * 1.1, -.04, -.46 + abs(x))], [.02, .036, .022, .003]) for x in (-.1, 0, .1)]; sculpt(lambda P: tongues(P, back, 1.2, .02), (-.22, -.16, -.5), (.22, .06, -.05), 130, 'tail fire', teal)
    sculpt(lambda P: tongues(P, [([(x, -.05, -.16), (x * 1.2, -.075, -.25), (x, -.06, -.35)], [.014, .02, .002]) for x in (-.05, .05)], 1), (-.12, -.15, -.38), (.12, .04, -.12), 80, 'tail hot', pale)
    for i, (x, y, z, r) in enumerate(((.27, -.05, -.16, .014), (-.3, -.04, -.12, .011), (.14, -.08, -.42, .012), (-.17, -.06, -.4, .016), (.38, -.02, .17, .01))): ball(r, pale if i % 2 else mint, (x, y, z), seg=10)
if __name__ == '__main__': main({'fireball_a': (sun, dict(hero=(-.35, -1, .15), roll=-8)), 'fireball_b': (meteor, dict(hero=(-.5, -1, -.1), roll=-24)), 'fireball_c': (ghost, dict(hero=(-.45, -1, .35), roll=26))})
