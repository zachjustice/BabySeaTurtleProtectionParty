"""Boomerangs, flat in the x-z plane, wide faces toward -y and +y. a: painted wood (elbow at the origin, held by the lower arm), b: angry crab (held by the tail end of the shell), c: folding badge star (held by the bar in the middle)."""
from gear import *
from ball import decal, blob, turtle
from spear import surf, wrap
PI = math.pi
def flatten(outline, y, m, t=.006, bevel=.0): return plate(outline, t, (0, y, 0), mat=m, bevel=bevel)
def wood():
    base, dark, teal, crm, cor, sun, cord = mat('wood', '#b8622a', 'wood'), mat('dark', '#54260f', 'wood'), mat('teal', '#0d8f97', 'paint', chip=.3, grime=.2), mat('cream', '#fff2d2', 'paint', chip=.2, grime=.2), mat('coral', '#ff5a3c', 'paint', chip=.25, grime=.2), mat('sun', '#ffc233', 'paint', chip=.2, grime=.2), mat('cord', '#f0dcae', 'cloth')
    # centre line: up the grip arm, round the elbow, out along the other arm
    C = kit.spline([(.0, 0, -.47), (.012, 0, -.32), (.005, 0, -.15), (.03, 0, .0), (.14, 0, .105), (.29, 0, .15), (.44, 0, .165)], 60); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 2], 0 * T[:, 0], T[:, 0]]; U = np.linspace(0, 1, 61); W = np.interp(U, [0, .03, .08, .3, .5, .7, .92, .97, 1], [.056, .057, .062, .062, .088, .066, .072, .07, .068]) * 1.0; H = .021 * np.interp(U, [0, .05, .5, .95, 1], [.9, .95, 1.25, .95, .9])
    prof = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, 20, endpoint=False)]; sec = lambda i, k=1, h=1: [C[i] + N[i] * (W[i] * k * np.sign(c) * abs(c) ** .9) + np.array([0, H[i] * h * np.sign(s) * abs(s) ** .75, 0]) for c, s in prof]
    # painted bands follow the arms
    tipr = lambda u: np.sqrt(np.clip(1 - (1 - np.clip(np.minimum(u, 1 - u) / .06, 0, 1)) ** 2, .0005, 1)); names = [base, dark, teal, crm, cor, sun]; band = lambda u: 2 if u < .07 else 3 if u < .085 else 4 if u < .115 else 3 if u < .13 else 0 if u < .345 else 3 if u < .362 else 5 if u < .38 else 3 if u < .397 else 0 if u < .62 else 3 if u < .637 else 5 if u < .655 else 3 if u < .672 else 0 if u < .8 else 3 if u < .815 else 4 if u < .87 else 3 if u < .885 else 2
    fine = np.unique(np.r_[U, np.linspace(0, .012, 6), np.linspace(.988, 1, 6), .07, .085, .115, .13, .345, .362, .38, .397, .62, .637, .655, .672, .8, .815, .87, .885]); at = lambda A: np.stack([np.interp(fine, U, A[:, k]) for k in range(3)], 1); C, N = at(C), at(N); W, H = np.interp(fine, U, W) * tipr(fine), np.interp(fine, U, H) * tipr(fine) ** .6
    surf([sec(i) for i in range(len(fine))], names, lambda j, i: band((fine[j] + fine[j + 1]) / 2), 'body', smooth=60)
    top = lambda u: float(np.interp(u, fine, H))
    # turtle badge on both faces of the elbow, sitting in a shallow painted disc
    e = int(np.argmin(abs(fine - .505))); c = C[e]
    for s in (-1, 1):
        y0 = s * (H[e] * 1.0); disc = lathe([(0, 0), (.083, 0), (.083, .003), (.079, .0055), (0, .0055)], (c[0], y0 - s * .001, c[2]), (PI / 2 * (1 if s < 0 else -1), 0, 0), crm, 44)
        R = Matrix.Rotation(-.75, 3, 'Y'); tr = lambda L, k=1: [tuple((R @ Vector((x, 0, z)))[i] + (c[0], c[2])[n] for n, i in enumerate((0, 2))) for x, z in L]
        for o in turtle(.057): flatten(tr(o), y0 + s * .0065, teal, .006)
        for o in ((0, .02, .0085, .0095), (0, -.005, .0095, .0095), (0, -.029, .008, .008), (.0175, .009, .006, .009), (-.0175, .009, .006, .009), (.0165, -.016, .006, .008), (-.0165, -.016, .006, .008)): flatten(tr(blob(o[:2], o[2:], 0, 6)), y0 + s * .0085, crm, .006)
        # dots and waves along the arms
        for u in list(np.linspace(.155, .325, 6)) + list(np.linspace(.7, .775, 3)):
            i = int(np.argmin(abs(fine - u))); p = C[i]; big = 1; lathe([(0, 0), (.011, 0), (.009, .003), (0, .0035)], (p[0], s * (H[i] - .0012), p[2]), (PI / 2 * (1 if s < 0 else -1), 0, 0), crm, 14)
            if u > .69: [lathe([(0, 0), (.0062, 0), (.005, .0025), (0, .003)], tuple(p + N[i] * W[i] * k + np.array([0, s * H[i] * .84, 0])), (PI / 2 * (1 if s < 0 else -1), 0, 0), sun, 10) for k in (.5, -.5)]
    # cord binding where she holds it
    for u in np.linspace(.17, .315, 13): i = float(u); p = np.array([np.interp(i, fine, C[:, k]) for k in range(3)]); q = np.array([np.interp(i, fine, N[:, k]) for k in range(3)]); w, h = np.interp(i, fine, W) + .005, np.interp(i, fine, H) + .003; cable([tuple(p + q * w * np.sign(math.cos(a)) * abs(math.cos(a)) ** .8 + np.array([0, h * np.sign(math.sin(a)) * abs(math.sin(a)) ** .6, 0])) for a in np.linspace(0, 2 * PI, 17)], .0065, cord, 32)
