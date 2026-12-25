"""Demons on vacation: Cannonball (blue bruiser in a duck ring), Bartender (pink and lanky, flaming coconut drinks), Dive Master (orange snorkeler).
Each limb is built with its joint at the origin and exported as its own game mesh <id>_<part>; the big picture poses them with the same joint tree and angles as moves/demonc.js.
Left limbs (+x) are built; right limbs are the same mesh mirrored. Origin on the ground between the feet, facing -y."""
import gear, sys; from gear import *
PI, S, C = math.pi, math.sin, math.cos; GAME = False; V3 = Vector
pick = lambda hero, light: light if GAME else hero
def ds(d): return np.array(d, float)

# ---- materials
def skin(name, hex, rough=.4):
    c = lin(hex); m = Mat(name, c, rough); n = m.noise(3.2, 7, .62); v = m.mix(m.ramp(n, [(.32, 0.), (.68, 1.)]), tuple(x * .74 for x in c), tuple(min(1, x * 1.12) for x in c)); v = m.mix(m.ramp(m.ao(.09), [(.2, .6), (.75, 0.)]), v, tuple(x * .28 for x in c)); m.link(v, 'Base Color')
    m.p['Subsurface Weight'].default_value = .16; m.p['Subsurface Radius'].default_value = (.08, .04, .03); m.p['Subsurface Scale'].default_value = .4; m.p['Coat Weight'].default_value = .22; m.p['Coat Roughness'].default_value = .3; d, _, _ = [m.noise(x, 5, .6) for x in (70, 70, 70)]; m.bump(m.math('ADD', d, m.math('MULTIPLY', n, .6)), .22, .003); m.mat['game'] = hex; m.mat['glow'] = 0; return m.mat
def fam(): # what all three share
    return dict(horn=mat('horn', '#ffe3a6', 'bone', rough=.32, game='#9a5b2c'), tip=mat('horntip', '#3b2352', 'bone', rough=.25), eye=mat('eye', '#fffdf0', 'plastic', rough=.06), pup=mat('pupil', '#150d1c', 'plastic', rough=.04), tooth=mat('tooth', '#fff8e0', 'plastic', rough=.18), gum=mat('mouth', '#4a0d2a', 'plastic', rough=.35), tongue=mat('tongue', '#ff5d7d', 'plastic', rough=.25), zinc=mat('zinc', '#ffffff', 'plastic', rough=.55), claw=mat('claw', '#3b2352', 'plastic', rough=.2), black=mat('black', '#1b1624', 'plastic', rough=.12))

