"""Demon family A, kin of the horror turtle god: cursed iron, shell plates with ember light between, bone fangs, one staring eye.
melee: knuckle-walking snapper, ranged: lean angler with a lure and a throat sac, flying: a shell with an eye and ragged flippers for wings.
Every limb is a function that builds it with its joint at the origin, hanging down, front toward -y. RIGS puts them together for the pictures; moves/demona.js holds the same joints for the game.
  python3 demona.py [demona_melee ...] [hero turn game] [--draft]     game writes one mesh per limb: demona_melee_torso ..."""
from gear import *
import gear, random
PI, S, C = math.pi, math.sin, math.cos; LO = False  # LO: building for the browser, fewer triangles
v3 = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
PAL = {'iron': ('#4b4e5c', 'steel', dict(rough=.46, grime=.5, game='#2c2e39')), 'plate': ('#747988', 'steel', dict(rough=.42, grime=.5, game='#4a4e5c')), 'scute': ('#7d8a6e', 'bone', dict(rough=.34, game='#60705a')), 'belly': ('#a89a72', 'bone', dict(rough=.4, game='#9a8c66')),
    'ember': ('#ff2a06', 'glow', dict(strength=2.4, game='#ff5420')), 'hot': ('#ffb02a', 'glow', dict(strength=2.6, game='#ffc244')), 'bone': ('#eadbb4', 'bone', dict(rough=.38)), 'horn': ('#c4a673', 'bone', dict(rough=.4, game='#a3845a')), 'gum': ('#7a1a17', 'bone', dict(rough=.3, game='#8a211c')), 'web': ('#8c201b', 'leather', dict(rough=.45, game='#99281f')),
    'amber': ('#ffa405', 'glow', dict(strength=1.3, game='#ffc22e')), 'iris': ('#f06a08', 'glow', dict(strength=.9, game='#f4801c')), 'pupil': ('#050405', 'plastic', {}), 'glint': ('#fff6dc', 'glow', dict(strength=2.))}
def M_(n): return bpy.data.materials.get(n) or mat(n, *PAL[n][:2], **PAL[n][2])

# ------------------------------------------------------------------ shared pieces
def fang(a, b, r, m='bone', bend=(0, 0, 0), seg=10, squash=1.):
    """Curved spike from a to b. bend pushes the middle sideways."""
    a, b, bend = v3(*a), v3(*b), v3(*bend); d = unit(b - a); x = unit(np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))); y = np.cross(d, x); bm = bmesh.new(); R = []; seg = max(4, seg // 2) if LO else seg * 2
    for u in ((0, .45) if LO else (0, .2, .4, .6, .8, .93)): c = a + (b - a) * u + bend * 4 * u * (1 - u); k = r * (1 - u ** 1.35); R.append([bm.verts.new(c + x * k * C(q) + y * k * squash * S(q)) for q in np.linspace(0, 2 * PI, seg, endpoint=False)])
    t = bm.verts.new(b)
    for p, q in zip(R, R[1:]): [bm.faces.new((p[i], p[(i+1) % seg], q[(i+1) % seg], q[i])) for i in range(seg)]
    [bm.faces.new((R[-1][i], R[-1][(i+1) % seg], t)) for i in range(seg)]; bm.faces.new(R[0][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'fang', M_(m), smooth_angle=50)
def flesh(f, lo, hi, m='iron', res=150, tris=300, rough=.004, name='flesh'):
    """Sculpted lump. In the game it is cut down to `tris` triangles."""
    g = f if LO or not rough else lambda P: f(P) - rough * kit.fbm(P, 16, 3) - rough * .8 * kit.ridged(P, 7, 2)
    o = sculpt(g, lo, hi, 56 if LO else res, name, M_(m))
    if LO: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / len(o.data.polygons))
    return o
def orb(r, m, loc=(0, 0, 0), scale=(1, 1, 1), seg=40, lo=12): return ball(r, M_(m), loc, scale, lo if LO else seg)
def cone_ring(n, th, off=0): return [(S(th) * S((i + off) / n * 2 * PI), C(th), S(th) * C((i + off) / n * 2 * PI)) for i in range(n)]  # directions round +y
def shell(E, seeds, ghosts=(), c=(0, 0, 0), rot=(0, 0, 0), gap=.035, th=.05, rise=.03, keel=.03, top='scute', rim='iron', core='ember', deep=None, seed=1, lean=(0, 0, 0), back=.8):
    """Turtle scutes on an ellipsoid: one plate per seed direction, light between them. Ghost seeds shape the outer edge but get no plate: there the inside closes with iron, pulled in to `back`."""
    E = v3(*E); deep = deep or .1 * E.max(); gap *= 1.9 if LO and len(seeds) != 6 else 1.35 if LO else 1.25; th = max(th, deep * 1.15); Q = np.array([unit(s) for s in [*seeds, *ghosts]]); n = len(seeds); rnd = random.Random(seed); bm = bmesh.new(); T = Matrix.LocRotScale(Vector(c), Euler(rot), None)
    for i, s in enumerate(Q[:n]):
        a = unit(np.cross(s, (.3, .2, 1))); b = np.cross(s, a); P = [s + (a * u + b * v) * 1.6 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, q in enumerate(Q):
            if j == i or len(P) < 3: continue
            N = unit(q - s); o = []
            for k in range(len(P)):
                p, r = P[k], P[(k+1) % len(P)]; u, v = p @ N + gap * .5, r @ N + gap * .5
                if u <= 0: o.append(p)
                if u * v < 0: o.append(p + (r - p) * u / (u - v))
            P = o
        if len(P) < 3: continue
        P = [unit(p) for p in P]; P = [p for k, p in enumerate(P) if np.linalg.norm(p - P[k-1]) > .05]; P = [q for k, p in enumerate(P) for q in ([p, unit(p + P[(k+1) % len(P)])] if np.linalg.norm(p - P[(k+1) % len(P)]) > .62 else [p])]; m = unit(np.mean(P, 0)); jit = rnd.uniform(.75, 1.25); ln = v3(*lean)
        def ring(k, lift): o = [unit(m + (p - m) * k) for p in P]; return [bm.verts.new(p * E + unit(p / E) * lift) for p in o]
        R = [ring(1, -th), ring(1, 0), ring(.78, rise * .55 * jit), ring(.5, rise * jit)] if LO else [ring(1, -th), ring(1, -.004), ring(.965, .004), ring(.82, rise * .42 * jit), ring(.79, rise * .62 * jit), ring(.6, rise * .8 * jit), ring(.56, rise * 1. * jit)]
        for k, (p, q) in enumerate(zip(R, R[1:])):
            for j in range(len(P)): f = bm.faces.new((p[j], p[(j+1) % len(P)], q[(j+1) % len(P)], q[j])); f.material_index = 0 if k < (1 if LO else 3) else 1
        t = bm.verts.new(m * E + unit(m / E) * (rise + keel) * jit + ln)
        for j in range(len(P)): bm.faces.new((R[-1][j], R[-1][(j+1) % len(P)], t)).material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, 'shell', M_(rim), smooth_angle=22); o.data.materials.append(M_(top)); o.matrix_world = T
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=(3 if n > 9 else 2) if LO else 4, radius=1); out = {v for v in bm.verts if np.argmax(Q @ np.array(v.co)) >= n}
    for f in bm.faces: f.material_index = int(any(v in out for v in f.verts)); f.smooth = True
    for v in bm.verts: u = np.array(v.co); v.co = u * E * (back if v in out else 1) - unit(u / E) * deep
    k = kit._obj(bm, 'core', M_(core), smooth_angle=180); k.data.materials.append(M_('iron')); k.matrix_world = T
    if LO: d = k.modifiers.new('d', 'DECIMATE'); d.ratio = .4 if n > 9 else .6; d.delimit = {'MATERIAL'}
    return [o, k]
