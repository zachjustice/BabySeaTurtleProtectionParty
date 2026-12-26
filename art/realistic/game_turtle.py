"""The horror turtle as a game model. python3 game_turtle.py [size]. The finished sculpt is kept in /work/game/turtle_high.blend; delete that file after changing turtle_horror.py."""
from game import *
from turtle_horror import *
from turtle_horror import tube as limb
OUTG = os.environ.get('GAME_OUT', '/work/game'); HIGH = '/work/game' + '/turtle_high.blend'; SIZE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2048; t0 = time.time()
if not os.path.exists(HIGH): reset(); real(list(build().children_recursive)); bpy.ops.wm.save_as_mainfile(filepath=HIGH)
bpy.ops.wm.open_mainfile(filepath=HIGH)
for o in list(bpy.data.objects):
    if not o.name.startswith('real_'): bpy.data.objects.remove(o)
G = lambda *n: [o for o in bpy.data.objects if o.name.split('.')[0][5:] in n]
# ------------------------------------------------------------------ teeth and drool, made for the game
def horns(H, seg, rings, name, mat=None, shape=lambda t: (1 - t) ** .72 * (1 + .30 * max(0, 1 - t / .16) ** 2)):
    """Curved closed cones. H: (root, way, bend, length, radius, turn, wide). Every cone has its own flat patch of uv sheet. Point data: t, 0 at the root and 1 at the tip."""
    V, F, U, T = [], [], [], []
    for p, d, b, L, R, w, wide in H:
        d = unit(d); b = b - (b @ d) * d; a = unit(np.cross(d, (.3, .2, .9))); c = np.cross(d, a); a, c = a * math.cos(w) + c * math.sin(w), c * math.cos(w) - a * math.sin(w); k = len(V); th = np.arange(seg) * 2 * math.pi / seg; W = 2 * math.pi * R; f = shape; S = [(i / rings) ** 1.15 for i in range(rings)]
        for t in S: V += [p + d * L * t + b * L * .42 * t * t + R * f(t) * (a * math.cos(h) * wide + c * math.sin(h) / wide) for h in th]; T += [t] * seg
        V.append(p + d * L + b * L * .42); T.append(1); n = len(V) - 1; q = lambda i, j: ((j / seg - .5) * W * f(S[i]), S[i] * L)
        for i in range(rings - 1):
            for j in range(seg): e = (j + 1) % seg; F.append((k + i*seg + j, k + i*seg + e, k + (i+1)*seg + e, k + (i+1)*seg + j)); U += [q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)]
        i = rings - 1
        for j in range(seg): F.append((k + i*seg + j, k + i*seg + (j + 1) % seg, n)); U += [q(i, j), q(i, j + 1), (0, L)]
        F.append(tuple(k + j for j in range(seg))[::-1]); U += [(R * .3 * math.cos(-h), -R * .4 + R * .3 * math.sin(-h)) for h in th[::-1]]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], F); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, np.float32).ravel()); A = me.attributes.new('t', 'FLOAT', 'POINT'); A.data.foreach_set('value', np.array(T, np.float32)); mat and me.materials.append(mat); return o
