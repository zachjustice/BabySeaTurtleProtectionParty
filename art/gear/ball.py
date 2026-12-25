"""Thrown balls, centre at the origin. a: striped beach ball, b: furious pufferfish, c: naval mine painted like a beach ball (chain and grip hang toward -z)."""
from gear import *
PI = math.pi
def orb(r, mats, pick, nu=96, nv=48, shape=None):
    """Sphere round z with a material per face. pick(longitude 0..1, latitude 0 bottom..1 top) -> index into mats. shape(points) moves them."""
    bm = bmesh.new(); g = []
    for j in range(nv + 1):
        a = PI * j / nv; row = [(r * math.sin(a) * math.cos(2 * PI * i / nu), r * math.sin(a) * math.sin(2 * PI * i / nu), -r * math.cos(a)) for i in range(nu if 0 < j < nv else 1)]; g.append(row)
    P = np.array(sum(g, []), float); P = shape(P) if shape else P; V = [bm.verts.new(p) for p in P]; k = 0; R = []
    for row in g: R.append(V[k:k + len(row)]); k += len(row)
    for j in range(nv):
        a, b = R[j], R[j + 1]
        for i in range(nu):
            q = [a[i % len(a)], a[(i + 1) % len(a)], b[(i + 1) % len(b)], b[i % len(b)]]; q = [v for n, v in enumerate(q) if v not in q[:n]]; f = bm.faces.new(q); f.material_index = pick((i + .5) / nu, (j + .5) / nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, 'orb', None, smooth_angle=60); [o.data.materials.append(m) for m in mats]; return o
def decal(outline, dir, surf, mat, up=(0, 0, 1), lift=.003, cell=.03):
    """A flat outline [(u, v)...] in metres, wrapped on a curved surface. surf: radius, or function direction -> radius."""
    n = Vector(dir).normalized(); u = Vector(up).cross(n).normalized(); v = n.cross(u); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline]); w = max(max(abs(x), abs(y)) for x, y in outline)
    for ax in range(2):
        for i in range(-int(w / cell), int(w / cell) + 1): c = [0, 0, 0]; c[ax] = i * cell + 1e-4; no = [0, 0, 0]; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=no)
    e = [x for x in bm.edges if len(x.link_faces) == 1]; ex = bmesh.ops.extrude_edge_only(bm, edges=e); low = {x for x in ex['geom'] if isinstance(x, bmesh.types.BMVert)}
    for q in bm.verts: d = (n * (surf if np.isscalar(surf) else surf(n)) + u * q.co.x + v * q.co.y).normalized(); q.co = d * ((surf if np.isscalar(surf) else surf(d)) + (-.004 if q in low else lift))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'decal', mat, smooth_angle=40)
def blob(c, r, rot=0, n=18): return [(c[0] + r[0] * math.cos(t) * math.cos(rot) - r[1] * math.sin(t) * math.sin(rot), c[1] + r[0] * math.cos(t) * math.sin(rot) + r[1] * math.sin(t) * math.cos(rot)) for t in np.linspace(0, 2 * PI, n, endpoint=False)]
def turtle(s=1):
    """Sea turtle seen from above, as outlines: shell, head, flippers."""
    flip = lambda L: [(-x, y) for x, y in L][::-1]; f = [tuple(p) for p in kit.spline([(.3, .5, 0), (.62, .78, 0), (1.02, .5, 0), (1.2, -.12, 0), (.88, .18, 0), (.42, .12, 0)], 22)[:, :2]]; b = [tuple(p) for p in kit.spline([(.3, -.5, 0), (.56, -.72, 0), (.66, -1.02, 0), (.34, -.9, 0), (.14, -.72, 0)], 14)[:, :2]]
    return [[(x * s, y * s) for x, y in L] for L in (blob((0, 0), (.52, .74), 0, 28), blob((0, 1.0), (.2, .27)), f, flip(f), b, flip(b))]
def star(r, k=.42, n=5, rot=0): return [((r if i % 2 == 0 else r * k) * math.sin(rot + i * PI / n), (r if i % 2 == 0 else r * k) * math.cos(rot + i * PI / n)) for i in range(2 * n)]