def eye(r):
    """Amber ball with a slit, looking along -y; the lid is a separate part so it can blink."""
    orb(r, 'amber', lo=14); cap = lambda q, k, m: lathe([(r * q * S(a), r * q * C(a)) for a in np.linspace(k, 0, 3 if LO else 10)], (0, 0, 0), (PI / 2, 0, 0), M_(m), 10 if LO else 48); g = 2.6 if LO else 1; cap(1 + .012 * g, .86, 'iris'); cap(1 + .026 * g, .62, 'amber')
    orb(r * .5, 'pupil', (0, -r * (.96 if LO else .93), 0), (.28, .3, 1.15), 24, 8); orb(r * (.14 if LO else .11), 'glint', (r * .33, -r * (1.02 if LO else .97), r * .36), seg=16, lo=5)
def lid(r):
    """Half shell over the eye, hinged on x. As built it is closed down to the middle of the eye; rotate back to open."""
    bm = bmesh.new(); n, k = (8, 4) if LO else (32, 16); G = []
    for q in (1.1, 1.2): G.append([[bm.verts.new((r * q * C(u), -r * q * S(u) * C(w), r * q * S(u) * S(w))) for u in np.linspace(.12, PI - .12, n)] for w in np.linspace(-.06, 1.9, k)])
    A, B = G
    for i in range(k - 1):
        for j in range(n - 1): bm.faces.new((A[i][j], A[i+1][j], A[i+1][j+1], A[i][j+1])); bm.faces.new((B[i][j], B[i][j+1], B[i+1][j+1], B[i+1][j]))
    for j in range(n - 1): bm.faces.new((A[0][j], A[0][j+1], B[0][j+1], B[0][j])); bm.faces.new((A[-1][j], B[-1][j], B[-1][j+1], A[-1][j+1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'lid', M_('plate'))
def brow(r, at, m='iron', fat=1.):
    """Two heavy wedges that meet low over the eye: always furious."""
    x, y, z = at; k = r
    for s in (1, -1): hull([(x + s * a * k, y + b * k, z + c * k) for a, b, c in ((-.06, -1.42, .42), (1.25, -.95, 1.05), (1.38, -.2, 1.0), (1.2, -.55, 1.4 * fat), (.0, -1.05, .98 * fat), (-.06, -.3, 1.2 * fat), (1.0, -.5, .7), (0, -.7, .5))], M_(m), 0 if LO else .008)

# ------------------------------------------------------------------ melee: the bruiser
def m_torso():
    flesh(lambda P: kit.union([kit.ell(P, (0, -.02, .36), (.4, .3, .4)), kit.ell(P, (0, .0, .08), (.33, .26, .2)), kit.cap(P, (-.42, -.04, .66), (.42, -.04, .66), .2), kit.cap(P, (0, -.1, .62), (0, -.28, .66), .21)], .14), (-.7, -.6, -.2), (.7, .4, 1.), 'iron', 190, 420)
    shell((.63, .43, .62), [(0, 1, 0)] + cone_ring(6, .68) + cone_ring(11, 1.27, .5), cone_ring(12, 1.85), (0, .12, .5), (-.32, 0, 0), .05, .07, .045, .05, seed=3, back=.8)
    shell((.47, .33, .33), [(0, -.55, 1), (.62, -.35, .85), (-.62, -.35, .85)], [(0, .6, 1), (0, -1.4, .5), (.9, .5, .7), (-.9, .5, .7), (1.2, -.4, .2), (-1.2, -.4, .2), (.7, -1.3, .2), (-.7, -1.3, .2)], (0, -.0, .62), gap=.07, th=.04, rise=.03, keel=.04, seed=8)  # collar over the hump
    # thorns along the crest, a skirt of points at the rim
    for x, a, l, m in ((0, .1, .2, 'horn'), (0, .72, .24, 'horn'), (0, 1.3, .2, 'horn'), (0, -.62, .15, 'horn'), (.33, .42, .17, 'plate'), (-.33, .42, .17, 'plate'), (.36, .98, .19, 'plate'), (-.36, .98, .19, 'plate')):
        u = Matrix.Rotation(-.32, 3, 'X') @ Vector((S(x * 1.5), C(x * 1.5) * C(a), C(x * 1.5) * S(a))); p = np.array(u) * (.63, .43, .62) + (0, .12, .5); n = np.array(u); fang(p - n * .02, p + n * (l + .06) + v3(0, .03, .05), .075, m, (0, 0, -.02), 10)
    shell((.36, .3, .38), [(x, -1, z) for x, z in ((0, .1), (0, -.55), (.55, .35), (-.55, .35), (.6, -.3), (-.6, -.3))], [(x, y, z) for x, y, z in ((1, 0, .2), (-1, 0, .2), (1, .1, -.9), (-1, .1, -.9), (0, .1, -1), (0, 0, 1), (.8, 0, 1), (-.8, 0, 1))], (0, -.06, .3), gap=.05, th=.04, rise=.02, keel=.01, top='belly', seed=2)
    flesh(lambda P: kit.limb(P, [(0, .25, .08), (0, .46, -.06), (0, .62, -.22), (0, .8, -.22)], [.14, .1, .065, .02], 12)[0], (-.2, .1, -.4), (.2, .9, .3), 'iron', 110, 70)
    [fang((0, y, z), (0, y + .06, z + .13), .035, 'plate', seg=8) for y, z in ((.42, .06), (.56, -.08), (.68, -.17))]
def m_head():
    ec = (0, -.4, .11)
    def f(P):
        d = kit.union([kit.ell(P, (0, -.2, .05), (.28, .27, .2)), kit.cap(P, (0, .12, 0), (0, -.1, .02), .19), kit.cap(P, (-.2, -.27, -.04), (.2, -.27, -.04), .1), kit.ell(P, (0, -.42, -.05), (.17, .13, .07))], .07)
        return kit.smax(kit.smax(d, -kit.sph(P, ec, .14), .02), -kit.ell(P, (0, -.34, -.2), (.24, .3, .13)), .02)
    flesh(f, (-.42, -.62, -.25), (.42, .34, .32), 'iron', 190, 330); brow(.13, ec, 'plate')
    # beak: one big hook in front, fangs behind it
    hull([(s * a, b, c) for s in (1, -1) for a, b, c in ((.05, -.6, -.0), (.15, -.5, -.02), (.13, -.52, -.09), (.03, -.62, -.12), (.1, -.44, -.03))], M_('bone'), 0 if LO else .012); fang((0, -.565, -.07), (0, -.6, -.27), .06, 'bone', (0, -.03, 0), 12)
    for s in (1, -1):
        fang((s * .16, -.49, -.07), (s * .175, -.52, -.21), .036); fang((s * .22, -.37, -.07), (s * .24, -.38, -.18), .032); fang((s * .24, -.26, -.07), (s * .25, -.26, -.16), .028)
        fang((s * .2, -.12, .16), (s * .47, .1, .34), .08, 'horn', (s * .06, .03, -.05), 12); fang((s * .25, -.1, .03), (s * .42, .06, .06), .05, 'plate', (s * .02, .02, 0))
    orb(.2, 'ember', (0, -.14, -.09), (.85, .8, .4), 30, 8); orb(.24, 'gum', (0, -.24, -.06), (.86, 1, .22), 30, 8)
    shell((.24, .24, .19), [(0, .1, 1), (.75, .1, .75), (-.75, .1, .75), (0, .9, .6)], [(0, -1, .8), (.9, -.8, .5), (-.9, -.8, .5), (1.2, .2, -.1), (-1.2, .2, -.1), (.8, 1, .3), (-.8, 1, .3), (0, 1, -.3)], (0, -.14, .08), gap=.07, th=.03, rise=.018, keel=.03, seed=5)
def m_jaw():
    flesh(lambda P: kit.smax(kit.union([kit.ell(P, (0, -.22, -.1), (.27, .29, .12)), kit.cap(P, (-.2, -.02, -.02), (.2, -.02, -.02), .07)], .05), -kit.ell(P, (0, -.2, .0), (.2, .24, .1)), .03), (-.36, -.6, -.3), (.36, .14, .1), 'iron', 150, 190)
    orb(.2, 'gum', (0, -.21, -.06), (.98, 1.15, .25), 30, 8); orb(.11, 'ember', (0, -.2, -.035), (.9, 1.3, .3), 24, 7)
    for s in (1, -1):
        fang((s * .175, -.4, -.07), (s * .23, -.5, .17), .052, 'bone', (s * .03, -.02, 0), 12)
        for x, y, h in ((.07, -.47, .1), (.235, -.29, .1), (.25, -.17, .08)): fang((s * x, y, -.06), (s * x * 1.06, y - .02, -.05 + h), .028, 'bone')
    [fang((s * .09, -.42, -.15), (s * .12, -.52, -.24), .035, 'plate') for s in (1, -1)]
def m_arm():
    flesh(lambda P: kit.limb(P, [(0, 0, 0), (0, .02, -.2), (0, 0, -.42)], [.15, .15, .12], 8)[0], (-.24, -.24, -.6), (.24, .24, .2), 'iron', 100, 90)
    shell((.25, .24, .22), [(.25, 0, 1), (.9, .55, .3), (.9, -.55, .3), (.2, -1, .3), (.2, 1, .3)], [(-1, 0, .6), (.7, .7, -.8), (.7, -.7, -.8), (0, 1.2, -.6), (0, -1.2, -.6)], (.02, 0, 0), gap=.07, th=.05, rise=.03, keel=.03, seed=4); fang((.11, 0, .2), (.26, .03, .42), .06, 'horn', (.03, 0, 0))
def m_fore():
    """Shell gauntlet, three claws. Elbow at the origin; knuckles at -.6."""
    flesh(lambda P: kit.union([kit.limb(P, [(0, 0, .0), (0, 0, -.2), (0, -.01, -.46)], [.13, .17, .16], 8)[0], kit.box(P, (0, -.02, -.52), (.17, .13, .09), .06), kit.cap(P, (-.16, -.05, -.4), (-.2, -.13, -.5), .06)], .05), (-.32, -.3, -.7), (.3, .3, .18), 'iron', 130, 190)
    shell((.25, .25, .34), [(1, 0, .1), (.5, 1, .15), (-.5, 1, .15), (.6, -1, .3), (.55, .3, 1.), (.6, .35, -1.1), (.7, -.8, -.9)], [(-1, -.2, 0), (-.4, -1.2, 0), (-.6, .5, 1.2), (-.6, .7, -1), (0, 0, 2), (0, 0, -1.2), (0, -1, -1.2), (0, -1, 1.1)], (0, 0, -.26), gap=.06, th=.05, rise=.03, keel=.035, seed=6)
    for x in (-.115, 0, .115): orb(.062, 'plate', (x, -.1, -.56), seg=20, lo=6); fang((x, -.12, -.57), (x * 1.2, -.31, -.68), .055, 'bone', (0, -.03, .035), 12)
    fang((-.19, -.12, -.48), (-.17, -.3, -.56), .045, 'bone', (-.03, 0, .02)); fang((.02, .2, -.12), (.06, .42, .02), .055, 'plate')
def m_leg():
    """Hip at the origin, sole at -.45."""
    flesh(lambda P: kit.smax(kit.union([kit.limb(P, [(0, 0, 0), (0, -.05, -.18), (0, .0, -.36)], [.17, .16, .13], 8)[0], kit.ell(P, (0, -.07, -.4), (.16, .2, .08))], .06), -(P[:, 2] + .45), .015), (-.26, -.34, -.5), (.26, .26, .24), 'iron', 110, 130)
    shell((.17, .16, .17), [(0, -1, .1), (.8, -.6, .1), (-.8, -.6, .1)], [(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -.9, 1.2), (0, -.9, -1.2)], (0, -.06, -.14), gap=.08, th=.04, rise=.025, keel=.03, seed=2)
    [fang((x, -.22, -.4), (x * 1.25, -.36, -.445), .045, 'bone', (0, 0, .02)) for x in (-.1, 0, .1)]

# ------------------------------------------------------------------ ranged: the angler
def r_torso():
    """Pelvis at the origin. A furnace behind bone ribs, a tall narrow shell down the back."""
    flesh(lambda P: kit.union([kit.ell(P, (0, 0, 0), (.13, .1, .09)), kit.limb(P, [(0, .02, 0), (0, .07, .14), (0, .06, .32), (0, -.03, .46), (0, -.1, .54)], [.07, .06, .07, .08, .06], 14)[0], kit.cap(P, (-.19, -.02, .42), (.19, -.02, .42), .062)], .06), (-.32, -.26, -.14), (.32, .2, .64), 'iron', 160, 270)
    orb(.13, 'ember', (0, -.035, .28), (.95, .82, 1.15), 30, 10)
    for i, z in enumerate((.17, .25, .33)):
        w = (.115, .145, .16)[i]
        for s in (1, -1): c = cable([(s * .02, .1, z + .05), (s * w, .05, z + .035), (s * w * .95, -.09, z), (s * .025, -.165 + .02 * (i == 0), z - .03)], .021, M_('bone'), 5 if LO else 20); c.data.bevel_resolution = 0 if LO else 4
    fang((0, -.15, .36), (0, -.135, .08), .035, 'bone', seg=8)
    shell((.23, .13, .37), [(0, 1, 0)] + cone_ring(6, .8) , cone_ring(8, 1.75, .5), (0, .09, .33), (.1, 0, 0), .07, .04, .03, .035, seed=9, back=.5); [fang((0, y, z), (0, y + .14, z + l), .04, 'horn', (0, 0, -.02)) for y, z, l in ((.24, .3, .1), (.215, .5, .15), (.2, .12, .05))]
    for s in (1, -1): fang((s * .1, .1, .6), (s * .3, .2, .9), .05, 'plate', (s * .05, 0, 0)); fang((s * .17, .1, .5), (s * .4, .19, .68), .045, 'plate', (s * .03, 0, 0))
    [fang((x, -.06, -.04), (x * 1.3, -.09, -.2), .035, 'plate') for x in (-.06, .06)]
def r_head():
    ec = (0, -.235, .1)
    def f(P):
        d = kit.union([kit.ell(P, (0, -.1, .05), (.165, .2, .14)), kit.cap(P, (0, .02, -.02), (0, -.05, .02), .09), kit.cap(P, (0, -.2, -.0), (0, -.36, -.03), .085, .055)], .05); return kit.smax(kit.smax(d, -kit.sph(P, ec, .098), .015), -kit.ell(P, (0, -.24, -.115), (.15, .24, .085)), .015)
    flesh(f, (-.24, -.5, -.18), (.24, .14, .24), 'iron', 170, 260); brow(.09, ec, 'plate')
    orb(.12, 'ember', (0, -.1, -.05), (.85, 1, .35), 26, 7); orb(.13, 'gum', (0, -.21, -.035), (.8, 1.25, .2), 26, 7)
    for s in (1, -1):
        for x, y, l in ((.025, -.4, .14), (.065, -.36, .17), (.095, -.29, .13), (.12, -.21, .14), (.13, -.13, .09)): fang((s * x, y, -.035), (s * x * 1.15, y - .025, -.05 - l), .019, 'bone', (0, -.012, 0), 8)
        # frill: webbed fins where ears would be
        P = [(s * .13, .0, .05), (s * .34, .1, .24), (s * .26, .1, .1), (s * .37, .12, .06), (s * .24, .09, -.02), (s * .28, .1, -.13), (s * .11, .03, -.05)]; bm = bmesh.new(); F = [bm.verts.new(p) for p in P]; B = [bm.verts.new((p[0], p[1] + .018, p[2])) for p in P]
        for i in range(1, 6): bm.faces.new((F[0], F[i], F[i+1])); bm.faces.new((B[0], B[i+1], B[i]))
        for i in range(7): bm.faces.new((F[i], B[i], B[(i+1) % 7], F[(i+1) % 7]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'frill', M_('web')); [fang((s * .12, .01, z0), tuple(np.array(p) * (1.06, 1, 1.04)), .017, 'plate', seg=8) for z0, p in ((.05, P[1]), (.03, P[3]), (.0, P[5]))]
    [fang((0, y, z), (0, y + .1, z + .1), .035, 'plate') for y, z in ((.0, .16), (.08, .08))]
def r_jaw():
    flesh(lambda P: kit.smax(kit.union([kit.ell(P, (0, -.17, -.05), (.145, .23, .07)), kit.cap(P, (-.11, 0, 0), (.11, 0, 0), .04)], .04), -kit.ell(P, (0, -.17, .01), (.11, .2, .06)), .015), (-.2, -.46, -.16), (.2, .08, .07), 'iron', 140, 150)
    orb(.11, 'gum', (0, -.17, -.035), (.98, 1.65, .25), 26, 7)
    for s in (1, -1):
        for x, y, l in ((.03, -.38, .15), (.075, -.335, .2), (.11, -.25, .12), (.125, -.16, .14)): fang((s * x, y, -.035), (s * x * 1.2, y - .035, -.03 + l), .02, 'bone', (0, -.015, 0), 8)
def r_lure():
    """Stalk off the forehead, an ember in an iron claw at the end."""
    c = cable([(0, 0, 0), (0, .04, .15), (0, -.05, .29), (0, -.21, .34), (0, -.33, .28)], .017, M_('plate'), 10 if LO else 40); c.data.bevel_resolution = 1 if LO else 4; c.data.splines[0].use_smooth = True
    fang((0, .02, .0), (0, .05, .1), .035, 'plate')
    p = v3(0, -.35, .19); orb(.066, 'ember', p, seg=28, lo=8); orb(.045, 'hot', p + (0, -.034, 0), seg=24, lo=7); lathe([(0, .09), (.035, .08), (.05, .05), (.045, .035)], p, mat=M_('plate'), seg=6 if LO else 24)
    for i in range(3): a = i / 3 * 2 * PI + .5; u = v3(S(a), C(a), 0); fang(p + u * .045 + (0, 0, .05), p + u * .035 + (0, 0, -.085), .016, 'bone', u * .035, 8)
def r_sac():
    orb(.1, 'ember', (0, 0, 0), (1, .95, 1), 32, 10); orb(.078, 'hot', (0, -.035, .005), (1, .95, 1), 28, 8)
    for a in (-.9, 0, .9): c = cable([(.106 * S(a) * S(t), -.103 * S(t) * C(a), .108 * C(t)) for t in np.linspace(.15, PI - .15, 7)], .012, M_('iron'), 5 if LO else 20); c.data.bevel_resolution = 0 if LO else 3
def r_arm():
    flesh(lambda P: kit.limb(P, [(0, 0, 0), (0, .015, -.14), (0, 0, -.27)], [.062, .045, .04], 8)[0], (-.09, -.09, -.34), (.09, .1, .09), 'iron', 100, 60); shell((.085, .08, .09), [(.5, 0, 1), (1, .3, -.2), (0, 1, .1), (0, -1, .1)], [(-1, 0, .1), (0, 0, -1)], (.012, 0, .005), gap=.1, th=.02, rise=.012, keel=.03, deep=.01, seed=2)
def r_fore():
    """Elbow at the origin, wrist at -.27."""
    flesh(lambda P: kit.union([kit.limb(P, [(0, 0, 0), (0, .01, -.1), (0, 0, -.27)], [.04, .052, .034], 8)[0], kit.ell(P, (0, -.005, -.3), (.05, .035, .05))], .02), (-.08, -.08, -.38), (.08, .1, .07), 'iron', 100, 70)
    plate([(0, 0), (.0, -.2), (.045, -.13), (.05, -.05), (.14, .1), (.05, .03)], .02, (0, .035, 0), (0, 0, PI / 2), M_('plate'), 0 if LO else .006)
    for x, z in ((-.035, -.33), (0, -.345), (.035, -.33), ): fang((x, -.005, z), (x * 2.1, -.07, z - .15), .02, 'bone', (0, .03, 0), 8)
    fang((-.045, -.02, -.29), (-.09, -.08, -.36), .018, 'bone', seg=8)
def r_thigh():
    flesh(lambda P: kit.limb(P, [(0, 0, 0), (0, -.015, -.13), (0, 0, -.33)], [.075, .078, .04], 8)[0], (-.12, -.12, -.4), (.12, .12, .1), 'iron', 100, 80); shell((.08, .085, .15), [(1, 0, .3), (0, -1, .4), (.1, -1, -.9), (1, .3, -1)], [(-1, 0, 0), (0, 1, 0), (0, 0, 1.6), (0, 0, -1.6)], (.012, -.012, -.12), gap=.1, th=.02, rise=.014, keel=.02, deep=.01, seed=3); fang((0, -.03, -.31), (0, -.12, -.27), .035, 'bone', seg=8)
def r_shin():
    """Knee at the origin, ankle at -.32."""
    flesh(lambda P: kit.limb(P, [(0, 0, 0), (0, .02, -.1), (0, 0, -.32)], [.042, .046, .03], 8)[0], (-.09, -.09, -.38), (.09, .1, .07), 'iron', 100, 50); fang((0, .02, -.28), (0, .14, -.22), .03, 'plate', seg=8)
def r_foot():
    """Ankle at the origin, .16 off the ground: she stands on her toes."""
    flesh(lambda P: kit.smax(kit.union([kit.cap(P, (0, 0, 0), (0, -.09, -.12), .032), kit.ell(P, (0, -.12, -.135), (.06, .06, .035))], .03), -(P[:, 2] + .16), .01), (-.1, -.22, -.2), (.1, .07, .06), 'iron', 100, 60); [fang((x, -.15, -.13), (x * 2.2, -.27, -.157), .026, 'bone', (0, 0, .015), 8) for x in (-.042, 0, .042)]
def r_tail():
    P = [(0, 0, 0), (0, .16, -.1), (0, .34, -.1), (0, .5, .02), (0, .58, .18)]; flesh(lambda Q: kit.limb(Q, P, [.075, .05, .036, .026, .014], 14)[0], (-.1, -.1, -.2), (.1, .66, .26), 'iron', 140, 90); fang((0, .575, .15), (0, .56, .36), .035, 'horn', (0, .03, 0)); [fang((0, y, z), (0, y + .05, z + .08), .022, 'plate', seg=8) for y, z in ((.15, -.05), (.27, -.07), (.4, -.03))]
def r_shot():
    """Ember shot, flying toward -y."""
    shell((.12, .12, .12), [(0, -1, 0), (1, .1, .3), (-1, .1, .3), (0, .2, -1), (.5, 1, .8), (-.5, 1, .8)], (), gap=.95, th=.02, rise=.012, keel=.03, top='plate', core='hot', deep=.006, seed=2); orb(.118, 'ember', (0, .02, 0), seg=30, lo=10)
    for i in range(5): a = i / 5 * 2 * PI; fang((.07 * S(a), .05, .07 * C(a)), (.05 * S(a + .5), .36 - .08 * (i % 2), .05 * C(a + .5)), .055, 'ember', (.03 * S(a), 0, .03 * C(a)), 8)

# ------------------------------------------------------------------ flying: the eye with wings
def f_body():
    ec = (0, -.2, .02)
    flesh(lambda P: kit.smax(kit.smax(kit.union([kit.ell(P, (0, 0, 0), (.27, .27, .24)), kit.cap(P, (-.2, .0, .06), (.2, .0, .06), .11)], .06), -kit.sph(P, ec, .172), .02), -kit.ell(P, (0, -.24, -.235), (.2, .22, .085)), .015), (-.4, -.36, -.32), (.4, .36, .34), 'iron', 180, 330)
    brow(.155, ec, 'plate'); shell((.33, .34, .27), [(0, .35, 1), (.8, .1, .8), (-.8, .1, .8), (0, 1, .15), (.85, .8, .15), (-.85, .8, .15)], [(0, -.9, 1), (.8, -.8, .7), (-.8, -.8, .7), (1.1, .2, -.35), (-1.1, .2, -.35), (0, .7, -1), (.7, .6, -.9), (-.7, .6, -.9)], (0, .03, .03), gap=.08, th=.05, rise=.03, keel=.04, seed=4)
    for x, y, z, l in ((0, -.02, .3, .17), (0, .2, .24, .19), (0, .36, .09, .15)): u = unit((0, y + .12, z)); fang((x, y, z), v3(x, y, z) + u * l, .055, 'horn', (0, -.015, .015))
    for s in (1, -1):
        fang((s * .17, -.06, .2), (s * .34, .03, .44), .058, 'horn', (s * .06, 0, -.01), 12)
        for x, y, l in ((.045, -.245, .11), (.115, -.215, .15), (.17, -.15, .1)): fang((s * x, y, -.16), (s * x * 1.1, y - .02, -.17 - l), .026, 'bone', seg=8)
    orb(.17, 'ember', (0, -.06, -.17), (.95, .95, .3), 28, 8)
def f_jaw():
    flesh(lambda P: kit.smax(kit.union([kit.ell(P, (0, -.16, -.05), (.2, .2, .085)), kit.cap(P, (-.15, 0, 0), (.15, 0, 0), .045)], .04), -kit.ell(P, (0, -.16, .03), (.155, .165, .085)), .015), (-.26, -.4, -.18), (.26, .1, .08), 'iron', 140, 150); orb(.14, 'gum', (0, -.15, -.035), (1.1, 1.1, .25), 26, 7)
    for s in (1, -1):
        for x, y, l in ((.05, -.33, .09), (.135, -.27, .17), (.18, -.17, .1)): fang((s * x, y, -.03), (s * x * 1.15, y - .02, -.02 + l), .026, 'bone', seg=8)
def wing(pts, bones, veins, th=.016):
    """Ragged flipper skin in the x-y plane, from the outline pts [(x, y, z)...] fanned from the first point."""
    bm = bmesh.new(); A = [bm.verts.new((x, y, z + th / 2)) for x, y, z in pts]; B = [bm.verts.new((x, y, z - th / 2)) for x, y, z in pts]; n = len(pts); bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i], B[i], B[(i+1) % n], A[(i+1) % n])) for i in range(n)]; bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'web', M_('web'))
    for a, b, r, r2, m in bones: rod(a, b, r, r2, M_(m), seg=6 if LO else 24)
    for a, b, r in veins: [fang(v3(*a) + (0, 0, s * (th / 2 - .002)), v3(*b) + (0, 0, s * (th / 2 - .002)), r, 'ember', seg=8, squash=1) for s in (1, -1)]
