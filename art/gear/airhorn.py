"""Air horns. a: marine horn with a huge trumpet, b: conch war horn, c: siren stack in the mecha's colours.
Also the shared parts for the big guns (paintgun.py and rocket.py import them): barrels lie along z, the top of a gun is toward -x."""
from gear import *
from gear import _parts
PI, S, C = math.pi, math.sin, math.cos
SIDE_ON = {'hero': (-.42, -1, .38), 'roll': 48}  # hero view for guns: muzzle up to the right, top side up
FLIP = {'hero': (-.42, 1, .38), 'roll': -48}

LOW = [0]  # 1 while the light mesh for the browser is built
def fine(hi, lo): return lo if LOW[0] else hi
def face(o, sign, x=0, y=0):
    """Open surfaces round a barrel: make every face look away from the axis (sign 1) or toward it (-1)."""
    me = o.data; M = o.matrix_world; t = sum(((M @ p.center - Vector((x, y, 0))) * Vector((1, 1, 0))).dot((M.to_3x3() @ p.normal)) * p.area for p in me.polygons)
    if t * sign < 0: me.flip_normals()
    return o
def shell(outer, t, mat, x=0, y=0, seg=32, deep=None, inner=None):
    """Open horn or tube along z: outer = [(r, z)...] from back to mouth, wall t. inner: another material for the inside."""
    inn = [(max(r - t, 1e-4), z) for r, z in outer if deep is None or z >= deep][::-1]
    if inner is None: return [lathe(outer + inn + [(0, inn[-1][1])], (x, y, 0), mat=mat, seg=seg)]
    e = outer[-1]; return [face(lathe(outer + inn[:1], (x, y, 0), mat=mat, seg=seg), 1, x, y), face(lathe([(e[0] - t, e[1])] + [(max(r - .002, 1e-4), z - .0015) for r, z in inn] + [(0, inn[-1][1])], (x, y, 0), mat=inner, seg=seg), -1, x, y)]
def ring(r, z, w, h, mat, x=0, y=0, seg=32):
    """Band round a barrel: w along it, h proud of radius r."""
    k = min(w, h) * .35; return lathe([(r - .012, z - w / 2), (r + h - k, z - w / 2), (r + h, z - w / 2 + k), (r + h, z + w / 2 - k), (r + h - k, z + w / 2), (r - .012, z + w / 2)], (x, y, 0), mat=mat, seg=seg)
def tube(r, z0, z1, mat, x=0, y=0, seg=32, b=.01): return lathe([(0, z0), (r - b, z0), (r, z0 + b), (r, z1 - b), (r - b, z1), (0, z1)], (x, y, 0), mat=mat, seg=seg)
def bar(z0, z1, mat, x=0, y=0, r=.03, n=None, cap=None, seg=18):
    """A handle along the barrel with finger ridges: what her fists close on."""
    n = n or max(3, round((z1 - z0) / .035)); p = [(0, z0), (r * .8, z0)]
    for i in range(n): a = z0 + (z1 - z0) * i / n; d = (z1 - z0) / n; p += [(r * .86, a + d * .08), (r, a + d * .3), (r, a + d * .7), (r * .86, a + d * .92)]
    o = [lathe(p + [(r * .8, z1), (0, z1)], (x, y, 0), mat=mat, seg=seg)]
    if cap: o += [tube(r * 1.2, z - .014, z + .014, cap, x, y, seg, .004) for z in (z0, z1)]
    return o
def round_bolts(r, z, n, s, mat, x=0, y=0, up=1): return [rod((x + r * C(a), y + r * S(a), z), (x + r * C(a), y + r * S(a), z + up * s * .8), s, mat=mat, seg=6, bevel=s * .15) for a in (2 * PI * i / n + .2 for i in range(n))]
def both(f): return [f(s) for s in (-1, 1)]
def disc(pts, y, t, mat, bevel=.003, x=0, z=0): return both(lambda s: plate([(x + a, z + b) for a, b in pts], t, (0, s * y, 0), mat=mat, bevel=bevel))
def star(r, k=.45, n=5, ph=0): return [((r if i % 2 == 0 else r * k) * -C(i * PI / n + ph), (r if i % 2 == 0 else r * k) * S(i * PI / n + ph)) for i in range(2 * n)]
def mecha():
    """The colours of the rusty mecha and its Buster Sword."""
    return dict(ol=mat('olive', '#5a6a3c', 'paint', chip=.62, grime=.5), tan=mat('tan', '#c39a5c', 'paint', chip=.55, grime=.45), dk=mat('frame', '#22282c', 'paint', chip=.4, grime=.4), gun=mat('gun', '#5d676c', 'steel', rough=.36), hz=mat('hazard', '#ffb81c', 'paint', chip=.4, grime=.35), cy=mat('cyan', '#0fd2ff', 'glow', strength=2.6, game='#4af0ff'), rub=mat('rubber', '#2a2d30', 'rubber'), rust=mat('rust', '#8a4a26', 'paint', chip=.7, grime=.6))
