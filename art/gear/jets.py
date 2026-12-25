"""Jet boosters for a baby turtle's shell. a: thrusters in the mecha's colours, b: shaken soda bottles, c: a squid in goggles.
Built in the turtle's own space like turret.py. The browser gets <id>_base<1> (fixed) and <id>_gun<1>, the part that swivels or pumps, with its pivot at the origin."""
from turret import *
from turret import _P, _BVH
import turret
from gear import _fit
AXLE = {'a': (0, .1, .335), 'b': (0, .1, .27), 'c': (0, .13, .33)}  # pivots of the moving parts
def flame(name, c, strength, alpha):
    m = Mat(name, lin(c), .5); m.glow(lin(c), strength); m.p['Alpha'].default_value = alpha; q = m.mat; q['game'] = c; q['glow'] = 1; return q
EYE = [Vector((0, 0, 0))]  # toward the camera, in the turtle's space
def plume(M, L, r, cols):
    """Flame for the big pictures only, the same as in moves/jets.js: solid layers from dark to white, each pulled toward the camera so it shows inside the last."""
    for i, (c, s, k, l, up) in enumerate(cols):
        with at(Matrix.Translation(EYE[0] * up * r) @ M): lathe([(r * k * w, L * l * u) for u, w in ((0, 0), (0, .8), (.1, 1.06), (.24, 1), (.45, .74), (.7, .42), (.9, .16), (1, 0))], mat=flame(f'fl{i}{c}', c, s, 1), seg=40)
FIRE = [('#0a4fa8', .9, 1.2, 1.08, -.75), ('#12b4f5', 1.0, 1, 1, 0), ('#7deaff', 1.3, .62, .74, .75), ('#ffffff', 2.2, .34, .5, 1.25)]
AFT = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))  # +z of a part to +y (backward), x to up

def mecha_base(n):
    m = pal(); ol, tan, dk, hz, gun, cy, rub, wht, hole = (m[k] for k in ('ol', 'tan', 'dk', 'hz', 'gun', 'cy', 'rub', 'wht', 'hole')); cyber_legs(m)
    # backpack: a wedge with a spine, vents and a tail fin
    hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.085, 0, .235), (.098, .19, .215), (.055, -.01, .285), (.075, .02, .325), (.082, .17, .345), (.06, .215, .3), (.075, .215, .225))], dk, .006)
    hull([(s * x, y, z) for s in (-1, 1) for x, y, z in ((.04, .0, .305), (.055, .03, .338), (.06, .165, .362), (.045, .18, .355), (.06, .16, .34), (.055, .03, .32))], ol, .005); block((.05, .012, .008), (0, .035, .345), (.17, 0, 0), wht, .001); block((.03, .07, .012), (0, .1, .356), (.17, 0, 0), cy, .002)
    plate([(.1, .345), (.19, .35), (.265, .47), (.225, .475), (.15, .4)], .014, rot=(0, 0, PI / 2), mat=ol, bevel=.004); plate([(.226, .43), (.241, .43), (.263, .467), (.227, .472), (.208, .455)], .017, rot=(0, 0, PI / 2), mat=hz, bevel=.003); [block((.018, .05, .006), (0, .185 + i * .012, .365 + i * .022), (.6, 0, 0), cy, 0) for i in range(1)]
    for i in range(4): block((.1, .01, .011), (0, .218, .24 + i * .02), (.4, 0, 0), cy if i in (1, 2) else hole, .002)
    x, y, z = AXLE['a']; Rod((-.12, y, z), (.12, y, z), .026, mat=gun); [Rod((s * .096, y, z), (s * .112, y, z), .042, mat=dk, bevel=.004) for s in (-1, 1)]; [Cable([(s * .06, .2, .26), (s * .1, .25, .27), (s * .13, .22, .3), (s * .15, .19, .325)], .009, rub, 14) for s in (-1, 1)]