def gums(head):
    """Where the teeth stand: rows round the mouth and down the gullet, found by looking from the middle of the mouth for the skin of the game model. Returns the horns and, for each, 0 on the head or 1 on the jaw."""
    from mathutils.bvhtree import BVHTree
    P = to_head(verts(head)); tree = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(p.vertices) for p in head.data.polygons]); r = np.random.default_rng(5); C = spline(MAW['p'], 100); H, J = [], []
    def grow(o, way, lean, L, R, far=1.3):
        h, _, _, D = tree.ray_cast(Vector(o), Vector(unit(way)), far)
        if h is None or D < .12: return
        h = np.array(h); j = headw(from_head(h))[0]; j = j[N.index('jaw')]
        if .25 < j < .75 or any(np.linalg.norm(h - q) < .56 * (R + s) + .045 for q, s in seen): return
        if h[1] < -1.72 or (abs(h[0]) > .80 and h[1] < -.55 and j < .5): return      # the beak has no teeth of its own
        d, x = unit(lean), unit(np.cross(lean, (.3, .2, .9))); y = np.cross(d, x)
        for deep in (.05, .09, .13, .17, .21):      # sink the whole foot under the gum
            foot = [h + unit(way) * deep + R * 1.35 * (x * math.cos(a) + y * math.sin(a)) for a in np.arange(6) * 1.047]; near = [tree.find_nearest(Vector(f)) for f in foot]
            if all((Vector(f) - n[0]).dot(n[1]) < 0 for f, n in zip(foot, near)): break
        else: return
        seen.append((h, R)); H.append((h + unit(way) * deep, lean + r.normal(0, .09, 3), None, L * r.uniform(.78, 1.15) + deep, R * r.uniform(.88, 1.12), r.uniform(0, 6), r.uniform(.88, 1.12))); J.append(j > .5); return True
    seen = []
    for row, (s, m, L, R) in enumerate(ROWS):
        c = C[int(s * 100)]; T = unit(C[int(s * 100) + 3] - C[int(s * 100) - 3]); up = unit(np.cross((1, 0, 0), T)); up = up * np.sign(up[2])
        for q in range(m):
            a = 2 * math.pi * (q + .5 * (row % 2) + r.uniform(-.16, .16)) / m; w = np.array([math.sin(a), 0, 0]) + up * math.cos(a)
            if s < .5 and w[2] < -.35 and abs(math.sin(a)) < .72: continue      # the tongue stays bare
            if s < .16 and w[2] < .2: continue
            side = abs(w[0]); grow(c, w, -w * .86 + T * .46 + np.array([0, 0, -.10 * (w[2] > 0)]), L * (.82 + .30 * side), R)
    M = Matrix.Rotation(GAPE, 3, 'X'); M = np.array(M)      # the open jaw's own frame, back to the head's
    for i, u in enumerate(np.linspace(-1, 1, 15)):      # one row along the lower jaw, inside its cutting edge
        a = u * 1.95; x = .80 * math.sin(a) if abs(a) < 1.57 else .80 * np.sign(a); y = -.95 - .78 * math.cos(a); inward = np.array([-x, (-.75 - y) * .8, 0]); grow(M @ np.array([x, y, .55]), M @ np.array([0, 0, -1.]), M @ (np.array([0, 0, 1.]) + inward * .45), .30 + .10 * abs(u), .062)
    for y, n in ((-.62, 3), (-.44, 4), (-.27, 5)):      # the back of the tongue
        for x in np.linspace(-.28, .28, n): grow((x + r.normal(0, .02), y + r.normal(0, .03), .18), (0, .1, -1), np.array([x * .5, .62, .75]), .24, .052)
    out = [(from_head(h)[0], unit(d) @ HR.T, (np.array([0, .9, -.1])) @ HR.T, L * HS, R * HS, w, k) for (h, d, _, L, R, w, k) in H]; print('teeth', len(out), 'on the jaw', sum(J)); return out, np.array(J)
ROWS = [(.13, 17, .30, .066), (.19, 22, .42, .076), (.27, 22, .50, .082), (.36, 21, .50, .080), (.46, 18, .44, .074), (.57, 14, .36, .066)]      # place down the gullet, how many, length, thickness
def ivory():
    m = Mat('ivory', (.8, .7, .5), .2); t = m.attr('t'); n = m.noise(5, 7, .7); f = m.noise(30, 4, .7); c = m.mix(m.ramp(n, [(.35, 0.), (.68, 1.)]), (.50, .36, .20), (.74, .64, .45)); c = m.mix(m.ramp(t, [(.45, 0.), (.95, .75)]), c, (.84, .78, .62)); c = m.mix(m.math('MULTIPLY', m.ramp(f, [(.52, 0.), (.68, 1.)]), .35), c, (.30, .19, .10)); e = m.math('ADD', t, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .35)); c = m.mix(m.ramp(e, [(.10, 1.), (.38, 0.)]), c, (.10, .015, .012)); c = m.mix(m.ramp(e, [(.0, 1.), (.14, 0.)]), c, (.035, .005, .005)); m.link(c, 'Base Color'); m.link(m.ramp(f, [(.35, .14), (.7, .34)]), 'Roughness'); m.bump(n, .25, .012); return m.mat
