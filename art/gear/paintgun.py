"""Paint guns. a: pump water blaster with paint tanks, b: spattered paintball marker, c: a live octopus. Each also has its projectile, <id>_shot."""
from airhorn import *
PINK, YEL, CYAN, LIME, ORG = '#ff3f8e', '#ffd21f', '#17c3d6', '#7ed321', '#ff7a1a'
gloss = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .2, **k})

def sweep(pts, radii, m, n=26, seg=12, flat=1., name='tentacle'):
    """Round tube through pts with changing thickness. Returns it with its centre line and side directions."""
    Q = kit.spline(pts, n); R = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); U = []
    for t in T: u = u - t * (u @ t); u /= np.linalg.norm(u); U.append(u.copy())
    bm = bmesh.new(); L = [[bm.verts.new(q + r * (a * C(g) * flat + np.cross(t, a) * S(g))) for g in (2 * PI * i / seg for i in range(seg))] for q, r, t, a in zip(Q, R, T, U)]
    for A, B in zip(L, L[1:]): [bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i])) for i in range(seg)]
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, name, m, smooth_angle=70), Q, R, T
def blob(c, n, r, m, h=.35, seed=0):
    """A splat stuck on a surface at c, facing n: a flat drop with smaller ones round it."""
    n = Vector(n).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix(); rnd = np.random.RandomState(seed)
    def one(p, r, h): o = ball(1, m, seg=12); o.matrix_world = Matrix.Translation(p) @ q.to_4x4() @ Matrix.Diagonal((r, r * (.8 + .35 * rnd.rand()), r * h, 1))
    one(Vector(c), r, h)
    for i in range(6): a = rnd.rand() * 6.3; d = r * (.8 + .75 * rnd.rand()); one(Vector(c) + q @ Vector((d * C(a), d * S(a), 0)), r * (.16 + .3 * rnd.rand()), h)

