"""Shovels. d is the one in the game: a plain garden shovel. a: giant toy sand shovel, b: army trench shovel, c: seashell on driftwood."""
from gear import *
PI = math.pi
# outline of the toy scoop, as a closed loop of (x, z)
_h = kit.spline([(.05, 0, .6), (.13, 0, .64), (.205, 0, .74), (.24, 0, .9), (.245, 0, 1.06), (.22, 0, 1.2), (.14, 0, 1.315), (0, 0, 1.36)], 60)[:, [0, 2]]; _loop = np.vstack([_h, (_h * [-1, 1])[::-1][1:]])
def inside(x, z, L=_loop):
    """Distance to the closed outline L, negative inside."""
    P = np.c_[x, z]; d = np.full(len(P), 9.); odd = np.zeros(len(P), bool)
    for a, b in zip(L, np.roll(L, -1, 0)):
        e = b - a; t = np.clip((P - a) @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * e, axis=1))
        if a[1] != b[1]: odd ^= ((a[1] > z) != (b[1] > z)) & (x < a[0] + (z - a[1]) / (b[1] - a[1]) * e[0])
    return np.where(odd, -d, d)
def scuffed(name, color, worn):
    """Beach plastic: shiny, with dull pale scratches."""
    m = mat(name, color, 'plastic', rough=.3); q = Mat(name + ' worn', lin(color), .3); q.p['Coat Weight'].default_value = .35; co, r = q.node('TexCoord'), None
    for rot, sc in (((0, .5, .2), (150, 150, 7)), ((0, -.75, 0), (110, 110, 5))):
        mp = q.node('Mapping'); mp.inputs['Rotation'].default_value = rot; mp.inputs['Scale'].default_value = sc; q.l.new(co.outputs['Object'], mp.inputs[0]); n = q.ramp(q.noise(1., 3, .5, .3, mp.outputs[0]), [(.66, 0.), (.72, 1.)]); r = n if r is None else q.math('MAXIMUM', r, n)
    f = q.math('MULTIPLY', r, q.ramp(q.noise(5, 4), [(.42, .12), (.62, .8)])); q.link(q.mix(f, lin(color), lin(worn)), 'Base Color'); q.link(q.math('ADD', .27, q.math('MULTIPLY', f, .4)), 'Roughness'); q.bump(f, -.15, .001)
    q.mat['game'] = m['game']; q.mat['glow'] = 0; return q.mat
def loop(path, w, t, mat, c=.3):
    """One closed bar along a path in the x-z plane, with its long edges cut off. w: width in the plane, t: thickness."""
    P = np.array(path, float); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[T[:, 1], -T[:, 0]]; k = min(w, t) * c; W, H = w / 2, t / 2; sec = [(-W, -H + k), (-W + k, -H), (W - k, -H), (W, -H + k), (W, H - k), (W - k, H), (-W + k, H), (-W, H - k)]
    bm = bmesh.new(); R = [[bm.verts.new((p[0] + n[0] * u, v, p[1] + n[1] * u)) for u, v in sec] for p, n in zip(P, N)]
    for a, b in zip(R, R[1:] + R[:1]): [bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i])) for i in range(8)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'loop', mat, smooth_angle=30)