def beach():
    R = .275; ms = [mat('coral', '#ff4f38', 'plastic', rough=.16), mat('white', '#fffaf0', 'plastic', rough=.16), mat('teal', '#0fa5b0', 'plastic', rough=.16), mat('sun', '#ffb81f', 'plastic', rough=.16), mat('navy', '#143f63', 'plastic', rough=.18)]
    seq = [4, 1, 2, 1, 3, 1, 0, 1]; n = len(seq)
    for m in ms: b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .05; b.inputs['Subsurface Weight'].default_value = .08
    def puff(P): # every panel bulges a little between its welded seams, with small puckers near the poles
        q = np.linalg.norm(P, axis=1); f = np.arctan2(P[:, 1], P[:, 0]) / (2 * PI) * n; s = np.abs(f - np.round(f)); z = np.abs(P[:, 2]) / q; k = 1 - .022 * np.exp(-(s / .07) ** 2) - .007 * np.sin(f * 2 * PI * 4) * np.clip(z - .72, 0, 1) * 3 * (z < .97); return P * k[:, None]
    orb(R, ms, lambda u, v: seq[int(u * n) % n], n * 16, 64, puff)
    # welded end caps, seams' lips, valve
    for s, m in ((1, ms[0]), (-1, ms[2])):
        decal(blob((0, 0), (.088, .088), 0, 40), (0, .001, s), R * .994, ms[1], (0, 1, 0), .004); decal(blob((0, 0), (.066, .066), 0, 40), (0, .001, s), R * .994, m, (0, 1, 0), .0075); decal(star(.05), (0, .001, s), R * .994, ms[1], (0, 1, 0), .011, .02)
    d = Vector((math.cos(2 * PI * 5.5 / 8), math.sin(2 * PI * 5.5 / 8), 0)); front = Vector((d.x, d.y, .12)).normalized()
    for o in turtle(.075): decal(o, front, R * 1.0, ms[2], lift=.004)
    for o in (blob((0, .03), (.012, .014), 0, 6), blob((0, -.004), (.014, .014), 0, 6), blob((0, -.036), (.012, .012), 0, 6), blob((.022, .012), (.008, .012), 0, 6), blob((-.022, .012), (.008, .012), 0, 6), blob((.022, -.021), (.008, .012), 0, 6), blob((-.022, -.021), (.008, .012), 0, 6)): decal(o, front, R, ms[1], lift=.0065)
    v = Vector((math.cos(2 * PI * 6.5 / 8 + .24), math.sin(2 * PI * 6.5 / 8 + .24), .62)).normalized(); r = v.to_track_quat('Z', 'Y').to_euler(); p = v * (R - .004); clear = mat('valve', '#e6eef0', 'plastic', rough=.12)
    lathe([(.0, 0), (.03, 0), (.03, .006), (.022, .009), (.013, .012), (.011, .034), (.014, .036), (.014, .042), (0, .042)], p, r, clear, 24); q = v.cross(Vector((0, 0, 1))).normalized(); cable([p + v * .012 + q * .012, p + v * .02 + q * .035, p + v * .016 + q * .055], .003, clear, 10); place(lathe([(0, 0), (.011, 0), (.011, .012), (.007, .015), (0, .015)], mat=clear, seg=16), p + v * .008 + q * .06, r)

