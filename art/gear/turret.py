"""Turtle turrets: three ideas, each with three levels that share its look (1 paint, 2 pellets, 3 laser).
Also the game's turtle for the big pictures and the picture layout; jets.py uses those too.
Built in the turtle's own space: origin on the sand under it, head toward -y, shell top at about z = .23. The browser gets a fixed mount and a part that turns: <id>_base<n>, <id>_gun<n>. The gun's origin is its pivot, PIV above the sand."""
from airhorn import *
from airhorn import LOW
import base64
from mathutils.bvhtree import BVHTree
T3 = {5126: '<f4', 5123: '<u2', 5121: 'u1', 5120: 'i1'}
def _gltf():
    j = json.load(open(f'{HERE}/../../models/turtle.gltf.json')); b = base64.b64decode(j['buffers'][0]['uri'].split(',')[1])
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; d = np.dtype(T3[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride') or d.itemsize * n; return np.stack([np.frombuffer(b, d, n, o + k * s) for k in range(a['count'])])
    return {n['name']: tuple(acc(k) for k in (q['attributes']['POSITION'], q['attributes']['COLOR_0'], q['indices'])) for n in j['nodes'] if 'mesh' in n for q in j['meshes'][n['mesh']]['primitives']}
GL = _gltf()
def _mesh(name, smooth):
    """One of the turtle's meshes, one material per colour. smooth: subdivision steps."""
    P, C_, I = GL[name]; P = P[:, [0, 2, 1]] * [1, -1, 1]; F = I.reshape(-1, 3); hexs = ['#%02x%02x%02x' % tuple(c[:3]) for c in C_[F[:, 0]]]; names = sorted(set(hexs)); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist())
    for h in names: me.materials.append(bpy.data.materials.get('tt' + h) or mat('tt' + h, h, 'plastic', rough=.5 if h not in ('#26352f', '#18211d') else .15))
    me.polygons.foreach_set('material_index', [names.index(h) for h in hexs]); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if smooth: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = smooth
    return o
_kept = {}
def carve(key, f, lo, hi, res, mats, pick=None):
    """sculpt(), kept in memory: a big picture shows it from four sides. pick(P): material number for each face centre."""
    k = (key, LOW[0]); res = res if LOW[0] or '--draft' not in sys.argv else round(res * .6)
    if k not in _kept:
        o = sculpt(f, lo, hi, res, key); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', t); c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); _kept[k] = v, t, (pick(c.reshape(-1, 3)) if pick else np.zeros(len(me.polygons))).astype(np.int32); bpy.data.objects.remove(o)
    v, t, i = _kept[k]; me = bpy.data.meshes.new(key); n = len(t) // 3; me.vertices.add(len(v) // 3); me.vertices.foreach_set('co', v); me.loops.add(len(t)); me.loops.foreach_set('vertex_index', t); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, 3 * n, 3, dtype=np.int32)); me.update(calc_edges=True); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', i); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); o = bpy.data.objects.new(key, me); bpy.context.collection.objects.link(o); return o
def seg(n): return fine(n, max(6, round(n * .36)))
def Rod(a, b, r, r2=None, mat=None, n=20, bevel=0): return rod(a, b, r, r2, mat, 0 if LOW[0] else bevel, seg(n))
def Ball(r, mat, loc=(0, 0, 0), scale=(1, 1, 1), n=24): return ball(r, mat, loc, scale, seg(n) // 2 * 2)
def Cable(pts, r, mat, n=24):
    o = cable(pts, r, mat, fine(n, max(5, n // 3)))
    if LOW[0]: o.data.bevel_resolution = 1
    return o
class at:
    """with at(matrix): every part made inside is moved by it."""
    def __init__(s, M): s.M = M
    def __enter__(s): s.was = set(bpy.data.objects.keys()); return s
    def __exit__(s, *a):
        bpy.context.view_layer.update()
        for o in list(bpy.data.objects):
            if o.name not in s.was: o.matrix_world = s.M @ o.matrix_world
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, k=1): return Matrix.LocRotScale(Vector((x, y, z)), Euler((rx, ry, rz)), Vector((k, k, k)))
def FWD(y=0, z=0, x=0, pitch=0, yaw=0): return T(x, y, z, -pitch, 0, yaw) @ Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))  # parts built along z (airhorn.py) then point at -y; their top, -x, is up. pitch: muzzle up
def turtle(face='open'):
    """The game's turtle, smoothed for the big pictures. The head is redrawn round, because its eyes are flat patches."""
    _mesh('body', 2); sk, sp, ink, wht, chk = mat('t skin', '#8fbf9a', 'plastic', rough=.5), mat('t spot', '#7aad8a', 'plastic', rough=.5), mat('t ink', '#1b2024', 'plastic', rough=.12), mat('t white', '#fffdf6', 'plastic'), mat('t cheek', '#ea9c8a', 'plastic', rough=.5); c, R = Vector((0, -.268, .167)), Vector((.15, .213, .157)); ball(1, sk, c, R, 48)
    def on(x, z, up=0): u, w = x / R.x, (z - c.z) / R.z; p = Vector((x, c.y - R.y * math.sqrt(max(0, 1 - u * u - w * w)), z)); n = Vector((u / R.x, (p.y - c.y) / R.y ** 2, w / R.z)).normalized(); return p + n * up, n
    def patch(x, z, a, b, t, m): p, n = on(x, z); o = ball(1, m, seg=24); o.matrix_world = Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((a, b, t, 1)); return o
    for s in (-1, 1): 
        if face == 'happy': cable([on(s * .084 + dx, z, .002)[0] for dx, z in ((-.03, .192), (-.018, .215), (0, .224), (.018, .215), (.03, .192))], .006, ink, 16)
        else: patch(s * .082, .2, .031, .043, .012, ink); patch(s * .074, .216, .0115, .0135, .018, wht); patch(s * .092, .182, .006, .006, .0165, wht)
        patch(s * .112, .146, .018, .012, .005, chk)
    cable([on(x, z, .0015)[0] for x, z in ((-.045, .158), (-.025, .141), (0, .136), (.025, .141), (.045, .158))], .0052, ink, 16)
    for x, y, r in ((.045, -.31, .024), (-.04, -.35, .02), (.0, -.235, .018)): u, w = x / R.x, (y - c.y) / R.y; p = Vector((x, y, c.z + R.z * math.sqrt(1 - u * u - w * w))); o = ball(1, sp, seg=20); o.matrix_world = Matrix.Translation(p) @ (p - c).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r, r * .8, .004, 1))
_P, _C, _I = GL['body']; _BVH = BVHTree.FromPolygons((_P[:, [0, 2, 1]] * [1, -1, 1]).tolist(), _I.reshape(-1, 3).tolist())
def skin(x, y, up=0.):
    """Point on the shell above (x, y), and its normal."""
    h, n, _, _ = _BVH.ray_cast(Vector((x, y, 1)), Vector((0, 0, -1))); return h + n * up, n