THREAD = lambda t: (1 - .75 * smooth(0, .3, t)) + 1.1 * math.exp(-((t - .93) / .06) ** 2) - 1.0 * smooth(.95, 1, t)
def drool(head):
    """Thin threads of spit, two from the beak and two from the jaw. They hang straight down in the pose he waits in (js/god.js tips his head back by .62 and rolls it by .22)."""
    P = verts(head); Q = to_head(P); w = headw(P)[:, N.index('jaw')]; down = unit((-.20, .58, -.80)); H, J = [], []
    for x, jaw, L, R in ((.33, 0, .95, .017), (-.33, 0, .55, .015), (.24, 1, .62, .016), (-.42, 1, .90, .018)): i = np.nonzero((np.abs(Q[:, 0] - x) < .16) & (Q[:, 1] < (-1.25 if jaw else -2.05)) & (np.abs(w - jaw) < .3))[0]; p = P[i[(P[i] @ down).argmax()]]; H.append((p - down * .10, down, np.array([.12, 0, .1]), L, R, 0, 1)); J.append(jaw)
    return H, np.array(J, bool)
def spit(): m = Mat('spit', (.40, .42, .38), .1); m.link(m.mix(m.attr('t'), (.20, .19, .16), (.50, .53, .49)), 'Base Color'); return m.mat
def wetter(o):
    """Dark wet red for everything that faces the middle of the mouth. The deep parts are rougher and never black: a smooth black wall would mirror the sky and turn blue."""
    P = verts(o); Q = to_head(P); n = np.empty(len(P) * 3, np.float32); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3) @ HR; d, u = maw(Q); C = spline(MAW['p'], 100); near = Q[:, 1] < 2.6; mid = np.stack([np.interp(Q[:, 1], C[:, 1], C[:, k]) for k in range(3)], 1); to = mid - Q; to /= np.maximum(np.linalg.norm(to, axis=1), 1e-6)[:, None]
    meat = np.maximum(smooth(.10, .0, d), smooth(.26, .16, d) * smooth(-.15, .1, (n * to).sum(1)) * smooth(-.9, -.4, Q[:, 1])) * smooth(-1.95, -1.6, Q[:, 1]) * near * (1 - head_attrs()['beak'](P))
    for k, v in (('meat', meat), ('far', smooth(-1.3, .5, Q[:, 1]))): o.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v.astype(np.float32))
    m = Mat.__new__(Mat); m.m = o.data.materials[0]; m.n, m.l = m.m.node_tree.nodes, m.m.node_tree.links; m.b = next(x for x in m.n if x.type == 'BSDF_PRINCIPLED'); m.p = m.b.inputs; old = m.p['Base Color'].links[0].from_socket, m.p['Roughness'].links[0].from_socket; far = m.attr('far'); f = m.noise(3.5, 9, .7, 1.)
    c = m.mix(m.ramp(f, [(.35, 0.), (.68, 1.)]), (.055, .010, .011), (.135, .034, .034)); c = m.mix(far, c, m.mix(m.ramp(f, [(.35, 0.), (.68, 1.)]), (.13, .010, .008), (.21, .020, .016))); m.link(m.mix(m.attr('meat'), old[0], c), 'Base Color'); m.link(m.mix(m.attr('meat'), old[1], m.mix(far, (.32,) * 3, (.8,) * 3)), 'Roughness'); m.link(m.math('MULTIPLY', m.math('MULTIPLY', m.attr('meat'), far), .55), 'Metallic')      # part metal: it mirrors the sky in its own red