def puffer():
    back, belly, spot, fin, spk, eye, pup, dark, lip, tooth = mat('back', '#12938f', 'bone', rough=.32), mat('belly', '#fff0cf', 'bone', rough=.34), mat('spot', '#0b4a5c', 'bone', rough=.35), mat('fin', '#ff7a2b', 'bone', rough=.4), mat('spike', '#ffd45a', 'bone', rough=.35), mat('eye', '#ffffff', 'plastic', rough=.08), mat('pupil', '#120d14', 'plastic', rough=.05), mat('mouth', '#5b1424', 'bone'), mat('lip', '#ff8f6b', 'bone', rough=.25), mat('tooth', '#fffdf2', 'plastic')
    R = .262; rad = lambda d: R * (1 + .02 * math.cos(3 * d[2]) - .05 * max(0, d[2]) ** 3)
    def shape(P): D = P / np.linalg.norm(P, axis=1)[:, None]; r = np.array([rad(d) for d in D]); w = kit.fbm(D, 5, 3) * .006; return D * (r + w)[:, None]
    orb(R, [belly, back], lambda u, v: int(v > .467), 120, 60, shape)
    rot = lambda a, b: Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) # a: round from the face, b: up
    for a, b, s in ((.0, .95, .042), (.62, .82, .034), (-.62, .84, .03), (1.35, .4, .05), (-1.35, .42, .048), (2.0, .75, .045), (-2.05, .7, .05), (2.5, .2, .036), (-2.55, .22, .04), (3.1, 1.0, .05), (.3, 1.35, .03), (1.75, .1, .026), (-1.75, .1, .028), (2.75, .62, .026)): decal(blob((0, 0), (s, s * .82), a), rot(a, b), rad, spot, lift=.003, cell=.025)
    # spikes, spread evenly, none on the face
    n = 92
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; f = i * PI * (3 - 5 ** .5); d = Vector((math.cos(f) * math.sqrt(1 - z * z), math.sin(f) * math.sqrt(1 - z * z), z)); face = d.dot(Vector((0, -1, .08)).normalized())
        if face > .74 or d.y > .93 or (abs(d.x) > .9 and abs(d.z) < .22): continue
        up = z > -.1; L = .088 if up else .062; rod(d * (R - .012), d * (R + L), .0215 if up else .017, .0012, spk if up else fin, seg=10); lathe([(.031 if up else .024, -.006), (.026 if up else .02, .005), (.018, .012)], d * (R - .003), d.to_track_quat('Z', 'Y').to_euler(), back if up else belly, 12)
    # face: bulging eyes, slammed brows, howling mouth with a beak
    for s in (-1, 1):
        c = Vector((s * .1, -.216, .085)); place(ball(.078, back, seg=32), c + Vector((s * .004, .016, 0)), (0, 0, 0), (1, .8, 1)); ball(.066, eye, c + Vector((0, -.02, 0)), seg=32); ball(.031, pup, c + Vector((-s * .014, -.066, -.006)), (1, .75, 1), 24); ball(.009, eye, c + Vector((-s * .004, -.092, .01)), seg=12)
        # brow: a thick lid slanting down toward the nose
        sculpt(lambda P, s=s: kit.limb(P, [(s * .19, -.21, .172), (s * .11, -.292, .142), (s * .028, -.305, .068)], [.018, .031, .024], 14)[0], (min(s * .23, 0), -.36, .02), (max(s * .23, 0), -.15, .23), 70, 'brow', spot)
    lathe([(.05, -.012), (.068, -.004), (.074, .012), (.066, .026), (.05, .026), (.044, .01)], (0, -.254, -.062), (PI / 2 - .1, 0, 0), lip, 36).scale = (1.12, 1, 1); place(ball(.056, dark, seg=28), (0, -.242, -.064), (0, 0, 0), (1.1, .55, 1))
    for s in (-1, 1): block((.034, .02, .036), (s * .0185, -.272, -.035), (.12, 0, 0), tooth, .006); block((.03, .02, .026), (s * .0165, -.268, -.097), (-.12, 0, 0), tooth, .006)
    # fins: fans of soft rays
    def fan(root, dirs, t, m=fin):
        for i, (a, b) in enumerate(zip(dirs, dirs[1:])): a, b = Vector(a), Vector(b); m1 = (a + b) / 2; root_ = Vector(root); nn = a.cross(b).normalized() * t; hull([root_ + nn, root_ - nn, root_ + a + nn * .3, root_ + a - nn * .3, root_ + b + nn * .3, root_ + b - nn * .3, root_ + m1 * 1.1], m, .002)
        for a in dirs: a = Vector(a); rod(Vector(root), Vector(root) + a * 1.05, .009, .005, spot, seg=8)
    for s in (-1, 1): fan((s * .245, -.02, -.01), [(s * .1, .02, .11), (s * .15, .035, .06), (s * .165, .04, 0), (s * .14, .035, -.06), (s * .085, .02, -.1)], .008)
    rod((0, .22, 0), (0, .33, .0), .06, .034, back, seg=20); fan((0, .31, 0), [(0, .1, .13), (0, .15, .07), (0, .155, 0), (0, .15, -.07), (0, .1, -.13)], .011)
    fan((0, .13, .2), [(0, .0, .14), (0, .055, .13), (0, .105, .1), (0, .13, .05)], .009)

def link(c, axis, side, m, l=.05, w=.032, r=.0105):
    a, s = Vector(axis).normalized(), Vector(side).normalized(); L = [(math.cos(t) * w, math.sin(t) * w + (l * .5 if math.sin(t) > 0 else -l * .5)) for t in np.linspace(.001, 2 * PI - .001, 22)]; return cable([Vector(c) + s * x + a * y for x, y in L] + [Vector(c) + s * L[0][0] + a * L[0][1]], r, m, 44)