def f_wing():
    """Left inner wing: shoulder at the origin, reaches out along +x to the wrist at .46."""
    wing([(0, -.05, 0), (.46, -.09, 0), (.5, .33, -.02), (.4, .24, -.01), (.3, .36, -.02), (.2, .22, -.01), (.06, .27, 0)], [((0, -.04, 0), (.46, -.08, 0), .055, .04, 'iron')], [((.42, -.06, 0), (.32, .3, -.015), .014), ((.25, -.06, 0), (.09, .22, -.005), .013)])
    shell((.17, .075, .06), [(-.8, -.2, 1), (0, -.2, 1), (.8, -.2, 1)], [(0, 1, .3), (0, -1.6, .2), (0, 0, -1), (1.8, 0, .3), (-1.8, 0, .3), (.8, 1.2, .4), (-.8, 1.2, .4)], (.23, -.055, .015), gap=.09, th=.02, rise=.012, keel=.015, deep=.008, seed=3)
def f_tip():
    """Outer wing: wrist at the origin, sweeps out and back."""
    wing([(0, -.05, 0), (.2, -.06, 0), (.42, .03, 0), (.62, .24, 0), (.46, .19, 0), (.45, .38, 0), (.32, .25, 0), (.27, .42, 0), (.16, .28, 0), (.04, .34, -.02), (0, .28, -.02)], [((0, 0, 0), (.22, -.04, 0), .044, .034, 'iron'), ((.22, -.04, 0), (.44, .05, 0), .034, .022, 'iron'), ((.44, .05, 0), (.62, .24, 0), .022, .003, 'iron')], [((.05, 0, 0), (.25, .37, 0), .015), ((.12, -.01, 0), (.43, .34, 0), .015)])
    orb(.055, 'plate', (0, 0, 0), seg=24, lo=7); fang((.0, -.03, .0), (.05, -.22, .05), .04, 'horn', (-.02, 0, .02)); fang((.22, -.05, 0), (.3, -.17, .02), .028, 'horn', seg=8)