# parts: what is baked onto what
S = lambda F: spline(F['p'], 40)
N = ['root', 'body', 'neck', 'head', 'jaw', 'arm_l', 'fore_l', 'hand_l', 'arm_r', 'fore_r', 'hand_r']
def headw(P):
    Q = to_head(P); W = np.zeros((len(P), len(N))); a = np.arctan2(-Q[:, 2] + .05, -Q[:, 1] + .05); front = smooth(.25, -.35, Q[:, 1]); j = front * smooth(GAPE * .42, GAPE * .62, a); nk = smooth(.1, 1.5, Q[:, 1]) * .95; bd = smooth(1.3, 2.4, Q[:, 1]); W[:, N.index('jaw')] = j; W[:, N.index('head')] = (1 - j) * (1 - nk); W[:, N.index('neck')] = (1 - j) * nk * (1 - bd); W[:, N.index('body')] = (1 - j) * nk * bd; return W
EY = G('eye'); wetter(G('head')[0]); PARTS = {'head': (G('head', 'barn2', 'weed2'), G('head'), 9900), 'eyes': (EY, EY, 700), 'body': (G('body', 'barn3', 'rope'), G('body'), 5700), 'shell': (G('shell', 'barn1', 'weed1'), G('shell'), 7600)}
VOX = dict(head=.045, body=.07, shell=.07); low = {k: thin(s, n, k, voxel=VOX.get(k, 0)) for k, (_, s, n) in PARTS.items()}
bm = bmesh.new(); bm.from_mesh(low['body'].data); bm.faces.ensure_lookup_table(); q = np.array([f.calc_center_median()[:] for f in bm.faces]); gone = maw(to_head(q))[0] < .22; bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(gone)[0]], context='FACES'); bm.to_mesh(low['body'].data); bm.free(); print('chest cut out of the gullet:', gone.sum())
bm = bmesh.new(); bm.from_mesh(low['head'].data); bm.normal_update(); gone = [f for f in bm.faces if (lambda q, n: q[1] > 2.2 and n[1] > .85)(to_head(np.array([f.calc_center_median()[:]]))[0], np.array(f.normal) @ HR)]; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(low['head'].data); bm.free(); print('end of the neck, inside the chest:', len(gone))
H, onjaw = gums(low['head']); low['teeth'] = horns(H, 6, 3, 'teeth'); PARTS['teeth'] = ([horns(H, 24, 14, 'ivory', ivory())],); D, onjaw2 = drool(low['head']); low['drool'] = horns(D, 4, 8, 'drool', None, THREAD); PARTS['drool'] = ([horns(D, 12, 24, 'spit', spit(), THREAD)],); REACH = dict(teeth=.03, drool=.02)
beaky = lambda P: 1 + .75 * smooth(-1.0, -1.7, to_head(P)[:, 1]) + .25 * smooth(.6, .0, to_head(P)[:, 1]); edge = lambda P: (lambda Q: np.where(ell(Q, (0, 0, -.75), (4.8, 5.9, 3.3)) < .1, .3, 1 + .45 * smooth(.6, -.4, Q[:, 2]) * smooth(3.2, 4.4, np.hypot(Q[:, 0], Q[:, 1] * .75))))(to_shell(P)); shoulder = lambda P: (1 + .3 * smooth(1.6, 0, P[:, 1]) * smooth(.8, 1.6, np.abs(P[:, 0]))) * np.where((ell(to_shell(P), (0, 0, -.75), (4.8, 5.9, 3.3)) < -.1) & (np.abs(P[:, 0]) < 3.2) & (P[:, 2] > 2.6), .3, 1) * (1 - .5 * smooth(1.1, .5, P[:, 2]) * (np.abs(P[:, 0]) < 3.2))      # little room for what the shell or the sea hides
unwrap(list(low.values()), {low['head']: 1.6, low['teeth']: 1.5, low['drool']: 1.5, low['eyes']: 2.4, low['shell']: 1., low['body']: .9}, {low['head']: 12, low['body']: 6, low['shell']: 12, low['teeth']: -1, low['drool']: -1}, even={low['head']: beaky, low['shell']: edge, low['body']: shoulder})
if 'uv' in sys.argv: show_uv(list(low.values()), '/tmp/uv.png', 2000); sys.exit()
if 'look' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath='/tmp/f_teeth/low.blend'); 
bake([PARTS[k][0] for k in low], list(low.values()), OUTG + '/god', SIZE, [REACH.get(k, .16) for k in low]); print('bake', time.time() - t0)
# skeleton
L, R = S(FL), S(FR); jawp = tuple(HP); B = {'root': ((0, 4.4, 0), 0, None), 'body': ((0, 4.4, 2.2), 0, 'root'), 'neck': ((0, .2, 2.7), 0, 'body'), 'head': (tuple(from_head((0, .55, .1))[0]), 0, 'neck'), 'jaw': (tuple(from_head((0, .05, -.05))[0]), 0, 'head')}
for s, C in (('l', L), ('r', R)): B |= {'arm_' + s: (tuple(C[4]), 0, 'body'), 'fore_' + s: (tuple(C[16]), 0, 'arm_' + s), 'hand_' + s: (tuple(C[27]), 0, 'fore_' + s)}
assert set(N) == set(B); rig = skeleton(B)
def bodyw(P):
    W = np.zeros((len(P), len(N))); rest = np.ones(len(P))
    for s, F in (('l', FL), ('r', FR)):
        d, u, _ = limb(P, F['p'], F['a'], F['b'], F['w'], 34); on = smooth(.7, .15, d) * smooth(.04, .20, u); e = smooth(.30, .48, u); h_ = smooth(.60, .76, u); W[:, N.index('arm_' + s)] = on * (1 - e); W[:, N.index('fore_' + s)] = on * e * (1 - h_); W[:, N.index('hand_' + s)] = on * h_; rest = rest - on
    n = smooth(1.2, -1.2, P[:, 1]) * smooth(2.6, 1.4, np.abs(P[:, 0])) * .8 * np.clip(rest, 0, 1); W[:, N.index('neck')] = n; W[:, N.index('body')] = np.clip(rest - n, 0, 1); return W