def go(designs, shots={}):
    """gear.main, plus projectiles, which only get a game mesh."""
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    for i in [x for x in shots if x in a or not any(q in designs or q in shots for q in a)]: f, v, b = shots[i] if isinstance(shots[i], tuple) else (shots[i], ['game'], 420); LOW[0] = 1; shoot(i, f, v, budget=b); LOW[0] = 0
    views = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; rest = [x for x in sys.argv[1:] if x not in shots and x not in views]
    if any(x in designs for x in a) or not any(x in shots for x in a):
        for v in views: LOW[0] = v == 'game'; sys.argv[1:] = rest + [v]; main(designs)

def marine():
    brass, red, wht, stl, rub, dark, org = mat('brass', '#e0a53a', 'brass', game='#f0b43e'), mat('red', '#d6301f', 'paint', chip=.3, grime=.25, rough=.3), mat('white', '#f6f1e4', 'paint', chip=.35, grime=.35, rough=.35), mat('chrome', '#cfd6da', 'steel', rough=.2), mat('rubber', '#26292c', 'rubber'), mat('throat', '#7c1710', 'paint', chip=.05, grime=.3), mat('float', '#f07a1e', 'plastic')
    X = -.3
    # trumpet: rolled rim, soldered rings, painted throat
    P = [(.034, -.1), (.04, 0), (.047, .14), (.058, .3), (.078, .44), (.11, .57), (.16, .68), (.235, .77), (.32, .825), (.352, .835)]
    shell(P, .012, brass, X, seg=44, deep=.25, inner=red); t = [(.352 + .017 * C(a), .835 + .017 * S(a)) for a in np.linspace(0, 2 * PI, 11)]; lathe(t, (X, 0, 0), mat=brass, seg=44); lathe([(0, .3), (.045, .3), (.02, .4), (0, .42)], (X, 0, 0), mat=dark, seg=20)
    [ring(r, z, .02, .009, stl, X) for r, z in ((.05, .19), (.07, .4))]; ring(.12, .592, .055, .012, wht, X, seg=40); ring(.128, .618, .012, .016, red, X, seg=40)
    # diaphragm drum
    tube(.12, -.17, -.09, stl, X, b=.014); ring(.12, -.13, .03, .01, red, X); round_bolts(.092, -.17, 8, .013, brass, X, up=-1); lathe([(0, -.2), (.035, -.198), (.05, -.185), (.055, -.165), (0, -.165)], (X, 0, 0), mat=brass, seg=24)
    # can: hangs under the trumpet
    Z = .2; R = .118; q = lambda p, m: lathe(p, (0, 0, Z), (0, PI / 2, 0), mat=m, seg=36)
    q([(0, -.125), (.05, -.125), (.085, -.112), (R - .004, -.075), (R, -.06), (R, .02)], red); q([(R, .02), (R, .22)], wht); q([(R, .22), (R, .3), (R - .006, .312), (.08, .318), (.07, .3), (0, .29)], red)
    for x in (-.062, .308): q([(R - .01, x - .01), (R + .007, x - .006), (R + .007, x + .006), (R - .01, x + .01)], stl)
    # label: three sound waves in a red roundel, wrapped on both sides
    for s in (-1, 1):
        W = lambda pts, m, h: [hull([((x), s * math.sqrt(max((R + e) ** 2 - z * z, 0)), Z + z) for x, z in pts for e in (-.004, h)], m, 0)]
        for a, b in ((-.026, .026),): pass
        for i, r in enumerate((.035, .062, .089)):
            for j in range(5): a0, a1 = -.62 + j * .248, -.62 + (j + 1) * .248; W([(.155 - r * C(a) * w, r * S(a) * w * .95) for a in (a0, a1) for w in (1, 1 - .011 / r)], red, .004)
        W([(.155 + .012 * C(a), .012 * S(a)) for a in np.linspace(0, 2 * PI, 9)[:-1]], red, .004)
    # valve and big red button
    block((.13, .07, .075), (-.19, 0, Z), mat=stl, bevel=.012); [rod((-.19, s * .034, Z), (-.19, s * .05, Z), .02, mat=brass, seg=6, bevel=.003) for s in (-1, 1)]
    lathe([(.03, 0), (.05, .004), (.05, .03), (.036, .036)], (X - .035, 0, .06), (0, -PI / 2, 0), mat=stl, seg=24); lathe([(.036, .03), (.04, .045), (.036, .062), (.022, .07), (0, .072)], (X - .035, 0, .06), (0, -PI / 2, 0), mat=red, seg=24)
    # handles: rear loop from can to drum, front bar from can to trumpet
    bar(-.12, .085, rub, r=.031); rod((0, 0, .07), (0, 0, .11), .038, mat=stl, seg=20, bevel=.005); cable([(0, 0, -.1), (-.0, 0, -.155), (-.05, 0, -.185), (-.12, 0, -.175), (-.21, 0, -.135)], .022, stl, 18)
    bar(.32, .5, rub, r=.031); rod((0, 0, .3), (0, 0, .335), .038, mat=stl, seg=20, bevel=.005); cable([(0, 0, .48), (-.01, 0, .53), (-.06, 0, .555), (-.13, 0, .53), (-.2, 0, .49)], .02, stl, 18); ring(.085, .47, .04, .012, stl, X)
    # cork float on a cord
    cable([(.02, .0, -.165), (.09, .05, -.17), (.15, .03, -.12), (.23, .06, -.1)], .009, wht, 18); place(ball(.05, org, seg=20), (.27, .065, -.095), (0, .4, 0), (1.25, 1, 1)); lathe([(.05, -.012), (.054, 0), (.05, .012)], (.27, .065, -.095), (0, PI / 2 + .4, 0), mat=wht, seg=20)