def f_tail():
    flesh(lambda P: kit.limb(P, [(0, -.03, 0), (0, .15, -.012), (0, .35, -.11), (0, .54, -.19)], [.06, .046, .036, .026], 12)[0], (-.09, -.12, -.3), (.09, .62, .09), 'iron', 110, 70)
    for i in range(5): u = i / 5; r = .07 * (1 - u * .6); shp = [(0, -.5), (.8, -.35), (1, 0), (.55, .55), (0, .6)]; lathe([(r * a, .13 * b) for a, b in shp], (0, .05 + i * .1, -.012 * i * i), (-PI / 2, 0, 0), M_('plate' if i % 2 else 'iron'), 6 if LO else 24)
    fang((0, .5, -.19), (0, .82, -.12), .05, 'horn', (0, 0, -.05), 12, .6); [fang((s * .02, .52, -.19), (s * .13, .62, -.17), .025, 'bone', seg=8) for s in (1, -1)]; [fang((0, .1 + i * .1, .045 - .012 * i * i - .008 * i), (0, .17 + i * .1, .12 - .012 * i * i - .012 * i), .024, 'bone' if i == 1 else 'plate', seg=8) for i in range(4)]
def f_claw():
    """Small hanging foot."""
    flesh(lambda P: kit.limb(P, [(0, 0, 0), (0, .02, -.08), (0, -.01, -.15)], [.05, .042, .04], 6)[0], (-.08, -.08, -.22), (.08, .09, .08), 'iron', 80, 50); [fang((x, -.02, -.16), (x * 2, -.09, -.27), .02, 'bone', (0, -.02, 0), 8) for x in (-.03, 0, .03)]