def calm(o, W, passes, where):
    """Evens out weights along the skin, so that a joint bends softly."""
    e = np.array([x.vertices[:] for x in o.data.edges]); deg = np.bincount(e.ravel(), minlength=len(W))[:, None]
    for _ in range(passes): A = np.zeros_like(W); np.add.at(A, e[:, 0], W[e[:, 1]]); np.add.at(A, e[:, 1], W[e[:, 0]]); W = W + where[:, None] * .6 * (A / np.maximum(deg, 1) - W)
    return W
one = lambda P, n: np.eye(len(N))[np.full(len(P), N.index(n))]
for k, o in low.items():
    P = verts(o); W = headw(P) if k == 'head' else one(P, 'head') if k == 'eyes' else bodyw(P) if k == 'body' else one(P, 'body')
    if k in ('teeth', 'drool'):      # each stands on one bone
        g, on = (H, onjaw) if k == 'teeth' else (D, onjaw2); m = len(P) // len(g); on = np.repeat(on, m); W = headw(np.repeat(np.array([h[0] for h in g]), m, 0)); W[:, N.index('jaw')] = 0; W[on] = 0; W[on, N.index('jaw')] = 1
    if k == 'body': W = calm(o, W, 14, smooth(5.2, 4.2, np.abs(P[:, 0])))
    bind(o, rig, W, N)
export(list(low.values()), rig, OUTG + '/god'); print('done', time.time() - t0)