def cyber_legs(m):
    for a in (.75, 2.2):
        for s in (-1, 1):
            d = Vector((s * S(a), -C(a))); q = lambda r0, r1, k: [(d.x * r, PX + d.y * r) for r in np.linspace(r0, r1, k)]; strap(q(.06, .178, 5), .058, .015, m['dk']); strap(q(.07, .165, 5), .04, .024, m['ol']); strap(q(.12, .158, 3), .009, .027, m['cy'], bevel=0)
            p, nn = skin(*q(0, .178, 2)[1]); t = Vector((d.x, d.y, 0)); t = (t - nn * t.dot(nn)).normalized()
            with at(Matrix.Translation(p) @ Matrix((t, nn.cross(t), nn)).transposed().to_4x4()): block((.034, .07, .032), (.006, 0, .012), mat=m['dk'], bevel=.005); block((.016, .046, .015), (.004, 0, .031), mat=m['hz'], bevel=.003)
def mecha_pods(n, fire=False):
    m = pal(); ol, tan, dk, hz, gun, cy, wht, hole = (m[k] for k in ('ol', 'tan', 'dk', 'hz', 'gun', 'cy', 'wht', 'hole')); x, y, z = AXLE['a']; rust = mat('scorched', '#8a5a3c', 'steel', rough=.4)
    for s in (-1, 1):
        X = s * .185; Rod((s * .108, y, z), (s * .15, y, z), .022, mat=gun)
        with at(T(X, y, z) @ AFT):
            shell([(.05, -.16), (.062, -.165), (.07, -.15), (.074, -.1), (.074, .06)][::1], .012, ol, seg=seg(36), inner=hole); lathe([(.074, .06), (.066, .085), (.05, .1), (0, .1)], mat=dk, seg=seg(32)); ring(.0745, -.105, .02, .004, hz, seg=seg(36)); ring(.0745, .035, .016, .005, dk, seg=seg(36)); ring(.0715, -.13, .007, .004, cy, seg=seg(36))
            lathe([(0, -.175), (.012, -.165), (.02, -.14), (.02, -.1)], mat=hz, seg=seg(16)); [hull([(r * C(a + t) , r * S(a + t), zz) for r, t, zz in ((.016, 0, -.145), (.058, .12, -.15), (.058, .55, -.128), (.016, .5, -.125), (.016, 0, -.142), (.058, .12, -.147))], gun, 0) for a in np.arange(7) * 2 * PI / 7]
            shell([(.036, .09), (.04, .11), (.058, .165), (.064, .2), (.064, .21)], .006, rust, seg=seg(32), inner=hole); lathe([(0, .125), (.036, .128)], mat=cy, seg=seg(20)); [rod((.047 * C(a), .047 * S(a), .1), (.062 * C(a), .062 * S(a), .175), .006, mat=gun, seg=6) for a in np.arange(6) * PI / 3]
        # armour cap, star, winglet
        hull([(X + a, y + b, z + c) for a, b, c in ((-.045, -.09, .062), (.045, -.09, .062), (-.05, .045, .062), (.05, .045, .062), (-.026, -.07, .088), (.026, -.07, .088), (-.03, .03, .09), (.03, .03, .09))], tan, .004); block((.012, .06, .006), (X, y - .02, z + .091), mat=cy, bevel=.001)
        with at(T(X + s * .066, y, z, ry=-s * .3)): o = hull([(0, -.05, -.006), (0, -.05, .006), (0, .06, -.006), (0, .06, .006), (s * .1, .06, -.004), (s * .1, .06, .004), (s * .1, .11, -.004), (s * .1, .11, .004)], ol, .002); hull([(s * .078, .046, -.008), (s * .078, .046, .008), (s * .078, .1, -.008), (s * .078, .1, .008), (s * .103, .064, -.007), (s * .103, .064, .007), (s * .103, .112, -.007), (s * .103, .112, .007)], hz, .002)
        o = plate(star(.022), .004, mat=wht, bevel=0); o.matrix_world = Matrix.Translation((X + s * .0755, y - .035, z)) @ Euler((0, 0, PI / 2)).to_matrix().to_4x4()
        if fire: plume(T(X, y, z) @ AFT @ T(z=.2), .44, .066, FIRE)