def crab():
    red, deep, crm, tip, eye, pup, org = mat('shell', '#e8351f', 'bone', rough=.3), mat('deep', '#8f1526', 'bone', rough=.35), mat('belly', '#ffd9a8', 'bone', rough=.4), mat('tip', '#2a1a2e', 'bone', rough=.25), mat('eye', '#ffffff', 'plastic', rough=.06), mat('pupil', '#0d0a10', 'plastic', rough=.05), mat('spot', '#ff8a3c', 'bone', rough=.35)
    # shell: a broad rounded trapezoid with toothed front corners; the back faces -y
    def shell(P):
        x, y, z = P.T; w = .24 + .045 * np.clip((z + .12) / .24, 0, 1); d = kit.ell(P * [1, 1, 1], (0, .0, 0), (1, 1, 1)); q = np.sqrt((x / .27) ** 2 + ((z + .1 * (x / .27) ** 2 * .5) / .165) ** 2 + (np.where(y < 0, y / .098, y / .05)) ** 2); d = (q - 1) * .085
        for s in (1, -1):
            for i, (a, b) in enumerate(((.255, .03), (.225, .083), (.18, .122))): d = kit.smin(d, kit.cap(P, (s * a * .85, 0, b * .8), (s * a * 1.13, 0, b * 1.16), .022, .004), .02)
        return d - .004 * kit.fbm(P, 22, 3)
    sculpt(shell, (-.34, -.14, -.22), (.34, .09, .2), 230, 'shell', red)
    def under(P): x, y, z = P.T; q = np.sqrt((x / .235) ** 2 + ((z + .01) / .14) ** 2 + ((y - .02) / .058) ** 2); return (q - 1) * .05
    sculpt(under, (-.28, -.06, -.2), (.28, .1, .2), 110, 'under', crm); [cable([(s * .12 * k, .073 - .01 * k, -.1 + .02 * i) for k in (-1, 0, 1)], .003, org, 8) for s in (1,) for i in range(3)]
    sy = lambda x, z: -.098 * math.sqrt(max(.05, 1 - (x / .27) ** 2 - ((z + .05 * (x / .27) ** 2) / .165) ** 2)); 
    for x, z, r in ((0, .02, .034), (.095, .045, .024), (-.095, .045, .024), (.075, -.05, .02), (-.075, -.05, .02), (0, -.075, .016), (.165, -.005, .016), (-.165, -.005, .016)): place(ball(r, org, seg=20), (x, sy(x, z) + .002, z), (0, 0, x * 1.6), (1, .28, 1))
    # scowling eyes on stalks, and a big gritted grin along the front edge
    for s in (1, -1):
        rod((s * .062, -.03, .13), (s * .078, -.055, .232), .022, .017, red, seg=16); ball(.05, eye, (s * .08, -.058, .262), seg=30); ball(.023, pup, (s * .068, -.101, .262), (1, .6, 1.1), 18); ball(.007, eye, (s * .075, -.115, .272), seg=10)
        sculpt(lambda P, s=s: kit.limb(P, [(s * .137, -.07, .312), (s * .085, -.1, .303), (s * .032, -.105, .262)], [.011, .021, .015], 12)[0], (min(s * .16, s * .01), -.14, .235), (max(s * .16, s * .01), -.04, .34), 60, 'brow', deep)
    mouth = [(-.085, -.02), (0, -.004), (.085, -.02), (.07, .03), (0, .044), (-.07, .03)]
    sculpt(lambda P: kit.limb(P, [(-.082, -.071, .118), (0, -.084, .098), (.082, -.071, .118)], [.012, .025, .012], 14)[0], (-.11, -.125, .06), (.11, -.04, .16), 80, 'mouth', tip)
    for i in range(6): x = (i - 2.5) * .0215; block((.019, .02, .022), (x, -.1 + abs(x) * .15, .1 + x * x * 2.6), (0, -x * 2.2, 0), eye, .004)
    # claws: raised, open wide
    for s in (1, -1):
        def arm(P, s=s): return kit.limb(P, [(s * .215, .0, .07), (s * .325, .0, .055), (s * .385, -.005, .15), (s * .36, -.01, .235)], [.032, .03, .036, .034], 20)[0] - .003 * np.maximum(kit.fbm(P, 30, 2), 0)
        sculpt(arm, (min(s * .16, s * .45), -.07, 0), (max(s * .16, s * .45), .07, .29), 100, 'arm', red); ball(.041, deep, (s * .385, -.004, .152), seg=22); ball(.036, crm, (s * .325, 0, .056), seg=20)
        big = 1.18 if s > 0 else 1.0; o = Vector((s * .355, -.012, .245))
        def claw(P, s=s, o=o, big=big):
            q = (P - np.array(o)) / big; q[:, 0] *= s; palm = kit.ell(q, (.0, 0, .075), (.078, .05, .095)); f1 = kit.limb(q, [(.03, 0, .1), (.093, 0, .18), (.075, 0, .275), (.02, 0, .325)], [.052, .043, .03, .004], 20)[0]; return kit.smin(palm, f1, .03) * big
        def thumb(P, s=s, o=o, big=big):
            q = (P - np.array(o)) / big; q[:, 0] *= s; return kit.limb(q, [(-.045, 0, .1), (-.103, 0, .165), (-.1, 0, .235), (-.052, 0, .285)], [.04, .034, .024, .004], 20)[0] * big
        lo, hi = (min(s * .15, s * .52), -.09, .2), (max(s * .15, s * .52), .08, .66); sculpt(claw, lo, hi, 170, 'claw', red); sculpt(thumb, lo, hi, 170, 'thumb', deep)
        q = lambda x, z, y=0: Vector((o.x + s * x * big, o.y + y * big, o.z + z * big))
        for i, (x, z, r) in enumerate(((.052, .19, .011), (.048, .225, .013), (.044, .258, .011))): ball(r * big, crm, q(x, z), seg=12)
        for i, (x, z, r) in enumerate(((-.072, .172, .011), (-.074, .205, .012), (-.07, .237, .009))): ball(r * big, crm, q(x, z), seg=12)
        for x, z, r in ((.02, .07, .017), (-.02, .11, .012), (.05, .12, .012)): place(ball(r * big, org, seg=16), q(x, z, -.045 + abs(x) * .16), (0, 0, 0), (1, .35, 1))
        # legs, swept back
        for i in range(3):
            z = .0 - i * .05; a = [(s * (.225 - .02 * i), .012, z), (s * (.345 - .025 * i), -.0, z - .015 - .02 * i), (s * (.405 - .04 * i), .01, z - .115 - .03 * i)]; rod(a[0], a[1], .022, .018, red, seg=12); ball(.0205, deep, a[1], seg=14); rod(a[1], a[2], .017, .003, deep, seg=12)
    # tail end wrapped for holding
    tape = mat('grip', '#22707a', 'cloth'); rod((0, .0, -.12), (0, 0, -.31), .026, mat=tape, seg=18); [lathe([(.025, -.0125), (.0325, 0), (.025, .0125)], (0, 0, -.165 - i * .0195), (.12 * (-1) ** i, 0, 0), tape, 16) for i in range(7)]; ball(.036, org, (0, 0, -.315), (1, 1, .7), 18); lathe([(.05, .02), (.046, -.014), (.03, -.02), (.02, -.02)], (0, 0, -.142), mat=deep, seg=20)
    bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE')]: o.matrix_world = Matrix.Scale(.85, 4) @ o.matrix_world