def strap(pts, w, t, mat, n=20, bevel=.002, wide=None):
    """Band laid on the shell through [(x, y)...]: w wide, t thick, following the dome. wide(u): width along it."""
    c = kit.spline([(*p, 0) for p in pts], fine(n, max(4, n // 3)))[:, :2]; bm = bmesh.new(); L = []
    for i, p in enumerate(c):
        d = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]; d /= np.linalg.norm(d); s = np.array([-d[1], d[0]]) * w / 2 * (wide(i / (len(c) - 1)) if wide else 1); a, b, (m, nn) = Vector(skin(*(p + s))[0]), Vector(skin(*(p - s))[0]), skin(*p); L.append([bm.verts.new(q) for q in (a - nn * .006, a + nn * t, m + nn * (t + .001), b + nn * t, b - nn * .006)])
    for A, B in zip(L, L[1:]): [bm.faces.new((A[k], A[(k + 1) % 5], B[(k + 1) % 5], B[k])) for k in range(5)]
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return kit._obj(bm, 'strap', mat, 0 if LOW[0] else bevel, 2)
PX, PIV = .075, .262  # the gun turns round the vertical line y = PX; its origin is there, PIV up

# ------------------------------------------------------------------ pictures
def unit(fns, M, face, aim=0.):
    """One turtle wearing base + gun, the gun turned by aim."""
    with at(M):
        turtle(face); fns[0]()
        with at(T(0, PX, 0, rz=aim) @ T(0, -PX, 0)): fns[1]()
def pictures(id, levels, faces=('open', 'happy', 'open'), aim=(.4, .4, .4), views=('hero', 'turn'), draft=False, hero=None):
    """levels: [(base, gun), ...]. hero: levels 1 and 2 on top, level 3 larger below. turn: the levels above each other, from three sides."""
    q, S_ = (.5, 16) if draft else (1, 56); from gear import _fit; n = len(levels); kit.LOCK = '/work/render.lock'; O = {'yaw': .62, 'pitch': .42, 'spots': ((-.355, .46, 1), (.355, .46, 1), (.0, -.42, 1.36)), **(hero or {})}
    for v in views:
        for nm, rz, up in ((('hero', O['yaw'], O['pitch']),) if v == 'hero' else (('front', 0, .22), ('side', PI / 2, .22), ('back', PI, .3))):
            kit.reset(); view = T(rx=up)
            for i, l in enumerate(levels): c = i - (n - 1) / 2; unit(l, T(O['spots'][i][0], 0, O['spots'][i][1], k=O['spots'][i][2]) @ view @ T(rz=rz) if v == 'hero' else T(0, 0, -c * .74) @ view @ T(rz=rz), faces[i], aim[i] if v == 'hero' else 0)
            studio(.5, 60); w, h = (800, 1000) if v == 'hero' else (260, 420); _fit((0, -1, 0), w, h, fov=9, pad=.96); kit.render(f'{OUT}/{id}_{nm}.png', int(w * q), int(h * q), S_, True)
def meshes(id, levels, budget=(700, 1750), piv=None):
    for i, l in enumerate(levels):
        for f, nm, b in zip(l, ('base', 'gun'), budget):
            kit.reset(); LOW[0] = 1
            with at(T(0, -PX, -PIV) if nm == 'gun' else T()): f()
            gear_game(f'{id}_{nm}{i + 1}', b); LOW[0] = 0
def run(designs):
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; os.makedirs(OUT, exist_ok=True); views = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']
    for id in [x for x in a if x in designs] or designs:
        lv, o = designs[id]
        if 'game' in views: meshes(id, lv, **o.pop('mesh', {})) if 'mesh' in o else meshes(id, lv)
        o.pop('mesh', 0); pictures(id, lv, views=[v for v in views if v != 'game'], draft='--draft' in sys.argv, **o)
from gear import game as gear_game

# ------------------------------------------------------------------ a: the mecha's little helpers
def pal():
    P = lambda n, c, **k: mat(n, c, 'paint', **{'chip': .5, 'grime': .4, 'scale': 7., 'edge': .0035, **k})
    return dict(ol=P('olive', '#6f8145', chip=.55), ol2=P('olive dark', '#4a5832'), tan=P('tan', '#c39a5c'), dk=P('frame', '#22282c'), hz=P('hazard', '#ffb81c'), wht=P('mark', '#efe7d0'), gun=mat('gun', '#66727a', 'steel', rough=.34), hole=mat('hole', '#0c1013', 'rubber'), rub=mat('rubber', '#2a2d30', 'rubber'), cy=mat('cyan', '#0fd2ff', 'glow', strength=2.4, game='#4af0ff'), pink=mat('paint pink', '#ff2f8e', 'plastic', rough=.12), pink2=mat('paint glow', '#ff3f98', 'glow', strength=.75, game='#ff3f98'))
def cyber_base(n):
    m = pal(); ol, dk, cy, gun, hz, tan = (m[k] for k in ('ol', 'dk', 'cy', 'gun', 'hz', 'tan')); z = skin(0, PX)[0].z
    # clamps over the shell, each with a glowing strip and a foot that grips the rim
    for a in (.75, 2.3):
        for s in (-1, 1):
            d = Vector((s * S(a), -C(a))); r1 = .195 / max(abs(d.x) , .8) ; e = [(d.x * r, PX + d.y * r) for r in np.linspace(.085, .178, 5)]; strap(e, .062, .017, dk); strap([(d.x * r, PX + d.y * r) for r in np.linspace(.09, .168, 5)], .044, .026, ol); strap([(d.x * r, PX + d.y * r) for r in np.linspace(.115, .16, 3)], .009, .029, cy, bevel=0)
            p, nn = skin(*e[-1]); q = nn.to_track_quat('Z', 'Y').to_matrix().to_4x4(); t = Vector((d.x, d.y, 0)); t = (t - nn * t.dot(nn)).normalized(); R = Matrix((t, nn.cross(t), nn)).transposed().to_4x4()
            with at(Matrix.Translation(p) @ R): block((.034, .074, .034), (.006, 0, .012), mat=dk, bevel=.005); block((.016, .05, .016), (.004, 0, .032), mat=hz, bevel=.003); [Rod((.004, y, .03), (.004, y, .043), .0075, mat=gun, n=6) for y in (-.027, .027)]
    oct_ = lambda r, z0, z1, mt, r2=None, b=.004: hull([(r * C(k * PI / 4 + PI / 8), PX + r * S(k * PI / 4 + PI / 8), z0) for k in range(8)] + [((r2 or r) * C(k * PI / 4 + PI / 8), PX + (r2 or r) * S(k * PI / 4 + PI / 8), z1) for k in range(8)], mt, b)
    oct_(.122, z - .034, z + .012, dk, .112); oct_(.108, z + .006, z + .026, ol, .1); lathe([(.09, z + .02), (.096, z + .024), (.096, z + .034), (.086, z + .038)], (0, PX, 0), mat=cy, seg=seg(40))
def cyber_gun(n):
    m = pal(); ol, ol2, tan, dk, hz, wht, gun, hole, rub, cy, pink, pg = (m[k] for k in ('ol', 'ol2', 'tan', 'dk', 'hz', 'wht', 'gun', 'hole', 'rub', 'cy', 'pink', 'pink2')); H = .425; W = .078
    # turntable and fork
    lathe([(0, .245), (.092, .245), (.095, .25), (.095, .272), (.085, .282), (0, .282)], (0, PX, 0), mat=dk, seg=seg(40)); 
    for s in (-1, 1):
        plate([(-.055, .275), (.055, .275), (.034, H + .035), (-.034, H + .035)], .022, (s * (W + .026), PX, 0), (0, 0, PI / 2), gun, .004); Rod((s * (W + .012), PX, H), (s * (W + .046), PX, H), .034, mat=dk, bevel=.004); Rod((s * (W + .04), PX, H), (s * (W + .05), PX, H), .021, mat=cy); block((.008, .05, .012), (s * (W + .039), PX, .305), mat=hz, bevel=.002)
    # housing: a chamfered box, low and wide, with a wedge nose
    sec = lambda w, h, c: [(-w, -h + c), (-w, h - c), (-w + c, h), (w - c, h), (w, h - c), (w, -h + c), (w - c, -h), (-w + c, -h)]
    def pod(y0, y1, w, h, c, mt, w1=None, h1=None, b=.005, dz=0): w1, h1 = w1 or w, h1 or h; return hull([(a, y0, H + dz + q) for a, q in sec(w, h, c)] + [(a * w1 / w, y1, H + dz + q * h1 / h) for a, q in sec(w, h, c)], mt, b)
    pod(PX + .13, PX - .13, W - .004, .058, .022, dk); pod(PX - .125, PX - .17, .072, .054, .02, tan, .058, .046)
    for s in (-1, 1): # side armour with a notch, a star and a light strip; rear light
        with at(T(s * (W + .001), PX, H)): plate([(-.115, .012), (-.085, .05), (.05, .05), (.12, .012), (.12, -.02), (.07, -.048), (-.06, -.048), (-.115, -.02)], .016, rot=(0, 0, PI / 2), mat=ol, bevel=.004)
        block((.006, .1, .01), (s * (W + .009), PX + .055, H + .037), mat=cy, bevel=.001); block((.02, .012, .05), (s * .05, PX + .131, H), mat=cy, bevel=.002)
        plate(star(.02), .004, (s * (W + .0105), PX - .085, H + .012), (0, 0, PI / 2), wht, 0)
    pod(PX + .125, PX + .147, .038, .04, .012, gun, b=.003)
    # crest on top: the piece all three share, a swept plate with an antenna
    Rod((.06, PX + .1, H + .05), (.085, PX + .15, H + .17), .004, .0025, gun, 8); Ball(.009, cy, (.085, PX + .15, H + .172), n=12)
    if n == 1: # paint: a fat dripping nozzle under a tank of pink
        with at(FWD(PX, H)):
            shell([(.05, .15), (.05, .29), (.056, .3), (.075, .355), (.079, .37)], .011, ol, seg=seg(36), inner=pink); ring(.05, .19, .03, .008, dk, seg=seg(36)); ring(.05, .275, .014, .009, cy, seg=seg(36)); ring(.0745, .362, .018, .006, hz, seg=seg(36))
            lathe([(0, .33), (.06, .345)], mat=pink, seg=seg(24))
            tube(.056, -.085, .095, pg if 0 else pink, -.115, 0, seg(36), .012); [tube(.061, a, b, mt, -.115, 0, seg(36), .006) for a, b, mt in ((-.115, -.075, ol), (.08, .12, ol), (-.004, .014, dk))]; tube(.03, .118, .132, gun, -.115, 0, seg(20), .003); tube(.03, -.128, -.113, gun, -.115, 0, seg(20), .003)
        for y in (PX + .07, PX - .07): block((.09, .02, .03), (0, y, H + .062), mat=dk, bevel=.004)
        Cable([(0, PX - .125, H + .115), (0, PX - .165, H + .12), (.0, PX - .2, H + .095), (0, PX - .205, H + .045)], .013, rub); [Ball(r, pink, (x, PX - .372, H - .058 - r * 1.2), (.75, .6, 1.7), 12) for x, r in ((-.022, .015), (.018, .01))]
        [block((.034, .006, .006), (.0, PX - .055 + i * .0, H + .176), mat=wht) for i in range(1)]
    if n == 2: # pellets: six barrels, a drum and a belt
        with at(FWD(PX, H)):
            for i in range(6): a = i * PI / 3 + .1; x, y = .037 * C(a), .037 * S(a); shell([(.0155, .15), (.0155, .385)], .005, gun, x, y, seg(14), .3, hole)
            for z0, z1, r, mt in ((.165, .195, .062, ol), (.29, .312, .06, dk), (.355, .375, .06, hz)): lathe([(.02, z0), (r - .004, z0), (r, z0 + .004), (r, z1 - .004), (r - .004, z1), (.02, z1)], mat=mt, seg=seg(30))
            ring(.061, .18, .008, .004, cy, seg=seg(30)); Rod((0, 0, .15), (0, 0, .37), .014, mat=dk)
        Rod((.1, PX + .05, H + .105), (-.1, PX + .05, H + .105), .072, mat=ol, n=36, bevel=.006); Rod((.106, PX + .05, H + .105), (-.106, PX + .05, H + .105), .05, mat=dk, n=30, bevel=.004); Rod((.11, PX + .05, H + .105), (-.11, PX + .05, H + .105), .017, mat=cy, n=16)
        for s in (-1, 1): [Rod((s * .1, PX + .05 + .061 * C(a), H + .105 + .061 * S(a)), (s * .107, PX + .05 + .061 * C(a), H + .105 + .061 * S(a)), .006, mat=hz, n=6) for a in np.arange(6) * PI / 3]
        for i in range(6): u = i / 5; a = 1.9 + u * 1.1; y, z = PX + .05 - .085 * S(a) * 1. - .06 * u, H + .105 + .078 * -C(a) - .03 * u; 
        for i in range(7): # the belt, from the drum into the breech
            a = .35 + i * .19; y, z = PX + .035 - .088 * S(a), H + .1 + .088 * C(a); o = Rod((-.034, 0, 0), (.026, 0, 0), .0095, mat=hz, n=10); o.matrix_world = Matrix.Translation((0, y, z)) @ o.matrix_world; o = Rod((.026, 0, 0), (.044, 0, 0), .0085, .004, mat=gun, n=10); o.matrix_world = Matrix.Translation((0, y, z)) @ o.matrix_world
        block((.075, .055, .03), (0, PX - .075, H + .062), mat=dk, bevel=.005)
    if n == 3: # laser: two rails round a burning core, coils, cooling fins
        for s in (-1, 1): 
            with at(T(0, PX, H)): plate([(-.15, s * .02), (-.15, s * .062), (-.3, s * .062), (-.42, s * .034), (-.42, s * .022), (-.32, s * .026)][::s], .05, rot=(0, 0, PI / 2), mat=ol, bevel=.004); plate([(-.17, s * .058), (-.17, s * .069), (-.29, s * .069), (-.315, s * .058)][::s], .03, rot=(0, 0, PI / 2), mat=tan, bevel=.002)
        with at(FWD(PX, H)):
            Rod((0, 0, .14), (0, 0, .385), .0125, mat=cy, n=14); lathe([(0, .375), (.017, .38), (.023, .4), (.012, .425), (0, .435)], mat=cy, seg=seg(16))
            for i in range(4): z = .175 + i * .042; lathe([(.02 + .0, z - .007), (.044 - .003 * i, z - .007), (.044 - .003 * i, z + .007), (.02, z + .007)], mat=dk if i % 2 else gun, seg=seg(24))
        for i in range(5): plate([(-.055, 0), (.055, 0), (.04, .055 - .004 * i), (-.04, .055 - .004 * i)], .008, (0, PX + .11 - i * .026, H + .054), mat=gun if i % 2 else dk, bevel=.0015)
        block((.05, .105, .012), (0, PX + .057, H + .066), mat=cy, bevel=.002)
        with at(FWD(PX - .06, H + .1)): shell([(.02, -.035), (.02, .03), (.027, .05), (.027, .06)], .005, dk, seg=seg(20), deep=.03, inner=hole); lathe([(0, .045), (.0225, .045)], mat=cy, seg=seg(16)); tube(.021, -.05, -.034, tan, seg=seg(16), b=.003)
        block((.02, .03, .04), (0, PX - .06, H + .065), mat=dk, bevel=.003)
        for s in (-1, 1): # swept wings
            with at(T(s * (W + .05), PX + .05, H + .03) @ T(ry=s * -.35)): plate([(-.05, -.01), (.05, -.01), (.105, .085), (.075, .09)], .01, rot=(0, 0, PI / 2), mat=ol, bevel=.003); plate([(.062, .055), (.088, .055), (.103, .084), (.077, .088)], .013, rot=(0, 0, PI / 2), mat=hz, bevel=.002)

# ------------------------------------------------------------------ b: a reef that moved in
def reef():
    G = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .3, **k})
    return dict(skin=mat('coral skin', '#f4572e', 'bone', rough=.32), belly=mat('cream belly', '#ffe9bd', 'bone', rough=.4), teal=G('teal marks', '#0f8f97'), eye=G('eye', '#ffd23a', rough=.12), ink=G('ink', '#171a22', rough=.12), wht=G('shine', '#ffffff'), rock=mat('reef rock', '#6a4a8c', 'bone', rough=.75), rock2=mat('reef pink', '#c255a0', 'bone', rough=.7), barn=mat('barnacle', '#efe2c8', 'bone', rough=.6), hole=G('hole', '#2a1f33'), yel=G('sponge', '#ffb52a', rough=.55), kelp=mat('kelp', '#7a5a16', 'leather'), purple=G('paint purple', '#8a35f0', rough=.1), glow=mat('volt', '#35e8ff', 'glow', strength=2.2, game='#5cf2ff'), mouth=G('mouth', '#8c1238'))