def soda_pal():
    G = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .22, **k}); return dict(cola=G('cola', '#5a2412', rough=.08), red=G('label red', '#e8242b'), wht=G('label white', '#fff8ea'), yel=G('label yellow', '#ffc21c'), clear=G('neck', '#8fd8c8', rough=.1), cap=G('cap', '#ff7a1a'), tape=mat('duct tape', '#a9b2b8', 'steel', rough=.45), rope=mat('rope', '#d8b77c', 'cloth'), wood=mat('driftwood', '#a8794a', 'wood'), card=mat('cardboard', '#c99b62', 'cloth'), foam=mat('foam', '#fff3dc', 'cloth'), blue=G('crayon blue', '#1f7fe0'), ink=G('ink', '#26201c'))
ROPES = (-.02, .05)
BOT = [(-.098, .1, .325, 0), (.098, .1, .325, 0), (0, .115, .452, 0)]  # x, y, z of each bottle's middle
def soda_base(n):
    m = soda_pal(); wood, rope, tape = m['wood'], m['rope'], m['tape']
    for y in (-.01, .085, .18): # driftwood cradle on the shell
        z = min(skin(0, y)[0].z, .23); w = .15 if y < .1 else .14; block((w * 2, .036, .026), (0, y, z + .012), mat=wood, bevel=.006)
        for s in (-1, 1): p, _ = skin(s * .13, y); block((.026, .034, .235 - p.z + .012), (s * .13, y, (p.z + .245) / 2 - .008), mat=wood, bevel=.005)
    from scipy.spatial import ConvexHull as CH; steel = mat('hook steel', '#7d878e', 'steel', rough=.35)
    for y in ROPES: # each rope runs tight over the bottles and down to a steel hook that grips under the rim of the shell
        rim = []
        for a in (-.1, -.3, -.42, -.55, -.7, -.85): d = Vector((C(a), 0, S(a))); h, nn, _, _ = _BVH.ray_cast(Vector((0, y, .13)) + d, -d); rim.append(h + nn * .009)
        top = [(x + .087 * C(a), z + .087 * S(a)) for x, _, z, _ in BOT for a in np.linspace(0, 2 * PI, 40, False)]; k = rim[1]; q = np.array(top + [(k.x, k.z), (-k.x, k.z)]); H = q[CH(q).vertices]; H = H[H[:, 1] >= k.z - 1e-6]; H = H[np.argsort(np.arctan2(H[:, 0], H[:, 1] - k.z + .001))]; P = [(a, y, b) for a, b in H]
        n = 90; g = np.linspace(0, 1, n); p = np.array(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; p = np.c_[[np.interp(g * l[-1], l, p[:, i]) for i in range(3)]].T; Cable([tuple(v) for v in p], .009, rope, 60)
        for s in (-1, 1):
            e = Vector((s * k.x, y, k.z)); u = (Vector((s * p[-4][0] if p[-4][0] > 0 else -s * p[-4][0], y, p[-4][2])) - e).normalized(); Cable([e + u * .03] + [Vector((s * v.x, y, v.z)) for v in rim[1:]], .0075, steel, 14)
            Rod(e + u * .012, e + u * .05, .0135, mat=rope, n=14, bevel=.003); [Rod(e + u * v, e + u * (v + .007), .0155, mat=rope, n=14, bevel=.002) for v in (.018, .031, .044)]
def soda_bottles(n, fire=False):
    m = soda_pal()
    for i, (x, y, z, _) in enumerate(BOT):
        lab = (m['red'], m['red'], m['yel'])[i]
        with at(T(x, y, z) @ AFT):
            foot = [(0, -.18), (.045, -.193), (.066, -.19), (.079, -.15)] if LOW[0] else [(0, -.185), (.03, -.18), (.045, -.193), (.066, -.19), (.076, -.17), (.079, -.14)]; lathe(foot + [(.079, -.09)], mat=m['cola'], seg=seg(36)); lathe([(.0775, -.09), (.0795, -.088), (.0795, .042), (.0775, .044)], mat=lab, seg=seg(36)); lathe([(.079, .044), (.078, .07), (.068, .115), (.046, .155), (.028, .175)], mat=m['cola'], seg=seg(36)); lathe([(.028, .175), (.024, .2), (.032, .202), (.03, .212), (.021, .212), (.021, .235)] if LOW[0] else [(.028, .175), (.024, .182), (.024, .2), (.031, .202), (.031, .21), (.022, .212), (.022, .232), (.016, .232), (.016, .215), (0, .215)], mat=m['clear'], seg=seg(24)); [lathe([(.081, a - .007), (.081, a + .007)], mat=m['wht'], seg=seg(36)) if LOW[0] else ring(.079, a, .014, .0018, m['wht'], seg=seg(36)) for a in (-.076, .03)]
        for s in (-1, 1): # a star on each side of the label, and one on top
            if x * s < 0: continue
            o = plate(star(.04), .005, mat=m['wht'], bevel=0); o.matrix_world = Matrix.Translation((x + s * .0795, y - .023, z)) @ Euler((0, 0, PI / 2)).to_matrix().to_4x4()
        o = plate(star(.036), .005, mat=m['wht'], bevel=0); o.matrix_world = Matrix.Translation((x, y - .023, z + .0795)) @ Euler((PI / 2, 0, 0)).to_matrix().to_4x4()
        with at(T(x, y, z) @ AFT): lathe([(0, .216), (.017, .222), (.02, .24), (.012, .25), (0, .252)], mat=m['foam'], seg=seg(14))
        if fire:
            R = np.random.RandomState(i)
            for k in range(70): u = (k + 1) / 70; a = R.rand() * 6.28; r = (.012 + .085 * u) * math.sqrt(R.rand()); ball(.012 + .03 * u * (1.2 - u) * (.6 + .8 * R.rand()), m['foam'] if R.rand() > .16 else mat('foam brown', '#c98a52', 'cloth'), (x + r * C(a), y + .24 + .36 * u, z + r * S(a) - .1 * u * u), seg=12)
    # cardboard fins, taped on like a rocket's, with a crayon star
    for s in (-1, 1):
        d, a = Vector((s * C(1.15), 0, S(1.15))), Vector((0, 1, 0)); M = Matrix.Translation(Vector((s * (.098 + .076 * C(.5)), .1, .325 + .076 * S(.5)))) @ Matrix((a, d.cross(a), d)).transposed().to_4x4()
        with at(M): plate([(-.015, 0), (.105, -.012), (.158, .1), (.158, .117), (.148, .125), (.092, .125), (.08, .119)], .009, mat=m['card'], bevel=.0015); plate([(.085 + u * 1, .062 + v) for u, v in star(.034)], .013, mat=m['blue'], bevel=0); block((.09, .03, .006), (.035, 0, .004), mat=m['tape'], bevel=.001)
    for y in (.015,): # one more band of tape round all three
        pts = [(x + .083 * C(a), z + .083 * S(a)) for x, _, z, _ in BOT for a in np.linspace(0, 2 * PI, 24, False)]; from scipy.spatial import ConvexHull as CH
        H = CH(pts).vertices; q = [pts[i] for i in H]; bm = bmesh.new(); L = [[bm.verts.new((a, y + d, b)) for d in (-.014, .014)] for a, b in q]; [bm.faces.new((A[0], A[1], B[1], B[0])) for A, B in zip(L, L[1:] + L[:1])]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, 'band', m['tape'], smooth_angle=60); w = o.modifiers.new('s', 'SOLIDIFY'); w.thickness = .003; w.offset = 1

