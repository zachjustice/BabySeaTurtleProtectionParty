"""The horror turtle as a game model. python3 game_turtle.py [size]. The finished sculpt is kept in /work/game/turtle_high.blend; delete that file after changing turtle_horror.py."""
from game import *
from turtle_horror import *
from turtle_horror import tube as limb
OUTG = '/work/game'; HIGH = OUTG + '/turtle_high.blend'; SIZE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2048; t0 = time.time()
if not os.path.exists(HIGH): reset(); real(list(build().children_recursive)); bpy.ops.wm.save_as_mainfile(filepath=HIGH)
bpy.ops.wm.open_mainfile(filepath=HIGH)
for o in list(bpy.data.objects):
    if not o.name.startswith('real_'): bpy.data.objects.remove(o)
G = lambda *n: [o for o in bpy.data.objects if o.name.split('.')[0][5:] in n]
def spikes(o, count):
    """The biggest spikes of the throat, each as a bent three-sided cone of nine triangles that already has its own patch of uv sheet."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = verts(o); e = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P),) * 2), False); V, F, U, T = [], [], [], []
    for i in range(c.max() + 1):
        q = P[c == i]
        if len(q) < 8: continue
        m = q.mean(0); ax = np.linalg.svd(q - m, full_matrices=False)[2][0]; s = (q - m) @ ax; lo, hi = s.min(), s.max(); r = lambda a, b: (lambda w: np.linalg.norm(w - w.mean(0), axis=1).max() if len(w) > 2 else 0)(q[(s >= lo + (hi - lo) * a) & (s <= lo + (hi - lo) * b)])
        if r(0, .2) < r(.8, 1): ax = -ax; s = -s; lo, hi = -hi, -lo
        T.append((hi - lo, r(0, .2), q[s < lo + .12 * (hi - lo)].mean(0), q[np.abs(s - lo - .5 * (hi - lo)) < .15 * (hi - lo)].mean(0), q[s.argmax()], max(r(.4, .6), .4 * r(0, .2)), ax))
    print('spikes', len(T)); T.sort(key=lambda x: -x[0] * x[1]); uv = []
    for L, r0, a, b, t, r1, ax in T[:count]:
        u = unit(np.cross(ax, (.3, .2, .9))); v = np.cross(ax, u); k = len(V); a = a - ax * .06
        for p, rr in ((a, r0 * 1.1), (b, r1 * 1.05)): V += [p + rr * (u * math.cos(w) + v * math.sin(w)) for w in (0, 2.094, 4.189, 6.283)]
        V.append(t)
        for j in range(3): F += [(k + j, k + j + 1, k + j + 5, k + j + 4), (k + j + 4, k + j + 5, k + 8)]
        uv += [(j * r0, 0) for j in range(4)] + [(j * r0, L * .5) for j in range(4)] + [(1.5 * r0, L)]
    o = mesh('teeth', np.array(V), F, None) if False else bpy.data.objects.new('teeth', bpy.data.meshes.new('teeth')); o.data.from_pydata([tuple(p) for p in V], [], F); bpy.context.collection.objects.link(o); l = o.data.uv_layers.new(name='UVMap').data
    for lp in o.data.loops: l[lp.index].uv = uv[lp.vertex_index]
    print('thin teeth', tris(o)); return o
# parts: what is baked onto what
EY = G('eye'); papn = [o.name for o in bpy.data.objects if 'pap' in o.name]; print(papn, [o.name for o in EY])
PARTS = {'head': (G('head', 'barn2', 'tear', 'weed2') , G('head'), 8200), 'teeth': ([bpy.data.objects[n] for n in papn], [bpy.data.objects[n] for n in papn], 420), 'eyes': (EY, EY, 700), 'body': (G('body', 'barn3', 'rope'), G('body'), 5200), 'shell': (G('shell', 'barn1', 'weed1'), G('shell'), 6400)}
VOX = dict(head=.045, body=.07, shell=.07); low = {k: thin(s, n, k, voxel=VOX.get(k, 0)) if k != 'teeth' else spikes(s[0], n) for k, (_, s, n) in PARTS.items()}
unwrap(list(low.values()), {low['head']: 1.7, low['teeth']: .7, low['eyes']: 2.6, low['shell']: .95, low['body']: .9}, {low['head']: 40, low['body']: 9, low['shell']: 60, low['teeth']: -1})
if 'uv' in sys.argv: show_uv(list(low.values()), '/tmp/uv.png'); sys.exit()
bake([PARTS[k][0] for k in low], list(low.values()), OUTG + '/god', SIZE, .16); print('bake', time.time() - t0)
# skeleton
S = lambda F: spline(F['p'], 40); L, R = S(FL), S(FR); jawp = tuple(HP); B = {'root': ((0, 4.4, 0), 0, None), 'body': ((0, 4.4, 2.2), 0, 'root'), 'neck': ((0, .2, 2.7), 0, 'body'), 'head': (tuple(from_head((0, .55, .1))[0]), 0, 'neck'), 'jaw': (tuple(from_head((0, .05, -.05))[0]), 0, 'head')}
for s, C in (('l', L), ('r', R)): B |= {'arm_' + s: (tuple(C[4]), 0, 'body'), 'fore_' + s: (tuple(C[16]), 0, 'arm_' + s), 'hand_' + s: (tuple(C[27]), 0, 'fore_' + s)}
N = list(B); rig = skeleton(B)
def headw(P, inside=False):
    Q = to_head(P); W = np.zeros((len(P), len(N))); a = np.arctan2(-Q[:, 2] + .05, -Q[:, 1] + .05); front = smooth(.25, -.35, Q[:, 1]); j = front * smooth(GAPE * .42, GAPE * .62, a); nk = smooth(.1, 1.5, Q[:, 1]) * .95; bd = smooth(1.3, 2.4, Q[:, 1]); W[:, N.index('jaw')] = j; W[:, N.index('head')] = (1 - j) * (1 - nk); W[:, N.index('neck')] = (1 - j) * nk * (1 - bd); W[:, N.index('body')] = (1 - j) * nk * bd; return W
def bodyw(P):
    W = np.zeros((len(P), len(N))); rest = np.ones(len(P))
    for s, F in (('l', FL), ('r', FR)):
        d, u, _ = limb(P, F['p'], F['a'], F['b'], F['w'], 34); on = smooth(.7, .15, d) * smooth(.04, .20, u); e = smooth(.30, .48, u); h_ = smooth(.60, .76, u); W[:, N.index('arm_' + s)] = on * (1 - e); W[:, N.index('fore_' + s)] = on * e * (1 - h_); W[:, N.index('hand_' + s)] = on * h_; rest = rest - on
    n = smooth(1.2, -1.2, P[:, 1]) * smooth(2.6, 1.4, np.abs(P[:, 0])) * .8 * np.clip(rest, 0, 1); W[:, N.index('neck')] = n; W[:, N.index('body')] = np.clip(rest - n, 0, 1); return W
one = lambda P, n: np.eye(len(N))[np.full(len(P), N.index(n))]
for k, o in low.items():
    P = verts(o); W = headw(P) if k in ('head', 'teeth') else one(P, 'head') if k == 'eyes' else bodyw(P) if k == 'body' else one(P, 'body')
    if k == 'teeth':     # each spike follows its root as one piece
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e = np.array([x.vertices[:] for x in o.data.edges]); _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P),) * 2), False); m = np.bincount(c); W = np.stack([np.bincount(c, W[:, i]) / m for i in range(len(N))], 1)[c]
    bind(o, rig, W, N)
export(list(low.values()), rig, OUTG + '/god'); print('done', time.time() - t0)