def eyes(m, p, r, look=(0, -1, 0), brow=.5, s=(1, -1), out=.6):
    """A pair of cross yellow eyes at (+-x, y, z), with heavy lids."""
    for q in s:
        c = Vector((q * p[0], p[1], p[2])); d = (Vector((q * out, 0, 0)) + Vector(look)).normalized(); Ball(r, m['eye'], c, n=20); Ball(r * .62, m['ink'], c + d * r * .5, n=16); Ball(r * .2, m['wht'], c + d * r * 1.02 + Vector((0, 0, r * .3)), n=8)
        o = block((r * 1.9, r * 1.7, r * .5), mat=m['skin'], bevel=r * .15); o.matrix_world = Matrix.Translation(c + d * r * .35 + Vector((0, 0, r * .72))) @ Euler((0, q * brow, math.atan2(d.x, -d.y))).to_matrix().to_4x4()
def barnacle(x, y, r, m, h=None, lean=None):
    p, n = skin(x, y); n = Vector(lean).normalized() if lean else n; h = h or r * 1.1
    with at(Matrix.Translation(p - n * r * .3) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()): lathe([(r, 0), (r * .92, h * .4), (r * .6, h * 1.05), (r * .5, h * 1.08), (r * .4, h * .95)], mat=m['barn'], seg=seg(14)); lathe([(0, h * .82), (r * .46, h * .97)], mat=m['hole'], seg=seg(14))