def conch():
    sienna, cream, pink, rope, coral, teal, gold = mat('sienna', '#a8452a', 'bone', rough=.28), mat('cream', '#f3d9a8', 'bone', rough=.3), mat('pink', '#ff7f94', 'plastic', rough=.18, game='#ff8a98'), mat('rope', '#d8c08c', 'cloth'), mat('coral', '#e8402f', 'bone', rough=.4), mat('teal', '#167f86', 'cloth'), mat('gold', '#e8b04a', 'brass', game='#f2bd4c')
    # rope-bound neck and coral mouthpiece
    rod((0, 0, -.11), (0, 0, .34), .032, mat=sienna, seg=18); n = 13
    for i in range(n): lathe([(.03, -.014), (.041, -.008), (.043, .001), (.04, .008), (.03, .014)], (0, 0, -.064 + i * .0265), (.09 * (-1) ** i, .05, 0), rope if i not in (6, 7, 8) else teal, 18)
    lathe([(0, -.345), (.02, -.345), (.034, -.372), (.052, -.375), (.055, -.36), (.045, -.325), (.028, -.285), (.03, -.24), (.044, -.215), (.044, -.2), (.03, -.19)], mat=coral, seg=28, loc=(0, 0, .11)); lathe([(.045, -.215), (.053, -.205), (.045, -.193)], mat=gold, seg=28, loc=(0, 0, .11))
    for a, l in ((.5, .1), (2.4, .12), (4.3, .085)): p = Vector((C(a) * .03, S(a) * .03, -.115)); e = p + Vector((C(a) * l * .7, S(a) * l * .7, -.02 + .07 * S(a * 3))); cable([p, p.lerp(e, .5) + Vector((0, 0, .02)), e], .014, coral, 8); ball(.02, coral, e, seg=10); m = p.lerp(e, .55) + Vector((0, 0, .02)); cable([m, m + Vector((C(a + 1) * .04, S(a + 1) * .04, .035))], .011, coral, 3)
    # the shell: bulging whorls that wind out from the neck, painted by where they sit on the spiral
    W, env = 2.7, lambda s: .05 + .215 * s ** 1.05; phase = lambda s, th: W * np.maximum(s, 0) ** .9 + th / (2 * PI)
    def body(P):
        x, y, z = P.T; s = (z - .27) / .43; u = phase(np.clip(s, 0, 1.1), np.arctan2(y, x)); w = u - np.floor(u); r = env(np.clip(s, .0, 1.05)) * (.7 + .4 * np.abs(np.sin(PI * w)) ** .7)
        return kit.smax((np.hypot(x, y) - r) * .62, np.abs(z - .475) - .205, .03)
    o = sculpt(body, (-.34, -.34, .255), (.34, .34, .7), fine(230, 46), 'whorls', sienna); o.data.materials.append(cream); me = o.data; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); x, y, z = c.reshape(-1, 3).T
    u = phase((z - .27) / .43, np.arctan2(y, x)); w = u - np.floor(u); me.polygons.foreach_set('material_index', ((np.abs(w - .5 - .07 * np.sin(np.arctan2(y, x) * 8)) < .13) | (w < .07)).astype(np.int32))
    for i in range(9 * 3): # knobs along the middle of each whorl
        th = i * 2 * PI / 9; s = ((.42 + i / 9 - .5 * 0) / W) ** (1 / .9); th = -th
        if s < .1 or s > .97: continue
        r = env(s) * 1.06; b = Vector((r * C(th), r * S(th), .27 + .43 * s)); d = Vector((C(th), S(th), -.3)).normalized(); rod(b - d * r * .15, b + d * r * .3, r * .26, r * .06, coral, 0, 12)
    # flared lip, longer on top, scalloped at the edge
    seg = fine(60, 40)  # four points to a scallop: the light mesh keeps every one of them, see the end
    def flare(prof, mt, sign=1):
        bm = bmesh.new(); L = []
        for rr, z in prof: k = max(0, (z - .74) / .3); L.append([bm.verts.new((rr * (1 + .05 * k * C(10 * a)) * C(a) * (1 + .15 * k) - .16 * k, rr * (1 + .05 * k * C(10 * a)) * S(a), z - .1 * k * C(a) + .02 * k * C(10 * a))) for a in (2 * PI * i / seg for i in range(seg))])
        for A, B in zip(L, L[1:]): [bm.faces.new((A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i])) for i in range(seg)]
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return face(kit._obj(bm, 'flare', mt, smooth_angle=60), sign)
    out = [(.215, .63), (.205, .69), (.2, .75), (.215, .82), (.245, .88), (.29, .94), (.345, .985), (.385, 1.01)]; light = _parts() if LOW[0] else []
    flare(out[:4], sienna); flare(out[3:5], cream); flare(out[4:6], sienna); flare(out[5:7], cream); flare(out[6:], sienna); inn = [(a - .016, z + .003) for a, z in fine(out[1:], out[1::2])][::-1]; flare([(.385, 1.01), (.395, 1.022), (.375, 1.028)] + inn, pink, -1); lathe([(0, .75), (.186, .75)], mat=mat('deep', '#7a1c38', 'plastic'), seg=30)
    # tied cords with shells and a feather-shaped sea glass
    for z in (.295, .32): lathe([(.036, -.014), (.052, 0), (.036, .014)], (0, 0, z), mat=rope, seg=20)
    for a, l, mt in ((.15, .2, gold), (-.25, .27, coral)): e = (.05 + l * .9, a * .6 - .03, .25 - l * .5); cable([(.03, a * .1, .305), (.09, a * .4, .3), (.05 + l * .6, a * .6, .24), e], .008, rope, 12); place(ball(.032, mt, seg=14), e, (0, 0, 0), (1.3, .8, 1))
    # in the light mesh the triangles go to the lip; everything else is thinned out here
    if LOW[0]:
        for o in light: n = sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else 0; d = o.modifiers.new('d', 'DECIMATE') if n > 60 else None; d and setattr(d, 'ratio', max(.05, min(1, 24 / n if n < 2000 else 950 / n)))