def blaster():
    vio, vio2, yel, org, wht, dark = gloss('violet', '#5a35d6'), gloss('violet dark', '#35208a'), gloss('yellow', YEL), gloss('orange', '#ff6a1c'), gloss('white', '#fff6e2'), mat('rubber', '#23212e', 'rubber')
    clear = mat('clear', '#ffffff', 'glass'); b = next(n for n in clear.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['IOR'].default_value = 1.05; b.inputs['Transmission Weight'].default_value = 1; b.inputs['Coat Weight'].default_value = 1; X = -.2
    # body: two moulded halves, with a yellow chevron on both sides
    plate([(-.32, -.2), (-.35, -.08), (-.34, .16), (-.3, .34), (-.27, .52), (-.12, .52), (-.09, .4), (-.09, .1), (-.07, -.02), (-.09, -.2), (-.2, -.27)], .15, mat=vio, bevel=.032)
    disc([(-.29, .0), (-.29, .1), (-.13, .22), (-.13, .12)], .074, .016, yel, .005); disc([(-.29, .13), (-.29, .2), (-.13, .32), (-.13, .25)], .074, .016, org, .005); disc([(-.3, -.17), (-.32, -.07), (-.14, -.03), (-.13, -.18), (-.2, -.23)], .073, .014, vio2, .006)
    disc(star(.042), .082, .012, wht, .003, -.215, -.12); both(lambda s: bolts([(-.3, s * .073, .3), (-.12, s * .073, .44), (-.12, s * .073, .06)], (0, s, 0), .011, dark))
    # barrel: fat stepped tube with a huge nozzle
    tube(.075, .5, .84, yel, X, b=.012); [ring(.075, z, .028, .012, org, X) for z in (.55, .61, .67)]; tube(.105, .8, .9, vio, X, b=.016)
    P = [(.085, .88), (.09, .95), (.115, 1.02), (.15, 1.07), (.158, 1.1), (.15, 1.115)]; shell(P, .03, org, X, seg=32, deep=.93, inner=yel); [block((.035, .02, .12), (X + .118 * C(a), .118 * S(a), .96), (0, 0, a), org, .006, (.5, 1)) for a in np.arange(6) * PI / 3 + .3]; lathe([(0, .96), (.04, .96), (.03, 1.0), (0, 1.0)], (X, 0, 0), mat=dark, seg=16)
    # three tanks on top: clear shells with paint and bubbles in them
    for i, (z, c, h) in enumerate(((-.06, PINK, .27), (.13, YEL, .3), (.32, CYAN, .26))):
        p = gloss('paint%d' % i, c, rough=.12); x0 = -.33; R = .088; t = lambda q, m: lathe(q, (x0, 0, z), (0, -PI / 2, 0), mat=m, seg=26)
        t([(0, 0), (R + .012, 0), (R + .012, .035), (R - .01, .045), (0, .045)], wht); top = h - .07; t([(0, .04), (R - .012, .04), (R - .008, .06), (R - .008, top - .05), (R - .03, top - .035), (0, top - .035)], p)
        if LOW[0]: t([(R - .008, top - .05), (R - .012, h - .03), (R - .04, h), (0, h)], gloss('air', '#dff3f2')); [block((.12, .012, .02), (x0 - .12, -s * (R - .008), z + .025), mat=wht, bevel=0) for s in (1, -1)]
        else: t([(R, .045), (R + .002, h - .05), (R - .012, h - .018), (R - .04, h), (0, h)], clear); [ball(.007 + .004 * (j % 3), wht, (x0 - .08 - .025 * j, .05 * S(j * 2.1), z + .05 * C(j * 2.1)), seg=8) for j in range(5)]
        t([(.0, h - .006), (.045, h - .006), (.05, h), (.05, h + .035), (.04, h + .045), (0, h + .045)], org if i != 1 else vio); [block((.03, .012, .014), (x0 - h - .02, .052 * S(a), z + .052 * C(a)), (a, 0, 0), dark, .003) for a in np.arange(6) * PI / 3]
    # pump: rod, sliding grip; rear grip loop with trigger
    rod((-.075, 0, .18), (-.075, 0, .8), .017, mat=wht, seg=14); bar(.2, .42, org, r=.036, n=6); [block((.085, .05, .04), (-.045, 0, z), mat=vio2, bevel=.01) for z in (.21, .41)]
    bar(-.12, .1, dark, r=.032, n=6); cable([(0, 0, -.1), (0, 0, -.16), (-.05, 0, -.2), (-.12, 0, -.19)], .026, vio, 14); block((.09, .05, .05), (-.05, 0, .11), mat=vio, bevel=.014); block((.05, .022, .025), (-.035, 0, .07), (0, .6, 0), yel, .006)
    # drips over the nozzle and a hose between the tanks and the barrel
    for a, l, c in ((.5, .07, PINK), (1.1, .05, CYAN), (-.7, .06, YEL), (2.6, .05, PINK)): blob((X + .155 * C(a), .155 * S(a), 1.085), (C(a), S(a), .1), .035, gloss('drip' + c, c), .5, int(l * 100))
    for s in (-1, 1): cable([(-.36, s * .04, .42), (-.4, s * .1, .52), (-.3, s * .12, .62), (-.24, s * .07, .72)], .014, dark, 16)

def marker():
    blk, gun, teal, wht, smoke, rub, org = mat('anodised', '#1f3550', 'paint', chip=.45, grime=.3, rough=.28), mat('steel', '#c3ccd2', 'steel', rough=.24), mat('teal', '#0fa3a3', 'paint', chip=.4, grime=.25, rough=.25), mat('white', '#ece8dc', 'paint', chip=.3, grime=.4), gloss('hopper', '#39424e'), mat('rubber', '#1b1d21', 'rubber'), mat('tank', '#e8501f', 'paint', chip=.35, grime=.3, rough=.3)
    cols = [gloss('p' + c, c, rough=.12) for c in (PINK, LIME, YEL, CYAN)]; X = -.2
    # receiver with milled slots and cocking knob
    plate([(-.265, -.16), (-.275, .28), (-.25, .33), (-.13, .33), (-.1, .24), (-.1, .04), (-.12, -.12), (-.15, -.17)], .095, mat=blk, bevel=.012); disc([(-.24, -.1), (-.25, .2), (-.18, .26), (-.14, .22), (-.14, .06), (-.16, -.08)], .048, .012, teal, .004)
    for i in range(4): disc([(-.225, -.06 + i * .05), (-.225, -.035 + i * .05), (-.17, -.02 + i * .05), (-.17, -.045 + i * .05)], .055, .006, rub, 0)
    rod((-.2, -.05, .24), (-.2, -.1, .24), .012, mat=gun, seg=10); ball(.022, org, (-.2, -.11, .24), seg=12); tube(.05, -.2, -.14, gun, X, b=.01)
    # barrel: long, ported, muzzle wound with tape
    tube(.042, .3, .98, gun, X, seg=24); tube(.058, .32, .46, blk, X); [ring(.042, z, .02, .012, teal, X, seg=24) for z in (.5, .54)]
    for i in range(5):
        for a in (.5, -.5, PI - .5, PI + .5): ball(.012, rub, (X + .04 * C(a + PI / 2), .04 * S(a + PI / 2), .64 + i * .045), seg=8)
    shell([(.042, .88), (.062, .9), (.066, 1.02), (.06, 1.035)], .022, blk, X, seg=24, deep=.94, inner=rub); ring(.064, .96, .05, .006, cols[0], X, seg=24)
    # hopper: a fat egg with a window full of paintballs, held on by a bent feed neck
    cable([(-.24, 0, .12), (-.3, 0, .12), (-.35, 0, .14)], .042, gun, 10); [ring(.044, 0, .02, .01, blk) and None for _ in ()]
    o = sculpt(lambda P: kit.smin(kit.ell(P, (-.47, 0, .1), (.135, .125, .25)), kit.cap(P, (-.33, 0, .13), (-.4, 0, .13), .058), .05), (-.64, -.16, -.2), (-.28, .16, .4), fine(150, 40), 'hopper', smoke); o.data.materials.append(wht)
    me = o.data; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); x, y, z = c.reshape(-1, 3).T; me.polygons.foreach_set('material_index', ((z < -.03) | (z > .27)).astype(np.int32))
    for s in (-1, 1): # window with balls
        k = 0
        for i in range(5):
            for j in range(3):
                x, z = -.545 + j * .05 + .0, .01 + i * .05 + (j % 2) * .025; e = 1 - ((x + .47) / .135) ** 2 - ((z - .1) / .25) ** 2; k += 1
                if e > .25 and z < .25: ball(.027, cols[(i * 2 + j + (s > 0)) % 4], (x, s * (.125 * math.sqrt(e) - .004), z), seg=12)
    lathe([(0, 0), (.055, 0), (.06, .012), (.05, .03), (0, .034)], (-.6, 0, .1), (0, -PI / 2, 0), mat=org, seg=20); [block((.014, .02, .03), (-.6 - .02, .06 * S(a), .1 + .06 * C(a)), (a, 0, 0), wht, .003) for a in np.arange(4) * PI / 2]
    # air tank as the shoulder stock, coiled hose
    tube(.03, -.26, -.14, gun, -.13, seg=16); q = [(0, 0), (.03, 0), (.04, -.03), (.075, -.07), (.085, -.12), (.085, -.31), (.07, -.36), (.03, -.38), (0, -.382)]; lathe(q, (-.13, 0, -.24), mat=org, seg=28); ring(.085, -.42, .05, .004, wht, -.13); ring(.085, -.48, .014, .005, blk, -.13); lathe([(0, 0), (.03, 0), (.03, .02), (0, .02)], (-.13, -.045, -.2), (PI / 2, 0, 0), mat=wht, seg=16)
    H = []; 
    for i in range(41): a = i * .95; H.append((-.02 + .02 * C(a) - .001 * i * 0, .06 * 0 + .02 * S(a) - .03, -.24 + i * .0062))
    cable([(-.1, -.02, -.25)] + H[4:-2:1] + [(-.1, -.03, .05)], .0075, rub, 150)
    # grips
    bar(-.12, .1, rub, r=.031, cap=teal); block((.1, .04, .045), (-.055, 0, .115), mat=blk, bevel=.01); block((.1, .04, .045), (-.06, 0, -.13), mat=blk, bevel=.01); cable([(-.09, 0, .03), (-.05, 0, .055), (-.035, 0, .1)], .009, org, 8)
    bar(.24, .43, rub, r=.031, cap=teal); block((.13, .045, .04), (-.07, 0, .25), mat=blk, bevel=.01); block((.14, .045, .04), (-.075, 0, .435), mat=blk, bevel=.01)
    # paint all over it
    for i, (c, n, r) in enumerate((((-.2, -.055, .02), (0, -1, 0), .042), ((-.16, -.056, .19), (0, -1, 0), .03), ((-.21, .055, .1), (0, 1, 0), .045), ((-.5, -.118, -.05), (0, -1, -.3), .05), ((-.47, .11, .27), (0, 1, .5), .05), ((-.59, -.05, .02), (-1, -.4, -.2), .045), ((X - .045, 0, .78), (-1, 0, 0), .035), ((X, -.043, .72), (0, -1, 0), .034), ((X, .043, .84), (0, 1, 0), .034), ((-.13, -.085, -.44), (0, -1, 0), .055), ((-.13, .085, -.36), (0, 1, 0), .05), ((-.215, 0, -.5), (-1, 0, 0), .05), ((X + .03, -.055, .4), (.4, -1, 0), .035))): blob(c, n, r, cols[i % 4], .3, i)