def reef_base(n):
    m = reef(); R = np.random.RandomState(4); c = [(.098 * S(a), PX + .098 * C(a), .034 + .012 * R.rand()) for a in np.arange(9) * 2 * PI / 9]; c = [(x, y, skin(x, y)[0].z, r * (.8 if y < .0 else 1)) for x, y, r in c]; z0 = skin(0, PX)[0].z
    def f(P): d = kit.union([kit.sph(P, (x, y, z), r) for x, y, z, r in c] + [kit.ell(P, (0, PX, z0), (.095, .095, .036))], .03); return d + .004 * kit.noise(P, 38)
    carve('rock', f, (-.17, PX - .16, .12), (.17, PX + .17, .3), fine(190, 44), [m['rock'], m['rock2']], lambda P: np.where(kit.noise(P, 17, 3) + (P[:, 2] - .225) * 7 > .12, 1, 0))
    strap([(-.19, PX + .03), (-.1, PX + .02), (0, PX), (.1, PX + .02), (.19, PX + .03)], .035, .008, m['kelp']); strap([(0, PX + .06), (.01, PX + .13), (0, PX + .19)], .03, .008, m['kelp'])
    for x, y, r in ((.135, .02, .026), (.158, .055, .018), (-.14, .06, .028), (-.15, .015, .017), (.12, .15, .024), (-.09, .19, .022), (-.115, .155, .015), (.055, .215, .017)): barnacle(x, y, r, m)
    # coral twigs and tube sponges round the edge
    for x, y, h, lean in ((-.135, .12, .1, -.4), (.15, .1, .075, .5)): 
        p = Vector((x, y, skin(x, y)[0].z)); q = p + Vector((lean * h, .02, h)); Cable([p, p.lerp(q, .5) + Vector((.0, .008, 0)), q], .011, m['yel'], 8); Ball(.0125, m['yel'], q, n=10)
        for u, sx, l in ((.45, 1, .04), (.62, -1, .035)): a = p.lerp(q, u); b = a + Vector((sx * l, .0, l * .9)); Cable([a, a.lerp(b, .6) + Vector((sx * .005, 0, -.004)), b], .008, m['yel'], 6); Ball(.0095, m['yel'], b, n=8)
    # a starfish holds on at the back
    p, nn = skin(.02, .235); o = plate(star(.045, .5), .012, mat=m['skin'], bevel=.004); o.matrix_world = Matrix.Translation(p + nn * .004) @ nn.to_track_quat('Y', 'Z').to_matrix().to_4x4()
