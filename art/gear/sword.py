"""Ninja swords. a: katana with a sea turtle guard, b: neon blade built like the mecha, c: a real swordfish held by the tail."""
from gear import *
PI, S, C = math.pi, math.sin, math.cos
def loft(rings, mats, pick, closed=True, sharp=30, name='loft'):
    """Skin over rings of points, bottom to top, ends closed. pick(i, j) gives the material number of the face after ring i, point j."""
    bm = bmesh.new(); R = [[bm.verts.new(tuple(p)) for p in r] for r in rings]; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n if closed else n - 1): k = (j + 1) % n; bm.faces.new((R[i][j], R[i][k], R[i+1][k], R[i+1][j])).material_index = pick(i, j)
    if closed: bm.faces.new(R[0][::-1]).material_index = pick(0, 0); bm.faces.new(R[-1]).material_index = pick(len(R) - 2, 0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, name, None, smooth_angle=sharp); [o.data.materials.append(m) for m in mats]; return o
def ribbon(path, side, out, w, t, mat): # flat band: path points, direction across, direction outward
    return loft([[p + s * w / 2 + o * t, p + s * w / 2, p - s * w / 2, p - s * w / 2 + o * t] for p, s, o in zip(path, side, out)], [mat], lambda i, j: 0)

# ------------------------------------------------------------------ a
def katana():
    body, edge, line = mat('blade body', '#7fa3ba', 'steel', game='#4f7590', rough=.42, grime=.1), mat('blade edge', '#f3faff', 'steel', rough=.5, grime=.05), mat('temper line', '#ffffff', 'bone', rough=.5)
    gold, dkg, navy, coral, silk = mat('gold', '#f0b645', 'brass', rough=.4), mat('old gold', '#8a5f22', 'brass'), mat('wrap', '#1c2742', 'cloth'), mat('ray skin', '#ee6f58', 'bone', rough=.45), mat('silk', '#ee6f58', 'cloth')
    # blade: dark body, wavy line, bright edge; bends back from the edge
    z0, L, n = .43, 1.17, 72; rings = []
    for i in range(n + 1):
        u = i / n; z = z0 + L * u; cx = -.2 * u ** 1.9; tn = Vector((-.2 * 1.9 * u ** .9 / L, 0, 1)).normalized(); X = Vector((tn.z, 0, -tn.x)); w = .125 - .025 * u; tip = max(0, (u - .87) / .13); xe = w / 2 - w * .97 * tip ** 1.7; xs = -w / 2; k = 1 - .75 * tip ** 1.5
        wave = .5 + .11 * S(u * 47) + .05 * S(u * 113 + 1) ; xh = xs + (xe - xs) * wave; xr = min(xs + (xe - xs) * .34, xh - .004 * k); g = max(0, min(1, (u - .03) * 30, (.8 - u) * 30)); t = .0185 * k
        half = [(xs, t * .62), (xs + (xr - xs) * .22, t * .74), (xs + (xr - xs) * .36, t * .78 - .006 * g), (xs + (xr - xs) * .76, t * .9 - .006 * g), (xs + (xr - xs) * .9, t * .97), (xr, t)]
        yh = t * (1 - .86 * (xh - xr) / max(1e-5, xe - xr)); half += [(xh, yh), (min(xe, xh + .006 * k), yh * .96 if xh + .006 * k < xe else 0)]; P = half + [(xe, .0004)] + [(a, -b) for a, b in half[::-1]]
        rings.append([Vector((cx, y, z)) + X * x for x, y in P])
    m = len(rings[0]); loft(rings, [body, line, edge], lambda i, j: 1 if j in (6, m - 8) else 2 if j in (7, 8, m - 9) else 0, sharp=9, name='blade')
    # collar
    loft([[(x * s, y * s, z) for x, y in ((-.066, .02), (-.03, .026), (.03, .02), (.07, .004), (.07, -.004), (.03, -.02), (-.03, -.026), (-.066, -.02))] for z, s in ((.42, 1.06), (.485, 1.03), (.497, .97))], [gold], lambda i, j: 0, sharp=25)
    # guard: a turtle seen from the blade side, head under the cutting edge
    gz = .405; lathe_ = lambda pr, m, s: place(lathe(pr, mat=m, seg=32), (0, 0, gz), (0, 0, 0), s)
    lathe_([(0, -.024), (.09, -.022), (.112, -.012), (.12, 0), (.112, .012), (.09, .026), (.05, .034), (0, .036)], gold, (1.08, .98, 1)); lathe_([(.113, -.006), (.128, -.004), (.128, .006), (.113, .008)], dkg, (1.08, .98, 1))
    for s in (1, -1): # shell plates on both faces
        for i in range(6): a = i * PI / 3 + PI / 6; r = .074; place(lathe([(.031, -.006), (.031, .002), (.025, .006), (0, .007)], mat=dkg, seg=6), (C(a) * r * 1.08, S(a) * r, gz + (.0285 if s > 0 else -.0225)), (0 if s > 0 else PI, .2 if s > 0 else -.04, a))
    def flipper(P, W, t=.012): # tapered paddle along P
        Q = kit.spline(P, 14); r = []
        for i, p in enumerate(Q):
            u = i / 14; d = Q[min(i + 1, 14)] - Q[max(i - 1, 0)]; d = d / np.linalg.norm(d); sd = np.cross(d, (0, 0, 1)); sd /= np.linalg.norm(sd); up = np.cross(sd, d); w = np.interp(u, [0, .35, .75, 1], W); q = t * (1 - .55 * u); r.append([p + sd * w, p + sd * w * .6 + up * q, p - sd * w * .6 + up * q, p - sd * w, p - sd * w * .6 - up * q, p + sd * w * .6 - up * q])
        loft(r, [gold], lambda i, j: 0, sharp=40)
    for s in (1, -1):
        flipper([(.07, s * .085, gz), (.115, s * .15, gz + .012), (.09, s * .21, gz + .035), (.015, s * .25, gz + .075)], [.034, .04, .032, .006]); flipper([(-.085, s * .07, gz), (-.13, s * .105, gz + .006), (-.175, s * .115, gz + .02)], [.026, .032, .026, .008])
    ball(.042, gold, (.168, 0, gz + .008), (1.15, .85, .72), 24); ball(.024, gold, (.203, 0, gz + .001), (1, .9, .75), 16); [ball(.009, navy, (.186, s * .028, gz + .018), seg=10) for s in (1, -1)]; hull([(-.12, .018, gz - .01), (-.12, -.018, gz - .01), (-.12, 0, gz + .012), (-.17, 0, gz)], gold, .003)
    # handle: coral ray skin under a dark crossed wrap that leaves diamonds open
    rx, ry = .036, .03; h0, h1 = -.13, .378; e = lambda a, r=0: ((rx + r) * C(a), (ry + r) * S(a)); loft([[(*e(j * PI / 10, b), z) for j in range(20)] for z, b in ((h0, 0), (.12, -.003), (h1, 0))], [coral], lambda i, j: 0)
    p, N = .088, 14; turns = (h1 - h0 - .035) / p
    for s in (1, -1):
        for lift, w in ((.0045 + .003 * (s > 0), .047),):
            A = np.linspace(0, turns * 2 * PI, int(turns * N) + 1); path = [Vector((*e(s * a + PI / 2, .002 + (.0035 if (int(a / PI) % 2 == 0) == (s > 0) else 0) * S(a) ** 2), h0 + .018 + p * a / (2 * PI))) for a in A]
            tang = [Vector((-S(s * a + PI / 2) * rx * s, C(s * a + PI / 2) * ry * s, p / (2 * PI))).normalized() for a in A]; out = [Vector((C(s * a + PI / 2) / rx, S(s * a + PI / 2) / ry, 0)).normalized() for a in A]; side = [o.cross(t).normalized() for o, t in zip(out, tang)]; ribbon(path, side, out, .03, .007, navy)
    for z, q, m in ((h1 - .012, .009, gold), (h1 + .002, .012, dkg), (h0 + .006, .009, gold)): place(lathe([(1, -.011), (1.16, -.007), (1.16, .007), (1, .011)], mat=m, seg=28), (0, 0, z), (0, 0, 0), (rx + q * .6, ry + q * .6, 1))
    place(lathe([(.99, .02), (1.18, .01), (1.2, -.02), (1.0, -.045), (.5, -.056), (0, -.058)], mat=gold, seg=28), (0, 0, h0 - .012), (0, 0, 0), (rx, ry, 1))
    # tassel
    z = h0 - .068; cable([(0, 0, z + .012), (.018, -.004, z - .02), (0, 0, z - .062), (-.018, .004, z - .02), (0, 0, z + .012)], .0065, silk, 20); ball(.024, silk, (0, 0, z - .075), (1, 1, .9), 16); lathe([(.017, 0), (.026, -.006), (.026, -.022), (.018, -.028)], (0, 0, z - .092), mat=gold, seg=16)
    loft([[(r * C(j * PI / 9) * (1 + .09 * (-1) ** j), r * S(j * PI / 9) * (1 + .09 * (-1) ** j), q) for j in range(18)] for q, r in ((z - .11, .02), (z - .15, .033), (z - .25, .042), (z - .275, .04))], [silk], lambda i, j: 0, sharp=20)