def octopus():
    skin, dark, pale, eye, pup, ink, gold = gloss('skin', '#ff5a2b', rough=.25), gloss('spots', '#c22a1e', rough=.25), gloss('suckers', '#ffd9b0', rough=.3), gloss('eye', '#fff8e6', rough=.08), gloss('pupil', '#1a1030', rough=.05), gloss('ink', '#5a1fd0', rough=.08), gloss('lid', '#e2431f')
    # mantle hanging back over her arm, head, and the siphon she aims with
    def f(P):
        d = kit.union([kit.ell(P, (-.36, 0, -.16), (.18, .175, .26), (0, .42, 0)), kit.ell(P, (-.2, 0, .1), (.15, .165, .16)), kit.cap(P, (-.2, 0, .14), (-.17, 0, .56), .1, .062)], .1); return kit.smin(d, np.minimum(*[kit.sph(P, (-.31, s * .115, .14), .075) for s in (-1, 1)]), .05) - .006 * kit.fbm(P, 9, 3)
    o = sculpt(f, (-.72, -.27, -.5), (.02, .27, .68), fine(230, 58), 'octopus', skin); o.data.materials.append(dark); me = o.data; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); P = c.reshape(-1, 3); a, b, i = kit.cells(P * [1, 1, .8], 9.5, 3); x, y, z = P.T; me.polygons.foreach_set('material_index', ((a < .3) & (i > .25) & (z < .02) & (x < -.27) | (np.abs(z - .36) < .018) | (np.abs(z - .45) < .018)).astype(np.int32))
    shell([(.06, .53), (.066, .6), (.085, .66), (.115, .71), (.12, .725), (.11, .735)], .022, dark, -.168, seg=28, deep=.58, inner=ink)
    for a, r in ((.3, .03), (1.3, .024), (-.9, .028), (2.6, .022)): blob((-.168 + .108 * C(a), .108 * S(a), .728), (C(a), S(a), .6), r, ink, .5, int(r * 1000))
    for s in (-1, 1): # big cross eyes with heavy lids
        e = Vector((-.335, s * .155, .165)); ball(.062, eye, e, seg=24); n = Vector((-.12, s * .8, .62)).normalized(); q = ball(.03, pup, seg=16); q.matrix_world = Matrix.Translation(e + n * .05) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1.25, .75, .55, 1)); ball(.009, eye, e + n * .066 + Vector((-.012, 0, .01)), seg=8)
        l = ball(.069, gold, seg=24); cut(l, block((.3, .3, .3), (.15 + .012, 0, 0), bevel=0)); place(l, e, (0, -.35, s * .25))
    # eight arms. Two make the grips, two loop round them, the rest dangle and curl
    def arm(pts, r0, r1, suck=1, seg=12, n=24):
        _, Q, R, T = sweep(pts, [r0, r0 * .85, r1 * 1.6, r1], skin, fine(n, 16), fine(seg, 7))
        if suck: 
            for i in range(2, len(Q) - 1, 1 if not LOW[0] else 2): d = np.cross(T[i], [0, 1, 0]); d /= np.linalg.norm(d) + 1e-9; w = Vector(Q[i] + d * suck * R[i] * .85); r = R[i] * .55; o = ball(1, pale, seg=8 if LOW[0] else 10); o.matrix_world = Matrix.Translation(w) @ Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r, r, r * .5, 1))
    arm([(-.13, 0, .1), (-.05, 0, .14), (0, 0, .1), (0, 0, 0), (0, 0, -.1), (.03, 0, -.17), (.09, 0, -.17), (.1, 0, -.11), (.065, 0, -.1)], .05, .013, 0)
    arm([(-.1, 0, .44), (-.02, 0, .46), (.0, 0, .4), (0, 0, .3), (0, 0, .22), (.04, 0, .17), (.09, 0, .19), (.09, 0, .245), (.06, 0, .24)], .046, .012, 0)
    for s in (-1, 1):
        arm([(-.14, s * .1, .0), (-.02, s * .16, -.02), (.12, s * .17, -.06), (.24, s * .12, -.02), (.27, s * .13, .08), (.2, s * .16, .1), (.18, s * .15, .04)], .048, .011, -1)
        arm([(-.15, s * .12, .1), (-.06, s * .2, .16), (.05, s * .23, .24), (.12, s * .2, .35), (.06, s * .18, .44), (-.02, s * .2, .4), (.0, s * .2, .34)], .045, .011, -1)
        arm([(-.2, s * .1, -.08), (-.1, s * .2, -.2), (.03, s * .22, -.3), (.14, s * .16, -.3), (.17, s * .15, -.2), (.1, s * .17, -.18)], .045, .011, -1)