def reef_gun(n):
    m = reef(); sk, bl, te, ink, eye = (m[k] for k in ('skin', 'belly', 'teal', 'ink', 'eye')); Y = PX; fl = lambda pts: [(0, Y + y, z) for y, z in pts]
    if n == 1: # a seahorse with cheeks full of paint
        B = fl([(-.035, .3), (-.025, .275), (.005, .262), (.045, .272), (.062, .31), (.05, .36), (.022, .41), (.015, .455), (.04, .5), (.05, .535)]); rad = [.009, .012, .016, .022, .032, .048, .062, .058, .04, .036]
        def f(P):
            d, u = kit.limb(P, B, rad, 40); d = d + .0035 * np.sin(u * 95) * kit.smooth(.02, .2, u) * (1 - kit.smooth(.8, .95, u))
            h = kit.ell(P, (0, Y + .02, .56), (.05, .066, .05), (-.25, 0, 0)); ch = kit.union([kit.sph(P, (s * .034, Y - .02, .54), .031) for s in (-1, 1)], .02); sn = kit.cap(P, (0, Y - .02, .548), (0, Y - .185, .536), .023, .019); tip = kit.cap(P, (0, Y - .18, .5365), (0, Y - .205, .5345), .026, .031); d = kit.union([d, h, ch, sn, tip], .022); return np.maximum(d, -kit.cap(P, (0, Y - .16, .5385), (0, Y - .26, .53), .0135, .022))
        def pick(P): d, u = kit.limb(P, B, rad, 24); front = (P[:, 1] - Y) + .32 * (P[:, 2] - .41) < -.018; spots = kit.cells(P, 27, 5)[0] < .27; return np.where((P[:, 1] < Y - .185) , 3, np.where(front & (P[:, 2] < .5) & (P[:, 2] > .33), 1, np.where(spots & (np.abs(P[:, 0]) > .018) & (P[:, 1] > Y - .03), 2, 0)))
        carve('horse', f, (-.085, Y - .24, .235), (.085, Y + .13, .64), fine(300, 84), [sk, bl, te, m['purple']], pick)
        eyes(m, (.045, Y + .002, .575), .021, (0, -.8, 0), .42, out=1.); [Rod((x, Y + y, .6), (x * 2.2, Y + y + dy, .6 + h), .011, .002, m['yel'], 10) for x, y, dy, h in ((0, .012, -.012, .055), (.012, .03, .012, .045), (-.012, .03, .012, .045), (0, .052, .03, .04))]
        # fan on its back, small fins behind the cheeks
        for i in range(7): a = -.55 + i * .26; b = Vector((0, Y + .062 + .004 * abs(3 - i) * -1, .4)); e = b + Vector((0, .072 * C(a), .078 * S(a))); Rod(b, e, .0045, .0035, te, 6)
        plate([(.045, .355), (.115, .36), (.143, .4), (.13, .45), (.1, .478), (.05, .45)], .006, (0, Y, 0), (0, 0, PI / 2), m['yel'], .002)
        for s in (-1, 1): o = plate([(0, -.008), (.05, -.026), (.062, .002), (.045, .024), (0, .01)], .006, mat=m['yel'], bevel=.002); place(o, (s * .038, Y + .045, .53), (0, 0, PI / 2 - s * .7))
        for x, r in ((.012, .011), (-.012, .008)): Ball(r, m['purple'], (x, Y - .205, .505 - r), (.8, .7, 1.9), 12)
    if n == 2: # a pistol shrimp, all claw
        segs = [(-.045, .375, .062), (.0, .378, .064), (.045, .37, .06), (.085, .35, .053), (.115, .32, .046), (.13, .288, .037)]
        for i, (y, z, r) in enumerate(segs): Ball(r, sk if i % 2 == 0 else bl, (0, Y + y, z), (.92, .62, 1), 26); lathe([(r * .93, -.004), (r * .985, 0), (r * .93, .004)], (0, Y + y + .0, z), (PI / 2 + .25 * i - .2, 0, 0), te, seg(26))
        Ball(.056, sk, (0, Y - .085, .385), (.9, 1.05, .9), 26); Rod((0, Y - .12, .405), (0, Y - .185, .425), .014, .002, te, 8)
        for a in (-1.0, -.5, 0, .5, 1.0): o = plate([(0, -.012), (.05, -.022), (.07, 0), (.05, .022), (0, .012)], .008, mat=te if a in (0,) else sk, bevel=.002); o.matrix_world = Matrix.Translation((0, Y + .135, .272)) @ Euler((0, 0, PI / 2)).to_matrix().to_4x4() @ Euler((0, 0, 0)).to_matrix().to_4x4() @ Euler((PI / 2 + .25, 0, 0)).to_matrix().to_4x4() @ Matrix.Rotation(a, 4, 'Y') @ o.matrix_world
        for s in (-1, 1):
            for i in range(3): y = Y - .05 + i * .045; Cable([(s * .04, y, .345), (s * .085, y + .01, .34), (s * (.1 + .006 * i), y + .02, .262)], .0075, bl if i % 2 else sk, 10)
            Cable([(s * .02, Y - .13, .4), (s * .05, Y - .17, .47), (s * .1, Y - .1, .55), (s * .15, Y + .02, .565)], .0035, te, 18); Rod((s * .028, Y - .105, .42), (s * .036, Y - .12, .455), .009, mat=sk, n=8)
        eyes(m, (.037, Y - .125, .468), .023, (0, -1, 0), .45, out=.45)
        # the claw that does the work; the other one is tiny
        X = .0; Z = .4; Cable([(.045, Y - .085, .36), (.08, Y - .13, .355), (.055, Y - .175, .388)], .024, sk, 10)
        with at(T(.055, Y - .165, .392, k=1.4)):
            def f(P): d = kit.ell(P, (0, -.075, 0), (.05, .1, .062)); lo = kit.limb(P, [(0, -.1, -.03), (0, -.17, -.04), (0, -.215, -.012)], [.036, .026, .006], 12)[0]; d = kit.smin(d, lo, .03); return np.maximum(d, -kit.limb(P, [(0, -.105, .012), (0, -.17, .008), (0, -.26, .03)], [.012, .026, .05], 8)[0])
            carve('claw', f, (-.07, -.25, -.09), (.07, .04, .08), fine(200, 60), [sk, bl, te], lambda P: np.where((P[:, 2] < -.03) & (P[:, 1] < -.09), 1, np.where(kit.cells(P, 24, 3)[0] < .3, 2, 0)))
            def g(P): return kit.limb(P, [(0, -.075, .045), (0, -.13, .078), (0, -.185, .072), (0, -.225, .035)], [.03, .034, .024, .006], 14)[0]
            carve('thumb', g, (-.05, -.25, -.0), (.05, -.03, .12), fine(140, 40), [sk, bl], lambda P: np.where(P[:, 1] < -.185, 1, 0)); Rod((-.047, -.082, .042), (.047, -.082, .042), .016, mat=te, n=14)
            [Ball(.0095, m['barn'], (x, -.15 - .02 * i, -.012 + .006 * i), n=8) for i in range(3) for x in (-.012, .012)]; Ball(.017, m['glow'], (0, -.128, .018), n=12)
        Cable([(-.045, Y - .085, .36), (-.075, Y - .12, .335), (-.06, Y - .165, .345)], .011, sk, 10); Ball(.022, sk, (-.058, Y - .18, .35), (.8, 1.2, .9), 14); Rod((-.058, Y - .195, .357), (-.056, Y - .235, .362), .009, .002, bl, 8); Rod((-.058, Y - .195, .342), (-.056, Y - .23, .336), .008, .002, bl, 8)
    if n == 3: # an electric eel, coiled up and charged
        t = np.linspace(0, 1, 12); B = [(.082 * S(a), Y + .082 * C(a), .272 + .045 * u) for u, a in ((q, .6 + q * 8.2) for q in t)] + [(.045, Y + .045, .36), (.0, Y + .07, .42), (0, Y + .055, .485), (0, Y - .005, .522), (0, Y - .06, .52)]; rad = np.interp(np.linspace(0, 1, 17), [0, .12, .45, .8, 1], [.006, .021, .031, .036, .04])
        def f(P):
            d, u = kit.limb(P, B, rad, 72); up = kit.ell(P, (0, Y - .085, .535), (.049, .085, .035), (-.12, 0, 0)); lo = kit.ell(P, (0, Y - .075, .492), (.044, .078, .02), (.3, 0, 0)); d = kit.union([d, up, lo], .016); return np.maximum(d, -kit.cap(P, (0, Y - .07, .508), (0, Y - .2, .5), .017, .032))
        def pick(P):
            d, u = kit.limb(P, B, rad, 48); q = P[:, 2]; band = (np.abs((u * 17) % 1 - .5) < .1) & (u < .9) & (LOW[0] == 0); inside = kit.cap(P, (0, Y - .07, .508), (0, Y - .2, .5), .017, .032) < .004; jaw = (P[:, 1] < Y - .02) & (q < .505); return np.where(inside & (P[:, 1] < Y - .03), 3, np.where(band, 2, np.where(jaw, 1, 0)))
        if LOW[0]: # the browser's eel wears its bands as rings: painted ones come out ragged on so few triangles
            c = [Vector(p) for p in kit.spline(B, 171)]
            for i in range(25, 150, 14): r_ = float(np.interp(i / 170, np.linspace(0, 1, 17), rad)) * 1.2; d = (c[i + 1] - c[i - 1]).normalized(); lathe([(r_ * .75, -.009), (r_, -.009), (r_, .009), (r_ * .75, .009)], mat=m['glow'], seg=9).matrix_world = Matrix.Translation(c[i]) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        carve('eel', f, (-.13, Y - .19, .225), (.13, Y + .13, .6), fine(320, 92), [sk, bl, m['glow'], m['mouth']], pick)
        eyes(m, (.037, Y - .085, .563), .021, (0, -1, 0), .45, out=.8)
        r, z = np.linspace(.0, .13, 131), np.linspace(.56, .495, 66) # teeth: each one is rooted in the upper lip, found by looking outward from the middle of the mouth
        for s in (-1, 1):
            for a in (.16, .5, .85, 1.2, 1.5):
                d = Vector((s * S(a), -C(a), 0)); R_, Z_ = np.meshgrid(r, z, indexing='ij'); solid = f(np.c_[R_.ravel() * d.x, Y - .085 + R_.ravel() * d.y, Z_.ravel()].astype(np.float32)).reshape(R_.shape) < 0
                lip = r[solid[:, 25]].max() - .009; col = solid[np.abs(r - lip).argmin()]; k = 25 + int(np.argmin(col[25:])) if not col[25:].all() else 65; zl = z[k]
                if zl < .512: zl = .52; lip = r[solid[:, 40]].max() - .003 # mouth shut here: the tooth hangs over the lower lip
                p = Vector((0, Y - .085, 0)) + d * lip; Rod(p + Vector((0, 0, zl + .008)), p + d * .001 + Vector((0, 0, zl - .02)), .0068, .001, m['wht'], 8)
        Ball(.021, m['glow'], (0, Y - .105, .507), n=14)
        # crest along the neck, and a sparking tail
        c = kit.spline([(Y + .098, .37), (Y + .108, .43), (Y + .093, .5), (Y + .03, .558), (Y - .03, .572)], 12); e = kit.spline([(Y + .115, .355), (Y + .16, .45), (Y + .13, .55), (Y + .045, .615), (Y - .035, .58)], 12); k = [(p - (.0 if i % 2 else .012)) if 0 else p for i, p in enumerate(e)]; z = [p if i % 2 else p * .55 + c[i] * .45 for i, p in enumerate(k)]
        for i in range(12): plate([tuple(c[i] - (e[i] - c[i]) * .35), tuple(z[i]), tuple(z[i + 1]), tuple(c[i + 1] - (e[i + 1] - c[i + 1]) * .35)], .007, rot=(0, 0, PI / 2), mat=te, bevel=0)
        q = Vector(B[0]); Ball(.02, m['glow'], q, n=12); [Rod(q, q + Vector((.034 * S(a), .034 * C(a), .018)), .005, .001, m['glow'], 6) for a in np.arange(5) * 1.256]