def squid_pal(): G = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .28, **k}); return dict(skin=mat('squid pink', '#ff4a86', 'bone', rough=.28), pale=mat('squid pale', '#ffd3cf', 'bone', rough=.35), spot=G('squid spot', '#c01c5e'), eye=G('eye white', '#fffbe8', rough=.1), ink=G('ink', '#171a2c', rough=.1), brass=mat('goggle brass', '#e8a93c', 'brass', game='#f2b43a'), strap=mat('goggle strap', '#6b3a1e', 'leather'), glass=G('lens', '#36d6e6', rough=.05), jet=G('ink jet', '#2a2f86', rough=.12), wht=G('shine', '#ffffff'))
def shellgrip(a, r0, r1, k=.9): return [Vector(skin(S(a + k * (r - r0) * 4) * r * (1 if 1 else 0), .1 - C(a + k * (r - r0) * 4) * r)[0]) for r in np.linspace(r0, r1, 6)]
def squid_base(n):
    m = squid_pal(); sk, pl, sp = m['skin'], m['pale'], m['spot']; A = []
    for s in (-1, 1): # arms that hold on: down over the shell with the tips curled under the rim
        for x1, y1, x2, y2 in ((.12, .0, .19, -.02), (.13, .09, .2, .09), (.11, .165, .155, .19)):
            a, b, c = Vector((s * .05, .15 + (y1 - .09) * .3, .31)), skin(s * x1, y1, .018)[0], skin(s * x2, y2, .014)[0]; q = c + Vector((s * .022, .004, -.03)); A.append(([a, a.lerp(b, .55) + Vector((0, 0, .035)), b, c, q, q + Vector((-s * .012, .012, -.018))], [.027, .024, .021, .016, .012, .006]))
    def f(P): return kit.union([kit.limb(P, *a, 16)[0] for a in A], .012)
    def pick(P): u = kit.cells(P, 40, 2)[0]; return np.where((u < .28) & (P[:, 2] > .2), 1, 0)
    carve('grip', f, (-.25, -.07, .07), (.25, .27, .37), fine(280, 80), [sk, sp], pick)