def drop(c, r=.1): return lambda: (lathe([(0, r), (r * .6, r * .8), (r, 0), (r * .85, -r * .7), (r * .45, -r * 1.6), (0, -r * 2.6)], mat=gloss('paint', c), seg=12), ball(r * .25, gloss('shine', '#ffffff'), (-r * .72, -r * .35, r * .2), seg=6))
def pellet(): p, w = gloss('paint', PINK), gloss('seam', '#ffe3ef'); ball(.05, p, seg=14); tube(.053, -.007, .007, w, seg=14, b=.002)
def inkball():
    ink, hi = gloss('ink', '#5a1fd0'), gloss('shine', '#c9a8ff'); sculpt(lambda P: kit.sph(P, (0, 0, 0), .24) - .05 * kit.noise(P, 7, 2), (-.33,) * 3, (.33,) * 3, 26, 'ink', ink); ball(.05, hi, (-.16, -.12, .1), (1, 1, 1), 8); [ball(.07, ink, (.2 * S(i * 2.2), .2 * C(i * 2.2), -.22 - .05 * (i % 2)), seg=8) for i in range(4)]
if __name__ == '__main__': go({'paintgun_a': (blaster, SIDE_ON), 'paintgun_b': (marker, SIDE_ON), 'paintgun_c': (octopus, SIDE_ON)}, {'paintgun_a_shot': drop(PINK), 'paintgun_b_shot': pellet, 'paintgun_c_shot': inkball})
