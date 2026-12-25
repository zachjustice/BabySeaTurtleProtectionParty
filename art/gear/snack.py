"""Beach bait. a: overloaded picnic basket, b: armoured ice-cream stand, c: crab waiter with a burger. snack_* is the good food, poison_* the same trap gone bad.
The food is its own game mesh, <id>_food, so it can vanish and come back. Origin on the sand under the middle, front toward -y."""
from gear import *
from ball import orb, blob, star
PI, S, C = math.pi, math.sin, math.cos; LOW = False; M = {}
q = lambda n, low: low if LOW else n # detail for the big picture, detail for the game mesh
def m(name, color, kind='plastic', **k): return M.setdefault(name, None) or M.__setitem__(name, mat(name, color, kind, **k)) or M[name]
def tox(name, color, k=.55): # slimy and lit from inside; unlit in the game
    if not M.get(name): x = mat(name, color, 'plastic', rough=.12); b = next(n for n in x.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*lin(color), 1); b.inputs['Emission Strength'].default_value = k; x['glow'] = 1; M[name] = x
    return M[name]
def grid(P, F, mats, wrap=False, angle=50, cap=False):
    """Mesh from rows of points P[j][i]; F(i, j) -> material index."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in P]; n = len(P[0])
    for j in range(len(P) - 1):
        for i in range(n if wrap else n - 1): f = bm.faces.new((V[j][i], V[j][(i + 1) % n], V[j+1][(i + 1) % n], V[j+1][i])); f.material_index = F(i, j)
    if cap: bm.faces.new(V[0][::-1]).material_index = F(0, 0); bm.faces.new(V[-1]).material_index = F(0, len(P) - 2)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, 'grid', None, smooth_angle=angle); [o.data.materials.append(x) for x in mats]; return o
def ball(r, mt=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=40): return kit.ball(r, mt, loc, scale, (8 if r > .045 else 6) if LOW else seg)
def decal_(o, t, mt, y=0): # a flat sign: a plate, or only its front in the game mesh
    if not LOW: return plate(o, t, (0, y, 0), mat=mt, bevel=0)
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y - t / 2 - .001, z)) for x, z in o]); f.normal_update(); f.normal.y > 0 and f.normal_flip(); return kit._obj(bm, 'sign', mt)
def slab(f, nu, nv, t, front, back, mats, wrap=False, angle=50, sides=0):
    """Sheet of thickness t: f(u, v) with u, v in 0..1. front(i, j), back(i, j) -> material index. sides, game mesh only: 1 front, -1 back, 2 both without edges."""
    e = 1e-3; A, B = [], []
    for j in range(nv + 1):
        a, b = [], []
        for i in range(nu + (0 if wrap else 1)): u, v = i / nu, j / nv; p = Vector(f(u, v)); du = Vector(f(u + e, v)) - Vector(f(u - e, v)); dv = Vector(f(u, v + e)) - Vector(f(u, v - e)); n = du.cross(dv); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)); a.append(p + n * t / 2); b.append(p - n * t / 2)
        A.append(a); B.append(b)
    bm = bmesh.new(); VA, VB = [[bm.verts.new(p) for p in r] for r in A], [[bm.verts.new(p) for p in r] for r in B]; k = len(A[0]); W = nu if wrap else nu
    for j in range(nv):
        for i in range(W):
            i2 = (i + 1) % k
            if sides != -1: bm.faces.new((VA[j][i], VA[j][i2], VA[j+1][i2], VA[j+1][i])).material_index = front(i, j)
            if sides != 1: bm.faces.new((VB[j][i], VB[j+1][i], VB[j+1][i2], VB[j][i2])).material_index = back(i, j)
    if sides: o = kit._obj(bm, 'slab', None, smooth_angle=angle); [o.data.materials.append(x) for x in mats]; return o
    for j in (0, nv):
        for i in range(W): i2 = (i + 1) % k; bm.faces.new((VA[j][i], VB[j][i], VB[j][i2], VA[j][i2])).material_index = front(i, min(j, nv - 1))
    if not wrap:
        for i in (0, nu):
            for j in range(nv): bm.faces.new((VA[j][i], VA[j+1][i], VB[j+1][i], VB[j][i])).material_index = front(min(i, nu - 1), j)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, 'slab', None, smooth_angle=angle); [o.data.materials.append(x) for x in mats]; return o
def tube(pts, r, mats, seg=12, closed=False, pick=None, ridge=0, spline=0):
    """Tube through pts; r: one radius or a list along it. ridge: grooves along it. pick(along 0..1, round 0..1) -> material index."""
    P = [Vector(p) for p in (kit.spline(pts, spline) if spline else pts)]; n = len(P); R = [r] * n if np.isscalar(r) else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r); T = [((P[(i+1) % n] - P[i-1]) if closed else (P[min(i+1, n-1)] - P[max(i-1, 0)])).normalized() for i in range(n)]; u = T[0].orthogonal().normalized(); rows = []
    for i in range(n): u = (u - T[i] * u.dot(T[i])).normalized(); w = T[i].cross(u); rows.append([P[i] + (u * C(2*PI*k/seg) + w * S(2*PI*k/seg)) * R[i] * (1 + ridge * (k % 2)) for k in range(seg)])
    if closed: rows.append(rows[0]) # small rings only, so any twist is not seen
    mats = mats if isinstance(mats, (list, tuple)) else [mats]; return grid(rows, (lambda i, j: pick(j / n, i / seg)) if pick else lambda i, j: 0, mats, True, 60, not closed)
def sq(a, b, k, n=4.): c, s = C(k), S(k); return a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s) ** (2 / n), s)
def ringpts(a, b, z, n, e=4.): return [(*sq(a, b, 2 * PI * i / n, e), z) for i in range(n)]
def lay(L, T, R=None):
    """Moves parts as one piece: parts built round their own origin, then placed."""
    for o in L: o.matrix_world = Matrix.LocRotScale(Vector(T), Euler(R or (0, 0, 0)), None) @ o.matrix_world
    return L
def group(f, *a, **k): old = set(bpy.data.objects); f(*a, **k); return [o for o in bpy.data.objects if o not in old]
def lathe_(p, mt, seg, loc=(0, 0, 0), rot=(0, 0, 0)): return lathe(p, loc, rot, mt, seg)

# ------------------------------------------------------------------ food and signs, each round its own origin
def skull(s, bone, dark, t=.008):
    """A raccoon skull: ears, big eye holes, two teeth. Faces -y, s = half its width."""
    out = [(-.95, .95), (-.62, 1.0), (-.36, .8), (.36, .8), (.62, 1.0), (.95, .95), (1, .55), (1, .0), (.72, -.32), (.46, -.42), (.46, -.82), (-.46, -.82), (-.46, -.42), (-.72, -.32), (-1, 0), (-1, .55)]
    decal_([(x * s, z * s) for x, z in out], t, bone)
    for d in (-1, 1): decal_([(x * s + d * .44 * s, z * s) for x, z in blob((0, .16), (.29, .33), -d * .5, q(20, 6))], t, dark, -t * .35)
    decal_([(0, -.02 * s), (.11 * s, -.2 * s), (-.11 * s, -.2 * s)], t, dark, -t * .35); decal_([(-.035 * s, -.84 * s), (.035 * s, -.84 * s), (.035 * s, -.5 * s), (-.035 * s, -.5 * s)], t, dark, -t * .35)
def slime(r, ext, mt, nu, nv, th=.012):
    """Goo poured over a dome with radii r. ext(angle): how far down it runs, 1 = the rim, more = drips hanging below."""
    rows = []
    for j in range(nv + 1):
        v = j / nv; row = []
        for i in range(nu):
            a = 2 * PI * i / nu; e = ext(a) * v; o = th * (1 - v ** 6) + .002; f = min(e, 1) * PI / 2; row.append(((r[0] + o) * S(f) * C(a), (r[1] + o) * S(f) * S(a), (r[2] + o) * C(f) - max(0, e - 1) * r[2] * PI / 2))
        rows.append(row)
    return grid(rows, lambda i, j: 0, [mt], True, 80)
def drips(n, base, amp, seed=0): return lambda a: base + amp * max(0, S(a * n + seed)) ** 2 * (.55 + .45 * S(a * 2.3 + seed * 3))
def bubbles(L, mt): [ball(r, mt, p, seg=q(24, 8)) for *p, r in (L[::2] if LOW else L)]
def doughnut(R, r, bun, ice, bits, ragged=.09):
    nu, nv = q(64, 14), q(28, 6); rows = []
    top = lambda a, b: S(b) > ragged * 2 * S(a * 5 + 1) * (1 if C(b) > 0 else .4) - .12
    for i in range(nu):
        a = 2 * PI * i / nu; row = []
        for j in range(nv): b = 2 * PI * (j + .5) / nv; o = r * (1.07 if top(a, b) else .98); row.append(((R + o * C(b)) * C(a), (R + o * C(b)) * S(a), o * S(b) * .9))
        rows.append(row)
    rows.append(rows[0]); grid(rows, lambda i, j: int(top(2 * PI * (j + .5) / nu, 2 * PI * (i + 1) / nv)), [bun, ice], True, 80)
    n = q(44, 9)
    for i in range(n):
        a = i * 2.399; b = PI / 2 + 1.05 * S(i * 1.9); p = Vector(((R + r * 1.07 * C(b)) * C(a), (R + r * 1.07 * C(b)) * S(a), r * 1.07 * S(b) * .9)); d = Vector((C(i * 3.1), S(i * 3.1), .1 * C(b))) * (.009 if not LOW else .013); rod(p - d, p + d, q(.0038, .006), mat=bits[i % len(bits)], seg=q(8, 3))
def ruffle(R, mt, wave, n, z=0, t=.006, sag=.012, seed=0): slab(lambda u, v: ((.2 + .8 * v) * R * (1 + .05 * S(u * 2 * PI * 3 + seed)) * C(u * 2 * PI), (.2 + .8 * v) * R * (1 + .05 * S(u * 2 * PI * 3 + seed)) * S(u * 2 * PI), z + wave * v ** 3 * S(u * 2 * PI * q(n, 5) + seed) - sag * v ** 3), q(n * 10, 12), q(6, 1), t, lambda i, j: 0, lambda i, j: 0, [mt], True, 70, q(0, 2))
def cheese(w, mt, z, turn=0, sag=.035): slab(lambda u, v: ((lambda x, y: (x * C(turn) - y * S(turn), x * S(turn) + y * C(turn), z - sag * (max(0, abs(x) + abs(y) - w * .95) / w) ** 1.3 * 1.4))((u - .5) * 2 * w, (v - .5) * 2 * w)), q(24, 2), q(24, 2), .008, lambda i, j: 0, lambda i, j: 0, [mt], False, 60)
def bread(w, t, crust, crumb, z, rot=0, off=(0, 0)):
    o = [(x * w, y * w) for x, y in ([(-.86, -1), (.86, -1), (.98, -.86), (.96, .1), (1.08, .36), (1.02, .74), (.7, .98), (-.7, .98), (-1.02, .74), (-1.08, .36), (-.96, .1), (-.98, -.86)])]
    if LOW: o = [p for i, p in enumerate(o) if i in (0, 1, 3, 4, 6, 7, 9, 10)]
    else: o = [tuple(p[:2]) for p in kit.spline([(*a, 0) for a in o + o[:1]], 60)][:-1]
    plate(o, t, (off[0], off[1], z), (-PI / 2, 0, rot), crust, q(.006, 0)); LOW or plate([(x * .93, y * .93) for x, y in o], t + .003, (off[0], off[1], z), (-PI / 2, 0, rot), crumb, .001)
def flag(h, stick, cloth, bad, bone, dark, olive):
    rod((0, 0, -.04), (0, 0, h), .0055, .0045, stick, seg=q(12, 4)); w, k = .125, .078
    if bad: slab(lambda u, v: (.004 + u * w * 1.05, .008 * S(u * 7), h - .003 - v * k * 1.15), q(16, 3), q(6, 1), .004, lambda i, j: 0, lambda i, j: 0, [cloth]); [lay(group(skull, .029, bone, dark, .006), (.07, y, h - .046), (0, 0, r)) for y, r in ((-.0085, .03), (.012, PI + .03))]
    else: slab(lambda u, v: (.004 + u * w, .008 * S(u * 7), h - .003 - k / 2 + (v - .5) * k * (1 - u * .92)), q(16, 3), q(6, 1), .004, lambda i, j: 0, lambda i, j: 0, [cloth])
    if olive: ball(.02, olive, (0, 0, h * .32), (1, 1, .85), q(24, 8))

# ------------------------------------------------------------------ a: the basket
def basket(bad, part):
    c = (lambda good, ill: ill if bad else good)
    if part != 'food':
        w1, w2, rope = m('wicker', c('#c98a43', '#5b4a78'), 'wood'), m('wicker2', c('#9c6028', '#3a2d55'), 'wood'), m('rim', c('#7d4a20', '#2a1f40'), 'wood'); r, p, w = m('check', c('#e23b2e', '#6d28b0'), 'cloth'), m('check2', c('#f58d7c', '#9d62d8'), 'cloth'), m('check3', c('#fff6e4', '#d9f26a'), 'cloth'); G = [r, p, w]; lining = m('lining', '#2c1446', 'cloth'); chk = lambda i, j: 0 if i % 2 == 0 and j % 2 == 0 else 2 if i % 2 and j % 2 else 1
        at = lambda v: (.235 + .062 * v, .15 + .045 * v, .02 + .27 * v)
        if LOW: nr, ns = 6, 20; rows = [ringpts(*at(j / nr), ns) for j in range(nr + 1)]; grid(rows, lambda i, j: (i + j) % 2, [w1, w2], True, 30)
        else:
            ns, nr = 40, 12
            for j in range(nr):
                a, b, z = at((j + .5) / nr); L = []
                for i in range(ns * 4): k = 2 * PI * i / (ns * 4); x, y = sq(a, b, k); d = Vector((x / a ** 2, y / b ** 2, 0)).normalized() * .0085 * C(PI * i / 4 + PI * j); L.append((x + d.x, y + d.y, z))
                tube(L, .0135, w1 if j % 4 else w2, 10, True)
            for i in range(ns): k = 2 * PI * i / ns; tube([(*sq(at(v)[0], at(v)[1], k), at(v)[2]) for v in (0, .5, 1)], .0085, w2, 8)
            grid([ringpts(at(v)[0] - .012, at(v)[1] - .012, at(v)[2], 64) for v in (0, 1)], lambda i, j: 0, [w2], True)
        # lining and floor, seen when it is empty
        rows = [ringpts(at(v)[0] - .022, at(v)[1] - .022, max(.05, at(v)[2]), q(72, 20)) for v in ((1, .8, .6, .4, .2, .08) if not LOW else (1, .55, .08))]; o = grid(rows + [[(0, 0, .05)] * len(rows[0])], lambda i, j: chk(i // q(3, 1), j) if not bad else 0, G if not bad else [lining], True, 60); o.data.flip_normals()
        for z, k, t in ((.297, 1.02, .017), (.02, 1.0, .015)): # rope rim and foot
            a, b, _ = at((z - .02) / .27)
            if LOW: tube(ringpts(a * k, b * k, z, 20), t * 1.2, rope, 4, True)
            else:
                for f in (0, PI): tube([(x + (x / a) * .3 * t * C(i * .55 + f), y + (y / b) * .3 * t * C(i * .55 + f), z + .55 * t * S(i * .55 + f)) for i, (x, y, z) in enumerate(ringpts(a * k, b * k, z, 240))], t * .72, rope, 8, True)
        # lid, propped open: wicker behind, checks inside
        W, H, a = .285, .29, .42; base = Vector((0, .2, .305)); up = Vector((0, S(a), C(a))); f = lambda u, v: base + Vector(((u * 2 - 1) * W * (1 - .16 * max(0, v) ** 5), 0, 0)) + up * v * H + Vector((0, .02 * (1 - (u * 2 - 1) ** 2), 0))
        lid = lambda nu, nv, sides: slab(f, nu, nv, .022, lambda i, j: chk(i // q(4, 1), j // q(4, 1)) if not bad else 5, lambda i, j: 3 + (i // q(2, 1) + j // q(2, 1)) % 2, G + [w1, w2, lining], sides=sides); LOW and lid(6, 4, -1); lid(q(44, 11), q(28, 7), q(0, 1))
        E = [f(0, v) for v in np.linspace(0, 1, q(12, 3))] + [f(u, 1) for u in np.linspace(.04, .96, q(16, 4))] + [f(1, v) for v in np.linspace(1, 0, q(12, 3))]; tube(E, .017, rope, q(12, 5))
        for x in (-.16, .16): tube([(x, .165, .3), (x, .205, .335), (x, .235, .33)], .012, m('strap', c('#4a2a14', '#1c1430'), 'leather'), q(10, 4), spline=q(12, 2)); 
        # the cloth hangs out over the front, one corner down
        def drape(u, v):
            x = (u * 2 - 1); L = .30 * (1 - .52 * abs(x)); s = v * (.09 + L); X = x * .235 * (1 - .06 * v)
            if s < .06: y, z = -.13 - s, .27 + s * .85
            elif s < .11: k = (s - .06) / .05 * PI / 2; y, z = -.19 - .035 * S(k), .285 + .036 * C(k)
            else: d = s - .11; y, z = -.225 + .16 * d - .012 * S(x * 7) * min(1, d * 9), .285 - d
            return X, y, z
        slab(drape, q(50, 10), q(48, 9), .006, lambda i, j: chk(i // q(5, 1), j // q(5, 1)), lambda i, j: chk(i // q(5, 1), j // q(5, 1)), G, sides=q(0, -1))
        # front tag: a paw, or the skull
        tag, ink = m('tag', c('#ffd45a', '#17131f'), 'wood'), m('ink', c('#7d4a20', '#f4ffe0'))
        def sign():
            rod((0, .006, 0), (0, -.012, 0), .066, mat=tag, seg=q(40, 10), bevel=q(.004, 0))
            lay(group(lambda: skull(.044, ink, tag, .008) if bad else [decal_([(x * 1.25, z * 1.25) for x, z in blob(p, s, 0, q(20, 6))], .008, ink) for p, s in (((0, -.014), (.024, .019)), ((-.029, .012), (.009, .013)), ((-.011, .027), (.009, .013)), ((.011, .027), (.009, .013)), ((.029, .012), (.009, .013)))]), (0, -.0135, 0))
        lay(group(sign), (0, -.232, .165), (.12, 0, 0))
        if bad: # goo that boiled over
            g = tox('goo', '#9cf02c')
            for a, L, r in ((3.55, .16, .021), (3.8, .08, .016), (5.75, .17, .02), (5.52, .1, .017), (2.9, .12, .019))[:q(5, 3)]: o = lambda k, z: (*sq(.292 * k, .19 * k, a, 4), z); tube([o(.86, .29), o(1.0, .319), o(1.085, .297), o(1.075, .28 - L * .5), o(1.05 - L * .1, .28 - L)], [r * .8, r * 1.3, r * .95, r * .75, r * 1.25], g, q(14, 5), spline=q(24, 4)); ball(r * 1.22, g, o(1.05 - L * .1, .28 - L), seg=q(18, 6))
    if part != 'base':
        crust, crumb, leaf, ham, chz, tom = m('crust', c('#c97a2e', '#7f8f2c')), m('crumb', c('#ffe3a8', '#c6e06a'), 'cloth'), m('leaf', c('#5cb531', '#7a35c4')), m('ham', c('#ff9aa0', '#5f2a96')), (tox('goo', '#9cf02c') if bad else m('cheese', '#ffc423')), m('tomato', c('#e5301f', '#b14be8'))
        def tower():
            z = 0; w = .105
            for k in range(3): bread(w * (1 - .04 * k), .03, crust, crumb, z + .015, (.12, -.1, .18, 0)[k], (.006 * (-1) ** k, 0)); z += .03; ruffle(.128, leaf, .012, 8, z + .012, seed=k * 2); z += .014; [rod((x, y, z), (x, y, z + .012), .046, mat=tom, seg=q(28, 6), bevel=q(.003, 0)) for x, y in ((-.045, -.05), (.05, -.045), (0, .05))[:q(3, 2)]]; z += .012; cheese(.1, chz, z + .012, .1 + .5 * k); z += .014; k < 2 and ruffle(.118, ham, .009, 6, z + .008, .01, seed=k); z += .012 * (k < 2)
            bread(w * .9, .034, crust, crumb, z + .02, .05); lay(group(flag, .15, m('stick', '#e9c98f', 'wood'), m('flag', c('#ff5a3c', '#17131f'), 'cloth'), bad, m('bone', '#f4ffe0'), m('pit', '#17131f'), m('olive', c('#7d9c2f', '#b14be8'))), (0, 0, z + .035)); return z
        rot = (.05, -.07, .12); lay(group(tower), (.0, -.01, .285), rot); block((.32, .22, .1), (0, .01, .235), (0, 0, 0), crust, q(.03, 0)) # hidden filling
        ice, bun = m('icing', c('#ff6fae', '#8a3fd1')), m('bun', c('#e09a45', '#93a53a')); lay(group(doughnut, .072, .043, bun, ice, [m('bit1', c('#fff6e4', '#c9ff4a')), m('bit2', c('#38b6c9', '#c9ff4a')), m('bit3', c('#ffd23c', '#f4ffe0'))]), (-.185, -.135, .375), (1.02, -.12, -.35))
        def melon():
            for R, t, mt in ((.165, .05, m('rind', c('#2f8f3c', '#33204f'))), (.152, .054, m('white', c('#f2ffd8', '#c9ff4a'))), (.141, .058, m('flesh', c('#ff4040', '#a53be0')))): plate([(R * C(k), R * S(k)) for k in np.linspace(PI, 2 * PI, q(40, 8))], t, (0, 0, 0), (0, 0, 0), mt, q(.003, 0))
            for x, z in ((-.08, -.03), (-.035, -.045), (.02, -.03), (.07, -.045), (-.045, -.1), (.005, -.085), (.05, -.095)): decal_([(x + a, z + b) for a, b in ((-.009, 0), (0, -.014), (.009, 0), (0, .014))], .059, m('seed', '#22130f')) if LOW else [ball(.0085, m('seed', '#22130f'), (x, y, z), (.75, .5, 1.25), 12) for y in (-.029, .029)]
        lay(group(melon), (.17, -.12, .43), (-.25, -.95, .28))
        def pizza():
            plate([(-.1, .11), (.1, .11), (0, -.16)], .02, (0, 0, 0), (0, 0, 0), bun, q(.005, 0)); plate([(-.092, .1), (.092, .1), (.03, -.07), (.012, -.05), (0, -.145), (-.02, -.08), (-.034, -.052)], .03, (0, 0, 0), (0, 0, 0), chz, q(.005, 0)); tube([(-.112, .004, .108), (0, .004, .128), (.112, .004, .108)], .022, crust, q(14, 6), spline=q(14, 3)); [rod((x, .018, z), (x, -.022, z), .024, mat=tom, seg=q(24, 7), bevel=q(.003, 0)) for x, z in ((-.042, .062), (.04, .05), (0, .002), (.0, -.06))]
        lay(group(pizza), (-.16, .1, .48), (-.22, PI + .3, .15))
        # sausages over the side
        P = kit.spline([(.12, .06, .33), (.24, .07, .385), (.332, .05, .335), (.335, .02, .21), (.335, -.03, .09), (.37, -.12, .03)], 5); saus = m('sausage', c('#b8402a', '#6fbf2b'))
        for a, b in zip(P, P[1:]): a, b = Vector(a), Vector(b); mid = (a + b) / 2; n = (b - a); tube([a.lerp(b, .04), a.lerp(b, .14), mid + Vector((.008, 0, .006)), a.lerp(b, .86), a.lerp(b, .96)], [.008, .023, .027, .023, .008], saus, q(16, 5), spline=q(16, 4))
        if bad: bubbles([(-.1, -.12, .5, .024), (.09, -.12, .55, .03), (.13, .03, .6, .02), (-.1, .0, .62, .022), (.27, -.15, .5, .018), (-.27, -.1, .45, .02)], tox('bub', '#d6ff6e'))

# ------------------------------------------------------------------ b: the ice-cream bunker
def bunker(bad, part):
    c = lambda good, ill: ill if bad else good
    if part != 'food':
        olive, tan, blk, stl = m('olive', c('#5f7334', '#4b3a6b'), 'paint', chip=.5), m('tan', c('#d9a868', '#2b2140'), 'paint', chip=.45), m('black', '#22262a', 'paint', chip=.3), m('steel', '#aab4b8', 'steel'); glo = m('cyan', c('#35e6ff', '#a6ff2e'), 'glow', strength=5); yel, a1, a2 = m('yellow', '#f2b21f', 'paint', chip=.5), m('awn1', c('#ff5238', '#17131f'), 'cloth'), m('awn2', c('#fff6e4', '#f5d21c'), 'cloth')
        loop = lambda a, b, k, z, y=0: [(sx * x, sy * yy + y, z) for sx in (-1, 1) for sy in (-1, 1) for x, yy in ((a, b - k), (a - k, b))]
        hull(loop(.205, .155, .05, .075) + loop(.255, .2, .06, .14) + loop(.255, .2, .06, .2) + loop(.225, .175, .05, .375), olive, q(.01, 0)); hull(loop(.17, .13, .04, .05) + loop(.17, .13, .04, .09), blk, 0)
        # side armour with vents, belt of tan
        for s in (-1, 1):
            hull([(s * x, y, z) for x, y, z in ((.262, -.11, .13), (.262, .11, .13), (.25, -.13, .21), (.25, .13, .21), (.237, -.1, .34), (.237, .1, .34), (.285, -.1, .14), (.285, .1, .14), (.282, -.115, .205), (.282, .115, .205), (.258, -.085, .33), (.258, .085, .33))], tan, q(.006, 0))
            for y in (-.05, 0, .05): LOW and abs(y) > .01 or block((.012, q(.022, .07), .06), (s * .274, y, .265), (0, -s * .19, 0), blk, q(.002, 0))
            block((.01, .15, .013), (s * .287, 0, .168), (0, 0, 0), glo, q(.003, 0)); LOW or bolts([(s * .262, y, .318) for y in (-.075, .075)] + [(s * .283, y, .205) for y in (-.1, .1)], (s, 0, .15), .008, stl)
            # feet
            for y in (-1, 1): tube([(s * .17, y * .12, .1), (s * .25, y * .17, .1), (s * .285, y * .195, .05)], .026, blk, q(16, 6)); hull([(s * (.285 + x), y * .2 + d, z) for x, d, z in ((-.05, -.05, 0), (.055, -.05, 0), (.055, .05, 0), (-.05, .05, 0), (-.03, -.03, .055), (.03, -.03, .05), (.03, .03, .05), (-.03, .03, .055))], tan if y < 0 else olive, q(.007, 0)); LOW or bolts([(s * .285, y * .2, .052)], (0, 0, 1), .013, stl)
            # loudspeakers that call the raccoons
            d = Vector((s * .75, -1, .28)).normalized(); r = d.to_track_quat('Z', 'Y').to_euler(); p = Vector((s * .235, -.1, .395)); rod((s * .215, -.09, .36), p + d * .02, .012, mat=blk, seg=q(12, 5)); lathe_(q([(0, -.03), (.026, -.03), (.028, .015), (.034, .035), (.066, .09), (.07, .092), (.062, .092), (.03, .04), (0, .038)], [(0, -.03), (.027, -.028), (.032, .035), (.07, .092), (.028, .042), (0, .042)]), yel, q(36, 8), p, r); ball(.014, glo, p + d * .055, seg=q(16, 6))
        # front: a screen with a glowing cone, or the skull
        a = -.142; f = lambda x, z, y=0: Vector((x, -.2 + (z - .2) * .143 - y, z)); plate([(-.12, -.062), (.12, -.062), (.135, -.045), (.135, .05), (-.135, .05), (-.135, -.045)], .03, f(0, .222), (a, 0, 0), blk, q(.005, 0))
        if bad: lay(group(skull, .045, glo, blk, .012), f(0, .222, .0165), (a, 0, 0))
        else:
            lay(group(lambda: ([decal_(o, .008, k) for o, k in (([(-.024, -.002), (.024, -.002), (0, -.05)], m('amber', '#ffc04d', 'glow', strength=3)), (blob((0, .014), (.031, .02), 0, q(24, 8)), m('pinkglow', '#ff7ab8', 'glow', strength=3)), (blob((0, .034), (.016, .012), 0, q(18, 6)), m('pinkglow', '#ff7ab8')))], [decal_([(s * x, z) for x, z in ((.055, .025), (.085, -.004), (.055, -.033), (.055, -.018), (.069, -.004), (.055, .01))][::s], .008, glo) for s in (-1, 1)])), f(0, .222, .0165), (a, 0, 0))
        block((.34, .02, .03), f(0, .135, -.004), (0, 0, 0), yel, q(.004, 0)); [plate([(x - .02, -.015), (x, -.015), (x + .018, .015), (x - .002, .015)], .022, f(0, .135, -.002), (0, 0, 0), blk, 0) for x in np.linspace(-.13, .14, q(7, 5))]
        # striped awning with a scalloped edge
        n = 7; W = .46
        for i in range(n):
            x0 = -W / 2 + W * i / n; w = W / n
            def strip(u, v, x0=x0, w=w): x = x0 + u * w; B = q(.72, .5); k = min(max(v, 0) / B, 1); y = -.165 - .125 * k; z = .39 - .062 * k ** 1.3; drop = max(0, v - B) / (1 - B) * (.018 + .024 * S(PI * min(1, max(0, u)))); return x * (1 + .08 * k), y - drop * .1, z - drop
            slab(strip, q(12, 3), q(12, 2), .008, lambda i, j: 0, lambda i, j: 0, [(a1, a2)[i % 2]], False, 50, q(0, 2))
        for s in (-1, 1): rod((s * .2, -.18, .3), (s * .235, -.28, .33), .006, mat=stl, seg=q(10, 4))
        # hatch: collar, glow, four petals folded open
        lathe_(q([(.105, .37), (.172, .37), (.172, .395), (.16, .408), (.14, .408), (.14, .38), (.0, .378)], [(.172, .37), (.172, .395), (.14, .408), (.14, .38), (.0, .378)]), blk, q(64, 18)); lathe_(q([(.139, .395), (.151, .395), (.151, .4125), (.139, .4125)], [(.137, .395), (.154, .395), (.146, .418)]), glo, q(64, 18))
        for k in range(4): b = PI / 4 + k * PI / 2; back = k in (0, 1); L = [plate([(-.075, 0), (.075, 0), (.088, .03), (.05, .1), (-.05, .1), (-.088, .03)], .016, (0, 0, 0), (0, 0, 0), olive, q(.004, 0)), plate([(-.05, .018), (.05, .018), (.058, .034), (.033, .082), (-.033, .082), (-.058, .034)], .02, (0, .001, 0), (0, 0, 0), yel, q(.003, 0))]; lay(L, (.168 * C(b), .168 * S(b), .397), (0, 0, 0)); [setattr(o, 'matrix_world', Matrix.Translation((.168 * C(b), .168 * S(b), .397)) @ Euler((0, 0, b - PI / 2)).to_matrix().to_4x4() @ Euler((-.85 if back else -1.25, 0, 0)).to_matrix().to_4x4() @ Matrix.Translation(-Vector((.168 * C(b), .168 * S(b), .397))) @ o.matrix_world) for o in L]
        # back: syrup tanks, pipes, fan, antenna
        for x, k in ((-.1, m('tank1', c('#ff7ab8', '#a6ff2e'), 'paint', chip=.3)), (.1, m('tank2', c('#fff6e4', '#8a3fd1'), 'paint', chip=.3))):
            lathe_(q([(0, .1), (.05, .105), (.064, .125), (.064, .29), (.05, .315), (.02, .32), (.02, .335), (0, .335)], [(0, .1), (.062, .11), (.064, .29), (.03, .325), (0, .33)]), k, q(36, 9), (x, .235, 0)); [LOW or lathe_([(.063, z), (.068, z), (.068, z + .018), (.063, z + .018)], blk, 36, (x, .235, 0)) for z in (.145, .25)]; tube([(x, .235, .33), (x, .235, .365), (x * .9, .2, .385), (x * .8, .14, .375)], .012, blk, q(12, 4), spline=q(16, 4))
        rod((.0, .19, .24), (.0, .212, .238), .042, mat=blk, seg=q(28, 8)); LOW or [block((.075, .006, .008), (0, .214, .24), (0, k, 0), stl, .002) for k in (0, PI / 3, 2 * PI / 3)]
        rod((-.2, .14, .35), (-.235, .165, .62), .0065, .004, blk, seg=q(10, 4)); ball(.017, glo, (-.236, .166, .625), seg=q(18, 6))
    if part != 'base':
        waf, waf2 = m('waffle', c('#e8a24a', '#7f8f2c')), m('waffle2', c('#a8611f', '#4a5a1c')); pk, cr = (tox('swirl', '#9cf02c', .4) if bad else m('pink', '#ff6fae')), m('cream', c('#fff3e2', '#8a3fd1')); pk['glow'] = 0 # shaded, so the coils show; the goo that drips glows
        # waffle cup with a raised lattice
        prof = lambda v: .088 + .052 * v; z = lambda v: .375 + .115 * v; nu, nv = q(96, 18), q(40, 3)
        cell = (lambda i, j: int(((i + j * 1.2) % 8 < 1.6) or ((i - j * 1.2) % 8 < 1.6))) if not LOW else lambda i, j: (i + j) % 2
        grid([[((prof(j / nv) + (.004 if not LOW and cell(i, j) else 0)) * C(2 * PI * i / nu), (prof(j / nv) + (.004 if not LOW and cell(i, j) else 0)) * S(2 * PI * i / nu), z(j / nv)) for i in range(nu)] for j in range(nv + 1)], cell, [waf, waf2], True, 60); lathe_(q([(.13, .478), (.15, .483), (.153, .497), (.142, .506), (.0, .5)], [(.13, .478), (.154, .49), (.142, .506), (.0, .5)]), waf, q(64, 18))
        # one long rope of soft serve, two flavours side by side
        n, turns = q(260, 48), 4.1; P = []
        for i in range(n + 1): u = i / n; k = 2 * PI * turns * u - .6; R = .104 * (1 - u) ** .8; P.append((R * C(k), R * S(k), .535 + .24 * u ** .92 + .03 * max(0, u - .9) * 10))
        tube(P, [.057, .057, .053, .048, .042, .036, .029, .02, .004], [pk, cr], q(20, 6), pick=lambda u, v: int(v >= .5), ridge=q(-.13, 0)); rod((0, 0, .5), (0, 0, .75), .1, .02, cr, seg=q(24, 8))
        tube([(.0, 0, .8), (.006, 0, .815), (.022, .004, .85)], .0035, m('stem', '#5a7a2a'), q(8, 3)); ball(.03, m('cherry', c('#d3122c', '#4a1c7a'), rough=.06), (0, 0, .805), seg=q(32, 9))
        L = [tube([(0, 0, 0), (0, 0, .24)], .0165, [waf, waf2], q(24, 6), pick=lambda u, v: 0)] if LOW else [rod((0, 0, 0), (0, 0, .24), .016, mat=waf), tube([(.0165 * C(t), .0165 * S(t), .004 + t * .0076) for t in np.linspace(0, 30, 160)], .0032, waf2, 6)]; lay(L, (.075, .03, .56), (-.15, .5, 0))
        n = q(46, 11) # sprinkles
        for i in range(n):
            u = .02 + .72 * (i + .5) / n; j = u * (len(P) - 1); p = Vector(P[int(j)]); r = np.interp(u, np.linspace(0, 1, 9), [.057, .057, .053, .048, .042, .036, .029, .02, .004]); o = Vector((p.x, p.y, 0)).normalized(); d = (o + Vector((0, 0, .55 + .5 * S(i * 5)))).normalized(); t = d.cross(Vector((S(i * 2.1), C(i * 1.3), .7))).normalized() * q(.0095, .014); p = p + d * r * .97; rod(p - t, p + t, q(.0042, .0065), mat=(m('sp1', c('#38b6c9', '#d6ff6e')), m('sp2', c('#ffd23c', '#f4ffe0')), m('sp3', c('#ff4040', '#c56bff')))[i % 3], seg=q(8, 3))
        if bad: bubbles([(-.1, -.09, .62, .026), (.1, -.08, .66, .021), (-.06, -.06, .73, .017), (.02, -.15, .585, .02), (-.13, .05, .6, .02), (.08, .12, .62, .026)], tox('bub', '#d6ff6e')); [tube([(R_ * C(k), R_ * S(k), .52), (.165 * C(k), .165 * S(k), .5), (.166 * C(k), .166 * S(k), e)], [.018, .02, .014, .019], tox('goo', '#9cf02c', .4), q(14, 6), spline=q(16, 3)) for k, e, R_ in ((-1.9, .43, .12), (-1.1, .45, .12), (.4, .44, .12), (2.6, .43, .12))]

# ------------------------------------------------------------------ c: the crab waiter
TRAY = Vector((.155, .0, .485))
def crab(bad, part):
    c = lambda good, ill: ill if bad else good
    if part != 'food':
        red, dk, belly = m('shell', c('#f0452a', '#7a3fc0'), 'bone', rough=.28), m('shell2', c('#b52518', '#472080'), 'bone', rough=.3), m('belly', c('#ffd9a0', '#c9a6ee'), 'bone', rough=.35); wht, blk, stl = m('white', '#fffaf0'), m('black', '#17151c', 'plastic', rough=.2), m('silver', '#dfe7ea', 'steel', game='#d3dee4', rough=.2); glove = m('glove', '#ffcf24', 'rubber') if bad else red
        X = -.07; rr = Vector((.205, .15, .1)); cen = Vector((X, 0, .19))
        def shape(P):
            D = P / np.linalg.norm(P, axis=1)[:, None]; Q = D * np.array(rr); a = np.arctan2(D[:, 1], D[:, 0]); Q[:, 2] = np.where(D[:, 2] > 0, Q[:, 2] * 1.15, Q[:, 2] * .85); k = 1 + .06 * np.exp(-(D[:, 2] / .22) ** 2) * (np.cos(a * 14) > .2) * (D[:, 1] > -.75) * (0 if LOW else 1); Q[:, :2] *= k[:, None]; Q[:, 0] *= 1 + .1 * D[:, 1]
            return Q + np.array(cen)
        orb(1, [belly, red], lambda u, v: int(v > .43), q(112, 18), q(56, 8), shape)
        on = lambda a, b: cen + Vector((C(a) * C(b) * rr.x * (1 + .1 * S(a)), S(a) * C(b) * rr.y, S(b) * rr.z * 1.15)) # a: round (-PI/2 = front), b: up
        for a, b, r in ((.3, .85, .026), (1.5, .8, .034), (2.7, .8, .028), (.9, .35, .02), (2.2, .35, .022), (-.1, .45, .018), (3.3, .45, .02))[:q(7, 5)]: ball(r, dk, on(a, b) - Vector((0, 0, r * .35)), (1, 1, .55), q(24, 7))
        # legs: three each side
        for s in (-1, 1):
            for i, a in enumerate((-.35, .1, .55)): d = Vector((s * C(a), S(a), 0)); p = cen + Vector((d.x * .17, d.y * .13, -.03)); k = p + d * .115 + Vector((0, 0, .055)); f = k + d * .075 + Vector((0, 0, -.13)); e = Vector((*(p + d * (.215 + .01 * i)).xy, 0)); tube([p, p.lerp(k, .5) + Vector((0, 0, .008)), k], [.028, .03, .024], red, q(16, 5), spline=q(10, 2)); LOW or ball(.026, dk, k, seg=18); tube([k, f + Vector((0, 0, .02)), e], [.024, .022, .003], [red, dk], q(16, 5), spline=q(14, 3), pick=lambda u, v: int(u > .6))
        # eyes on stalks, watching the tray (or you)
        for s in (-1, 1): e = Vector((X + s * .068, -.135, .36 + (.012 if s > 0 else 0))); tube([(X + s * .05, -.11, .24), (X + s * .062, -.13, .3), e], [.019, .016, .018], red, q(14, 6), spline=q(10, 2)); ball(.047, wht, e, seg=q(32, 10)); look = Vector((.16, -.95, .28) if not bad else (.05, -1, .05)).normalized(); ball(.023, blk, e + look * .03, seg=q(24, 8)); ball(.007, wht, e + look * .05 + Vector((-.008, 0, .008)), seg=q(12, 5)); o = place(orb(.051, [red], lambda u, v: 0, q(28, 8), q(14, 4), lambda P: P), e, (0, 0, 0)); cut_lid(o, e, -.35 * s if not bad else .3 * s, .012 if not bad else .02)
        ny = -.158
        if not bad: # curled moustache, shirt front, bow tie
            for s in (-1, 1): tube([(X + s * .004, ny - .008, .215), (X + s * .04, ny - .012, .202), (X + s * .085, ny + .004, .208), (X + s * .112, ny + .012, .236), (X + s * .098, ny + .006, .255)], [.013, .018, .012, .008, .003], blk, q(12, 4), spline=q(24, 5))
            plate([(-.055, .045), (.055, .045), (.03, -.05), (0, -.062), (-.03, -.05)], .012, (X, ny + .024, .135), (.62, 0, 0), wht, q(.003, 0)); [LOW or ball(.006, blk, (X, ny + .017 + .7 * (.135 - z), z), seg=12) for z in (.128, .1)]
        else: # gas mask with two filter cans
            lathe_([(.075, -.02), (.078, 0), (.062, .035), (.036, .055), (.036, .066), (0, .066)], blk, q(40, 12), (X, ny + .03, .21), (PI / 2 + .1, 0, 0)); lathe_([(0, 0), (.028, 0), (.028, .012), (0, .012)], m('fil', '#a6ff2e', 'glow', strength=2.5), q(24, 8), (X, ny - .034, .203), (PI / 2 + .1, 0, 0))
            for s in (-1, 1): d = Vector((s * .75, -1, -.35)).normalized(); r = d.to_track_quat('Z', 'Y').to_euler(); p = Vector((X + s * .045, ny - .005, .195)); lathe_([(0, 0), (.024, 0), (.024, .02), (.036, .022), (.036, .06), (.03, .064), (0, .064)], stl, q(32, 9), p, r); lathe_([(.0365, .034), (.039, .034), (.039, .048), (.0365, .048)], m('fil2', '#ffcf24'), q(32, 9), p, r)
            tube([on(a, .3) + Vector((C(a), S(a), .3)) * .004 for a in np.linspace(-1.1, 2 * PI - 2.04, q(40, 12))], .009, blk, q(8, 4))
        bow = m('bow', c('#17151c', '#a6ff2e')); by, bz = (ny - .012, .172) if not bad else (ny + .0, .125)
        for s in (-1, 1): hull([(X + s * x, by + y, bz + z) for x, y, z in ((.004, -.008, .009), (.004, -.008, -.009), (.004, .01, .009), (.004, .01, -.009), (.052, -.013, .028), (.052, -.013, -.028), (.052, .012, .024), (.052, .012, -.024))], bow, q(.005, 0))
        ball(.0135, bow, (X, by - .004, bz), seg=q(16, 6))
        # serving arm: bent, palm flat under the tray, pincers spread along its underside
        def pincer(size, gap, mt): # opens toward +z, grows from the origin
            k = size; orb(1, [mt], lambda u, v: 0, q(40, 7), q(24, 4), lambda P: P * np.array((.052, .036, .058)) * k + np.array((0, 0, .045 * k))); tube([(-.018 * k, 0, .07 * k), (-(.045 + gap) * k, 0, .115 * k), (-(.035 + gap) * k, 0, .165 * k), (-.004 * k - gap * .6 * k, 0, .2 * k)], [.034 * k, .032 * k, .022 * k, .003], [mt, wht if not bad else mt], q(16, 5), spline=q(18, 4)); tube([(.022 * k, 0, .07 * k), (.05 * k + gap * k, 0, .11 * k), (.046 * k + gap * k, 0, .145 * k), (.018 * k + gap * .5 * k, 0, .172 * k)], [.026 * k, .024 * k, .017 * k, .003], mt, q(16, 5), spline=q(18, 4))
            if bad: lathe_([(.03 * k, -.028 * k), (.042 * k, -.03 * k), (.045 * k, -.018 * k), (.036 * k, .01 * k)], mt, q(24, 8))
        t = TRAY; sh, el, wr = Vector((X + .165, -.045, .215)), Vector((.235, -.06, .275)), Vector((.17, -.015, .355)); tube([sh, (sh + el) / 2, el], [.03, .032, .028], red, q(16, 6), spline=q(10, 2)); ball(.032, dk, el, seg=q(20, 7)); tube([el, wr], [.027, .031], red, q(16, 6)); lay(group(pincer, .85, .022, glove), wr - Vector((0, 0, .035 if LOW else 0)), (.0, -.08, .25)) # lower in the game mesh, where the thin tray would let the tips through
        # the tray
        lathe_(q([(0, 0), (.17, .0), (.195, .012), (.218, .018), (.222, .026), (.214, .029), (.19, .022), (.165, .01), (0, .009)], [(0, 0), (.18, .0), (.224, .026), (.17, .011), (0, .009)]), stl, q(96, 20), t); LOW or tube([(t.x + .2205 * C(a), t.y + .2205 * S(a), t.z + .0245 + .0015 * S(a * 40)) for a in np.linspace(0, 2 * PI, 320)[:-1]], .0055, stl, 8, True)
        ruffle_ = m('doily', c('#fffaf0', '#17131f'), 'cloth', game='#fffaf0'); lathe_(q([(0, 0), (.13, 0), (.148, .004), (.148, .007), (0, .004)], [(.148, 0), (.148, .007), (0, .005)]), ruffle_, q(64, 14), t + Vector((0, 0, .0095)))
        # other arm: a napkin over it, or a warning sign
        sh, el, wr = Vector((X - .165, -.045, .21)), Vector((-.33, -.1, .25)), Vector((-.325, -.19, .3)) if not bad else Vector((-.34, -.15, .33)); tube([sh, (sh + el) / 2 + Vector((0, 0, .01)), el], [.03, .032, .028], red, q(16, 6), spline=q(10, 2)); ball(.032, dk, el, seg=q(20, 7)); tube([el, wr], [.028, .03], red, q(16, 6)); lay(group(pincer, .95, .012, glove), wr, (.35, -.1, .5) if not bad else (0, 0, .3))
        if not bad:
            nap, st = m('napkin', '#fffaf0', 'cloth'), m('stripe', '#38a6c9', 'cloth'); a0 = (sh + el) / 2 + Vector((-.025, -.01, .012))
            def cloth(u, v): x = (u - .5) * .085; s = (v - .5) * .27; k = min(abs(s) / .04, 1) * PI / 2; side = math.copysign(1, s); y = side * (.041 * S(k)) + side * .012 * S(u * 9) * max(0, abs(s) - .04) * 6; z = .036 * C(k) - max(0, abs(s) - .04) ; return a0.x + x, a0.y + y, a0.z + z + .004
            slab(cloth, q(24, 2), q(40, 10), .006, lambda i, j: int(j in ((3, 4, 36, 35) if not LOW else (1, 8))), lambda i, j: int(j in ((3, 4, 36, 35) if not LOW else (1, 8))), [nap, st], False, 60, q(0, 2))
        else:
            top = wr + Vector((-.012, -.02, .1)); rod(wr + Vector((0, -.012, -.09)), top + Vector((0, 0, .0)), .009, mat=m('stick', '#8a5a2c', 'wood'), seg=q(12, 5)); L = group(lambda: (plate([(-.088, -.068), (.088, -.068), (.1, -.055), (.012, .105), (-.012, .105), (-.1, -.055)], .016, (0, 0, 0), (0, 0, 0), m('fil2', '#ffcf24'), q(.004, 0)), [decal_([(-.074, -.055), (.074, -.055), (0, .082)], .02, blk), lay([decal_([(-.074, -.055), (.074, -.055), (0, .082)], .02, blk)], (0, 0, 0), (0, 0, PI))], lay(group(skull, .031, m('bone', '#f4ffe0'), blk, .008), (0, -.0135, -.018)), lay(group(skull, .031, m('bone', '#f4ffe0'), blk, .008), (0, .0135, -.018), (0, 0, PI)))); lay(L, top + Vector((0, -.004, .06)), (-.15, .12, .1))
    if part != 'base':
        bun, patty, leaf, chz, tom, seed = m('bun', c('#e8953a', '#7f8f2c')), m('patty', c('#6b3318', '#3a2350'), 'bone', rough=.45), m('leaf', c('#5cb531', '#9a4fe0')), (tox('goo', '#9cf02c') if bad else m('cheese', '#ffc423')), m('tomato', c('#e5301f', '#b14be8')), m('sesame', c('#fff0c4', '#d6ff6e'))
        def burger():
            sg = q(64, 16); lathe_(q([(0, 0), (.125, 0), (.14, .012), (.142, .032), (.13, .044), (0, .044)], [(0, 0), (.13, 0), (.142, .03), (0, .044)]), bun, sg); ruffle(.166, leaf, .014, 9, .056, sag=.01); lathe_(q([(0, .056), (.138, .058), (.15, .07), (.15, .088), (.138, .1), (0, .1)], [(0, .056), (.148, .062), (.148, .096), (0, .1)]), patty, sg); cheese(.124, chz, .106, .5, .05); [rod((x, y, .108), (x, y, .124), .062, mat=tom, seg=q(32, 7), bevel=q(.004, 0)) for x, y in ((-.066, -.05), (.07, -.045), (.0, .07))]
            lathe_(q([(0, .124), (.135, .124), (.15, .135), (.15, .152), (.138, .18), (.112, .206), (.075, .225), (.035, .234), (0, .236)], [(0, .124), (.148, .127), (.15, .152), (.132, .188), (.08, .223), (0, .236)]), bun, sg)
            n = q(46, 13)
            for i in range(n): r = math.sqrt((i + .4) / n) * .9; a = i * 2.399; z = .148 + .09 * math.sqrt(max(0, 1 - (r * .93) ** 2)); o = ball(q(.0072, .0095), seed, (0, 0, 0), (1.35, .8, .55), q(12, 5)); lay([o], (.148 * r * C(a), .148 * r * S(a), z + (.004 if bad else 0)), (-.9 * r * S(a) * -1, .9 * r * C(a), 0)) if not (bad and r < .7) else bpy.data.objects.remove(o)
            if bad: lay([slime((.149, .149, .093), drips(5, .62, .75, 1.2), chz, q(100, 20), q(24, 5))], (0, 0, .145)); bubbles([(-.05, -.09, .235, .026), (.06, -.07, .245, .02), (-.1, .03, .225, .021), (.09, .05, .23, .028), (.015, -.12, .205, .016)], tox('bub', '#d6ff6e'))
            lay(group(flag, .13, m('stickf', '#e9c98f', 'wood'), m('flag', c('#38a6c9', '#17131f'), 'cloth'), bad, m('bone', '#f4ffe0'), m('pit', '#17131f'), None if bad else m('olive', '#7d9c2f')), (0, 0, .232), (.04, -.06, .1))
        lay(group(burger), TRAY + Vector((0, 0, .0165)), (0, 0, .3))
def cut_lid(o, e, tilt, up):
    """Keeps the top of a shell over an eye: a heavy eyelid."""
    bm = bmesh.new(); bm.from_mesh(o.data); n = Vector((S(tilt), -.35, 1)).normalized(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=n * up, plane_no=n, clear_inner=True); bmesh.ops.triangle_fill(bm, edges=[x for x in bm.edges if len(x.link_faces) == 1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

A = {'a': (basket, (-.42, -1, .5)), 'b': (bunker, (-.5, -1, .42)), 'c': (crab, (-.32, -1, .34))}
def build(f, bad, part, low): # a fresh scene each time, so materials are made again
    global LOW; LOW = low; M.clear(); f(bad, part)
if __name__ == '__main__':
    draft = '--draft' in sys.argv; a = [x for x in sys.argv[1:] if x[0] != '-']; V = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; ids = [x for x in a if x not in V] or [w + '_' + k for w in ('snack', 'poison') for k in 'abc']
    for id in ids:
        w, k = id.split('_'); f, hero = A[k]
        for v in V:
            if v == 'game': [shoot(id + s, lambda p=p: build(f, w == 'poison', p, True), ['game'], budget=n) for s, p, n in (('', 'base', {'a': 1350, 'b': 1450, 'c': 1800}[k]), ('_food', 'food', {'a': 1250, 'b': 1050, 'c': 700}[k]))]
            else: shoot(id, lambda: build(f, w == 'poison', 'all', False), [v], hero=hero, roll=0, draft=draft)