def badge():
    gold, dkg, stl, cy, navy, lea, gun = mat('gold', '#ffb92e', 'brass'), mat('shade', '#a8641a', 'brass'), mat('steel', '#e3ebee', 'steel', rough=.26, grime=.18), mat('cyan', '#0fd2ff', 'glow', strength=2.8, game='#3fe6ff'), mat('navy', '#1c3a4a', 'paint', chip=.35, grime=.3), mat('leather', '#5a2f1c', 'leather'), mat('gun', '#4b565c', 'steel', rough=.38)
    n = 5; R1, r1 = .235, .135; P = lambda r, a: (r * math.sin(a), r * math.cos(a)); pts = [P(R1 if i % 2 == 0 else r1, i * PI / n) for i in range(2 * n)]
    # frame: a star with a round window; built as ten facets so nothing needs cutting
    for i in range(2 * n):
        a, b = i * PI / n, (i + 1) * PI / n; A, B = pts[i], pts[(i + 1) % (2 * n)]; q = [P(.092, a), P(.092, (a + b) / 2), P(.092, b), B, A]; plate(q, .05, mat=navy, bevel=0)
        for s in (-1, 1): # raised gold ridges, faceted like a badge
            k = .82; mid = P(.112, (a + b) / 2); f = [Vector((x, s * y, z)) for (x, z), y in ((P(.108, a), .026), (P(.108, b), .026), ((B[0] * k, B[1] * k), .026), ((A[0] * k, A[1] * k), .026), (P(.125, a if i % 2 == 0 else b), .043), (P(R1 * .5, a if i % 2 == 0 else b), .043))]; hull(f, gold if i % 2 else dkg, .0015)
    for s in (-1, 1): lathe([(.082, 0), (.112, 0), (.112, .012), (.106, .018), (.088, .018), (.082, .012)], (0, s * .024, 0), (PI / 2 * (1 if s < 0 else -1), 0, 0), gold, 48); [lathe([(0, 0), (.0062, 0), (.004, .004), (0, .005)], (P(.097, 2 * PI * i / 20)[0], s * .0415, P(.097, 2 * PI * i / 20)[1]), (PI / 2 * (1 if s < 0 else -1), 0, 0), navy, 8) for i in range(20)]
    lathe([(.084, -.03), (.094, -.03), (.094, .03), (.084, .03)], (0, 0, 0), (PI / 2, 0, 0), gun, 48)
    # grip bar across the window
    rod((0, 0, -.088), (0, 0, .088), .021, mat=gun, seg=18); [lathe([(.02, -.0095), (.0285, 0), (.02, .0095)], (0, 0, -.06 + i * .015), (.1 * (-1) ** i, 0, 0), lea, 16) for i in range(9)]
    # five blades on hinges, all swept the same way
    B = [(-.03, -.045), (.034, -.045), (.052, .02), (.05, .09), (.022, .17), (-.045, .245), (-.022, .16), (-.03, .07), (-.046, .0)]
    for i in range(n):
        a = 2 * PI * i / n; M = Matrix.Rotation(a, 4, 'Y') @ Matrix.Translation((0, 0, .215)); o = [surf([[(x * k, y, z if k == 1 else (z - .07) * k + .07) for x, z in B] for k, y in ((.62, -.0135), (1, -.002), (1, .002), (.62, .0135))], [stl], lambda j, i: 0, 'blade', smooth=15)]
        o += [plate([(x * .62, (z - .07) * .62 + .07) for x, z in B], .027, mat=gun, bevel=.0)]
        o += [cable([(x, 0, z) for x, z in [(.036, -.04), (.0545, .02), (.0525, .09), (.0245, .17), (-.045, .248)]], .0062, cy, 22)]
        o += [plate([(.006, .03), (.02, .04), (.018, .09), (.0, .13), (.004, .085)], .034, mat=cy, bevel=0)]
        for s in (-1, 1): o += [lathe([(0, 0), (.036, 0), (.036, .012), (.028, .018), (0, .018)], (0, s * .0125, -.005), (PI / 2 * (1 if s < 0 else -1), 0, 0), gold, 28), rod((0, s * .029, -.005), (0, s * .037, -.005), .017, mat=gun, seg=6, bevel=.002)]
        for x in o: x.matrix_world = M @ x.matrix_world
if __name__ == '__main__': main({'boomerang_a': (wood, {'roll': 14, 'hero': (-.35, -1, .25)}), 'boomerang_b': (crab, {'roll': -12, 'hero': (-.3, -1, .3)}), 'boomerang_c': (badge, {'roll': -14, 'hero': (-.5, -1, .3)})})