def mine():
    R = .262; red, crm, nav, dk, stl, brs, rope = mat('red', '#e2412c', 'paint', chip=.42, grime=.3, edge=.012), mat('cream', '#fff0cc', 'paint', chip=.4, grime=.32, edge=.012), mat('navy', '#1f5f8f', 'paint', chip=.42, grime=.3, edge=.012), mat('iron', '#2c3338', 'paint', chip=.6, grime=.4), mat('steel', '#c2ccd0', 'steel'), mat('brass', '#e8b040', 'brass'), mat('rope', '#e6cf9c', 'cloth')
    orb(R, [red, crm, nav, dk], lambda u, v: 3 if v > .93 or v < .07 else (0, 1, 2, 1)[int(u * 8) % 4], 128, 60)
    # riveted seams between the panels
    for i in range(8):
        f = 2 * PI * i / 8; d = lambda t: Vector((math.cos(f) * math.cos(t), math.sin(f) * math.cos(t), math.sin(t)))
        for s in (-1, 1): cable([d(s * t) * (R + .001) for t in np.linspace(.13, 1.3, 8)], .0065, dk, 14)
    # bolted belt
    lathe([(R - .01, -.034), (R + .012, -.03), (R + .012, -.008), (R + .02, -.006), (R + .02, .006), (R + .012, .008), (R + .012, .03), (R - .01, .034)], mat=dk, seg=64)
    for i in range(16):
        f = 2 * PI * (i + .5) / 16; d = Vector((math.cos(f), math.sin(f), 0))
        for z in (-.019, .019): bolts([d * (R + .01) + Vector((0, 0, z))], d, .0095, stl)
    # horns
    for lat, n, off in ((.68, 4, .5), (-.68, 4, .5), (0, 4, 0)):
        for i in range(n):
            f = 2 * PI * (i + off) / n + PI / 8 * 0; d = Vector((math.cos(f) * math.cos(lat), math.sin(f) * math.cos(lat), math.sin(lat))); base = R + (.018 if lat == 0 else -.002); r = d.to_track_quat('Z', 'Y').to_euler()
            lathe([(0, -.01), (.05, -.01), (.05, .008), (.044, .014), (.031, .016), (.03, .05), (0, .05)], d * base, r, dk, 28); lathe([(.026, .045), (.026, .062), (.022, .078), (.012, .088), (0, .09)], d * base, r, brs, 24)
            t = d.orthogonal().normalized(); [bolts([d * (base + .008) + (t * math.cos(k) + d.cross(t) * math.sin(k)) * .04], d, .006, stl) for k in np.linspace(0, 2 * PI, 6, endpoint=False)]
    # top cap, warning star
    lathe([(0, 0), (.075, -.004), (.075, .012), (.066, .02), (.03, .022), (.028, .034), (0, .036)], (0, 0, R - .008), mat=stl, seg=32); bolts([(math.cos(k) * .054, math.sin(k) * .054, R + .008) for k in np.linspace(0, 2 * PI, 8, endpoint=False)], (0, 0, 1), .009, dk)
    # shackle, chain, wrapped grip
    lathe([(0, 0), (.07, .002), (.07, -.014), (.04, -.022), (.036, -.03), (0, -.03)], (0, 0, -R + .008), mat=stl, seg=32); z = -R - .045
    for i in range(3): link((0, 0, z - i * .062), (0, 0, 1), ((1, 0, 0), (0, 1, 0))[i % 2], stl if i % 2 else dk, .045, .027, .0115)
    e = z - 2 * .062 - .045; lathe([(0, .02), (.018, .018), (.032, .004), (.032, -.012), (.022, -.016)], (0, 0, e), mat=stl, seg=24); rod((0, 0, e), (0, 0, e - .25), .021, mat=dk, seg=20); [lathe([(.02, -.011), (.031, 0), (.02, .011)], (0, 0, e - .03 - i * .0195), (.12 * (-1) ** i, 0, 0), rope, 18) for i in range(10)]; lathe([(.02, .012), (.036, .008), (.04, -.008), (.03, -.024), (0, -.03)], (0, 0, e - .245), mat=red, seg=24)
    print('grip', e - .03, e - .22)
if __name__ == '__main__': main({'ball_a': (beach, {'roll': -18, 'hero': (-.35, -1, .42)}), 'ball_b': (puffer, {'roll': -8, 'hero': (-.42, -1, .22)}), 'ball_c': (mine, {'roll': -24, 'hero': (-.5, -1, .35)})})