def rounded(pts, r, n=7): # polygon with round corners
    P = [np.array(p, float) for p in pts]; o = []
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p; a, b = p + a / np.linalg.norm(a) * r, p + b / np.linalg.norm(b) * r
        for t in np.linspace(0, 1, n): o.append((1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b)
    return o
def toy():
    red, yel, wht, sand = scuffed('red', '#d9503c', '#eba792'), scuffed('yellow', '#f0b93f', '#fbe7b4'), mat('white', '#fff4dc', 'plastic'), mat('sand', '#c9a36a', 'cloth')
    # shaft: ends hidden inside both sockets, moulded seams and stop rings
    rod((0, 0, -.1), (0, 0, .6), .033, mat=yel, seg=28); [block((.012, .072, .42), (0, 0, .25), mat=yel, bevel=.004), block((.072, .012, .42), (0, 0, .25), mat=yel, bevel=.004)]
    [lathe([(.032, -.014), (.044, -.009), (.046, 0), (.044, .009), (.032, .014)], (0, 0, z), mat=yel, seg=28) for z in (.03, .25, .47)]
    for z, f in ((-.135, 1), (.6, -1)): place(lathe([(.03, -.03), (.05, -.026), (.054, -.01), (.054, .012), (.048, .018), (.047, .06), (.053, .064), (.053, .08), (.047, .086), (.034, .087)], mat=red, seg=32), (0, 0, z), (0 if f > 0 else PI, 0, 0))
    for z in (-.1, .565): [ball(.009, yel, (s * .049, 0, z), (.6, 1, 1), 12) for s in (1, -1)]
    # ring handle, moulded finger bumps on the far bar
    g = [(-.05, -.16), (.05, -.16), (.115, -.215), (.115, -.29), (.07, -.335), (-.07, -.335), (-.115, -.29), (-.115, -.215)]; c = np.array(rounded(g, .034)); cc = np.array([(x, 0, z) for x, z in c])
    def ring(Q):
        d = np.full(len(Q), 9.)
        for a, b in zip(cc, np.roll(cc, -1, 0)): e = b - a; t = np.clip((Q - a) @ e / (e @ e), 0, 1); d = np.minimum(d, np.linalg.norm((Q - a - t[:, None] * e) * [1, .92, 1], axis=1))
        return d - .029 - .004 * np.maximum(np.cos(Q[:, 0] * 160), 0) * (Q[:, 2] < -.3) * (np.abs(Q[:, 0]) < .07)
    sculpt(ring, (-.16, -.05, -.38), (.16, .05, -.12), 150, 'ring', red)
    # scoop: one moulded shell. Rolled rim, spine running in from the socket, two long ribs
    mid = lambda x, z: -.05 + .9 * x * x + .12 * (z - .7)
    def shell_(P, more=0):
        x, y, z = P.T; s = inside(x, z); m = y - mid(x, z); line = lambda px, a, b, w: np.clip(1 - np.hypot(np.abs(x) - px, np.maximum(np.maximum(a - z, z - b), 0)) / w, 0, 1); b = lambda v: v * v * (3 - 2 * v)
        t = .011 + .013 * b(line(.135, .8, 1.14, .024)) + .02 * b(line(0, .5, .8, .05)); return s, m, t
    def scoop(P):
        s, m, t = shell_(P); d = kit.smax(np.abs(m) - t, s, .012) * .9; return kit.smin(d, np.hypot(s, m) - .025, .022)
    sculpt(scoop, (-.29, -.1, .56), (.29, .13, 1.4), 330, 'scoop', red)
    star = [((.1 if i % 2 == 0 else .046) * math.sin(i * PI / 5), (.1 if i % 2 == 0 else .046) * math.cos(i * PI / 5)) for i in range(10)]
    for s in (-1, 1): plate(star, .026, (0, mid(0, 1.0) + s * .014 + .002, 1.0), (-.12, 0, 0), wht, .006)
    # damp sand left on the lip
    def stuck(P):
        s, m, t = shell_(P); x, y, z = P.T; n = kit.fbm(P, 14, 4); edge = 1.255 + .28 * x + .1 * n * 1.5 - z; return kit.smax(np.abs(m) - t - .009 - .012 * kit.fbm(P, 45, 3) - .02 * np.clip((z - 1.2) * 4, 0, 1), np.maximum(edge * .8, s + .012), .02)
    sculpt(stuck, (-.25, -.12, 1.1), (.25, .12, 1.37), 170, 'sand', sand)
    for i in range(26): x, z = .16 * math.sin(i * 7.3), 1.13 + .07 * math.sin(i * 3.1); ball(.004 + .003 * (i % 3) / 2, sand, (x, mid(x, z) - .013, z), seg=8)
def trench():
    od, stl, dk, tan, red = mat('olive', '#59643f', 'paint', chip=.6, grime=.5), mat('edge', '#c9d0d2', 'steel'), mat('dark', '#2d2f30', 'paint', chip=.5), mat('wrap', '#b3966a', 'cloth'), mat('tally', '#e6ddc6', 'paint', chip=.1, grime=.1)
    rod((0, 0, -.13), (0, 0, .66), .026, mat=od, seg=20)
    for i in range(9): lathe([(.026, -.016), (.036, 0), (.026, .016)], (0, 0, -.06 + i * .05), (.18 * (-1) ** i, 0, 0), tan, 20)
    # D handle: one bar all the way round, held by a bolted collar
    loop(rounded([(-.035, -.15), (.035, -.15), (.105, -.215), (.105, -.29), (-.105, -.29), (-.105, -.215)], .026), .034, .042, dk); lathe([(.027, .052), (.036, .046), (.04, .03), (.04, -.004), (.046, -.012), (.046, -.036), (.038, -.044)], (0, 0, -.135), mat=dk, seg=28); lathe([(.0405, -.006), (.0425, 0), (.0405, .006)], (0, 0, -.11), mat=stl, seg=28)
    rod((-.07, 0, -.29), (.07, 0, -.29), .0265, mat=tan, seg=20, bevel=.004); [bolts([(0, s * .047, -.158)], (0, s, 0), .01, stl) for s in (1, -1)]
    lathe([(.03, 0), (.055, .01), (.055, .08), (.035, .1)], (0, 0, .62), mat=dk, seg=6); block((.15, .07, .06), (0, 0, .72), mat=dk, bevel=.012)
    L = [(-.05, .7), (-.19, .78), (-.2, 1.02), (0, 1.3), (.2, 1.02), (.19, .78), (.05, .7)]; plate(L, .022, mat=od, bevel=.005)
    E = [(-.2, .8), (-.235, .82), (-.238, 1.03), (0, 1.365), (.238, 1.03), (.235, .82), (.2, .8), (.19, 1.02), (0, 1.275), (-.19, 1.02)]; plate(E, .013, mat=stl, bevel=.004)
    for i in range(6): z = .83 + i * .035; plate([(.225, z), (.268, z + .012), (.225, z + .03)], .012, mat=stl, bevel=.002)
    block((.03, .035, .42), (0, 0, .9), mat=od, bevel=.012, taper=(.4, .4))
    for y in (-.014, .014):
        for i in range(4): block((.012, .006, .09), (-.125 + i * .026, y, .87), mat=tally_(tan, red), bevel=0)
        block((.012, .006, .14), (-.086, y * 1.27, .87), (0, 1.0, 0), red, 0)
    bolts([(-.05, -.036, .72), (.05, -.036, .72)], r=.013, mat=stl); bolts([(-.05, .036, .72), (.05, .036, .72)], (0, 1, 0), .013, stl)
tally_ = lambda a, b: b
def shell():
    wood, rope, pearl, rib, coral = mat('drift', '#8d7a63', 'wood'), mat('rope', '#d9c596', 'cloth'), mat('pearl', '#ffd9c2', 'bone', rough=.3), mat('rib', '#e0836a', 'bone', rough=.35), mat('coral', '#5fb8a6', 'bone')
    P = [(-.02, .01, -.3), (.025, -.01, -.05), (-.015, 0, .2), (.02, .01, .45), (0, .02, .72), (0, .03, .86)]
    def st(Q): d, u = kit.limb(Q, P, [.03, .036, .03, .034, .042, .03], 20); return d - .005 * kit.fbm(Q * [1, 1, .15], 40, 3)
    sculpt(st, (-.12, -.12, -.36), (.12, .12, .92), 260, 'stick', wood)
    for i in range(10): lathe([(.036, -.011), (.053, 0), (.036, .011)], (0, .02, .6 + i * .021), (.12, .1 * (-1) ** i, 0), rope, 18)
    for i in range(8): lathe([(.03, -.012), (.045, 0), (.03, .012)], (.008 - .002 * i, 0, -.02 + i * .024), (.1 * (-1) ** i, 0, 0), rope, 18)
    cable([(.04, .02, .62), (.14, -.03, .52), (.12, -.02, .38), (.17, 0, .3)], .011, rope); place(ball(.03, coral), (.17, 0, .28))
    # scallop fan: 11 ribs from the hinge
    n = 11
    for i in range(n):
        a = (i - 5) * .2; R = .66 - .05 * (a / 1.0) ** 2; pts = [(math.sin(a) * r, -.17 * math.sin(PI * min(1, r / R)) ** 1.0 * .8 + .03, .72 + math.cos(a) * r) for r in np.linspace(.05, R, 9)]
        def rib_(Q, pts=pts): return kit.limb(Q, pts, [.018, .05, .066, .07], 12)[0]
        lo, hi = np.min(pts, 0) - .09, np.max(pts, 0) + .09; sculpt(rib_, lo, hi, 60, 'rib', pearl if i % 2 else rib)
    [hull([(s * .02, -.02, .72), (s * .17, -.01, .74), (s * .15, 0, .82), (s * .02, 0, .84), (s * .02, .05, .73), (s * .16, .04, .76)], rib, .01) for s in (1, -1)]
def plain():
    """Everyday round-point shovel: ash handle, steel socket, dished blade with rolled steps."""
    ash, stl, edge, dark = mat('ash', '#c79a5e', 'wood', game='#c4935a'), mat('steel', '#9aa3a7', 'steel', game='#8c979c', rough=.45, grime=.35), mat('worn', '#dfe4e5', 'steel', game='#dfe5e5', rough=.22), mat('socket', '#5d666b', 'steel', game='#566065', rough=.5, grime=.4)
    lathe([(0, 0), (.014, .002), (.021, .012), (.0225, .05), (.0215, .3), (.0205, .7), (.021, 1.0)], mat=ash, seg=20)
    lathe([(.0215, .8), (.0265, .803), (.027, .9), (.031, 1.0), (.03, 1.04), (.02, 1.07)], mat=dark, seg=20); rod((0, -.032, .86), (0, .032, .86), .007, mat=edge, seg=8)
    # the blade: zs and ws give its half width at each height
    q = kit.spline([(.13, 0, 1.0), (.144, 0, 1.03), (.148, 0, 1.14), (.139, 0, 1.25), (.108, 0, 1.345), (.06, 0, 1.415), (.016, 0, 1.45)], 60); zs, ws = q[:, 2], q[:, 0]; U, V = 16, 18
    def at(u, v): # u: -1 to 1 across, v: 0 to 1 along. Dished sideways, curled at the point, with a ridge down the middle
        z = 1.0 + .45 * v; w = float(np.interp(z, zs, ws)); x = u * w; return x, -1.5 * x * x + .05 * math.sin(v * PI * .75) - .03 - .022 * (1 - v) * math.exp(-(x / .028) ** 2), z + .012 * v * (1 - u * u)
    bm = bmesh.new(); g = [[bm.verts.new(at(2 * i / U - 1, j / V)) for i in range(U + 1)] for j in range(V + 1)]; F = [bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])) for j in range(V) for i in range(U)]
    for f in F: c = f.calc_center_median(); f.material_index = int(c.z > 1.18 and (abs(c.x) > np.interp(c.z, zs, ws) * (1 - 2 / U) or c.z > 1.43))
    o = kit._obj(bm, 'blade', stl, smooth_angle=60); o.data.materials.append(edge); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .008; m.offset = 0
    [cable([(s * .024, at(.17, 0)[1] - .004, 1.002), (s * .08, at(.6, 0)[1] - .006, 1.002), (s * .128, at(.97, 0)[1] - .004, 1.004)], .0085, stl, 10) for s in (1, -1)]
main({'shovel_d': (plain, {}), 'shovel_a': (toy, {}), 'shovel_b': (trench, {}), 'shovel_c': (shell, {})})