# ---- shapes
def tube(pts, radii, m, seg=None, n=None, flat=None, ridge=(0, 0), name='tube'):
    """Round tube through pts, closed at both ends. flat=(axis, k): squashed to k along axis. ridge=(count, depth): rings, as on a horn. m may be [(up to u, material)...]."""
    seg = seg or pick(28, 8); n = n or pick(40, 8); n = max(n, ridge[0] * pick(8, 2)) if ridge[0] else n; c = kit.spline(pts, n); u = np.linspace(0, 1, n + 1); r = np.interp(u, np.linspace(0, 1, len(radii)), radii)
    if ridge[0]: q = (u * ridge[0]) % 1; r = r * (1 + ridge[1] * (S_(q) - .5))
    T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.array(flat[0], float) if flat else np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); X = []; prev = a
    for t in T: x = (a if flat else prev) - t * ((a if flat else prev) @ t); x /= np.linalg.norm(x); X.append(x); prev = x
    X = np.array(X); Y = np.cross(T, X); f = np.linspace(0, 2 * PI, seg, endpoint=False); k = flat[1] if flat else 1; V = (c[:, None] + r[:, None, None] * (np.cos(f)[None, :, None] * X[:, None] * k + np.sin(f)[None, :, None] * Y[:, None])).reshape(-1, 3); F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n) for j in range(seg)]
    e = [len(V), len(V) + 1]; V = np.vstack([V, c[0] - T[0] * r[0] * .45, c[-1] + T[-1] * r[-1] * .45]); F += [(e[0], (j + 1) % seg, j) for j in range(seg)] + [(e[1], n * seg + j, n * seg + (j + 1) % seg) for j in range(seg)]
    ms = m if isinstance(m, list) else [(2, m)]; me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); [me.materials.append(x[1]) for x in ms]
    if len(ms) > 1: me.polygons.foreach_set('material_index', [next(i for i, x in enumerate(ms) if (((k // seg) + .5) / n if k < n * seg else float(k >= n * seg + seg)) <= x[0]) for k in range(len(F))])
    return keep(me, name)
S_ = lambda q: np.sin(q * PI) ** .7
def keep(me, name):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def carve(f, lo, hi, res, m, light=None, name='sculpt'): o = sculpt(f, lo, hi, pick(res, light or max(24, res // 5)), name, m, block=pick(12, 6)); o['sculpt'] = 1; return o
def thin(objs, budget):
    """Game mesh: takes the triangles out of the sculpted skin first, so that eyes, teeth and straps keep their shape."""
    tris = lambda o: len(o.data.polygons) if o.get('sculpt') else sum(len(p.vertices) - 2 for p in o.data.polygons); a = [o for o in objs if o.get('sculpt')]; rest = sum(tris(o) for o in objs if o not in a); n = sum(map(tris, a)); k = max(.02, (budget * 1.02 - rest) / max(n, 1)); print('sculpt', n, 'rest', rest, 'keep %.3f' % k)
    if k < 1:
        for o in a: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k
def march(f, P, d): # slides points along d until they touch the surface
    P = np.array(P, float); d = np.array(d, float)
    for _ in range(60): P = P + np.clip(f(P), -.05, .05)[:, None] * d * .8
    return P
def decal(f, c, n, line, m, lift=.004, rings=None, name='decal'):
    """A flat outline [(x, y)...] laid on the surface f = 0 near c, seen from direction n."""
    n = V3(n).normalized(); u = V3((0, 0, 1)).cross(n).normalized(); v = n.cross(u); rings = rings or pick(4, 1); L = np.array(line, float); P = [np.zeros(2)[None]] + [L * (i + 1) / rings for i in range(rings)]; P = np.vstack(P); W = np.array(c) + np.array(n) * .12 + P[:, :1] * np.array(u) + P[:, 1:] * np.array(v); W = march(f, W, -np.array(n)) + np.array(n) * lift; k = len(L)
    F = [(0, 1 + j, 1 + (j + 1) % k) for j in range(k)] + [(1 + i * k + j, 1 + (i + 1) * k + j, 1 + (i + 1) * k + (j + 1) % k, 1 + i * k + (j + 1) % k) for i in range(rings - 1) for j in range(k)]
    me = bpy.data.meshes.new(name); me.from_pydata(W.tolist(), [], F); me.materials.append(m); return keep(me, name)
def petals(r, k=5, tw=0, n=None): n = n or pick(40, 15); return [(q * C(a), q * S(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False) for q in [r * (.62 + .38 * abs(C(k * (a - tw) / 2)))]]
oval = lambda a, b, n=None: [(a * C(t), b * S(t)) for t in np.linspace(0, 2 * PI, n or pick(24, 8), endpoint=False)]
def flowers(f, spots, m, mid):
    """spots: (point, direction, radius, twist)"""
    for c, n, r, tw in spots: decal(f, c, n, petals(r, 5, tw), m, .004); decal(f, c, n, oval(r * .27, r * .27, pick(16, 5)), mid, .007, 1)
def cap_on(c, r, d, a, m, sx=1, roll=0, seg=None): # a patch on a ball: iris, pupil, glint. a = half its angle
    prof = [(r * S(t), r * C(t)) for t in np.linspace(0, a, pick(8, 3))]; o = lathe(prof, mat=m, seg=seg or pick(32, 10)); o.data.transform(Matrix.Rotation(roll, 4, 'Z') @ Matrix.Diagonal((sx, 1, 1, 1))); o.data.transform(Matrix.Translation(V3(c)) @ V3(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o
def lid(c, r, m, open_, slant=0, under=False):
    """Eyelid: half a shell. open_ 0 = down to the middle of the eye, 1 = wide open. slant > 0 lowers it toward +x."""
    prof = [(r * S(t), r * C(t)) for t in np.linspace(0, PI / 2, pick(16, 5))] + [(r * .9, 0)]; o = lathe(prof, mat=m, seg=pick(48, 12)); o.data.transform(Matrix.Translation(V3(c)) @ Matrix.Rotation(slant, 4, 'Y') @ Matrix.Rotation((PI if under else 0) + (1 if under else -1) * open_ * PI / 2, 4, 'X')); return o
def eye(c, r, look, iris, F, lidm, up, slant=0, low=.75, size=.52, slit=.45):
    ball(r, F['eye'], c, seg=pick(40, 12)); d = V3((S(look[0]) * C(look[1]), -C(look[0]) * C(look[1]), S(look[1]))); cap_on(c, r * 1.012, d, size, iris); cap_on(c, r * pick(1.03, 1.05), d, size * pick(.66, .74), F['pup'], pick(slit, slit * 1.25)); g = (d + V3((.26, 0, .3))).normalized(); cap_on(c, r * pick(1.045, 1.075), g, pick(.13, .16), F['eye'], seg=pick(16, 5)); lid(c, r * 1.1, lidm, up, slant); lid(c, r * 1.09, lidm, low, -slant * .4, True)
class Mouth:
    """A grin cut into a head. Points along it by u in -1..1. curve lifts the corners, tilt makes it lopsided."""
    def __init__(s, f, w, H, z, curve, tilt=0, x=0, depth=.07, flat=0): s.f, s.w, s.H, s.z, s.k, s.tl, s.x, s.dep, s.flat = f, w, H, z, curve, tilt, x, depth, flat
    def mid(s, x): q = (x - s.x) / s.w; return s.z + s.k * q * q + s.tl * q
    def cut(s, P): q = (P[:, 0] - s.x) / s.w; d = (P[:, 2] - s.mid(P[:, 0])) / s.H; d = np.where(d > 0, d * (1 + s.flat), d); return np.maximum((np.sqrt(q * q + d * d) - 1) * s.H, np.maximum(-(s.f(P) + s.dep), P[:, 1] + .02))
    def edge(s, u, side): x = s.x + u * s.w; h = s.H * math.sqrt(max(0, 1 - u * u)); return x, s.mid(x) + (h / (1 + s.flat) if side > 0 else -h)
    def at(s, x, z, sink=0): p = march(s.f, [(x, -.8, z)], (0, 1, 0))[0]; return V3(p) + V3((0, sink, 0))
    def fill(s, F, lips, r=.013, tongue=True):
        box = lambda P: np.maximum(s.f(P) + s.dep * .72, (np.sqrt(((P[:, 0] - s.x) / (s.w * 1.1)) ** 2 + ((P[:, 2] - s.mid(P[:, 0])) / (s.H * 1.4)) ** 2) - 1) * s.H); lo, hi = (s.x - s.w * 1.15, -.6, s.z - s.H * 2 - .05), (s.x + s.w * 1.15, .0, s.z + s.H * 1.6 + max(s.k, 0) + abs(s.tl)); carve(lambda P: np.maximum(box(P), P[:, 1] + .02), lo, hi, 90, F['gum'], 22, 'gums')
        n = pick(44, 16); q = [s.edge(u, 1) for u in np.linspace(-1, 1, n)] + [s.edge(u, -1) for u in np.linspace(1, -1, n)][1:-1]; pts = [s.at(x, z, .004) for x, z in q]; pts += pts[:1]; tube(pts, [r, r], lips, pick(12, 5), pick(160, 24))
        if tongue: x, z = s.edge(.08, -1); p = s.at(x, z + s.H * .3, s.dep * .62); ball(1, F['tongue'], p, (s.w * .42, s.dep * .42, s.H * .42), pick(32, 10))
    def tooth(s, u, side, L, r, m, lean=0, out=0): # a fang from the upper (1) or lower (-1) lip
        x, z = s.edge(u, side); p = s.at(x, z, .02 - out); tube([p + V3((0, 0, side * .012)), p + V3((lean * L * .4, -.004, -side * L * .5)), p + V3((lean * L, -.012 - out, -side * L))], [r, r * .8, r * .12], m, pick(18, 5), pick(12, 2))
    def row(s, us, side, L, r, m): [s.tooth(u, side, L * (1 - .45 * u * u), r, m) for u in us]
def spiral(c, r0, r1, turns, fwd, start=PI): return [(c[0] + (r0 + (r1 - r0) * u) * C(start - 2 * PI * turns * u), c[1] - fwd * u, c[2] + (r0 + (r1 - r0) * u) * S(start - 2 * PI * turns * u)) for u in np.linspace(0, 1, 16)]
def both(fn):
    n0 = set(bpy.data.objects); fn(); new = [o for o in bpy.data.objects if o not in n0]; bpy.context.view_layer.update(); return new + flip(new)
def sandal(sole, strap, z, L, W, y=0):
    w = lambda t: W * (.78 + .22 * C((t - .3) * 5)); n = pick(30, 9); top = [(w(t) * k * max(.0, 1 - (2 * abs(t - .5)) ** 5) ** .5, y + L * (.5 - t), ) for k, ts in ((1, np.linspace(.0, 1, n)), (-1, np.linspace(1, 0, n)[1:-1])) for t in ts]; plate(top, .035, (0, 0, z), (0, 0, 0), sole, .008).data.transform(Matrix.Rotation(-PI / 2, 4, 'X')); o = bpy.context.collection.objects[-1]; return o
def spade(p, d, up, w, m, t=.03): # the point of a tail
    q = [(0, 1.35), (.55, .55), (1, .12), (.42, .16), (.2, -.1), (-.2, -.1), (-.42, .16), (-1, .12), (-.55, .55)]; o = plate([(x * w, z * w) for x, z in q], t, mat=m, bevel=t * .35); d, up = V3(d).normalized(), V3(up); s = d.cross(up).normalized(); o.matrix_world = Matrix.Translation(V3(p)) @ Matrix((s, s.cross(d) * -1, d)).transposed().to_4x4(); return o
def paw(P, c, r, spread, curl, n=3, thumb=True):
    """Cartoon hand hanging from the wrist: palm, n fat fingers, thumb toward the body's front."""
    c = np.array(c); d = kit.ell(P, c, (r * .72, r * 1.02, r * .95)); tips = []
    for i in range(n):
        t = (i - (n - 1) / 2) * spread; a = c + np.array([0, t * r * .8, -r * .55]); b = a + np.array([-curl * r * .35, t * r * .42, -r * .72 * (1 - .35 * curl)]); e = b + np.array([-curl * r * .95, t * r * .1, -r * .52 * (1 - 1.5 * curl)]); d = kit.smin(d, np.minimum(kit.cap(P, a, b, r * .34, r * .31), kit.cap(P, b, e, r * .31, r * .25)), r * .22); tips.append((e, e - b))
    if thumb: a = c + np.array([-.1 * r, -r * .75, r * .1]); b = a + np.array([-r * .4, -r * .45, -r * .55]); e = b + np.array([-r * .45, r * .1, -r * .4]); d = kit.smin(d, np.minimum(kit.cap(P, a, b, r * .33, r * .3), kit.cap(P, b, e, r * .3, r * .24)), r * .22); tips.append((e, e - b))
    return d, tips
def claws(tips, L, r, m):
    for e, d in tips: d = d / np.linalg.norm(d); tube([e + d * r * .3, e + d * L * .6, e + d * L], [r, r * .7, r * .1], m, pick(14, 5), pick(8, 2))

# ================================================================ Cannonball: belly, arms, duck
BLUE, BURN = '#2a6bff', '#ff5c8a'
def m_mats(): F = fam(); F.update(sk=skin('blue', BLUE), dk=skin('navy skin', '#1a2fa8'), burn=skin('sunburn', BURN), belly=skin('belly', '#5fa8ff'), short=mat('shorts', '#f23b2f', 'cloth'), flower=mat('flower', '#fff3d0', 'cloth'), sun=mat('sun', '#ffb400', 'cloth'), trim=mat('trim', '#fff3d0', 'cloth'), sole=mat('sole', '#19c7b0', 'rubber'), strap=mat('strap', '#ff3f8e', 'rubber'), duck=mat('duck', '#ffc60a', 'plastic', rough=.2), beak=mat('beak', '#ff6a13', 'plastic', rough=.22), red=mat('red', '#e8262a', 'plastic', rough=.2), iris=mat('iris', '#ffb80a', 'plastic'), white=mat('white', '#ffffff', 'plastic', rough=.25), lens=mat('lens', '#2a1040', 'plastic', rough=.04), gold=mat('gold', '#ffc53a', 'brass')); return F
def m_trunk(P): Q = kit.mirror(P); d = kit.smin(kit.ell(P, (0, -.03, .61), (.385, .35, .34)), kit.ell(P, (0, .03, .98), (.40, .26, .25)), .2); d = kit.smin(d, kit.ell(Q, (.17, -.17, .98), (.18, .10, .12)), .05); d = kit.smin(d, kit.cap(Q, (.1, .07, 1.12), (.37, .03, 1.04), .13, .13), .1); return d
def m_body():
    F = m_mats(); f = m_trunk; carve(f, (-.62, -.5, .2), (.62, .42, 1.32), 200, F['sk'], 44)
    tank = lambda P: np.minimum(np.maximum(np.abs(P[:, 0]) - .155 - .75 * np.maximum(0, .93 - P[:, 2]) ** 1.0 * (P[:, 2] > .78) - .1125 * (P[:, 2] <= .78), P[:, 2] - .93), np.abs(np.abs(P[:, 0]) - .155) - .036) # where the vest was
    carve(lambda P: np.maximum(np.maximum(f(P) - pick(.005, .017), -tank(P)), .52 - P[:, 2]), (-.62, -.5, .5), (.62, .42, 1.32), 230, F['burn'], 60, 'burn')
    carve(lambda P: np.maximum(f(P) - .018, P[:, 2] - .47), (-.5, -.5, .2), (.5, .42, .5), 120, F['short'], 30, 'shorts')
    for i, (y, z, r) in enumerate(((.265, 1.16, .05), (.305, 1.0, .055), (.33, .84, .05))): tube([(0, y - .05, z), (0, y + .02, z + .02), (0, y + .09, z + .055)], [r, r * .72, .006], F['horn'], pick(20, 6), pick(10, 2)) # back spines
def m_ring():
    """Duck ring, joint at its middle."""
    F = m_mats(); A, B, r = .425, .40, .112; n = pick(72, 18); m = pick(24, 7); V = []; Fc = []
    for i in range(n):
        a = 2 * PI * i / n; k = 1 - .03 * abs(C(a * 6)) ** 8
        for j in range(m): b = 2 * PI * j / m; V.append((S(a) * (A + r * k * C(b)), -C(a) * (B + r * k * C(b)), r * k * 1.05 * S(b)))
    Fc = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]; me = bpy.data.meshes.new('ring'); me.from_pydata(V, [], Fc); me.materials.append(F['duck']); keep(me, 'ring')
    q = (0, -.555, .245); head = lambda P: kit.smin(kit.sph(P, q, .118), kit.cap(P, (0, -.47, .03), (0, -.53, .2), .1, .075), .06); carve(head, (-.16, -.72, -.1), (.16, -.35, .4), 90, F['duck'], 20, 'duck head')
    b = lambda P: kit.smin(kit.ell(P, (0, -.69, .235), (.07, .075, .02), (.12, 0, 0)), kit.ell(P, (0, -.67, .205), (.055, .055, .016), (-.15, 0, 0)), .012); carve(b, (-.09, -.79, .17), (.09, -.6, .27), 60, F['beak'], 20, 'beak')
    for s in (-1, 1):
        e = (s * .055, -.638, .29); ball(.034, F['white'], e, seg=pick(24, 8)); cap_on(e, .0352, (-s * .1, -1, -.12), .55, F['pup']); tube([(s * .1, -.63, .345), (s * .055, -.672, .322), (s * .014, -.67, .3)], [.009, .014, .008], F['black'], pick(12, 5), pick(12, 3)); tube([(s * .05, -.55, .34), (s * .085, -.555, .40), (s * .075, -.575, .455)], [.03, .022, .003], F['red'], pick(16, 6), pick(12, 3))
        o = plate([(0, 0), (.05, .055), (.16, .075), (.27, .05), (.235, .01), (.2, -.04), (.13, -.055), (.05, -.04)], .04, mat=F['beak'], bevel=.014); o.matrix_world = Matrix.Translation((s * .537, -.17, .02)) @ Matrix.Rotation(PI / 2, 4, 'Z') @ Matrix.Rotation(s * -.12, 4, 'Z')
    tube([(0, .46, .04), (0, .56, .12), (0, .6, .2)], [.07, .05, .008], F['duck'], pick(20, 7), pick(12, 3)); 
    if not GAME: rod((.30, .33, .1), (.32, .345, .135), .014, mat=F['white'], bevel=.004)
def m_skull(P): Q = kit.mirror(P); d = kit.smin(kit.ell(P, (0, 0, .31), (.245, .235, .215)), kit.ell(P, (0, -.075, .13), (.30, .25, .165)), .12); d = kit.smin(d, kit.cap(Q, (0, -.215, .385), (.15, -.18, .40), .042, .04), .06); d = kit.smin(d, kit.ell(Q, (.2, -.2, .19), (.09, .08, .07)), .05); return d
def m_face(P): Q = kit.mirror(P); return kit.smin(m_skull(P), kit.smin(kit.ell(P, (0, -.325, .245), (.07, .065, .055)), kit.ell(Q, (.06, -.30, .225), (.042, .045, .036)), .03), .035)
def m_head(yell=False):
    F = m_mats(); f = m_face; M = Mouth(m_skull, .20, .105 if yell else .05, .075 if yell else .095, .035 if yell else .06, 0 if yell else .02, depth=.085, flat=.35)
    carve(lambda P: kit.smax(f(P), -M.cut(P), .012), (-.36, -.44, -.09), (.36, .3, .58), 230, F['sk'], 46, 'head'); M.fill(F, F['dk'], .016)
    M.row((-.45, -.15, .15, .45), 1, .05 if yell else .034, .021, F['tooth']); M.row((-.3, 0, .3), -1, .045 if yell else .03, .021, F['tooth']); [M.tooth(s * .72, -1, .15, .034, F['tooth'], s * .22, .024) for s in (-1, 1)] # big tusks up from the underbite
    # sunburnt pate and nose, zinc on the nose
    carve(lambda P: np.maximum(np.maximum(m_skull(P) - pick(.005, .013), .405 - P[:, 2] + .035 * np.cos(P[:, 0] * 14)), -1), (-.3, -.3, .34), (.3, .3, .58), 130, F['burn'], 26, 'pate')
    carve(lambda P: np.maximum(f(P) - .008, kit.ell(P, (0, -.345, .272), (.085, .1, .045)) + .005 * np.sin(P[:, 0] * 90)), (-.14, -.44, .21), (.14, -.18, .31), 90, F['zinc'], 26, 'zinc')
    lk = (0, -.08) if yell else (.28, -.03)
    for s in (-1, 1):
        eye((s * .104, -.205, .335), .072, lk, F['iris'], F, F['dk'], (.62 if s < 0 else .8) if yell else (.2 if s < 0 else .38), s * (-.3 if yell else -.1), .85, .5)
        z = .06 if yell else (.0 if s < 0 else .045); tube([(s * .20, -.215, .425 + z), (s * .11, -.285, .432 + z * 1.1), (s * .022, -.285, .385 + z * .4)], [.018, .036, .026], F['tip'], pick(20, 6), pick(20, 4)) # brows, one up
    both(lambda: (tube([(.2, .02, .36), (.27, .02, .385)] + spiral((.395, .0, .36), .125, .035, 1.18, .12, PI * .8), [.082, .086, .08, .066, .05, .034, .006], [(.66, F['horn']), (2, F['tip'])], pick(28, 8), pick(120, 20), ridge=(12, .13)), tube([(.24, .03, .2), (.36, .05, .20), (.44, .06, .15)], [.045, .062, .006], F['sk'], flat=((0, 1, .2), .4), n=pick(20, 4), seg=pick(24, 7))))
    # sunglasses pushed up on his burnt head
    for s in (-1, 1):
        sh = [(-.075, .035), (.075, .045), (.088, .0), (.05, -.056), (-.02, -.06), (-.07, -.02)]; a = [plate([(x * 1.2, z * 1.22) for x, z in sh], .024, mat=F['duck'], bevel=.007), plate(sh, .034, mat=F['lens'], bevel=.004)]
        for o in a: o.data.transform(Matrix.Scale(s, 4, (1, 0, 0))); place(o, (s * .096, -.195, .53), (-.55, 0, s * .16))
    tube([(-.2, -.12, .555), (-.1, -.185, .572), (0, -.2, .57), (.1, -.185, .572), (.2, -.12, .555)], [.013, .013], F['strap'], pick(12, 5), pick(30, 6)); both(lambda: tube([(.18, -.14, .55), (.225, -.02, .50), (.23, .08, .44)], [.012, .009], F['strap'], pick(12, 5), pick(20, 4)))
def m_upper():
    F = m_mats(); tube([(.0, 0, .05), (.0, 0, -.08), (0, 0, -.2), (0, 0, -.35)], [.115, .15, .14, .105], F['burn'], pick(36, 8), pick(30, 4)); [lathe([(.10, -.052), (.155, -.05), (.178, -.03), (.185, 0), (.178, .03), (.155, .05), (.10, .052)][:: pick(1, 2)] if GAME else [(.145 + .042 * C(t), .05 * S(t)) for t in np.linspace(-PI / 2 - .6, PI / 2 + .6, 18)], (0, 0, z), mat=m, seg=pick(48, 11)) for z, m in ((-.13, F['beak']), (-.215, F['white']))]
def m_fore():
    F = m_mats(); g = lambda P: paw(P, (0, -.01, -.47), .155, .95, .75)[0]; f = lambda P: kit.smin(kit.limb(P, [(0, 0, 0), (0, .01, -.14), (0, 0, -.3), (0, 0, -.42)], [.11, .152, .13, .10], 14)[0], g(P), .05); carve(f, (-.32, -.3, -.78), (.24, .26, .13), 170, F['sk'], 36, 'forearm'); claws(paw(np.zeros((1, 3)), (0, -.01, -.47), .155, .95, .75)[1], .085, .036, F['claw']); tube([(0, .08, -.02), (0, .16, .01), (0, .235, .07)], [.045, .032, .004], F['horn'], pick(18, 6), pick(10, 2)); lathe([(.108, -.02), (.127 + pick(0, .012), -.017), (.13 + pick(0, .014), 0), (.127 + pick(0, .012), .017), (.108, .02)], (0, 0, -.335), mat=F['strap'], seg=pick(36, 9))
def toes(f_c, r, n, w, F, sk):
    for i in range(n): x = (i - (n - 1) / 2) * w; ball(r, sk, (x, f_c[0], f_c[1]), (1, 1.25, .95), pick(24, 8)); tube([(x, f_c[0] - r * .9, f_c[1] + r * .3), (x, f_c[0] - r * 1.7, f_c[1] + r * .1), (x, f_c[0] - r * 2.1, f_c[1] - r * .5)], [r * .5, r * .4, r * .06], F['claw'], pick(14, 5), pick(8, 2))
def flop(F, sole, strap, L, W, top, y): # flip-flop with its thong; z = 0 is the ground
    n = pick(18, 5); w = lambda t: W * (.86 + .14 * C((t - .22) * 6)); R = [(w(t) * (1 - abs(2 * t - 1) ** 4.5) ** .5, y - L * (.5 - t)) for t in np.linspace(.004, .996, n)]; out = R + [(-x, q) for x, q in R[::-1]]; o = plate(out, top, mat=sole, bevel=.007); o.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, top / 2), (0, 0, 0, 1)))); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
def m_leg(): # hip at .42 above the ground
    F = m_mats(); g = -.42; f = lambda P: kit.limb(P, [(-.02, 0, .04), (0, -.01, -.09), (.01, -.01, -.2)], [.19, .19, .185], 10)[0] - .003; tube([(-.02, 0, .04), (0, -.01, -.09), (.01, -.01, -.2)], [.19, .19, .185], F['short'], pick(40, 10), pick(20, 3)); lathe([(.12, -.022), (.196, -.02), (.2, 0), (.194, .02), (.12, .022)], (.01, -.01, -.215), mat=F['trim'], seg=pick(48, 10)); flowers(f, [((.02, -.2, -.09), (.1, -1, 0), .075, .3), ((.2, -.03, -.07), (1, -.15, 0), .07, 1), ((.03, .2, -.08), (.15, 1, 0), .075, .6)], F['flower'], F['sun'])
    tube([(.01, 0, -.18), (.01, .01, -.29), (.01, 0, -.35)], [.125, .115, .1], F['sk'], pick(28, 8), pick(12, 2)); carve(lambda P: kit.smin(kit.ell(P, (.01, -.05, g + .1), (.115, .17, .062)), kit.cap(P, (.01, .02, g + .13), (.01, .02, g + .2), .09, .09), .06), (-.13, -.26, g + .02), (.15, .15, g + .3), 80, F['sk'], 18, 'foot'); toes((-.2, g + .085), .043, 3, .076, F, F['sk']); n0 = set(bpy.data.objects); flop(F, F['sole'], F['strap'], .44, .15, .042, -.06); [place(o, (.01, 0, g)) for o in bpy.data.objects if o not in n0]; tube([(-.118, .0, g + .045), (-.075, -.09, g + .15), (-.03, -.175, g + .155), (-.026, -.215, g + .1)], [.015, .02, .016, .01], F['strap'], pick(12, 5), pick(20, 5)); tube([(.138, .0, g + .045), (.1, -.09, g + .15), (-.01, -.175, g + .155), (-.026, -.215, g + .1)], [.015, .02, .016, .01], F['strap'], pick(12, 5), pick(20, 5))
def m_tail(): F = m_mats(); p = [(0, 0, 0), (0, .16, -.1), (0, .34, -.12), (.03, .5, .0), (.06, .55, .18)]; tube(p, [.075, .055, .042, .032, .024], F['sk'], pick(20, 6), pick(40, 7)); spade((.065, .55, .19), (.05, -.05, 1), (0, 1, 0), .1, F['burn'], .035)

# ================================================================ Bartender: long, pink, relaxed
def r_mats(): F = fam(); F.update(sk=skin('pink', '#f0219a'), dk=skin('plum skin', '#a50f78'), hair=mat('hair', '#4a1f9e', 'plastic', rough=.35), hair2=mat('hair light', '#7a3ff0', 'plastic', rough=.35), belly=skin('peach', '#ff9ac0'), shirt=mat('shirt', '#00a9b5', 'cloth'), flower=mat('flower', '#fff3d0', 'cloth'), sun=mat('sun', '#ff7a1a', 'cloth'), leaf=mat('leaf', '#0a5f7a', 'cloth'), short=mat('trunks', '#ffb800', 'cloth'), trim=mat('trim', '#fff3d0', 'cloth'), sole=mat('sole', '#6cd62a', 'rubber'), strap=mat('strap', '#5b2bd0', 'rubber'), frame=mat('frame', '#ffd21f', 'plastic', rough=.12), lens=mat('lens', '#2b0c4a', 'plastic', rough=.03), iris=mat('iris', '#35e0c8', 'plastic'), gold=mat('gold', '#ffc53a', 'brass'), pack=mat('pack', '#8be021', 'cloth'), zip=mat('zip', '#26223a', 'plastic')); return F
def r_trunk(P): d = kit.limb(P, [(0, .0, .56), (0, -.01, .68), (0, .01, .82), (0, .02, .92), (0, .0, 1.0)], [.115, .108, .118, .10, .055], 16)[0]; d = kit.smin(d, kit.ell(P, (0, -.065, .67), (.10, .085, .10)), .05); return kit.smin(d, kit.cap(kit.mirror(P), (.03, .015, .89), (.145, .015, .885), .07, .06), .06)
def r_shirt(P): return kit.smin(kit.limb(P, [(0, .0, .60), (0, -.01, .70), (0, .01, .82), (0, .02, .92)], [.175, .15, .145, .115], 14)[0], kit.cap(kit.mirror(P), (.03, .015, .895), (.15, .015, .885), .085, .078), .05)
def r_body():
    F = r_mats(); f, g = r_trunk, r_shirt; carve(f, (-.27, -.24, .40), (.27, .22, 1.1), 170, F['sk'], 34); decal(f, (0, -.16, .74), (0, -1, 0), oval(.062, .15), F['belly'], .004, pick(8, 3)); ball(.011, F['dk'], (0, -.158, .665), seg=pick(12, 6))
    slit = lambda P: np.abs(P[:, 0]) - (.052 + .10 * np.clip(.82 - P[:, 2], 0, .3) + .16 * np.clip(P[:, 2] - .84, 0, .1)); sh = lambda P: np.maximum(np.maximum(np.maximum(g(P), -(g(P) + .03)), np.maximum(.60 + .015 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 5) - P[:, 2], P[:, 2] - .955)), -np.maximum(slit(P), P[:, 1])); carve(sh, (-.29, -.25, .55), (.29, .25, 1.0), 210, F['shirt'], 48, 'shirt')
    flowers(g, [((-.12, -.12, .69), (-.75, -1, 0), .06, .2), ((.13, -.1, .8), (.7, -1, .1), .062, .9), ((0, .16, .84), (0, 1, .05), .085, .3), ((-.1, .14, .68), (-.4, 1, 0), .058, .5), ((.13, .1, .68), (.8, .8, 0), .06, .5), ((-.11, -.1, .855), (-.5, -1, .2), .042, 1.2)], F['flower'], F['sun'])
    both(lambda: tube([(.012, .1, .985), (.075, .06, .985), (.095, -.03, .945), (.065, -.125, .865)], [.02, .026, .03, .008], F['shirt'], flat=((.5, -.5, 1), .45), seg=pick(18, 6), n=pick(20, 4))) # collar
    carve(lambda P: np.maximum(f(P) - .02, np.abs(P[:, 2] - .545) - .055), (-.2, -.24, .45), (.2, .2, .62), 90, F['short'], 24, 'trunks'); block((.17, .075, .09), (.02, -.175, .565), (0, .08, -.05), F['pack'], .022); block((.13, .01, .012), (.02, -.214, .585), (0, .08, -.05), F['zip'], .003); tube([(.02 + .155 * S(a), -.02 - .145 * C(a), .572) for a in np.linspace(.5, 2 * PI - .5, 14)], [.017, .017], F['strap'], pick(12, 5), pick(40, 12), flat=((0, 0, 1), 1.4))
def r_skull(P): d = kit.smin(kit.ell(P, (0, .01, .305), (.195, .19, .185)), kit.ell(P, (0, -.055, .125), (.165, .165, .125)), .12); d = kit.smin(d, kit.cap(P, (0, -.12, .06), (0, -.165, -.015), .075, .038), .07); return kit.smin(d, kit.ell(kit.mirror(P), (.12, -.13, .185), (.06, .06, .05)), .05)
def r_face(P): return kit.smin(r_skull(P), kit.limb(P, [(0, -.17, .275), (0, -.27, .245), (0, -.365, .185), (0, -.39, .15)], [.035, .042, .05, .034], 10)[0], .045)
def heart(k, n): return [(k * 16 * S(t) ** 3 / 16, k * (13 * C(t) - 5 * C(2 * t) - 2 * C(3 * t) - C(4 * t)) / 16) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
def r_head(yell=False):
    F = r_mats(); f = r_face; M = Mouth(r_skull, .125, .06 if yell else .032, .06 if yell else .075, .03 if yell else .035, .0 if yell else .035, .01, .06, .3); carve(lambda P: kit.smax(f(P), -M.cut(P), .01), (-.25, -.46, -.1), (.25, .24, .53), 210, F['sk'], 46, 'head'); M.fill(F, F['dk'], .011)
    M.row((-.75, -.45, -.15, .15, .45, .72), 1, .026, .0145, F['tooth']); M.row((-.4, -.1, .2, .48), -1, .02, .013, F['tooth']); M.tooth(-.62, 1, .055, .017, F['tooth'], 0, .006); M.tooth(.62, 1, .055, .017, F['tooth'], 0, .006)
    carve(lambda P: np.maximum(f(P) - .008, kit.sph(P, (0, -.36, .20), .075) + .006 * np.sin(P[:, 0] * 90)), (-.09, -.46, .1), (.09, -.26, .28), 70, F['zinc'], 20, 'zinc')
    # goatee, brows, quiff
    tube([(0, -.15, -.015), (.0, -.195, -.07), (.0, -.17, -.135), (0, -.2, -.17)], [.035, .038, .022, .004], F['hair'], pick(20, 6), pick(24, 5))
    for s in (-1, 1):
        eye((s * .083, -.142, .335), .07, (.0, -.05) if yell else (.3, -.02), F['iris'], F, F['dk'], (.85 if yell else .28 if s < 0 else .5), s * -.08, .95, .5); z = .035 if yell else (0 if s < 0 else .035); tube([(s * .165, -.14, .415 + z), (s * .09, -.205, .438 + z), (s * .025, -.205, .41 + z * .5)], [.007, .02, .013], F['hair'], pick(16, 6), pick(20, 4))
    for i, (x, y, r, l) in enumerate(((0, -.09, .07, 1), (-.055, -.06, .055, .8), (.06, -.05, .055, .85), (0, .03, .07, .8))): tube([(x, y + .08, .43), (x * 1.1, y + .02, .53 + .02 * l), (x * 1.4 + .02, y - .07 * l, .56 + .035 * l), (x * 1.6 + .045, y - .15 * l, .53 + .05 * l), (x * 1.6 + .05, y - .14 * l, .575 + .06 * l)], [r, r, r * .85, r * .5, .004], F['hair2'] if i == 0 else F['hair'], pick(20, 6), pick(24, 5))
    helix = lambda: [(.105 + .16 * u + (.03 + .025 * u) * S(2 * PI * 1.6 * u) * min(1, u * 5), .02 + .05 * u + (.03 + .025 * u) * C(2 * PI * 1.6 * u) * min(1, u * 5), .42 + .40 * u) for u in np.linspace(0, 1, 20)]
    both(lambda: (tube(helix(), [.052, .05, .042, .032, .02, .003], [(.68, F['horn']), (2, F['tip'])], pick(26, 7), pick(120, 18), ridge=(12, .16)), tube([(.16, .02, .25), (.29, .05, .29), (.40, .07, .37)], [.034, .06, .005], F['sk'], flat=((0, 1, .1), .35), seg=pick(24, 7), n=pick(20, 4)), tube([(.18, -.005, .258), (.29, .026, .292), (.375, .05, .35)], [.018, .036, .004], F['belly'], flat=((0, 1, .1), .3), seg=pick(20, 5), n=pick(16, 3))))
    tube([(.335 + .028 * C(a), .045 + .0 * a, .245 + .032 * S(a)) for a in np.linspace(PI / 2, PI / 2 + 2 * PI, 14)], [.0075, .0075], F['gold'], pick(10, 4), pick(40, 9))
    # heart shades, slid down his nose so he can look over them
    for s in (-1, 1):
        o = plate(heart(.088, pick(48, 16)), .022, mat=F['frame'], bevel=.005); place(o, (s * .092, -.285, .232), (-.2, 0, s * .2)); o = plate(heart(.066, pick(40, 14)), .012, mat=F['lens'], bevel=.003); place(o, (s * .0935, -.2935, .2335), (-.2, 0, s * .2)); tube([(s * .165, -.262, .25), (s * .205, -.13, .262), (s * .20, .02, .275)], [.009, .007], F['frame'], pick(10, 4), pick(20, 4))
        if not GAME: place(ball(1, F['eye'], seg=16), (s * .0935 - .026, -.3, .262), (0, .5, 0), (.012, .002, .006))
    tube([(-.03, -.312, .25), (0, -.318, .262), (.03, -.312, .25)], [.009, .009], F['frame'], pick(10, 4), pick(10, 2))
def r_upper(): F = r_mats(); tube([(0, 0, .02), (0, 0, -.12), (0, 0, -.255)], [.045, .043, .042], F['sk'], pick(24, 7), pick(14, 2)); f = lambda P: kit.cap(P, (0, 0, .015), (0, 0, -.15), .078, .092); tube([(0, 0, .03), (0, 0, -.05), (0, 0, -.145)], [.066, .083, .098], F['shirt'], pick(32, 9), pick(14, 2)); flowers(f, [((.09, -.03, -.075), (1, -.3, 0), .052, .4)], F['flower'], F['sun'])
def r_fore(): F = r_mats(); c, r = (0, -.0, -.305), .062; f = lambda P: kit.smin(kit.limb(P, [(0, 0, 0), (0, 0, -.12), (0, 0, -.27)], [.043, .046, .033], 10)[0], paw(P, c, r, 1.1, .55)[0], .025); carve(f, (-.14, -.13, -.45), (.07, .12, .06), 150, F['sk'], 38, 'forearm'); claws(paw(np.zeros((1, 3)), c, r, 1.1, .55)[1], .03, .013, F['claw']); [tube([(.043 * C(a), .043 * S(a), -.225 - .018 * i) for a in np.linspace(0, 2 * PI, 14)], [.0085, .0085], m, pick(10, 4), pick(40, 9)) for i, m in enumerate((F['frame'], F['shirt']))]
def r_thigh(): F = r_mats(); tube([(-.01, 0, .02), (0, 0, -.1), (0, 0, -.255)], [.07, .055, .046], F['sk'], pick(24, 7), pick(14, 2)); f = lambda P: kit.cap(P, (-.005, 0, .02), (0, 0, -.13), .098, .106); tube([(-.01, 0, .03), (0, 0, -.06), (0, 0, -.13)], [.09, .1, .106], F['short'], pick(32, 9), pick(12, 2)); lathe([(.06, -.012), (.108, -.011), (.111, 0), (.107, .011), (.06, .012)], (0, 0, -.135), mat=F['strap'], seg=pick(36, 9)); flowers(f, [((.02, -.1, -.055), (.25, -1, 0), .05, .2), ((.03, .1, -.05), (.5, 1, 0), .05, .7)], F['flower'], F['strap'])
def r_shin():
    F = r_mats(); g = -.31; ball(.05, F['sk'], seg=pick(24, 8)); tube([(0, 0, 0), (0, .015, -.1), (0, .01, -.26)], [.045, .047, .033], F['sk'], pick(24, 7), pick(14, 3)); carve(lambda P: kit.smin(kit.cap(P, (0, .02, g + .06), (0, -.12, g + .05), .04, .036), kit.cap(P, (0, .01, g + .07), (0, .01, g + .12), .035, .034), .04), (-.09, -.2, g), (.09, .1, g + .17), 70, F['sk'], 16, 'foot'); toes((-.155, g + .05), .024, 3, .042, F, F['sk']); n0 = set(bpy.data.objects); flop(F, F['sole'], F['strap'], .30, .078, .028, -.05); [place(o, (0, 0, g)) for o in bpy.data.objects if o not in n0]
    for s in (-1, 1): tube([(s * .066, -.0, g + .03), (s * .04, -.065, g + .092), (-.02, -.125, g + .09), (-.021, -.155, g + .06)], [.009, .012, .011, .006], F['strap'], pick(10, 4), pick(16, 4))
def r_tail(): F = r_mats(); p = [(0, 0, 0), (0, .14, -.1), (.03, .30, -.12), (.1, .42, .0), (.08, .44, .17), (.0, .41, .27)]; tube(p, [.036, .028, .022, .019, .016, .013], F['sk'], pick(16, 5), pick(40, 9)); spade((-.005, .408, .275), (-.6, -.15, .7), (0, 1, 0), .072, F['hair'], .024)
def drink():
    """The flaming coconut. The fire itself is drawn by the move; the big picture gets it from flame()."""
    F = r_mats(); nut, rim, juice = mat('coconut', '#7a3f1d', 'wood'), mat('coconut flesh', '#fff6e2', 'plastic'), mat('juice', '#ff8a1c', 'plastic', rough=.05); pk, w, g = mat('paper', '#ff2f7d', 'cloth'), mat('paper light', '#ffe14a', 'cloth'), mat('green', '#5fd12c', 'plastic'); lathe([(0, -.085), (.045, -.078), (.078, -.045), (.092, 0), (.088, .035)], mat=nut, seg=pick(48, 12)); lathe([(.088, .033), (.09, .044), (.082, .047), (.074, .04), (.072, .02)], mat=rim, seg=pick(48, 12)); lathe([(0, .03), (.075, .03)], mat=juice, seg=pick(48, 12)); lathe([(.05, -.09), (.055, -.08), (.03, -.07)], mat=rim, seg=pick(32, 10))
    rod((.03, .02, .01), (.075, .045, .16), .003, mat=nut, seg=6); o = lathe([(.0, .035), (.045, .013), (.082, -.012)], mat=pk, seg=pick(16, 8)); [o.data.materials.append(w)]; me = o.data; 
    for p in me.polygons: p.material_index = int((math.atan2(p.center.y, p.center.x) / (2 * PI) * 8) % 8) % 2
    place(o, (.078, .047, .155), (-.25, .28, 0)); tube([(-.03, .02, .0), (-.065, .035, .13), (-.105, .02, .165)], [.0085, .0085], g, pick(12, 5), pick(14, 4)); lathe([(0, -.006), (.045, -.006), (.045, .006), (0, .006)], (-.05, -.05, .06), (PI / 2 - .2, 0, .8), juice, pick(28, 10))
def flame(c, h, r, glow=4.):
    q = [mat('fire1', '#ff5a10', 'glow', strength=glow), mat('fire2', '#ffb21a', 'glow', strength=glow * 1.3), mat('fire3', '#fff0a0', 'glow', strength=glow * 1.6)]
    for i, (dx, k, l) in enumerate(((0, 1, 1), (.4, .55, .62), (-.45, .5, .7), (.05, .55, .5))): tube([(c[0] + dx * r, c[1] - (.25 * r if i else 0), c[2]), (c[0] + dx * r * 1.3, c[1] - (.3 * r if i else 0), c[2] + h * .28 * l), (c[0] + dx * r * .7 + .1 * r, c[1], c[2] + h * .62 * l), (c[0] + dx * r * 1.2 - .1 * r, c[1], c[2] + h * l)], [r * k * .6, r * k, r * k * .5, .001], q[0 if i == 0 else 1 if i < 3 else 2], 18, 18)

# ================================================================ Dive Master: a head with wings
def f_mats(): F = fam(); F.update(sk=skin('orange', '#ff6a08'), dk=skin('rust skin', '#c03a08'), burn=skin('sunburn', '#ff3d66'), belly=skin('cream belly', '#ffc870'), wing=skin('wing', '#c81d9a'), vein=skin('wing bone', '#7a1890'), mask=mat('mask', '#12b8e8', 'plastic', rough=.18), mask2=mat('mask dark', '#0b3f8a', 'rubber'), tube_=mat('snorkel', '#d6ff1f', 'plastic', rough=.2), red=mat('red tip', '#ff2440', 'plastic'), fin=mat('flipper', '#3ddb2a', 'rubber', rough=.4), fin2=mat('flipper rib', '#118a3a', 'rubber', rough=.45), trunk=mat('briefs', '#2a2fd0', 'cloth'), white=mat('white', '#ffffff', 'cloth'), iris=mat('iris', '#6c2bff', 'plastic'), band=mat('band', '#ffe21a', 'plastic', rough=.2)); return F
def f_trunk(P): return kit.smin(kit.ell(P, (0, -.012, .355), (.135, .12, .13)), kit.cap(P, (0, 0, .4), (0, 0, .5), .085, .075), .06)
def f_body():
    F = f_mats(); f = f_trunk; carve(f, (-.18, -.18, .19), (.18, .16, .6), 130, F['sk'], 28); decal(f, (0, -.13, .375), (0, -1, .1), oval(.085, .085), F['belly'], .004, pick(6, 2)); decal(f, (0, -.13, .37), (0, -1, .1), petals(.05, 5, PI / 2), F['burn'], .008); carve(lambda P: np.maximum(f(P) - .008, P[:, 2] - .30 + .02 * np.cos(P[:, 0] * 14)), (-.18, -.18, .19), (.18, .16, .36), 90, F['trunk'], 24, 'briefs'); [decal(lambda P: f(P) - .008, (s * .06, -.12, .26), (s * .5, -1, -.2), oval(.022, .022, pick(20, 6)), F['white'], .004, 1) for s in (-1, 1)]
def f_skull(P): Q = kit.mirror(P); d = kit.smin(kit.ell(P, (0, 0, .30), (.30, .265, .25)), kit.ell(P, (0, -.05, .14), (.275, .235, .16)), .1); return kit.smin(d, kit.ell(Q, (.2, -.17, .16), (.08, .07, .07)), .05)
def f_face(P): Q = kit.mirror(P); return kit.smin(f_skull(P), kit.smin(kit.ell(P, (0, -.29, .218), (.05, .05, .04)), kit.ell(Q, (.036, -.295, .205), (.026, .028, .024)), .02), .03)
def f_head(yell=False):
    F = f_mats(); f = f_face; M = Mouth(f_skull, .185, .088 if yell else .068, .075 if yell else .088, .04 if yell else .065, 0 if yell else -.012, depth=.08, flat=.9); carve(lambda P: kit.smax(f(P), -M.cut(P), .012), (-.36, -.4, -.08), (.36, .32, .6), 230, F['sk'], 46, 'head'); M.fill(F, F['dk'], .013)
    [M.tooth(s * .17, 1, .05, .03, F['tooth']) for s in (-1, 1)]; [M.tooth(s * .5, 1, .036, .02, F['tooth']) for s in (-1, 1)]; [M.tooth(s * .76, 1, .05, .02, F['tooth']) for s in (-1, 1)]; M.row((-.55, -.2, .2, .55), -1, .032, .018, F['tooth'])
    carve(lambda P: np.maximum(f(P) - .008, kit.ell(P, (0, -.31, .215), (.10, .1, .024)) + .005 * np.sin(P[:, 0] * 80)), (-.13, -.39, .16), (.13, -.18, .27), 80, F['zinc'], 24, 'zinc')
    # dive mask: a fat rubber frame following the head, eyes bulging inside
    g = lambda P: f_skull(P); th = np.linspace(0, 2 * PI, 25)[:-1]; sq = lambda t, a, b: (a * np.sign(C(t)) * abs(C(t)) ** .55, b * np.sign(S(t)) * abs(S(t)) ** .6); line = [(x, z + .355 - .022 * math.exp(-(x / .05) ** 2) * (z < 0) * -1.6) for t in th for x, z in [sq(t, .222, .118)]]; pts = [march(g, [(x, -.8, z)], (0, 1, 0))[0] + np.array([0, -.022, 0]) for x, z in line]; tube(pts + pts[:1], [.032, .032], F['mask'], pick(16, 5), pick(120, 26), flat=((0, 1, 0), 1.5)); pts2 = [march(g, [(x * .86, -.8, .355 + (z - .355) * .82)], (0, 1, 0))[0] + np.array([0, -.05, 0]) for x, z in line]; 
    if not GAME: tube(pts2 + pts2[:1], [.009, .009], F['mask2'], 10, 120)
    decal(g, (0, -.25, .355), (0, -1, 0), [(x * .95, z - .355) for x, z in line][:: pick(1, 2)], F['dk'], .003, pick(5, 2))
    for s in (-1, 1): eye((s * .097, -.198, .358), .092, (-s * .22, -.02) if yell else (-.22, .02), F['iris'], F, F['sk'], .95 if yell else (.42 if s > 0 else .62), s * (-.32 if yell else -.12), 1.0, .5, .5)
    for s in (-1, 1): z = .02 if yell else (.04 if s < 0 else 0); tube([(s * .19, -.215, .497 + z), (s * .10, -.265, .513 + z), (s * .02, -.265, .478 + z * .3)], [.012, .025, .018], F['vein'], pick(18, 6), pick(20, 4)) # brows on top of the mask
    strap = [march(g, [(.8 * S(a), .8 * -C(a), .355 + .02 * C(a))], (-S(a), C(a), 0))[0] + np.array([S(a), -C(a), 0]) * .004 for a in np.linspace(.95, 2 * PI - .95, 18)]; tube(strap, [.024, .024], F['mask2'], pick(12, 4), pick(60, 14), flat=((0, 0, 1), 1)) if GAME else [tube([p + np.array([0, 0, z]) for p in strap], [.013, .013], F['mask2'], 12, 70) for z in (-.018, .0, .018)]
    tube([(.14, -.30, .035), (.24, -.27, .04), (.325, -.17, .13), (.338, -.12, .36), (.34, -.06, .62), (.33, -.03, .70)], [.022, .024, .024, .024, .024, .024], [(.84, F['tube_']), (2, F['red'])], pick(20, 6), pick(60, 11)); block((.05, .05, .05), (.318, -.12, .36), (0, 0, .3), F['mask2'], .01)
    both(lambda: (tube([(.13, .02, .47), (.17, .02, .53)] + spiral((.235, .03, .615), .075, .022, 1.05, .07, PI * 1.12), [.056, .055, .046, .036, .024, .004], [(.62, F['horn']), (2, F['tip'])], pick(26, 7), pick(100, 14), ridge=(9, .15)), tube([(.23, .06, .27), (.38, .12, .33), (.47, .16, .44)], [.05, .088, .006], F['sk'], flat=((-.2, 1, 0), .3), seg=pick(26, 7), n=pick(20, 4)), tube([(.255, .035, .275), (.375, .09, .33), (.44, .125, .41)], [.03, .055, .004], F['burn'], flat=((-.2, 1, 0), .28), seg=pick(22, 5), n=pick(16, 3))))
def f_arm(): F = f_mats(); c, r = (0, 0, -.235), .058; f = lambda P: kit.smin(kit.limb(P, [(0, 0, .01), (0, 0, -.1), (0, 0, -.2)], [.045, .042, .036], 10)[0], paw(P, c, r, 1.05, .6)[0], .025); carve(f, (-.13, -.12, -.37), (.07, .11, .07), 130, F['sk'], 34, 'arm'); claws(paw(np.zeros((1, 3)), c, r, 1.05, .6)[1], .032, .013, F['claw']); lathe([(.03 + .04 * max(0, C(t)) ** .5, .036 * S(t)) for t in np.linspace(-PI / 2, PI / 2, pick(16, 5))], (0, 0, -.075), mat=F['band'], seg=pick(36, 9))
def f_leg():
    F = f_mats(); tube([(0, 0, .02), (0, 0, -.07), (0, 0, -.13)], [.056, .046, .04], F['sk'], pick(24, 7), pick(12, 2)); a = PI * .16; T = Matrix.Translation((0, 0, -.13)) @ Matrix.Rotation(-a, 4, 'X'); n0 = set(bpy.data.objects)
    out = [(-.045, .02), (.045, .02), (.058, -.07), (.118, -.27), (.092, -.292), (.05, -.272), (.0, -.3), (-.05, -.272), (-.092, -.292), (-.118, -.27), (-.058, -.07)]; plate(out, .022, mat=F['fin'], bevel=.007); [tube([(x * .4, -.0, .0), (x * .7, -.018, -.1), (x, -.008, -.27)], [.017, .014, .007], F['fin2'], pick(12, 4), pick(12, 2)) for x in (-.09, 0, .09)]; ball(1, F['fin'], (0, -.005, -.03), (.056, .052, .075), pick(28, 9)); lathe([(.03, -.012), (.05, -.012), (.053, 0), (.05, .012), (.03, .012)], (0, 0, .035), mat=F['fin2'], seg=pick(30, 8)); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o not in n0: o.matrix_world = T @ o.matrix_world
def f_wing():
    F = f_mats(); tips = [(.47, .20), (.44, -.02), (.30, -.13), (.13, -.13)]; W = (.17, .17); base = [(0, .03), W]; edge = []
    for a, b in zip(tips, tips[1:] + [(.0, -.07)]): a, b = V3((*a, 0)), V3((*b, 0)); m = (a + b) / 2; m = m + (V3((*W, 0)) * .55 - m) * .30; edge += [tuple(a.lerp(m, t).lerp(m.lerp(b, t), t))[:2] for t in np.linspace(0, 1, pick(8, 4))[:-1]]
    line = base + edge + [(0, -.07)]; o = plate(line, .010, mat=F['wing'], bevel=0); tube([(0, 0, 0), (.08, 0, .1), (*W[:1], 0, W[1])], [.036, .026, .024], F['vein'], pick(16, 6), pick(14, 3)); [tube([(W[0], 0, W[1]), ((W[0] + x) / 2 + .015, -.006, (W[1] + z) / 2 + .02), (x, 0, z)], [.02, .013, .004], F['vein'], pick(12, 5), pick(12, 2)) for x, z in tips]; tube([(W[0], 0, W[1] - .005), (W[0] - .02, -.015, W[1] + .06)], [.018, .003], F['horn'], pick(12, 5), 2)
    for o in list(bpy.data.objects): # cupped a little, swept back
        if o.type == 'MESH':
            for v in o.data.vertices: q = o.matrix_world @ v.co; q.y += .55 * q.x * q.x + .10 * q.x; v.co = o.matrix_world.inverted() @ q
def f_tail(): F = f_mats(); tube([(0, 0, 0), (0, .12, -.05), (.02, .25, .0), (.03, .31, .12)], [.036, .026, .02, .014], F['sk'], pick(16, 5), pick(30, 6)); spade((.032, .312, .125), (.05, -.05, 1), (0, 1, 0), .068, F['wing'], .022)

# ================================================================ joints. part: (builder, parent, joint place in the parent's space, mirrored pair, triangles)
RIG = {
 'demonc_melee': dict(body=(m_body, None, (0, 0, .5), 0, 760), ring=(m_ring, 'body', (0, -.01, .06), 0, 640), head=(m_head, 'body', (0, -.10, .60), 0, 1650), upper=(m_upper, 'body', (.45, .02, .54), 1, 130), fore=(m_fore, 'upper', (0, 0, -.35), 1, 400), leg=(m_leg, None, (.19, 0, .42), 1, 370), tail=(m_tail, 'body', (0, .28, -.1), 0, 110)),
 'demonc_ranged': dict(body=(r_body, None, (0, 0, .57), 0, 880), head=(r_head, 'body', (0, -.02, .40), 0, 1650), upper=(r_upper, 'body', (.165, .015, .315), 1, 120), fore=(r_fore, 'upper', (0, 0, -.25), 1, 330), thigh=(r_thigh, 'body', (.082, 0, -.01), 1, 170), shin=(r_shin, 'thigh', (0, 0, -.25), 1, 330), tail=(r_tail, 'body', (0, .09, -.02), 0, 110)),
 'demonc_flying': dict(body=(f_body, None, (0, 0, .36), 0, 420), head=(f_head, 'body', (0, -.02, .12), 0, 2000), arm=(f_arm, 'body', (.105, 0, .085), 1, 300), leg=(f_leg, 'body', (.06, 0, -.09), 1, 230), wing=(f_wing, 'body', (.05, .10, .06), 1, 210), tail=(f_tail, 'body', (0, .1, -.08), 0, 100)) }
BODY0 = {k: V3(v['body'][2]) for k, v in RIG.items()}
def build(id, part, yell=False): # one part, joint at the origin
    fn = RIG[id][part][0]; n0 = set(bpy.data.objects); fn(True) if yell else fn(); new = [o for o in bpy.data.objects if o not in n0]; bpy.context.view_layer.update()
    if part == 'body': [setattr(o, 'matrix_world', Matrix.Translation(-BODY0[id]) @ o.matrix_world) for o in new]
    if GAME: thin(new, RIG[id][part][4])
    bpy.context.view_layer.update(); return new
def pose(id, P, yell=False):
    """P: {joint: (rx, ry, rz)}; pairs take 'armL' style keys <part>L / <part>R in mirrored angles; root: ((x, y, z), (rx, ry, rz))."""
    r = P.get('root', ((0, 0, 0), (0, 0, 0))); W = {None: Matrix.LocRotScale(V3(r[0]), Euler(r[1]), None)}
    for n, (fn, par, at, pair, _) in RIG[id].items():
        for s, k in (((1, 'L'), (-1, 'R')) if pair else ((1, ''),)):
            a = P.get(n + k, (0, 0, 0)); m = W.get((par, k)) or W.get((par, '')) or W[None]; off = V3((at[0] * s, at[1], at[2])) + V3(P.get(n + k + '@', (0, 0, 0))); W[(n, k)] = m @ Matrix.LocRotScale(off, Euler((a[0], a[1] * s, a[2] * s)), None)
        objs = build(id, n, yell and n == 'head'); sides = ((1, 'L'), (-1, 'R')) if pair else ((1, ''),)
        for s, k in sides[::-1]:
            for o in objs:
                q = o
                if k == 'R': q = o.copy(); bpy.context.collection.objects.link(q)
                q.matrix_world = W[(n, k)] @ Matrix.Scale(s, 4, (1, 0, 0)) @ o.matrix_world
        bpy.context.view_layer.update()
    return W
# Hero poses
def cannonball(): pose('demonc_melee', dict(body=(.0, .03, 0), head=(-.02, -.07, .1), upperL=(-.3, -.75, 0), foreL=(-1.0, .9, .2), upperR=(-.1, -.62, 0), foreR=(-.75, .35, 0), legL=(-.05, -.12, .25), legR=(.05, -.1, .25), tail=(0, 0, .5)))
def bartender():
    W = pose('demonc_ranged', dict(body=(-.04, .09, 0), head=(.04, -.17, .1), upperR=(-.35, -.95, 0), foreR=(-1.35, .55, -.2), upperL=(.45, -.95, 0), foreL=(-.75, 1.75, 0), thighL=(-.12, -.14, 0), shinL=(.1, .08, .3), thighR=(-.03, -.12, 0), shinR=(-.02, 0, .35), tail=(0, 0, -.5))); p = W[('fore', 'R')] @ V3((0, 0, -.33)); n0 = set(bpy.data.objects); drink(); flame((.0, 0, .035), .24, .055); T = Matrix.Translation(p + V3((-.01, -.055, .055))) @ Matrix.Rotation(-.12, 4, 'Y') @ Matrix.Scale(1.12, 4); bpy.context.view_layer.update(); [setattr(o, 'matrix_world', T @ o.matrix_world) for o in bpy.data.objects if o not in n0]
def divemaster(): pose('demonc_flying', dict(root=((0, 0, .0), (0, 0, 0)), body=(.1, 0, 0), head=(-.1, .1, .05), armL=(-.5, -1.75, 0), armR=(-.6, -.6, 0), legL=(.35, -.25, 0), legR=(-.15, -.2, 0), wingL=(0, -.15, -.1), wingR=(0, -.15, -.1), tail=(.3, 0, .6)))
HERO = {'demonc_melee': (cannonball, (-.42, -1, .16)), 'demonc_ranged': (bartender, (-.45, -1, .1)), 'demonc_flying': (divemaster, (-.38, -1, .1))}
if __name__ == '__main__':
    A = [x for x in sys.argv[1:] if not x.startswith('--')]; ids = [x for x in A if x in HERO] or list(HERO); views = [x for x in A if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; only = [x[2:] for x in sys.argv if x.startswith('--') and x != '--draft']; draft = '--draft' in sys.argv
    for i in ids:
        for v in views:
            if v == 'game':
                GAME = True
                for n, q in RIG[i].items():
                    if only and n not in only: continue
                    for y in ((0, 1) if n == 'head' else (0,)): gear.shoot(f'{i}_{n}' + ('_yell' if y else ''), lambda: build(i, n, bool(y)), ['game'], budget=q[4])
                if i == 'demonc_ranged' and not only: gear.shoot(i + '_drink', drink, ['game'], budget=420)
                GAME = False
            else: gear.shoot(i, HERO[i][0], [v], hero=HERO[i][1], roll=0, draft=draft)