# ------------------------------------------------------------------ b
def neon():
    olive, tan, core, steel_, blk, cyan, red, rub, rust = mat('olive', '#707b40', 'paint', chip=.62, grime=.45, scale=4, edge=.006), mat('tan', '#cf9d55', 'paint', chip=.5, grime=.4, scale=4, edge=.006), mat('core', '#2a3239', 'paint', chip=.35, grime=.2, edge=.004), mat('steel', '#a9b1b3', 'steel'), mat('black', '#17191c', 'rubber'), mat('cyan', '#00c4e6', 'glow', game='#19d8ee', strength=1.15), mat('red', '#ff2a1a', 'glow', strength=1.5), mat('grip', '#23262a', 'rubber'), mat('rust', '#8c4a26', 'paint', chip=.7, grime=.7, scale=5)
    # blade: thick dark spine, glowing wedge edge, slanted tip
    z0, zt, zs = .46, 1.62, 1.44; xs, xm, xe = -.075, .05, .1; t = .024
    def sec(z): f = max(0, (z - zs) / (zt - zs)); e = xe + (xs + .004 - xe) * f; m = min(xm, e - .05 * (1 - .2 * f)) if f else xm; return max(xs + .001, m), e
    zz = [z0, .5, zs - .001] + list(np.linspace(zs, zt, 8)); R = []
    for z in zz: m, e = sec(z); m0 = m - .008 * (m > xs + .01); R.append([(xs, t * .8, z), (xs + .008 if m0 > xs + .01 else xs, t, z), (m0, t, z), (m, t * .55, z), (e, 0, z), (m, -t * .55, z), (m0, -t, z), (xs + .008 if m0 > xs + .01 else xs, -t, z), (xs, -t * .8, z)])
    loft(R, [core, cyan], lambda i, j: 1 if j in (3, 4) else 0, sharp=25, name='blade')
    # olive armour riding on the blade, one skin each side, with steps and panel gaps
    for s in (-1, 1):
        y = s * (t + .008); plate([(-.092, .47), (.036, .47), (.036, .66), (.012, .7), (.012, .8), (-.092, .8)], .02, (0, y, 0), mat=olive, bevel=.005); plate([(-.092, .812), (.012, .812), (.028, .84), (.028, .985), (-.03, 1.045), (-.092, 1.045)], .02, (0, y, 0), mat=olive, bevel=.005)
        plate([(-.092, 1.3), (-.02, 1.3), (.005, 1.335), (.005, 1.4), (-.05, 1.47), (-.092, 1.47)], .02, (0, y, 0), mat=olive, bevel=.005)
        plate([(-.08, .86), (.016, .92), (.016, .955), (-.08, .895)], .006, (0, s * (t + .02), 0), mat=tan, bevel=.001); plate([(-.08, .915), (.0, .965), (-.02, .985), (-.08, .95)], .006, (0, s * (t + .02), 0), mat=tan, bevel=.001)
        bolts([(-.075, s * (t + .0165), z) for z in (.49, .78, .835, 1.025, 1.32, 1.45)] + [(.018, s * (t + .0165), .49), (.018, s * (t + .0165), .645)], (0, s, 0), .0085, steel_)
        block((.05, .006, .012), (-.04, s * (t + .019), .72), mat=blk, bevel=0); block((.05, .006, .012), (-.04, s * (t + .019), .745), mat=blk, bevel=0); block((.05, .006, .012), (-.04, s * (t + .019), .695), mat=blk, bevel=0)
        # window onto the cells: rust frame, three cells across
        [rod((-.066, s * (t + .008), z), (.022, s * (t + .008), z), .021, mat=cyan, seg=14) for z in (1.085, 1.145, 1.205, 1.262)]
        for x in (-.075, .026): block((.018, .036, .24), (x, s * (t + .012), 1.173), mat=rust, bevel=.004)
        [block((.1, .012, .009), (-.024, s * (t + .029), z), mat=steel_, bevel=.002) for z in (1.115, 1.175, 1.234)]
        block((.018, .008, .115), (.018, s * (t + .021), .57), mat=cyan, bevel=.002) # charge bar
        [block((.024, .012, .006), (.018, s * (t + .021), z), mat=blk, bevel=0) for z in (.545, .572, .6)]
        plate([(-.066, .56), (-.03, .54), (-.0, .56), (-.012, .625), (-.054, .625)], .008, (0, s * (t + .02), 0), mat=tan, bevel=.002) # park badge
    for y in (-.16, .16): # light the edge throws on the rest
        for z in (.62, .95, 1.3): kit.light('POINT', (.17, y, z), 1.6, (.05, .75, 1), .03).visible_camera = False
    # spine rail and cables
    block((.03, .05, .3), (-.098, 0, .6), mat=rust, bevel=.007); block((.034, .058, .05), (-.1, 0, .77), mat=steel_, bevel=.006); block((.036, .058, .05), (-.1, 0, 1.35), mat=steel_, bevel=.006)
    for y, m, r, b in ((-.017, blk, .0105, .055), (.017, blk, .0105, .07), (0, mat('wire', '#d4482f', 'rubber'), .009, .095)): cable([(-.105, y, .775), (-.112 - b * .55, y * 1.3, .88), (-.105 - b * .75, y * 1.5, 1.06), (-.112 - b * .55, y * 1.3, 1.24), (-.105, y, 1.345)], r, m, 26)
    for z, x in ((.9, -.143), (1.21, -.146)): block((.075, .056, .022), (x, 0, z), mat=steel_, bevel=.005)
    # guard: olive box with a slab each way, red lamp
    hull([(x, y, .372) for x in (-.085, .1) for y in (-.045, .045)] + [(x, y, .43) for x in (-.13, .15) for y in (-.052, .052)] + [(x, y, .468) for x in (-.115, .13) for y in (-.042, .042)], olive, .007); hull([(.13, -.036, .39), (.13, .036, .39), (.13, -.036, .455), (.13, .036, .455), (.205, -.022, .47), (.205, .022, .47), (.215, -.022, .505), (.215, .022, .505)], tan, .006); hull([(-.11, -.036, .39), (-.11, .036, .39), (-.11, -.036, .455), (-.11, .036, .455), (-.18, -.022, .4), (-.18, .022, .4), (-.19, -.022, .365), (-.19, .022, .365)], tan, .006)
    for s in (1, -1): rod((.045, s * .046, .42), (.045, s * .062, .42), .024, mat=steel_, seg=18, bevel=.003); rod((.045, s * .06, .42), (.045, s * .067, .42), .0165, mat=red, seg=16); bolts([(-.055, s * .049, .42), (.1, s * .049, .425)], (0, s, 0), .012, steel_); block((.05, .006, .01), (-.015, s * .05, .42), mat=blk, bevel=0)
    # grip, hand guard, pommel
    rod((0, 0, -.12), (0, 0, .375), .029, mat=rub, seg=16); [lathe([(.029, -.012), (.0375, -.007), (.0375, .007), (.029, .012)], (0, 0, -.085 + i * .034), mat=rub, seg=14) for i in range(13)]; lathe([(.03, -.012), (.042, -.008), (.042, .008), (.03, .012)], (0, 0, .362), mat=tan, seg=16)
    hull([(x * .042, y * .042, -.115) for x in (-1, 1) for y in (-1, 1)] + [(x * .05, y * .046, -.15) for x in (-1, 1) for y in (-1, 1)] + [(x * .034, y * .034, -.19) for x in (-1, 1) for y in (-1, 1)], olive, .006); rod((0, -.05, -.152), (0, .05, -.152), .015, mat=red, seg=12)
    B = [(.115, .4), (.145, .33), (.148, .06), (.12, -.08), (.045, -.135), (.045, -.165), (.135, -.105), (.172, .05), (.17, .34), (.145, .42)]; plate(B, .03, mat=olive, bevel=.006); plate([(.145, .1), (.176, .1), (.176, .26), (.145, .26)], .036, mat=tan, bevel=.004)

