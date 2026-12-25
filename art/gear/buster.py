"""Giant buster swords. a: longboard with a bolted-on cutting edge, b: cursed turtle-scute greatsword, c: thruster sword for the ranger and the mecha."""
from gear import *
import random
PI = math.pi; INK = '#23282d'

# ------------------------------------------------------------------ shared
def loft(sections, mat, bevel=0, name='loft', tag=None, extra=()):
    """Skin through closed loops with the same number of points. tag(i, j): which of (mat, *extra) face j of ring i uses."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in s] for s in sections]; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n):
            q = [R[i][j], R[i][(j+1) % n], R[i+1][(j+1) % n], R[i+1][j]]
            try: f = bm.faces.new(q); f.material_index = tag(i, j) if tag else 0
            except ValueError: pass
    for r in (R[0], R[-1]):
        f = bm.faces.new(r); f.material_index = tag(0 if r is R[0] else len(R) - 2, 0) if tag else 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, name, mat, bevel)
    for m in extra: o.data.materials.append(m)
    return o
def edge(inner, outer, th, mat, grind=.45, name='edge', bevel=.002):
    """Cutting edge between two lines of (x, z): full thickness near the inner line, ground down to a sharp outer line."""
    S = []
    for (a, b), (c, d) in zip(inner, outer): m = (a + (c - a) * grind, b + (d - b) * grind); S.append([(a, -th/2, b), (m[0], -th/2, m[1]), (c, -.0015, d), (c, .0015, d), (m[0], th/2, m[1]), (a, th/2, b)])
    return loft(S, mat, bevel, name)
def both(f):
    """Calls f(side) for front (-1) and back (1)."""
    return [f(s) for s in (-1, 1)]
def wrap(z0, z1, r, mat, n, fat=.007, tilt=.32, core=None):
    """Criss-cross grip binding."""
    for i in range(n): z = z0 + (z1 - z0) * (i + .5) / n; lathe([(r * .96, -.5 * (z1 - z0) / n), (r + fat, -.14 * (z1 - z0) / n), (r + fat, .14 * (z1 - z0) / n), (r * .96, .5 * (z1 - z0) / n)], (0, 0, z), (tilt * (-1) ** i, tilt * .5, 0), mat, 18)

# ------------------------------------------------------------------ a: surfboard
def surf():
    teal, cream, coral, navy = mat('teal', '#1593a0', 'paint', chip=.05, grime=.22, rough=.3), mat('cream', '#fff1d0', 'paint', chip=.05, grime=.25, rough=.3), mat('coral', '#ff5f3a', 'paint', chip=.05, grime=.2, rough=.3), mat('navy', '#15465c', 'paint', chip=.1, grime=.25, rough=.3)
    stl, dk, rope, wood, cord = mat('edge', '#f1f6f6', 'steel', rough=.5, grime=.12, game='#dfe8ea'), mat('dark', '#3a4348', 'paint', chip=.6), mat('rope', '#f2e2ba', 'cloth'), mat('wood', '#8a5630', 'wood'), mat('cord', '#ff5f3a', 'plastic')
    Z0, Z1 = .47, 2.03; W = kit.spline([(.12, 0, 0), (.178, 0, .1), (.212, 0, .3), (.222, 0, .52), (.205, 0, .74), (.15, 0, .9), (.085, 0, .97), (.012, 0, 1)], 90); half = lambda v: np.interp(v, W[:, 2], W[:, 0])
    # deck: columns follow the outline so the stripes taper with the board; the cross lines bend into chevrons
    cols = [0, .1, .26, .36, .46, .74, .87, .95, 1.]; sgn = [-c for c in cols[:0:-1]] + cols; v0 = np.concatenate([np.linspace(0, .74, 14), [.76, .79, .82, .85, .88, .91, .94, .965, .985, 1]])
    def pt(v, s, side):
        w = half(v); vv = min(1, v); th = .034 * (1 - abs(s) ** 5) ** .5 * (1 - .55 * max(0, (v - .8) / .2) ** 2); return (w * s, side * (th + .001), Z0 + (Z1 - Z0) * vv)
    # one skin per colour, a hair apart, so the game mesh keeps the stripes
    def band(s0, s1, v1, v2, m):
        vs = [v for v in v0 if v1 < v < v2]; vs = [v1, *vs, v2]; ss = [s0] + [c for c in sgn if s0 < c < s1] + [s1]
        for sd in (-1, 1):
            bm = bmesh.new(); G = [[bm.verts.new(np.array(pt(v, s, sd)) + (3e-4 if k == 0 else -3e-4 if k == len(ss) - 1 else 0, 0, 3e-4 if v == v1 else -3e-4 if v == v2 else 0)) for k, s in enumerate(ss)] for v in vs]
            for i in range(len(G) - 1):
                for j in range(len(ss) - 1): q = [G[i][j], G[i][j+1], G[i+1][j+1], G[i+1][j]]; bm.faces.new(q if sd < 0 else q[::-1])
            kit._obj(bm, 'band', m)
    for s0, s1, m in ((-1, -.46, teal), (-.46, -.36, cream), (-.36, -.26, coral), (-.26, -.1, cream), (-.1, .1, navy), (.1, .26, cream), (.26, .36, coral), (.36, .46, cream), (.46, 1, teal)): band(s0, s1, 0, .84, m)
    band(-1, 1, .84, .875, cream); band(-1, 1, .875, 1, navy)
    # steel edge: hugs the +x rail, runs past the nose into a cleaver tip
    f = lambda v, k: (half(v) * k, Z0 + (Z1 - Z0) * v); Vs = np.linspace(.035, .985, 34); inn = [f(v, .8) for v in Vs]; out = [(half(v) + .062 + .02 * math.sin(v * 21) + .02 * v, Z0 + (Z1 - Z0) * v + .1 * max(0, (v - .7) / .3) ** 2) for v in Vs]
    inn[-1] = (-.012, 1.985); out[-1] = (.075, 2.155); inn[-2] = (.05, 1.96); out[-2] = (.15, 2.09); edge(inn, out, .082, stl, .5)
    for y in (-1, 1):
        for i in range(9): v = .09 + i * .1; x, z = f(v, .9); x += .012; rod((x, y * .038, z), (x, y * .047, z), .02, mat=dk, seg=16, bevel=.002); bolts([(x, y * .046, z)], (0, y, 0), .012, stl)
    # shark fin on the spine, keel fins on the back
    fin = [(-.2, .78), (-.235, .86), (-.3, .93), (-.385, .955), (-.35, 1.0), (-.33, 1.07), (-.325, 1.13), (-.31, 1.17), (-.2, 1.2)]; plate(fin, .03, mat=navy, bevel=.01); plate([(-.19, .74), (-.232, .77), (-.236, 1.24), (-.19, 1.24)], .092, mat=stl, bevel=.008); both(lambda s: bolts([(-.215, s * .046, z) for z in (.81, .92, 1.06, 1.19)], (0, s, 0), .011, dk))
    # hatchling badge
    for s in (-1, 1):
        def on(o): return place(o, (0, s * .0355, 1.36))
        ov = lambda rx, rz, cx=0, cz=0, a=0, n=16: [(cx + rx * math.cos(q) * math.cos(a) - rz * math.sin(q) * math.sin(a), cz + rx * math.cos(q) * math.sin(a) + rz * math.sin(q) * math.cos(a)) for q in np.linspace(0, 2 * PI, n, endpoint=False)]
        on(plate(ov(.125, .125, n=28), .006, mat=coral, bevel=0)); on(plate(ov(.056, .07), .014, mat=cream, bevel=.003)); on(plate(ov(.022, .026, 0, .083, n=12), .014, mat=cream, bevel=.003))
        for k in (-1, 1): on(plate(ov(.05, .021, k * .066, .044, k * .55, 12), .013, mat=cream, bevel=.003)); on(plate(ov(.032, .017, k * .046, -.058, -k * .8, 10), .013, mat=cream, bevel=.003))
        on(plate(ov(.037, .05, n=6, a=0), .021, mat=navy, bevel=.003))
    # tail clamp, grip, leash
    hull([(x, y, z) for x, y, z in [(s * a, t * b, c) for s in (1, -1) for t in (1, -1) for a, b, c in ((.165, .058, .47), (.19, .054, .56), (.075, .058, .4), (.13, .05, .62))]], dk, .012)
    both(lambda s: bolts([(x, s * .056, z) for x, z in ((-.13, .535), (0, .55), (.13, .535))], (0, s, 0), .017, stl)); block((.44, .075, .05), (0, 0, .425), mat=wood, bevel=.02); [lathe([(.012, -.03), (.044, -.024), (.044, .024), (.012, .03)], (x, 0, .425), (0, PI / 2, 0), stl, 20) for x in (-.225, .225)]
    rod((0, 0, -.4), (0, 0, .42), .03, mat=wood, seg=20); wrap(-.33, .36, .033, rope, 13); [lathe([(.034, -.012), (.045, -.008), (.045, .008), (.034, .012)], (0, 0, z), mat=stl, seg=20) for z in (-.345, .375)]
    lathe([(.0, -.075), (.04, -.07), (.06, -.04), (.06, 0), (.035, .03)], (0, 0, -.385), mat=stl, seg=24); rod((0, 0, -.475), (0, 0, -.452), .03, mat=coral, seg=20)
    co = [(-.02, .05, -.4)] + [(-.075 - .05 * math.sin(a / 9 * PI) + .024 * math.cos(a * 2.6), .055 + .024 * math.sin(a * 2.6), -.38 + a * .083) for a in range(0, 10)] + [(-.1, .05, .46), (-.1, .045, .54)]; c = cable(co, .012, cord, 34); c.data.bevel_resolution = 1

# ------------------------------------------------------------------ b: cursed
def _clip(P, n, d):
    """Part of polygon P where p.n <= d."""
    o = []
    for i in range(len(P)):
        a, b = P[i], P[(i+1) % len(P)]; u, v = a @ n - d, b @ n - d
        if u <= 0: o.append(a)
        if u * v < 0: o.append(a + (b - a) * u / (u - v))
    return o
def _tooth(base, tip, r, m, squash=.62, bend=0., seg=8):
    """Curved fang from a base point to a tip, both (x, y, z)."""
    a, b = np.array(base, float), np.array(tip, float); d = b - a; L = np.linalg.norm(d); d /= L; y = np.array([0, 1., 0]); s = np.cross(d, y); s /= np.linalg.norm(s); S = []
    for u in (0, .3, .6, .85, 1): c = a + d * L * u + s * bend * u * u; k = r * (1 - u) ** .7 + .0015; S.append([tuple(c + s * k * math.cos(q) + y * k * squash * math.sin(q)) for q in np.linspace(0, 2 * PI, seg, endpoint=False)])
    return loft(S, m, 0, 'fang')
def cursed():
    iron, scute, ember, bone, flesh = mat('iron', '#1d1e24', 'steel', rough=.42, grime=.5, game='#24252c'), mat('scute', '#6b7562', 'bone', rough=.34, game='#4a5548'), mat('ember', '#ff2204', 'glow', strength=2.4, game='#ff4a1c'), mat('fang', '#eadbb4', 'bone', rough=.38), mat('flesh', '#6e1513', 'bone', rough=.3)
    amber, pupil, hide, wet = mat('amber', '#ffa405', 'glow', strength=1.3, game='#ffc02e'), mat('pupil', '#050405', 'plastic'), mat('hide', '#4a1e1c', 'leather'), mat('gum', '#4b1513', 'bone', rough=.3)
    # outline: waisted at the hilt, heaviest near the top, hooked like a snapping turtle's beak
    O = [np.array(p) for p in [(-.10, .44), (-.17, .58), (-.165, .8), (-.2, 1.05), (-.225, 1.35), (-.23, 1.62), (-.19, 1.82), (-.09, 1.98), (.05, 2.08), (.21, 2.14), (.36, 2.12), (.285, 1.99), (.225, 1.86), (.215, 1.66), (.205, 1.4), (.18, 1.1), (.155, .82), (.14, .6), (.09, .44)]]
    # glowing heart, seen through the gaps
    c = sum(O) / len(O); plate([tuple(p + (np.array([p[0] * .9, p[1]]) - p) * 1.0 - np.array([0, .02 * np.sign(p[1] - 1.3)])) for p in O], .042, mat=ember, bevel=0)
    rnd = random.Random(5); seeds = []
    for r, z in enumerate((.52, .97, 1.2, 1.44, 1.68, 1.92)):
        w = np.interp(z, [.5, 1.0, 1.6, 2.0], [.1, .17, .22, .2]); n = 2 if r == 0 else 3
        for i in range(n): seeds.append((w * ((i + .5) / n * 2 - 1) * 1.02 + rnd.uniform(-.018, .018) + (.07 if z > 1.9 else 0), z + (.055 if i % 2 else -.03) + rnd.uniform(-.02, .02)))
    seeds += [(-.13, .74), (.12, .74), (.3, 2.1)]; eye = np.array((.0, .755)); Q = [np.array(s) for s in seeds]
    for i, s in enumerate(Q):
        def cell(gap, inset=0):
            P = O if not inset else [p + (s - p) * inset for p in O]
            for j, q in enumerate(Q):
                if j != i: n = (q - s) / np.linalg.norm(q - s); P = _clip(P, n, (s + q) / 2 @ n - gap)
            return P
        P = cell(.0075)
        if len(P) < 3: continue
        P = np.array(P); m = P.mean(0); th = .1 + rnd.uniform(-.01, .012); near = np.linalg.norm(s - eye) < .2
        # scute: iron rim, two raised growth rings, a keel point
        plate([tuple(p) for p in P], .078, mat=iron, bevel=.005); a = [m + (p - m) * .8 for p in P]; b = [m + (p - m) * .5 for p in P]; k = m + (.02, .02)
        if not near:
            for sd in (-1, 1): bm_scute(a, b, k, .036 * sd, .056 * sd, (.074 + rnd.uniform(0, .014)) * sd, scute)
    # spine: iron thorns
    for x, z, l, up in ((-.17, .66, .1, .03), (-.17, .9, .13, .05), (-.2, 1.13, .15, .07), (-.215, 1.37, .17, .09), (-.222, 1.6, .17, .11), (-.19, 1.8, .15, .12)): _tooth((x + .035, 0, z), (x - l, 0, z + up), .06, iron, .55, -.03, 6)
    # jaw: gum line and bone teeth on the cutting side
    gum = [(.125, .56), (.15, .82), (.175, 1.1), (.2, 1.4), (.21, 1.66), (.225, 1.84)]; G = kit.spline([(x, 0, z) for x, z in gum], 24)
    loft([[(x + .032 * math.cos(q) * 1.1, .05 * math.sin(q), z) for q in np.linspace(0, 2 * PI, 8, endpoint=False)] for x, _, z in G], wet, 0, 'gum')
    big = [.1, .13, .09, .15, .11, .17, .12, .18, .13, .17]
    for i, l in enumerate(big): z = .62 + i * .126; x = np.interp(z, G[:, 2], G[:, 0]); _tooth((x + .008, 0, z), (x + l + .03, 0, z + .03 + .02 * (i % 2)), .05 + .06 * l, bone, .55, .035, 8)
    both(lambda s: [_tooth((np.interp(z, G[:, 2], G[:, 0]) - .004, s * .036, z), (np.interp(z, G[:, 2], G[:, 0]) + .055, s * .05, z + .018), .024, bone, .8, .0, 6) for z in (.69, .94, 1.19, 1.44, 1.7)])
    _tooth((.27, 0, 2.06), (.47, 0, 1.97), .062, bone, .55, .05, 8)  # beak hook
    # eye
    for s in (-1, 1):
        place(ball(.115, flesh, seg=20), (0, s * .036, .755), (0, 0, 0), (1.05, .42, 1.12)); place(ball(.086, amber, seg=20), (0, s * .055, .755), (0, 0, 0), (1, .56, 1)); place(ball(.058, pupil, seg=12), (0, s * .0885, .755), (0, 0, 0), (.24, .32, 1.05))
        for a0, a1, t in ((.15, PI - .15, .02), (PI + .3, 2 * PI - .3, 0)): cable([(.106 * math.cos(q), s * (.074 + .008 * math.sin((q - a0) / (a1 - a0) * PI)), .755 + .084 * math.sin(q) + t * .3) for q in np.linspace(a0, a1, 7)], .021, iron, 14).data.bevel_resolution = 2
    # guard: two curved horns (the inner one short, it sits next to her throat) and a knot of sinew; grip in hide with bone rings; claw pommel round an ember
    for s in (-1, 1): _tooth((s * .05, 0, .4), (.33, 0, .5) if s > 0 else (-.21, 0, .455), .062, bone, .75, -s * (.09 if s > 0 else .05), 8); lathe([(.05, -.022), (.07, 0), (.05, .022)], (s * .115, 0, .412), (0, s * 1.25, 0), iron, 14)
    place(ball(.085, iron, seg=18), (0, 0, .41), (0, 0, 0), (1.15, .85, .85)); rod((0, 0, -.36), (0, 0, .4), .031, mat=hide, seg=16); wrap(-.3, .32, .034, hide, 12, .008, .4); [lathe([(.036, -.014), (.05, 0), (.036, .014)], (0, 0, z), mat=bone, seg=16) for z in (-.315, .345)]
    ball(.047, ember, (0, 0, -.415), seg=14); [_tooth((.034 * math.cos(q), .034 * math.sin(q), -.335), (.03 * math.cos(q), .03 * math.sin(q), -.485), .021, iron, .9, 0, 6) for q in np.linspace(.4, .4 + 2 * PI, 4, endpoint=False)]
    for q in np.linspace(.4, .4 + 2 * PI, 4, endpoint=False): cable([(.03 * math.cos(q), .03 * math.sin(q), -.33), (.062 * math.cos(q), .062 * math.sin(q), -.395), (.05 * math.cos(q), .05 * math.sin(q), -.445), (.012 * math.cos(q), .012 * math.sin(q), -.49)], .013, iron, 10).data.bevel_resolution = 1
def bm_scute(a, b, k, y0, y1, y2, m):
    bm = bmesh.new(); A = [bm.verts.new((p[0], y0, p[1])) for p in a]; B = [bm.verts.new((p[0] * .3 + q[0] * .7, y1, p[1] * .3 + q[1] * .7)) for p, q in zip(a, b)]; C = [bm.verts.new((p[0], y1 * 1.04, p[1])) for p in b]; K = bm.verts.new((k[0], y2, k[1])); n = len(a); bm.faces.new(A)
    for i in range(n): j = (i + 1) % n; bm.faces.new((A[i], A[j], B[j], B[i])); bm.faces.new((B[i], B[j], C[j], C[i])); bm.faces.new((C[i], C[j], K))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'scute', m, .002)

# ------------------------------------------------------------------ c: mecha
def mecha():
    ol, tan, dk, gun = mat('olive', '#5a6a3c', 'paint', chip=.62, grime=.5), mat('tan', '#c39a5c', 'paint', chip=.55, grime=.45), mat('frame', '#22282c', 'paint', chip=.4, grime=.4), mat('gun', '#5d676c', 'steel', rough=.36)
    stl, cy, hz, hk, rub, burnt = mat('edge', '#f1f7f8', 'steel', rough=.5, grime=.15, game='#dbe6ea'), mat('cyan', '#0fd2ff', 'glow', strength=2.6, game='#4af0ff'), mat('hazard', '#ffb81c', 'paint', chip=.4, grime=.35), mat('hazdark', '#1b1d1f', 'paint', chip=.3), mat('rubber', '#2a2d30', 'rubber'), mat('burnt', '#6d5038', 'brass')
    # core frame, full length
    plate([(-.15, .46), (.12, .46), (.15, .6), (.15, 1.85), (.06, 2.0), (-.09, 1.94), (-.15, 1.8)], .062, mat=dk, bevel=.008)
    # cutting edge in three bolted lengths, chisel tip; a lit seam runs behind it
    def cut_(z0, z1, a0, a1): edge([(.125, z0), (.125, z1)], [(a0, z0 + .02), (a1, z1 + .02)], .068, stl, .4)
    cut_(.56, .985, .235, .25); cut_(1.0, 1.425, .25, .265); edge([(.125, 1.44), (.125, 1.82), (-.02, 1.985)], [(.265, 1.46), (.278, 1.9), (.235, 2.14)], .068, stl, .4)
    plate([(-.09, 1.935), (.03, 1.985), (.235, 2.14), (.1, 2.1), (-.07, 2.0)], .05, mat=stl, bevel=.006)
    both(lambda s: plate([(.098, .6), (.122, .6), (.122, 1.84), (.098, 1.86)], .012, (0, s * .034, 0), mat=cy, bevel=0))
    # armour, front and back: olive forte, hazard band, tan mid, olive top with a cyan slot
    for s in (-1, 1):
        y = s * .048; A = lambda P, m, t=.036, b=.007: plate(P, t, (0, y, 0), mat=m, bevel=b)
        A([(-.19, .5), (.075, .5), (.085, .56), (.085, .86), (.055, .9), (-.16, .9), (-.19, .86)], ol); A([(-.185, 1.03), (.075, 1.03), (.085, 1.07), (.085, 1.33), (-.04, 1.46), (-.185, 1.46)], tan)
        A([(-.02, 1.465), (.085, 1.355), (.085, 1.83), (.03, 1.9), (-.02, 1.88)], ol); A([(-.185, 1.485), (-.045, 1.485), (-.045, 1.87), (-.09, 1.89), (-.17, 1.78), (-.185, 1.74)], ol); plate([(-.042, 1.5), (-.023, 1.49), (-.023, 1.85), (-.042, 1.85)], .012, (0, s * .04, 0), mat=cy, bevel=0)
        # hazard band: side-by-side slanted bars
        for i in range(7):
            x = -.187 + i * .039; P = _clip(_clip([np.array(p) for p in ((x - .045, .912), (x - .006, .912), (x + .09, 1.018), (x + .051, 1.018))], np.array((1., 0)), .085), np.array((-1., 0)), .187)
            if len(P) > 2: plate([tuple(p) for p in P], .034, (0, y, 0), mat=hz if i % 2 else hk, bevel=.002)
        # raised details: access hatch, ribs, badge, bolts
        yy = s * .068; plate([(-.155, .56), (-.05, .56), (-.03, .58), (-.03, .76), (-.155, .76)], .014, (0, yy, 0), mat=dk, bevel=.004); [block((.1, .012, .014), (-.095, s * .076, .59 + i * .036), mat=gun, bevel=.003) for i in range(5)]
        plate([(0, .79), (.045, .75), (.04, .67), (0, .6), (-.0, .6), (-.0, .6)][:4] + [(-.012, .62), (-.012, .77)], .012, (.018, yy, 0), mat=hz, bevel=.003)
        for i in range(4): plate([(-.165, 1.1 + i * .062), (-.105, 1.1 + i * .062), (-.09, 1.135 + i * .062), (-.15, 1.135 + i * .062)], .014, (0, yy, 0), mat=dk, bevel=.003)
        star = [((.058 if i % 2 == 0 else .025) * math.sin(i * PI / 5), (.058 if i % 2 == 0 else .025) * math.cos(i * PI / 5)) for i in range(10)]; plate(star, .01, (.01, yy, 1.23), mat=mat_white(), bevel=.002)
        bolts([(x, s * .066, z) for x, z in ((-.17, .52), (.06, .53), (.065, .84), (-.17, .87), (-.165, 1.055), (.065, 1.08), (.062, 1.3), (-.165, 1.435), (-.165, 1.51), (-.065, 1.51), (-.065, 1.84), (.065, 1.42), (.065, 1.8), (0, 1.86))], (0, s, 0), .0105, gun)
        bolts([(.14, s * .034, z) for z in (.6, .78, .95, 1.04, 1.22, 1.39, 1.5, 1.68, 1.84)], (0, s, 0), .011, dk)
    # thruster pack down the spine: four canted bells, housing, fuel line
    plate([(-.13, .56), (-.2, .6), (-.225, .68), (-.225, 1.68), (-.2, 1.76), (-.13, 1.8)], .1, mat=dk, bevel=.012)
    for i, z in enumerate((.74, .98, 1.22, 1.46)):
        a = Vector((-.2, 0, z)); d = Vector((-1, 0, -.42)).normalized(); rod(a - d * .02, a + d * .05, .05, .044, gun, .004, 18); q = d.to_track_quat('Z', 'Y').to_euler(); lathe([(.03, .02), (.04, .05), (.068, .135), (.072, .14), (.06, .135), (.034, .06), (.0, .055)], tuple(a), tuple(q), burnt, 18); lathe([(0, .066), (.041, .068), (.041, .06), (0, .058)], tuple(a), tuple(q), cy, 12)
        block((.07, .115, .028), (-.2, 0, z + .105), (0, .4, 0), hz if i % 2 else ol, .006)
    both(lambda s: cable([(-.15, s * .06, .5), (-.215, s * .066, .6), (-.212, s * .062, .9), (-.212, s * .062, 1.5), (-.17, s * .055, 1.78)], .011, burnt, 14))
    # guard: folded hydraulic crossbar with lit ends
    block((.3, .13, .1), (0, 0, .43), mat=ol, bevel=.018, taper=(.9, .8)); block((.5, .075, .055), (0, 0, .395), mat=dk, bevel=.012); [(block((.075, .1, .095), (s * .25, 0, .4), (0, s * -.25, 0), hz, .014), block((.02, .06, .05), (s * .293, 0, .41), (0, s * -.25, 0), cy, .003)) for s in (1, -1)]
    both(lambda s: [kit.piston((x * .06, s * .062, .4), (x * .13, s * .05, .53), .016, gun, stl) for x in (1, -1)])
    # grip and reactor pommel
    rod((0, 0, -.36), (0, 0, .4), .029, mat=gun, seg=18); [lathe([(.03, -.02), (.04, -.015), (.04, .015), (.03, .02)], (0, 0, -.25 + i * .049), mat=rub, seg=14) for i in range(11)]; lathe([(.03, -.02), (.052, -.016), (.052, .016), (.03, .02)], (0, 0, .33), mat=hz, seg=18); lathe([(.03, -.02), (.052, -.016), (.052, .016), (.03, .02)], (0, 0, -.295), mat=hz, seg=18)
    lathe([(0, -.07), (.045, -.07), (.066, -.045), (.066, .035), (.045, .06), (.02, .06)], (0, 0, -.38), mat=ol, seg=8, bevel=.005); lathe([(.0, -.008), (.069, -.008), (.069, .008), (0, .008)], (0, 0, -.385), mat=cy, seg=16); rod((0, 0, -.475), (0, 0, -.445), .034, mat=gun, seg=12, bevel=.004)
def mat_white(): return bpy.data.materials.get('stencil') or mat('stencil', '#f4ead2', 'paint', chip=.5, grime=.3)
main({'buster_a': (surf, {'hero': (-.5, -1, .18)}), 'buster_b': (cursed, {'hero': (-.42, -1, .16)}), 'buster_c': (mecha, {'hero': (-.6, -1, .2)})})