# ------------------------------------------------------------------ joints: part: (builder, parent, where). A part ending in L is the left one (+x); its R twin is the mirror image.
RIGS = {
    'demona_melee': {'torso': (m_torso, None, (0, .1, .47)), 'head': (m_head, 'torso', (0, -.24, .68)), 'eye': (lambda: eye(.125), 'head', (0, -.4, .11)), 'lid': (lambda: lid(.125), 'head', (0, -.4, .11)), 'jaw': (m_jaw, 'head', (0, -.09, -.1)), 'armL': (m_arm, 'torso', (.56, -.05, .68)), 'foreL': (m_fore, 'armL', (0, 0, -.42)), 'legL': (m_leg, None, (.25, .08, .45))},
    'demona_ranged': {'torso': (r_torso, None, (0, .02, .76)), 'head': (r_head, 'torso', (0, -.12, .57)), 'eye': (lambda: eye(.087), 'head', (0, -.235, .1)), 'lid': (lambda: lid(.087), 'head', (0, -.235, .1)), 'jaw': (r_jaw, 'head', (0, -.03, -.06)), 'lure': (r_lure, 'head', (0, -.06, .17)), 'sac': (r_sac, 'torso', (0, -.17, .47)), 'armL': (r_arm, 'torso', (.225, -.02, .42)), 'foreL': (r_fore, 'armL', (0, 0, -.27)), 'thighL': (r_thigh, None, (.1, .02, .74)), 'shinL': (r_shin, 'thighL', (0, 0, -.33)), 'footL': (r_foot, 'shinL', (0, 0, -.32)), 'tail': (r_tail, 'torso', (0, .06, .0))},
    'demona_flying': {'body': (f_body, None, (0, 0, .62)), 'eye': (lambda: eye(.155), 'body', (0, -.2, .02)), 'lid': (lambda: lid(.155), 'body', (0, -.2, .02)), 'jaw': (f_jaw, 'body', (0, -.03, -.19)), 'wingL': (f_wing, 'body', (.24, .02, .08)), 'tipL': (f_tip, 'wingL', (.46, -.05, 0)), 'tail': (f_tail, 'body', (0, .24, -.04)), 'clawL': (f_claw, 'body', (.12, .1, -.2))},
}
SIZE = {'demona_ranged': .94}  # the whole body
BUDGET = {'demona_melee': {'torso': 1340, 'head': 680, 'eye': 230, 'lid': 90, 'jaw': 360, 'arm': 290, 'fore': 555, 'leg': 275}, 'demona_ranged': {'torso': 1030, 'eye': 230}}
def reach(M0, a, b, T, pole):
    """Two-bone reach: turns for the upper and lower limb so that a then b, hanging down, end at T. pole: where the joint bends to. Local to M0."""
    I = M0.inverted(); T = I @ Vector(T); pole = (I.to_3x3() @ Vector(pole)).normalized(); d = min(T.length, (a + b) * .999); u = T.normalized(); k = (a * a + d * d - b * b) / (2 * d); side = (pole - u * pole.dot(u)).normalized(); E = u * k + side * math.sqrt(max(0, a * a - k * k)); x = u.cross(side); x = -x if pole.y < 0 and abs(pole.y) > .3 else x
    fr = lambda d: (lambda z: Matrix((x, z.cross(x), z)).transposed())(-d.normalized()); A = fr(E); return A.to_4x4(), (A.inverted() @ fr(u * d - E)).to_4x4()