# ------------------------------------------------------------------ c
def fish():
    def skin(name, flat): # one shaded fish, three flat colours in the browser
        q = Mat(name, lin('#2f6ea8'), .2); q.p['Coat Weight'].default_value = .7; q.p['Metallic'].default_value = .35; g = q.node('TexCoord'); sep = q.node('SeparateXYZ'); q.l.new(g.outputs['Object'], sep.inputs[0]); u = q.attr('up'); w = q.math('ADD', u, q.math('MULTIPLY', q.math('SUBTRACT', q.noise(16, 4), .5), .16))
        r = q.node('ValToRGB'); e = r.color_ramp.elements; [e.new(.5) for _ in range(4)]
        for i, (p, c) in enumerate([(.0, '#ffffff'), (.36, '#e3edf2'), (.47, '#8fd0dc'), (.56, '#2f86c6'), (.7, '#174a86'), (1., '#0b2550')]): e[i].position = p; e[i].color = (*lin(c), 1)
        q.l.new(w, r.inputs[0]); q.link(r.outputs[0], 'Base Color'); v = q.node('TexVoronoi'); mp = q.node('Mapping'); mp.inputs['Scale'].default_value = (75, 75, 48); q.l.new(g.outputs['Object'], mp.inputs[0]); q.l.new(mp.outputs[0], v.inputs['Vector']); q.bump(v.outputs[0], .12, .002); q.mat['game'] = flat; q.mat['glow'] = 0; return q.mat
    back, side, belly = skin('back', '#1d4f8c'), skin('side', '#4fa9d6'), skin('belly', '#f1f6f7')
    sail, ray, eye, iris, ink, pink, band, beak = mat('sail', '#3d5fd0', 'plastic', rough=.32), mat('rays', '#152c60', 'plastic'), mat('eye', '#ffffff', 'plastic', rough=.12), mat('iris', '#f2b63c', 'plastic', rough=.12), mat('ink', '#10131c', 'plastic', rough=.08), mat('mouth', '#e8705c', 'plastic'), mat('bandana', '#e8604a', 'cloth'), mat('bill', '#39506b', 'bone', rough=.25)
    # body: rings from tail to brow. x is up the fish's back when negative
    Z = [-.17, -.13, 0, .2, .33, .42, .52, .64, .76, .88, .98, 1.06, 1.12, 1.17]; X = [.024, .03, .031, .034, .05, .083, .118, .146, .154, .146, .122, .09, .062, .04]; Y = [.018, .024, .027, .03, .04, .06, .08, .098, .104, .1, .088, .07, .052, .034]; O = [0, 0, 0, 0, .004, .008, .012, .014, .012, .006, -.002, -.01, -.016, -.018]
    q = kit.spline(np.c_[Z, X, Y, O], 52); n = 28; a = (np.arange(n) + .5) * 2 * PI / n; o = loft([[(ox + rx * C(t), ry * S(t), z) for t in a] for z, rx, ry, ox in q], [back, side, belly], lambda i, j: (lambda c: 0 if c < -.22 else 1 if c < .22 else 2)(C(a[j] + PI / n)), sharp=60, name='body')
    up = np.array([.5 - .5 * C(t) for _ in q for t in a]); A = o.data.attributes.new('up', 'FLOAT', 'POINT'); A.data.foreach_set('value', up[:len(o.data.vertices)].astype(np.float32))
    # bill
    loft([[(ox + rx * C(j * PI / 6), ry * S(j * PI / 6), z) for j in range(12)] for z, rx, ry, ox in ((1.1, .034, .04, -.03), (1.17, .031, .038, -.028), (1.3, .022, .031, -.025), (1.5, .015, .024, -.02), (1.68, .01, .016, -.014), (1.78, .002, .003, -.01))], [beak, belly], lambda i, j: 1 if j in (10, 11, 0, 1) else 0, sharp=50)
    # open mouth and short lower jaw
    ball(.036, ink, (.018, 0, 1.135), (1.0, .95, 1.25), 20); loft([[(ox + rx * C(j * PI / 6), ry * S(j * PI / 6), z) for j in range(12)] for z, rx, ry, ox in ((1.03, .03, .055, .055), (1.1, .024, .046, .056), (1.16, .017, .032, .058), (1.2, .011, .017, .058), (1.215, .002, .003, .056))], [belly], lambda i, j: 0, sharp=50); ball(.02, pink, (.036, 0, 1.145), (.7, 1, 1.6), 14)
    for s in (1, -1):
        c = Vector((-.03, s * .073, 1.015)); d = Vector((-.1, s, .22)).normalized(); rot = d.to_track_quat('Z', 'Y').to_euler(); lathe([(.05, -.02), (.062, -.004), (.06, .01), (.048, .016)], c, rot, back, 24); ball(.05, eye, c + d * .004, seg=24); place(lathe([(.031, 0), (.03, .006), (0, .009)], mat=iris, seg=20), c + d * .045 - Vector((0, 0, .0)), rot); place(lathe([(.021, 0), (.02, .006), (0, .009)], mat=ink, seg=16), c + d * .0505, rot); ball(.0075, eye, c + d * .057 + Vector((-.012, 0, .008)), seg=10)
        cable([(-.085, s * .092, .9), (-.02, s * .111, .868), (.05, s * .1, .875), (.095, s * .068, .905)], .006, ray, 14) # gill
        # side fin, a sickle swept to the tail
        F = [(0, 0), (.055, -.0), (.075, -.09), (.055, -.2), (.012, -.27), (.012, -.16)]; f = plate([(x, z) for x, z in F], .012, mat=sail, bevel=.004); f.matrix_world = Matrix.Translation((.03, s * .098, .84)) @ Euler((s * .3, 0, 0)).to_matrix().to_4x4() @ f.matrix_world
    # sail: spiky sheet with rays
    top = [(.44, .02), (.5, .13), (.56, .175), (.63, .235), (.7, .285), (.77, .315), (.84, .31), (.9, .25), (.945, .12)]; base = lambda z: -float(np.interp(z, Z, X)) + float(np.interp(z, Z, O)) + .02; tips = [(base(z) - h, z - .035) for z, h in top]; out = []
    for i, p in enumerate(tips):
        out.append(p)
        if i < len(tips) - 1: r = tips[i + 1]; b = base((top[i][0] + top[i+1][0]) / 2); mx, mz = (p[0] + r[0]) / 2, (p[1] + r[1]) / 2; out.append((mx + (b - mx) * .16, mz + .004))
    low = [(base(z), z) for z in np.linspace(.96, .43, 9)]; plate(out + low, .012, mat=sail, bevel=.003)
    for (z, h), p in zip(top, tips): rod((base(z) + .01, 0, z), (p[0] - .004, 0, p[1] - .001), .0095, .004, ray, seg=8)
    for s in (1, -1):
        for x, z, r in ((-.19, .6, .017), (-.235, .69, .019), (-.3, .735, .015), (-.21, .77, .021), (-.285, .81, .02), (-.2, .865, .018), (-.36, .79, .013)): rod((x, s * .003, z), (x, s * .0085, z), r, mat=side, seg=12)
    plate([(.1, .6), (.135, .52), (.2, .44), (.115, .455), (.062, .46)], .014, mat=ray, bevel=.004); plate([(-.05, .4), (-.075, .37), (-.1, .31), (-.06, .33), (-.035, .35)], .012, mat=ray, bevel=.003)
    # crescent tail
    cr = [(0, -.1), (.035, -.135), (.13, -.2), (.215, -.315), (.24, -.4), (.165, -.325), (.07, -.255), (0, -.235)]; plate(cr + [(-x, z) for x, z in cr[::-1][1:-1]], .02, mat=ray, bevel=.006); [cable([(s * .012, y, -.15), (s * .08, y, -.205), (s * .165, y, -.29)], .005, side, 10) for s in (1, -1) for y in (-.011, .011)]
    # ranger's neckerchief as the grip
    [place(lathe([(.94, -.019), (1.14, -.006), (1.16, .006), (.96, .02)], mat=band, seg=18), (0, 0, -.045 + i * .031), (.16 * (-1) ** i, .1, 0), (.0365, .033, 1)) for i in range(12)]
    ball(.026, band, (.0, -.042, .3), (1, .8, 1), 14); [plate([(0, 0), (.03 * s, -.03), (.075 * s, -.13), (.03 * s, -.115), (.008 * s, -.13)], .01, (0, -.055, .3), (-.16, 0, 0), band, .003) for s in (1, -1)]
main({'sword_a': (katana, {'hero': (-.42, -1, .5), 'roll': -34}), 'sword_b': (neon, {'roll': -32}), 'sword_c': (fish, {})})