# ------------------------------------------------------------------ c: whatever was lying on the beach
def junk():
    G = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .28, **k})
    return dict(red=G('toy red', '#ee2f2b'), wht=G('toy white', '#fff8ea'), yel=G('toy yellow', '#ffc21c'), blue=G('toy blue', '#1f7fe0'), aqua=G('toy aqua', '#17b3c4'), org=G('toy orange', '#ff7a1a'), lime=G('paint lime', '#3ed12f', rough=.1), ink=G('black plastic', '#1f2328', rough=.4), wood=mat('lolly stick', '#dba764', 'wood'), tape=mat('duct tape', '#a9b2b8', 'steel', rough=.45), rope=mat('rope', '#d8b77c', 'cloth'), tin=mat('tin', '#ccd3d8', 'steel', rough=.22), cop=mat('copper', '#e08a3c', 'brass'), hot=mat('hot pink', '#ff1f6a', 'glow', strength=2.4, game='#ff3f86'), pink=G('gum pink', '#ff5fa8'))
def junk_base(n):
    m = junk(); z = .222; R, r = .102, .031
    for i in range(8): # lifebuoy, in quarters
        a0, a1 = i * PI / 4 + PI / 8, (i + 1) * PI / 4 + PI / 8; bm = bmesh.new(); L = []; k = fine(8, 3); q = fine(16, 8)
        for j in range(k + 1): a = a0 + (a1 - a0) * j / k; L.append([bm.verts.new(((R + r * C(b)) * S(a), PX + (R + r * C(b)) * C(a), z + r * S(b))) for b in np.arange(q) * 2 * PI / q])
        for A, B in zip(L, L[1:]): [bm.faces.new((A[x], A[(x + 1) % q], B[(x + 1) % q], B[x])) for x in range(q)]
        bm.faces.new(L[0]); bm.faces.new(L[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); kit._obj(bm, 'buoy', m['wht'] if i % 2 else m['red'], smooth_angle=60)
    pts = [];
    for i in range(33): a = i * PI / 16; b = abs(S(i * PI / 8)); pts.append(((R + r + .001 + .012 * b) * S(a), PX + (R + r + .001 + .012 * b) * C(a), z + .004 - .012 * b))
    Cable([p for p in pts if p[1] > -.045], .0045, m['rope'], 70); [strap([(s * .135, PX + dy), (s * .165, PX + dy * 1.05), (s * .192, PX + dy * 1.1)], .036, .007, m['tape']) for s in (-1, 1) for dy in (-.0,)]; strap([(0, PX + .13), (0, PX + .19)], .036, .007, m['tape'])
    for d in ((1, 0), (-1, 0), (0, 1)): # tape over the buoy
        q = [(R + (r + .003) * C(b), z + (r + .003) * S(b)) for b in np.linspace(-.9, 2.6, fine(12, 6))]; bm = bmesh.new(); t = Vector((-d[1], d[0], 0)) * .019; L = [(bm.verts.new(Vector((d[0] * a, PX + d[1] * a, h)) + t), bm.verts.new(Vector((d[0] * a, PX + d[1] * a, h)) - t)) for a, h in q]; [bm.faces.new((A[0], A[1], B[1], B[0])) for A, B in zip(L, L[1:])]; o = kit._obj(bm, 'tape', m['tape'], smooth_angle=60); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .003; s.offset = 0
def junk_gun(n):
    m = junk(); red, wht, yel, blue, aqua, org, lime, ink, wood, tape, rope, tin, cop, hot = (m[k] for k in ('red', 'wht', 'yel', 'blue', 'aqua', 'org', 'lime', 'ink', 'wood', 'tape', 'rope', 'tin', 'cop', 'hot')); Y = PX
    # upturned sand bucket, with a castle-shaped bottom
    lathe([(.0, .245), (.088, .245), (.094, .249), (.094, .262), (.087, .266), (.072, .352), (.068, .358), (0, .358)], (0, Y, 0), mat=yel, seg=seg(40)); [block((.024, .016, .022), (.06 * S(a), Y + .06 * C(a), .364), (0, 0, -a), yel, .003) for a in np.arange(8) * PI / 4 + PI / 8]
    for a in (PI / 2, -PI / 2): d = Vector((S(a), -C(a), 0)); o = plate(star(.026), .006, mat=blue, bevel=.002); o.matrix_world = Matrix.Translation(Vector((0, Y, .305)) + d * .0815) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(-.18, 4, 'X'); Rod(Vector((0, Y, .256)) + Vector((0, 0, 0)) + d * .09, Vector((0, Y, .256)) + d * .102, .009, mat=wht, n=12)
    Cable([(.099, Y, .256), (.106, Y + .06, .262), (.07, Y + .118, .272), (0, Y + .135, .276), (-.07, Y + .118, .272), (-.106, Y + .06, .262), (-.099, Y, .256)], .0055, wht, 28)
    def wrap(y, w, x, z0, z1, mt=tape): # a loop of tape round everything between z0 and z1
        o = lathe([(1, -w / 2), (1.0, w / 2)], rot=(PI / 2, 0, 0), mat=mt, seg=seg(28)); o.matrix_world = Matrix.Translation((0, y, (z0 + z1) / 2)) @ Matrix.Diagonal((x, 1, (z1 - z0) / 2, 1)) @ o.matrix_world; q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .003
    if n == 1: # water pistol with a sun-cream bottle for a tank
        prof = [(.145, .47), (.13, .488), (-.13, .482), (-.15, .47), (-.15, .432), (-.13, .42), (-.03, .415), (-.02, .395), (.045, .395), (.075, .31), (.13, .318), (.118, .4), (.15, .43)]; plate(prof, .058, (0, Y, 0), (0, 0, PI / 2), aqua, .011); plate([(.1, .45), (.1, .47), (-.11, .467), (-.11, .437), (-.0, .435), (.02, .45)], .064, (0, Y, 0), (0, 0, PI / 2), blue, .004)
        for s in (-1, 1): [block((.006, .012, .05), (s * .029, Y + .098 - i * .003 + (.0), .37), (.1 + .14, 0, 0), blue, .002) for i in range(1)]; [plate(star(.017), .004, (s * .0335, Y + .06, .46), (0, 0, PI / 2), yel, 0)]
        plate([(-.028, .4), (-.012, .4), (-.0, .372), (-.012, .366)], .014, (0, Y - .0, 0), (0, 0, PI / 2), org, .003)
        with at(FWD(Y, .452)): lathe([(0, .14), (.024, .14), (.024, .205), (.034, .212), (.034, .232), (.026, .24), (.0165, .24)], mat=org, seg=seg(24)); lathe([(0, .232), (.0165, .239)], mat=lime, seg=seg(14)); ring(.024, .175, .012, .005, yel, seg=seg(24))
        for x, r in ((0, .012), (.012, .008)): Ball(r, lime, (x, Y - .238, .43 - r), (.8, .7, 2), 12)
        with at(T(0, Y + .03, .49, rx=.12)): lathe([(0, 0), (.02, 0), (.02, .022), (.03, .024), (.03, .044), (0, .044)], mat=org, seg=seg(20)); lathe([(.022, .044), (.05, .062), (.054, .075), (.054, .1)], mat=lime, seg=seg(28)); lathe([(.0545, .1), (.0545, .145)], mat=wht, seg=seg(28)); lathe([(.054, .145), (.054, .172), (.046, .184), (0, .186)], mat=lime, seg=seg(28)); [plate([(a * .5, b * .5) for a, b in star(.042, .62, 9)], .004, (0, s * .0545, .1225), mat=yel, bevel=0) for s in (-1, 1)]; [plate([(a * .5, b * .5) for a, b in star(.042, .62, 9)], .004, (s * .0545, 0, .1225), (0, 0, PI / 2), yel, 0) for s in (-1, 1)]
        for s in (-1, 1): block((.008, .05, .16), (s * .036, Y - .03, .4), (.25, 0, 0), wood, .003)
        wrap(Y - .075, .022, .036, .412, .494); wrap(Y + .095, .02, .037, .4, .492)
    if n == 2: # straws, a drinks can and a funnel full of bubble gum
        with at(FWD(Y, .425)):
            lathe([(0, -.115), (.035, -.115), (.04, -.12), (.047, -.105), (.056, -.095)], mat=tin, seg=seg(32)); lathe([(.056, -.095), (.056, -.03)], mat=red, seg=seg(32)); lathe([(.0563, -.03), (.0563, .02)], mat=wht, seg=seg(32)); lathe([(.056, .02), (.056, .085)], mat=red, seg=seg(32)); lathe([(.056, .085), (.047, .1), (.045, .108), (.04, .1), (0, .1)], mat=tin, seg=seg(32))
            for i in range(7):
                a = i * PI / 3; x, y = (0, 0) if i == 6 else (.0255 * C(a), .0255 * S(a)); L = .3 - .018 * (i % 3) + (.02 if i == 6 else 0); k = 8; z = np.linspace(.095, L, k + 1)
                for j in range(k): lathe([(.0118, z[j]), (.0118, z[j + 1])] + ([(.0085, z[j + 1]), (.0085, z[j + 1] - .012)] if j == k - 1 else []), (x, y, 0), mat=(red, blue, org)[i % 3] if j % 2 else wht, seg=seg(14))
                lathe([(0, L - .012), (.0085, L - .012)], (x, y, 0), mat=ink, seg=seg(12))
            for z, mt in ((.15, blue), (.158, yel), (.232, m['pink'])): ring(.037, z, .009, .005, mt, seg=seg(24))
        lathe([(0, .475), (.02, .475), (.02, .5), (.07, .555), (.074, .555), (.074, .563), (.066, .563), (.05, .545), (0, .545)], (0, Y + .02, 0), mat=blue, seg=seg(32)); R = np.random.RandomState(2); cols = [m['pink'], lime, yel, red, wht, org, aqua]
        for i, (r, k, h) in enumerate([(.05, 8, .562), (.027, 5, .582), (.0, 1, .6)]):
            for j in range(k): a = j * 2 * PI / k + i * .4; Ball(.0205, cols[(j * 3 + i * 2) % 7], (r * S(a), Y + .02 + r * C(a), h), n=14)
        Rod((.054, Y + .05, .425), (.092, Y + .05, .425), .008, mat=tin, n=10); block((.01, .022, .1), (.09, Y + .05 + .032, .4 + .055), (-.75, 0, 0), wood, .003); Rod((.088, Y + .115, .49), (.125, Y + .115, .49), .013, mat=red, n=14, bevel=.003)
        wrap(Y + .045, .02, .0585, .352, .4835); wrap(Y - .045, .02, .0585, .352, .4835)
    if n == 3: # torch, magnifying glass, old batteries and a CD
        with at(FWD(Y, .432)):
            lathe([(0, -.15), (.03, -.15), (.036, -.142), (.036, -.12)], mat=ink, seg=seg(28)); lathe([(.034, -.12), (.034, .05), (.04, .06), (.058, .1), (.062, .105), (.062, .14), (.055, .145), (.052, .135)], mat=red, seg=seg(32)); lathe([(0, .13), (.053, .136)], mat=hot, seg=seg(28)); [ring(.034, z, .012, .005, ink, seg=seg(24)) for z in (-.09, -.066, -.042, -.018)]; ring(.062, .122, .012, .004, wht, seg=seg(32))
            disc_ = lathe([(.012, -.158), (.082, -.158), (.082, -.154), (.012, -.154)], mat=tin, seg=seg(40)); lathe([(.028, -.1595), (.048, -.1595)], mat=m['pink'], seg=seg(32)); lathe([(.056, -.1595), (.066, -.1595)], mat=aqua, seg=seg(32)); lathe([(0, -.166), (.012, -.166), (.012, -.148), (0, -.148)], mat=red, seg=seg(16))
            t = [(.06 + .0075 * C(a), .235 + .0075 * S(a)) for a in np.linspace(0, 2 * PI, 9)]; lathe(t, mat=ink, seg=seg(36)); lathe([(0, .228), (.03, .23), (.055, .235), (.03, .24), (0, .242)], mat=hot, seg=seg(28)); lathe([(0, .31 - .02), (.006, .27), (.014, .2425), (0, .24)][::-1], mat=hot, seg=seg(12))
        for s in (-1, 1): block((.007, .16, .02), (s * .066, Y - .165, .432), mat=wood, bevel=.003); Rod((s * .06, Y - .235, .432), (s * .076, Y - .235, .432), .007, mat=tin, n=8)
        Rod((0, Y - .235, .372), (0, Y - .235, .352), .008, mat=ink, n=12)
        for s in (-1, 1): # batteries on both sides
            with at(FWD(Y + .03, .422, s * .053)): lathe([(0, -.075), (.021, -.075), (.021, .03)], mat=ink, seg=seg(22)); lathe([(.0211, .03), (.021, .062), (.017, .067), (0, .067)], mat=cop, seg=seg(22)); lathe([(0, .076), (.008, .076), (.008, .066)], mat=tin, seg=seg(12))
            Cable([(s * .053, Y - .042, .422), (s * .06, Y - .065, .45), (s * .04, Y - .08, .485), (s * .02, Y - .06, .478)], .004, (red, blue)[s > 0], 14)
        wrap(Y + .05, .024, .0765, .39, .4705)
        # sunglasses on top, because lasers
        for s in (-1, 1): plate([(-.03, .012), (.03, .014), (.026, -.016), (.008, -.024), (-.016, -.022), (-.028, -.008)][::s], .008, (s * .034, Y - .1, .518), mat=ink, bevel=.003); block((.006, .1, .008), (s * .062, Y - .052, .527), (-.05, 0, 0), yel, .002); plate([(-.034, .0125), (.034, .0165), (.034, .0225), (-.034, .0185)][::s], .011, (s * .034, Y - .1, .518), mat=yel, bevel=.002)
        block((.02, .009, .007), (0, Y - .1, .527), mat=yel, bevel=.002); block((.018, .03, .03), (0, Y - .092, .506), mat=ink, bevel=.003)
lv = lambda b, g: [((lambda i=i: b(i)), (lambda i=i: g(i))) for i in (1, 2, 3)]
DESIGNS = {'turret_a': (lv(cyber_base, cyber_gun), {}), 'turret_b': (lv(reef_base, reef_gun), {}), 'turret_c': (lv(junk_base, junk_gun), {})}
if __name__ == '__main__': run(DESIGNS)