def assemble(id, rot={}, move={}, hands={}, root=(0, 0, 0), size={}):
    """rot: turns per part (R twins mirror L unless given); hands: {'armL': (a, b, target, pole)} in body space."""
    R, W = RIGS[id], {}
    for p, (f, up, at) in R.items():
        for q in ([p, p[:-1] + 'R'] if p[-1] == 'L' else [p]):
            m = -1 if q != p else 1; u = up if up in W and up[-1] != 'L' or up is None else up[:-1] + ('L' if m > 0 else 'R'); P = W[u] if u else Matrix.Translation(root) @ Matrix.Scale(SIZE.get(id, 1), 4); e = rot.get(q); e = e if e is not None else ([v * k for v, k in zip(rot[p], (1, m, m))] if p in rot else (0, 0, 0)); J = P @ Matrix.Translation((at[0] * m + move.get(q, (0, 0, 0))[0], at[1] + move.get(q, (0, 0, 0))[1], at[2] + move.get(q, (0, 0, 0))[2]))
            if q in hands: a, b, T, pole = hands[q]; A, B = reach(J, a, b, T, pole); W[q] = J @ A; hands['_' + q] = B
            elif u and '_' + u in hands and p in ('foreL', 'shinL'): W[q] = J @ hands['_' + u]
            else: W[q] = J @ Euler(e).to_matrix().to_4x4()
            if p in ('footL',): W[q] = Matrix.LocRotScale(W[q].to_translation(), Euler(e), W[q].to_scale())
            old = set(bpy.data.objects); f()
            for o in set(bpy.data.objects) - old: o.matrix_world = W[q] @ Matrix.Diagonal((m, 1, 1, 1)) @ Matrix.Scale(size.get(p, 1), 4) @ o.matrix_world