def squid_body(n, fire=False):
    m = squid_pal(); sk, pl, sp, ink, brass = (m[k] for k in ('skin', 'pale', 'spot', 'ink', 'brass')); body = [(0, .1, .345), (0, .03, .372), (0, -.07, .405), (0, -.17, .43), (0, -.27, .45)]; tr = []
    for s in (-1, 1): # trailing arms and the two long tentacles
        tr += [([(s * .02, .2, .35), (s * .045, .28, .365), (s * .06, .36, .345), (s * .085, .43, .365), (s * .1, .47, .4)], [.026, .021, .016, .011, .004]), ([(s * .045, .19, .33), (s * .09, .26, .325), (s * .13, .33, .3), (s * .17, .38, .315), (s * .185, .4, .345)], [.025, .02, .015, .01, .004]), ([(s * .012, .2, .37), (s * .03, .3, .405), (s * .035, .41, .39), (s * .055, .52, .41), (s * .06, .575, .42)], [.016, .011, .009, .02, .006])]
    def f(P):
        d = kit.union([kit.limb(P, body, [.082, .1, .092, .06, .012], 22)[0], kit.ell(P, (0, .155, .35), (.078, .07, .066))], .03); rim = kit.ell(P, (0, .098, .347), (.104, .02, .1), (.3, 0, 0)); d = kit.smin(d, rim, .02); return kit.union([d] + [kit.limb(P, *a, 14)[0] for a in tr], .014)
    def pick(P): c = kit.cells(P, 21, 6); return np.where((P[:, 2] < .335 - .33 * (P[:, 1] - .1)) & (P[:, 1] < .1) & (np.abs(P[:, 0]) < .07), 1, np.where((c[0] < .3) & (P[:, 1] < .5), 2, 0))
    carve('squid', f, (-.21, -.31, .22), (.21, .6, .5), fine(380, 116), [sk, pl, sp], pick)
    for s in (-1, 1): # fins at the front end, goggles
        o = plate([(0, -.065), (.05, -.06), (.125, .02), (.12, .042), (.04, .05), (0, .058)], .012, mat=sk, bevel=.004); o.matrix_world = Matrix.Translation((s * .03, -.185, .435)) @ Euler((-PI / 2 - .2, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((s, 1, 1, 1)) @ o.matrix_world
        d = Vector((s * .92, -.18, .42)).normalized(); c = Vector((s * .062, .145, .39)); 
        with at(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()): lathe([(.034, -.012), (.046, -.008), (.048, .012), (.043, .02), (.036, .02), (.035, .012)], mat=brass, seg=seg(28)); lathe([(.036, .012), (.028, .02), (.014, .0245), (0, .026)], mat=m['eye'], seg=seg(24)); Ball(.019, ink, (.0, -.002, .02), (1, 1, .55), 16); Ball(.006, m['wht'], (-.008, .012, .031), (1, 1, .5), 8)
    Cable([(-.05, .13, .43), (-.02, .12, .447), (.02, .12, .447), (.05, .13, .43)], .009, brass, 10); lathe([(.079, -.011), (.083, -.011), (.083, .011), (.079, .011)], (0, .155, .352), (PI / 2, 0, 0), m['strap'], seg(36))
    # the siphon, under the arms, pointing back
    q = Vector((0, .165, .29)); d = Vector((0, 1, .12)).normalized()
    with at(Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()): shell([(.04, -.04), (.042, 0), (.036, .05), (.034, .085), (.042, .105)], .009, pl, seg=seg(26), inner=m['jet'])
    if fire:
        R = np.random.RandomState(7)
        with at(Matrix.Translation(q) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()):
            lathe([(0, .06), (.03, .08), (.036, .16), (.048, .26), (.062, .36), (.05, .42), (0, .44)], mat=m['jet'], seg=24)
            for k in range(46): u = R.rand(); a = R.rand() * 6.28; r = (.03 + .075 * u) * (.6 + .5 * R.rand()); ball(.012 + .03 * R.rand() * (.4 + u), m['jet'], (r * C(a), r * S(a), .2 + .34 * u), (1, 1, 1.3), 14)
D = {'jets_a': (mecha_base, mecha_pods, 'a', dict(yaw=.85, pitch=.45, tilt=-.22)), 'jets_b': (soda_base, soda_bottles, 'b', dict(yaw=.95, pitch=.4, tilt=-.22)), 'jets_c': (squid_base, squid_body, 'c', dict(yaw=.9, pitch=.4, tilt=-.22))}
def shots_(id, views, draft):
    b, g, k, o = D[id]; q, S_ = (.5, 16) if draft else (1, 56); kit.LOCK = '/work/render.lock'
    if 'game' in views:
        for f, nm, bud, p in ((b, 'base', 900, (0, 0, 0)), (g, 'gun', 1550 if k != 'c' else 1700, AXLE[k])):
            kit.reset(); LOW[0] = 1
            with at(T(-p[0], -p[1], -p[2])): f(1)
            turret.gear_game(f'{id}_{nm}1', bud); LOW[0] = 0
    if 'hero' in views:
        kit.reset(); EYE[0] = (T(rx=o['pitch']) @ T(rz=o['yaw']) @ T(rx=o['tilt'])).to_3x3().inverted() @ Vector((0, -1, 0))
        with at(T(rx=o['pitch']) @ T(rz=o['yaw']) @ T(rx=o['tilt'])): turtle('happy'); b(1); g(1, True)
        studio(.55, 65); _fit((0, -1, 0), 1000, 900, fov=9, pad=.96); kit.render(f'{OUT}/{id}_hero.png', int(1000 * q), int(900 * q), S_, True)
    if 'turn' in views:
        for nm, rz, up in (('front', 0, .22), ('side', PI / 2, .22), ('back', PI, .3)):
            kit.reset()
            with at(T(rx=up) @ T(rz=rz)): turtle('open'); b(1); g(1)
            studio(.5, 60); _fit((0, -1, 0), 420, 420, fov=9, pad=.96); kit.render(f'{OUT}/{id}_{nm}.png', int(420 * q), int(420 * q), S_, True)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; views = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; os.makedirs(OUT, exist_ok=True)
    for id in [x for x in a if x in D] or D: shots_(id, views, '--draft' in sys.argv)
