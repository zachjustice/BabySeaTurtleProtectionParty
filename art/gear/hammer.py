"""Two-handed hammers. a: carnival high-striker mallet, b: ship's anchor maul, c: propane rocket hammer."""
from gear import *
PI = math.pi; X = (0, PI / 2, 0)  # turns a lathe's axis from z to +x
def stave(profile, a0, a1, z, mat, n=4, inner=.03, bevel=.006):
    """One barrel stave: [(x, radius)...] swept from angle a0 to a1 round the x axis at height z."""
    bm = bmesh.new(); A = np.linspace(a0, a1, n + 1); ring = lambda k: [[bm.verts.new((x, (r - k) * math.sin(a), z + (r - k) * math.cos(a))) for x, r in profile] for a in A]; O, I = ring(0), ring(inner); m = len(profile)
    for i in range(n):
        for j in range(m - 1): bm.faces.new((O[i][j], O[i+1][j], O[i+1][j+1], O[i][j+1])); bm.faces.new((I[i][j], I[i][j+1], I[i+1][j+1], I[i+1][j]))
        for j in (0, m - 1): bm.faces.new((O[i][j], O[i+1][j], I[i+1][j], I[i][j]))
    for i in (0, n):
        for j in range(m - 1): bm.faces.new((O[i][j], O[i][j+1], I[i][j+1], I[i][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'stave', mat, bevel, 2, 25)
star = lambda R, k=.45: [((R if i % 2 == 0 else R * k) * math.sin(i * PI / 5), (R if i % 2 == 0 else R * k) * math.cos(i * PI / 5)) for i in range(10)]
wrap = lambda z0, z1, r, m, step=.03, t=.18, seg=20: [lathe([(r - .006, -step * .55), (r + .009, -step * .25), (r + .009, step * .25), (r - .006, step * .55)], (0, 0, z), (t * (-1) ** i * 0 + t, 0, 0), m, seg) for i, z in enumerate(np.arange(z0, z1, step))]

def carnival():
    red, cream, brass = mat('red', '#cf3f35', 'paint', chip=.3, grime=.3), mat('cream', '#fff1d2', 'paint', chip=.3, grime=.3), mat('brass', '#eeb041', 'brass'); navy, lea, bulb, wood = mat('navy', '#23407a', 'paint', chip=.3, grime=.3), mat('leather', '#7c3a22', 'leather'), mat('bulb', '#ffe9a0', 'glow', strength=5.), mat('wood', '#c98d4f', 'wood'); dk = mat('iron', '#33302f', 'steel')
    Z, L = 1.0, .38; rad = lambda x: .285 - .075 * (x / L) ** 2
    prof = [(x, rad(x)) for x in np.linspace(-L, L, 9)]; n = 14
    for i in range(n): stave(prof, 2 * PI * (i + .02) / n, 2 * PI * (i + .98) / n, Z, red if i % 2 else cream)
    rod((-L + .02, 0, Z), (L - .02, 0, Z), .2, mat=dk, seg=28)
    for s in (1, -1):
        # end cap: plank disc, target ring, star, and a brass hoop with bulbs
        rod((s * (L - .05), 0, Z), (s * (L - .008), 0, Z), .186, mat=wood, bevel=.004, seg=36)
        lathe([(.105, 0), (.145, 0), (.145, .014), (.105, .014)], (s * (L - .01), 0, Z), (0, s * PI / 2, 0), red, 36, .003)
        plate(star(.108), .034, (s * (L + .0), 0, Z), (0, 0, PI / 2), brass, .006)
        for x, w in ((L - .025, .062), (L * .5, .05)): r0, r1 = rad(x - w / 2), rad(x + w / 2); lathe([(r0 - .012, -w / 2), (r0 + .013, -w / 2), (r1 + .013, w / 2), (r1 - .012, w / 2)], (s * x, 0, Z), (0, s * PI / 2, 0), brass, 42, .004)
        for i in range(10):
            a = 2 * PI * (i + .5) / 10; r = rad(L - .025) + .012; lathe([(0, .036), (.014, .032), (.021, .018), (.015, 0)], (s * (L - .025), r * math.sin(a), Z + r * math.cos(a)), (-a, 0, 0), bulb, 16)
            r = rad(L * .5) + .012; lathe([(0, .011), (.009, .007), (.012, 0)], (s * L * .5, r * math.sin(a), Z + r * math.cos(a)), (-a, 0, 0), dk, 6)
    # shaft: barber pole through the head, brass bell on top like the one you ring
    rod((0, 0, -.16), (0, 0, 1.24), .032, mat=navy, seg=20)
    cable([(.0305 * math.cos(a), .0305 * math.sin(a), .4 + .3 * a / (2 * PI) * .42) for a in np.linspace(0, 5.6 * PI, 34)], .0085, cream, 90)
    lathe([(.03, 0), (.085, .0), (.085, .025), (.045, .05), (.045, .075), (.03, .08)], (0, 0, 1.262), mat=brass, seg=28, bevel=.003)
    lathe([(.0, .175), (.03, .17), (.075, .145), (.092, .1), (.1, .05), (.125, .02), (.125, 0), (.0, 0)], (0, 0, 1.345), mat=brass, seg=32); ball(.024, red, (0, 0, 1.53), seg=16)
    lathe([(.032, 0), (.075, .02), (.085, .05), (.06, .085), (.032, .09)], (0, 0, .635), mat=brass, seg=28)
    wrap(-.1, .36, .034, lea); [lathe([(.03, -.014), (.048, -.01), (.048, .01), (.03, .014)], (0, 0, z), mat=brass, seg=24) for z in (-.125, .375)]
    lathe([(.0, -.075), (.03, -.07), (.056, -.04), (.056, -.01), (.03, .02)], (0, 0, -.16), mat=brass, seg=24); plate(star(.036), .13, (0, 0, -.2), mat=red, bevel=.004)
    # prize ribbons
    for s, m, l in ((1, red, .3), (-1, cream, .25), (.25, navy, .34)):
        P = [(s * .03, -.036, .62), (s * .1, -.07, .62 - l * .3), (s * .09, -.05, .62 - l * .65), (s * .15, -.075, .62 - l)]; q = kit.spline(P, 8); bm = bmesh.new(); v = [[bm.verts.new((p[0] + k * .026, p[1] + d, p[2] - (0.02 if (i == 8 and k) else 0))) for k in (-1, 0, 1) for d in (-.003, .003)] for i, p in enumerate(q)]
        for i in range(8): a, b = v[i], v[i+1]; [bm.faces.new(f) for f in ((a[0], a[2], b[2], b[0]), (a[2], a[4], b[4], b[2]), (a[1], b[1], b[3], a[3]), (a[3], b[3], b[5], a[5]), (a[0], b[0], b[1], a[1]), (a[4], a[5], b[5], b[4]))]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'ribbon', m)
    place(ball(.03, brass, seg=14), (0, -.045, .615), scale=(1.5, .7, 1))

def anchor():
    LITE = sys._getframe(1).f_locals.get('v') == 'game'  # gear.shoot is building the browser mesh: small parts start simple, or thinning tears them up
    q = Mat('ironrust', lin('#2c4048'), .55, .55); n = q.noise(7, 10, .7); c = q.mix(q.ramp(n, [(.56, 0.), (.7, 1.)]), lin('#44626d'), lin('#a8552c')); q.link(q.mix(q.ramp(q.ao(.12), [(.4, 1.), (.95, 0.)]), c, lin('#1d2a2b')), 'Base Color'); q.bump(q.noise(24, 9, .7), .5, .008); iron = q.mat; iron['game'], iron['glow'] = '#34505b', 0
    rust, worn, rope, shell, coral, hole = mat('rust', '#b2532c', 'bone', rough=.8), mat('worn', '#9fb0b3', 'steel', grime=.6), mat('rope', '#e2cd98', 'cloth'), mat('shell', '#f6efe0', 'bone', rough=.7), mat('star', '#f0763c', 'bone', rough=.7), mat('hole', '#3a3431', 'rubber')
    A = [(0, 0, 1.2), (.24, 0, 1.15), (.42, 0, .99), (.5, 0, .77)]
    def f(P):
        Q = kit.mirror(P); d = kit.smin(kit.cap(Q, (0, 0, .44), (0, 0, 1.15), .042, .066), kit.limb(Q, A, [.105, .09, .072, .05], 14)[0], .1)
        # faceted feel: squeeze the arms flat front and back, pits, dents
        d = kit.smax(d, np.abs(Q[:, 1]) - .078, .03); return d + .006 * kit.fbm(P, 16, 4) + .012 * kit.smooth(.25, .5, kit.noise(P, 9, 5))
    body = sculpt(f, (-.62, -.14, .25), (.62, .14, 1.36), 230, 'anchor', iron)
    if LITE: d = body.modifiers.new('d', 'DECIMATE'); d.ratio = 500 / len(body.data.polygons)
    # maul block bolted over the crown
    block((.44, .36, .26), (0, 0, 1.25), mat=iron, bevel=.035); [block((.46, .38, .055), (0, 0, z), mat=rust, bevel=.012) for z in (1.165,)]; block((.4, .32, .06), (0, 0, 1.39), mat=worn, bevel=.018)
    for y, s in ((-.18, -1), (.18, 1)): [LITE and o.modifiers.clear() for o in bolts([(x, y, 1.27) for x in (-.16, .16)], (0, s, 0), .032, worn)]
    for s in (1, -1):
        # flukes: broad arrowheads with a worn edge, plus a raised spine on each face
        for m, k, th in ((worn, 1.0, .05), (iron, .8, .088)): o = plate([(x * k, (z - .02) * k + .02) for x, z in ((0, -.27), (.19, .09), (.05, .05), (-.05, .05), (-.19, .09))], th, mat=m, bevel=.01); place(o, (s * .5, 0, .8), (0, s * -.12, 0))
        hull([(s * .5 + x, y, z) for x, y, z in ((0, 0, .6), (-.03, 0, .84), (.03, 0, .84), (0, -.07, .8), (0, .07, .8))], rust, .008)
    # stock: crossbar with ball ends
    rod((-.2, 0, .5), (.2, 0, .5), .027, mat=iron, seg=8 if LITE else 16); [ball(.05, rust, (s * .21, 0, .5), seg=8 if LITE else 18) for s in (1, -1)]; block((.12, .12, .1), (0, 0, .5), mat=iron, bevel=.02)
    # chain wrapped round the shank
    def link(c, t, u, m=iron, L=.05, W=.026, r=.0125):
        t = Vector(t).normalized(); u = Vector(u); u = (u - t * u.dot(t)).normalized(); c = Vector(c); o = cable([c + t * (L * .55 * math.sin(a) + (L * .45 if math.sin(a) > .01 else -L * .45 if math.sin(a) < -.01 else 0)) + u * W * math.cos(a) for a in np.linspace(0, 2 * PI, 9 if LITE else 11)], r * (1.2 if LITE else 1), m, 8 if LITE else 20)
        if LITE: o.data.bevel_resolution = 0; o.data.use_fill_caps = False
        return o
    N, da, dz, G = (8, 1.5, .047, 1.35) if LITE else (17, .8, .0225, 1)
    for i in range(N):
        a = i * da; z = .6 + i * dz; R = .1 if LITE else .088; p = lambda a, z: Vector((R * math.cos(a), R * math.sin(a), z)); t = p(a + .1, z + .0025) - p(a - .1, z - .0025); out = Vector((math.cos(a), math.sin(a), 0)); up = Vector((0, 0, 1)); link(p(a, z), t, (up + out if i % 2 else up - out), worn if i % 5 == 2 else iron, .048 * G, .029 * G, .0145 * G)
    # shaft, rope grip, ring and loose links
    [rod((0, 0, a), (0, 0, b), .03, mat=iron, seg=8 if LITE else 16) for a, b in ((-.24, -.18), (.39, .46))]  # no iron under the rope, or it shows through the light mesh
    rod((0, 0, -.19), (0, 0, .4), .043, mat=rope, seg=8 if LITE else 16)
    if LITE: [lathe([(.04, -.03), (.056, 0), (.04, .03)], (0, 0, -.13 + i * .094), (.12, 0, PI / 8), rope, 8) for i in range(6)]
    else: [lathe([(.028, -.019), (.047, -.012), (.052, 0), (.047, .012), (.028, .019)], (0, 0, -.16 + i * .028), (.2, 0, 0), rope, 18) for i in range(20)]
    [lathe([(.03, -.03), (.062, -.022), (.066, 0), (.062, .022), (.03, .03)], (0, 0, z), mat=rope, seg=8 if LITE else 18) for z in (-.19, .4)]
    ball(.05, iron, (0, 0, -.25), seg=8 if LITE else 18); link((0, 0, -.33), (0, 0, 1), (1, 0, 0), worn, .055, .055, .015); [link((.006 * i, 0, -.405 - i * .062), (.1, 0, 1), ((0, 1, 0), (1, 0, 0))[i % 2], iron, .045, .026, .0125) for i in range(1 if LITE else 3)]
    # sea life: barnacles, starfish, weed
    rng = np.random.default_rng(4); spots = []
    def barn(p, nrm, r):
        if LITE and r < .026: return
        e = Vector(nrm).to_track_quat('Z', 'Y').to_euler(); lathe([(r, -.01), (r * .5, r * .95), (0, r * .9)] if LITE else [(r, -.01), (r * .78, r * .55), (r * .5, r * .95), (r * .34, r * .8)], p, e, shell, 5 if LITE else 8); LITE or lathe([(r * .4, 0), (0, .001)], Vector(p) + Vector(nrm).normalized() * r * .8, e, hole, 6)
    for sx, cz, y, k in ((-.12, 1.22, -.18, 6), (.3, 1.1, -.078, 7), (-.38, 1.04, -.078, 7), (.1, 1.24, .18, 6), (-.32, 1.09, .078, 7), (.4, 1.0, .078, 6)):
        for j in range(k):
            for _ in range(40):
                r = rng.uniform(.018, .042); x, z = sx + rng.normal(0, .05), cz + rng.normal(0, .04)
                if abs(y) > .1 and not (abs(x) < .17 and 1.2 < z < 1.35 and (y > 0 or x < -.02)): continue
                if abs(y) < .1 and (kit.limb(np.array([[abs(x), 0, z]]), A, [.1, .085, .066, .045], 14)[0][0] > -.02 or abs(x) < .25 or z < .93): continue
                if all((x - a) ** 2 + (z - b) ** 2 > (r + c) ** 2 * .75 or y != d for a, b, c, d in spots): spots.append((x, z, r, y)); barn((x, y * .97, z), (rng.normal(0, .15), y, rng.normal(0, .15)), r); break
    o = plate(star(.115, .4), .05, mat=coral, bevel=.014); place(o, (.09, -.2, 1.265), (0, .3, 0)); LITE or [ball(.0085, shell, (.09 + math.sin(a + .3) * r, -.227, 1.265 + math.cos(a + .3) * r), seg=8) for a in np.arange(5) * 2 * PI / 5 for r in (.03, .062)]

def rocket():
    teal, white, blk, stl = mat('tank', '#1fa39b', 'paint', chip=.6, grime=.45), mat('label', '#fff6e2', 'paint', chip=.4, grime=.3), mat('black', '#2a2b2e', 'paint', chip=.5), mat('steel', '#c3cacd', 'steel'); soot, cop, red, yel, rub = mat('soot', '#1c1a1a', 'rubber'), mat('copper', '#c2703c', 'brass', rough=.35), mat('hose', '#d8402f', 'rubber'), mat('hazard', '#ffc52e', 'paint', chip=.35), mat('rubber', '#232427', 'rubber'); hot, org = mat('hot', '#ffb03a', 'glow', strength=6.), mat('orange', '#ee6a26', 'paint', chip=.5)
    Z = 1.0
    # tank: domed cylinder with weld seams and a flame-shaped lick of paint
    T = [(0, -.3), (.09, -.295), (.17, -.265), (.222, -.21), (.24, -.14), (.24, .12), (.222, .19), (.17, .245), (.1, .27), (0, .275)]; lathe(T, (0, 0, Z), X, teal, 48)
    lathe([(.236, -.012), (.25, -.007), (.25, .007), (.236, .012)], (-.13, 0, Z), X, stl, 48); lathe([(.236, -.03), (.247, -.026), (.247, .026), (.236, .03)], (.1, 0, Z), X, white, 48)
    for i in range(9):  # flames licking forward from the nozzle end
        a = 2 * PI * i / 9; l = (.21, .13, .17)[i % 3]; bm = bmesh.new(); us = np.linspace(-1, 1, 9); edge = [-.112 + l * (1 - abs(u)) ** 1.35 for u in us]
        v = [[bm.verts.new((x, r * math.sin(a + u * .349), Z + r * math.cos(a + u * .349))) for x, r in ((-.15, .2425), (e, .2425), (e, .232), (-.15, .232))] for u, e in zip(us, edge)]
        [bm.faces.new((v[k][m], v[k+1][m], v[k+1][(m+1) % 4], v[k][(m+1) % 4])) for k in range(8) for m in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'flame', org)
    # striking face: stepped steel ram with hex rim and bolts
    lathe([(.0, 0), (.15, 0), (.15, .05), (.12, .07), (.12, .12), (0, .12)], (.225, 0, Z), X, blk, 32, .005); o = lathe([(0, 0), (.2, 0), (.215, .02), (.215, .1), (.195, .125), (0, .125)], (.325, 0, Z), X, stl, 8, .008)
    for i in range(8): a = 2 * PI * (i + .5) / 8; rod((.44, .145 * math.sin(a), Z + .145 * math.cos(a)), (.462, .145 * math.sin(a), Z + .145 * math.cos(a)), .02, mat=blk, seg=6, bevel=.002)
    rod((.445, 0, Z), (.458, 0, Z), .085, mat=yel, seg=24, bevel=.003)
    # nozzle: copper throat, flared bell, hot inside
    lathe([(.0, 0), (.13, 0), (.13, .04), (.09, .06), (.085, .1), (0, .1)], (-.255, 0, Z), (0, -PI / 2, 0), blk, 32, .004)
    lathe([(.07, 0), (.085, .03), (.13, .1), (.165, .19), (.172, .2), (.158, .2), (.12, .115), (.07, .05), (0, .045)], (-.34, 0, Z), (0, -PI / 2, 0), cop, 36); lathe([(.150, .185), (.176, .18), (.182, .2), (.176, .215), (.150, .21)], (-.34, 0, Z), (0, -PI / 2, 0), soot, 36)
    lathe([(0, .06), (.075, .058), (.108, .105), (.1, .11), (0, .075)], (-.34, 0, Z), (0, -PI / 2, 0), hot, 24)
    for i in range(3): a = 2 * PI * i / 3 + .5; rod((-.25, .11 * math.sin(a), Z + .11 * math.cos(a)), (-.47, .16 * math.sin(a), Z + .16 * math.cos(a)), .012, mat=stl, seg=10)
    # collar, valve wheel and gauge on top
    for s in (0, 1, 2): a0 = s * 2 * PI / 3 + .3; pts = [(.125 * math.cos(a), .125 * math.sin(a), 0) for a in np.linspace(a0, a0 + 1.55, 7)]; cable([(x, y, Z + .325) for x, y, _ in pts], .016, yel, 14); [rod((pts[k][0], pts[k][1], Z + .2), (pts[k][0], pts[k][1], Z + .325), .014, mat=yel, seg=10) for k in (0, -1)]
    lathe([(.0, 0), (.06, 0), (.06, .03), (.03, .04), (.03, .1), (0, .1)], (0, 0, Z + .225), mat=stl, seg=20); lathe([(0, 0), (.055, 0), (.062, .01), (.062, .022), (.055, .03), (0, .03)], (0, 0, Z + .32), mat=red, seg=10, bevel=.004)
    # hoses from the valve back into the nozzle
    for s in (1, -1): cable([(-.02, s * .03, Z + .275), (-.1, s * .15, Z + .29), (-.2, s * .235, Z + .15), (-.29, s * .19, Z + .06), (-.31, s * .1, Z + .03)], .021, red, 30); rod((-.285, s * .1, Z + .03), (-.3, s * .155, Z + .045), .032, mat=stl, seg=12)
    # labels, both sides: a fuel diamond with a flame
    for s in (1, -1):
        for m, k, y in ((white, 1, .232), (red, .8, .24)): plate([(0, -.1 * k), (.1 * k, 0), (0, .1 * k), (-.1 * k, 0)], .03, (.0, s * y, Z), mat=m, bevel=.003)
        plate([(0, -.05), (.036, -.03), (.032, .01), (.012, .055), (.004, .02), (-.02, .035), (-.034, -.0), (-.03, -.035)], .03, (0, s * .247, Z), mat=white, bevel=.002)
    # clamp and shaft: black pipe, rubber grips, fuel line, brake-lever trigger
    [lathe([(.236, -.022), (.258, -.022), (.258, .022), (.236, .022)], (x, 0, Z), X, blk, 48, .004) for x in (-.175,)]; hull([(x, y, z) for x in (-.075, .075) for y in (-.06, .06) for z in (Z - .235,)] + [(x, y, Z - .33) for x in (-.05, .05) for y in (-.05, .05)] + [(x, y, Z - .2) for x in (-.1, .1) for y in (-.09, .09)], blk, .01)
    rod((0, 0, -.24), (0, 0, .7), .03, mat=stl, seg=20); [lathe([(.03, -.02), (.05, -.015), (.05, .015), (.03, .02)], (0, 0, z), mat=m, seg=20, bevel=.002) for z, m in ((.42, yel), (.62, blk), (-.19, yel))]
    for i in range(8): z = -.155 + i * .068; lathe([(.03, -.032), (.044, -.028), (.044, .024), (.036, .032), (.03, .032)], (0, 0, z), mat=rub, seg=18)
    for i in range(3): lathe([(.029, -.018), (.034, -.018), (.034, .018), (.029, .018)], (0, 0, .47 + i * .05), mat=(yel, blk)[i % 2], seg=20)
    cable([(-.045, 0, .4), (-.085, 0, .47), (-.09, 0, .58), (-.13, 0, .68), (-.22, 0, .76), (-.27, 0, .88)], .014, red, 30)
    block((.05, .03, .05), (-.05, 0, .41), mat=blk, bevel=.008); lathe([(0, -.03), (.05, -.026), (.05, .02), (0, .03)], (0, -.05, .555), (PI / 2, 0, 0), stl, 20); lathe([(0, 0), (.04, 0), (.04, .004), (0, .004)], (0, -.078, .555), (PI / 2, 0, 0), white, 20); block((.006, .004, .036), (.008, -.084, .563), (0, .6, 0), red, 0)
    rod((0, 0, -.25), (0, 0, -.22), .05, mat=org, seg=16, bevel=.006)
main({'hammer_a': (carnival, {}), 'hammer_b': (anchor, {}), 'hammer_c': (rocket, {})})