def melee():
    assemble('demona_melee', {'torso': (.12, 0, .0), 'head': (-.05, 0, -.28), 'eye': (0, 0, -.12), 'jaw': (.5, 0, 0), 'lid': (-1.05, 0, 0), 'legL': (.05, 0, .25)}, hands={'armL': (.42, .6, (.86, -.3, .1), (1, .5, .1)), 'armR': (.42, .6, (-1.0, -.42, 1.42), (-1, .3, -.5))})
def ranged():
    assemble('demona_ranged', {'torso': (.1, 0, 0), 'head': (-.1, 0, -.3), 'eye': (0, 0, -.15), 'jaw': (.75, 0, 0), 'lid': (-.95, 0, 0), 'sac': (0, 0, 0), 'tail': (0, 0, .25)}, hands={'armL': (.27, .36, (.42, -.36, .92), (.8, .6, -.5)), 'armR': (.27, .36, (-.55, -.1, 1.3), (-.5, .7, -.8)), 'thighL': (.33, .32, (.18, .17, .16), (0, -1, 0)), 'thighR': (.33, .32, (-.17, .03, .16), (0, -1, 0))})
def flying():
    assemble('demona_flying', {'body': (.0, 0, 0), 'jaw': (.5, 0, 0), 'eye': (0, 0, -.2), 'lid': (-1.0, 0, 0), 'wingL': (.75, -.95, -.1), 'tipL': (.1, .45, -.2), 'tail': (-.35, 0, .3), 'clawL': (.3, 0, 0)})