def siren():
    m = mecha(); ol, tan, dk, gun, hz, cy, rub, rust = (m[k] for k in ('ol', 'tan', 'dk', 'gun', 'hz', 'cy', 'rub', 'rust')); amb = mat('beacon', '#ff8a10', 'glow', strength=2.2, game='#ff9d1c'); hole = mat('hole', '#0e1214', 'rubber')
    # frame: spine plate, body, rear battery
    plate([(-.8, .16), (-.82, .22), (-.78, .28), (-.2, .36), (-.07, .34), (-.07, .0), (-.1, -.1), (-.3, .0)], .07, mat=dk, bevel=.01)
    disc([(-.74, .18), (-.72, .24), (-.22, .32), (-.1, .31), (-.1, .03), (-.14, -.03), (-.27, .05)], .044, .024, ol, .006); disc([(-.24, .1), (-.22, .28), (-.09, .3), (-.09, .04)], .058, .012, tan, .004)
    for i in range(4): disc([(-.215 + i * .03, .13), (-.2 + i * .03, .13), (-.2 + i * .03, .2), (-.215 + i * .03, .2)], .064, .006, hole, 0)
    disc(star(.026), .065, .007, mat('mark', '#efe7d0', 'paint', chip=.3), .001, -.155, .25)
    block((.2, .15, .19), (-.19, 0, -.13), mat=tan, bevel=.02); block((.21, .16, .035), (-.19, 0, -.185), mat=ol, bevel=.008); block((.21, .16, .03), (-.19, 0, -.09), mat=dk, bevel=.006); both(lambda s: block((.12, .012, .018), (-.19, s * .078, -.135), mat=cy, bevel=.003)); rod((-.285, 0, -.13), (-.32, 0, -.13), .025, mat=gun, seg=12, bevel=.004)
    # pistol grip (the fist closes on the bar), trigger, front bar
    bar(-.11, .1, rub, r=.032, cap=hz); cable([(0, 0, -.1), (-.01, 0, -.15), (-.05, 0, -.165), (-.12, 0, -.15)], .02, gun, 10); block((.12, .045, .045), (-.04, 0, .115), mat=gun, bevel=.01); block((.04, .02, .025), (-.03, 0, .075), (0, .5, 0), hz, .005)
    bar(.23, .42, rub, r=.032, cap=hz); block((.13, .045, .045), (-.04, 0, .225), mat=gun, bevel=.01); block((.16, .045, .045), (-.055, 0, .435), mat=gun, bevel=.01)
    # three horns
    for x, R, z0, L in ((-.22, .235, .3, .5), (-.56, .175, .27, .4), (-.8, .12, .24, .29)):
        k = R / .245; tube(.115 * k ** .7, z0 - .13 * k, z0 + .03, gun, x, b=.015); [ring(.115 * k ** .7, z0 - .1 * k + i * .035 * k, .014 * k, .014, dk, x) for i in range(3)]
        P = [(R * .3, z0), (R * .36, z0 + L * .25), (R * .48, z0 + L * .5), (R * .7, z0 + L * .75), (R * .97, z0 + L * .97), (R, z0 + L)]; o, i2 = shell(P, .012, ol, x, seg=40, deep=z0 + L * .2, inner=tan)
        t = [(R + .016 * k * C(a), z0 + L + .016 * k * S(a)) for a in np.linspace(0, 2 * PI, 9)]; lathe(t, (x, 0, 0), mat=hz if R > .2 else rust, seg=40); ring(R * .52, z0 + L * .5, .03 * k, .012, rust if R > .2 else hz, x)
        lathe([(0, z0 + L * .62), (R * .1, z0 + L * .6), (R * .2, z0 + L * .45), (R * .2, z0 + L * .25), (0, z0 + L * .2)], (x, 0, 0), mat=dk, seg=20); t = [(R * .55 + .009 * k * C(a), z0 + L * .69 + .011 * k * S(a)) for a in np.linspace(0, 2 * PI, 7)]; lathe(t, (x, 0, 0), mat=cy, seg=32); ball(R * .1, cy, (x, 0, z0 + L * .62), seg=12)
        for a in (.5, 2.6, 4.2, 5.8): rod((x + R * .4 * C(a), R * .4 * S(a), z0 + .02), (x + R * .8 * C(a), R * .8 * S(a), z0 + L * .86), .008 * k, mat=gun, seg=8)
    # beacon and cables
    lathe([(0, 0), (.05, 0), (.05, .02), (.04, .03)], (-.81, 0, .19), (0, -PI / 2, 0), mat=dk, seg=20); lathe([(.038, .025), (.038, .07), (.028, .092), (0, .1)], (-.81, 0, .19), (0, -PI / 2, 0), mat=amb, seg=20)
    both(lambda s: cable([(-.2, s * .05, -.1), (-.32, s * .1, -.06), (-.42, s * .1, .08), (-.42, s * .06, .2)], .013, rub, 16)); cable([(-.24, .02, -.13), (-.42, .03, -.12), (-.7, .03, .02), (-.79, .02, .15)], .011, hz, 18)
    both(lambda s: bolts([(-.68, s * .056, .22), (-.42, s * .056, .15), (-.42, s * .056, .26), (-.12, s * .056, .05), (-.12, s * .056, .29)], (0, s, 0), .011, gun))

if __name__ == '__main__': go({'airhorn_a': (marine, SIDE_ON), 'airhorn_b': (conch, {'hero': (-.42, -1, .75), 'roll': 48, 'budget': 2950}), 'airhorn_c': (siren, SIDE_ON)})