HERO = {'demona_melee': (melee, (-.5, -1, .16)), 'demona_ranged': (ranged, (-.62, -1, .1)), 'demona_flying': (flying, (-.42, -1, .2))}
def parts(id):
    global LO; LO = True; n = 0
    for p, (f, _, _) in [*RIGS[id].items(), *([('shot', (r_shot, 0, 0))] if id == 'demona_ranged' else [])]: kit.reset(); f(); q = f'{id}_{p[:-1] if p[-1] == "L" else p}'; game(q, BUDGET.get(id, {}).get(p.rstrip('L'), 1200)); k = len(json.load(open(f'{HERE}/models/{q}.json'))['i']) // 3; n += k * (2 if p[-1] == 'L' else 1) if p != 'shot' else 0
    LO = False; print(id, 'whole body', n, 'triangles')
if __name__ == '__main__':
    a = sys.argv[1:]; views = [v for v in ('hero', 'turn') if v in a] or ([] if 'game' in a else ['hero', 'turn']); every = not any(v in a for v in ('hero', 'turn', 'game'))
    for id in [i for i in HERO if i in a] or HERO:
        if 'game' in a or every: parts(id)
        if views: shoot(id, HERO[id][0], views, hero=HERO[id][1], roll=0, draft='--draft' in a)
