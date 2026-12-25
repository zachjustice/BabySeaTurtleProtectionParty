"""The cyberpunk mecha as a game model. python3 game_mecha.py [size]. The finished build is kept in /work/game/mecha_high.blend; delete that file after changing mecha_cyberpunk.py.
The build runs twice: once as painted, once with plain low shapes (no bevels, few sides, no bolts or wires) that carry the baked pictures. So the armour keeps its true corners."""
import game, mecha_cyberpunk as mc
from game import *
from mathutils.bvhtree import BVHTree
OUTG = '/work/game'; HIGH = OUTG + '/mecha_high.blend'; SIZE = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2048; t0 = time.time(); D = bpy.data
SIDED = ('thigh', 'shin', 'foot', 'thruster'); BONE = dict(pelvis='hips', torso='torso', backpack='torso', pauldron='torso', head='head', cannon='fore_r', forearm='fore_l', hand='hand_l', broom_head='hand_l', pod='pod')
K = {n: getattr(mc, n) for n in 'part rod lathe cable ball block hose louvers fan strip shell merge decal cut chute broom sculpt holo plate'.split()}
# ------------------------------------------------------------------ which bone and which picture group each object belongs to
now = dict(deep=0, tag=None, link=0)
def tag(o, bone, group): o['bone'], o['group'] = bone, group
def part(fn, m, *a, **k):
    old = set(D.objects); now['deep'] += 1; r = K['part'](fn, m, *a, **k); now['deep'] -= 1
    if not now['deep']:
        n, s = fn.__name__, 'l' if Matrix(m).translation.x > 0 else 'r'; g = n + '_' + s if n in SIDED + ('pauldron', 'upper_arm') else 'torso' if n == '<lambda>' else n; b = 'jet_' + s if n == 'thruster' else 'upper_' + s if n == 'upper_arm' else g if n in SIDED else BONE.get(n, 'torso')
        if now['tag'] == 'chute': b, g = 'link_%d' % (now['link'] // 3), 'chute'; now['link'] += 1
        for o in set(D.objects) - old: tag(o, b, g)
    return r
def held(name, bone, group):
    def f(*a, **k):
        old = set(D.objects); now['tag'] = name; r = K[name](*a, **k); now['tag'] = None
        for o in set(D.objects) - old:
            if 'bone' not in o: tag(o, bone, group)
        return r
    return f
none = lambda *a, **k: D.objects.new('none', None)
def make(low):
    """The whole suit, tagged. low: with the plain shapes."""
    now.update(deep=0, tag=None, link=0); mc.broom_head, mc.part, mc.chute, mc.broom, mc.holo = full_broom_head, part, held('chute', 'link_0', 'chute'), held('broom', 'hand_l', 'broom_head'), lambda: None
    hose = low_hose if low else K['hose']; mc.hose = lambda pts, r, *a, **k: hose(pts[:3] if not now['deep'] else pts, r, *a, **k)    # the hose behind the leg stops at the thigh, so the knee can bend
    if low:
        for n, f in LOW.items(): setattr(mc, n, f)
    old = set(D.objects); mc.build(); bpy.context.view_layer.update()
    for o in set(D.objects) - old:
        if o.type not in ('MESH', 'CURVE') or (o.type == 'MESH' and any(m and m.name.startswith('glass') for m in o.data.materials)): D.objects.remove(o); continue
        c = sum((o.matrix_world @ Vector(q) for q in o.bound_box), Vector()) / 8
        if 'bone' not in o: tag(o, *(('thigh_' + 'rl'[c.x > 0],) * 2 if c.z < 2.1 else ('torso', 'torso')))
        if o['group'] == 'cannon' and (mc.P['gun'].inverted() @ c).z < -.95: tag(o, 'barrels', 'barrels')
        if o['group'] == 'torso' and any(m and m.name.split('.')[0] in PILOT for m in o.data.materials): tag(o, 'torso', 'cab')
PILOT = ('skin', 'hairm', 'shirt', 'felt', 'band', 'cloth', 'glove')
# ------------------------------------------------------------------ plain shapes
sides = lambda r, seg: min(seg, 5 if r < .03 else 6 if r < .05 else 8 if r < .09 else 12 if r < .17 else 16 if r < .3 else 24)
def low_rod(a, b, r, r2=None, mat=None, bevel=0, seg=32, name='rod'): L = (Vector(b) - Vector(a)).length; return none() if r < .012 or (r < .032 and L < .07) or r * L < .0006 else K['rod'](a, b, r, r2, mat, 0, sides(r, seg), name)
def low_lathe(profile, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, seg=48, bevel=0, name='lathe'): r = max(p[0] for p in profile); h = np.ptp([p[1] for p in profile]); return none() if r < .03 or h < .01 else K['lathe'](profile, loc, rot, mat, sides(r, seg), 0, name)
def low_cable(pts, r=.02, mat=None, n=40, name='cable'): return low_wire(pts) if r == .006 else none() if r < .0165 else low_tube(pts, r, mat, max(3, min(8, n)))
def low_wire(pts): return mc.tube(pts, lambda u: .011, mc.M['steel'], n=4, seg=3)    # the tall aerial
def low_tube(pts, r, mat, n): o = mc.tube(pts, lambda u: r, mat or mc.M['rubber'], n=n, seg=5); return o
def low_hose(pts, r, mat=None, rib=.022): return low_tube(pts, r * 1.1, mat, 4 * (len(pts) - 1))
def low_ball(r, mat=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=40): return none() if r < .02 else K['ball'](r, mat, loc, scale, 6 if r < .05 else 10)
def low_block(size, *a, **k): s = sorted(size); return none() if s[2] < .06 or s[1] < .02 or s[1] * s[2] < .0022 or tuple(size) == (.15, .012, .1) else K['block'](size, *a, **k)
def low_louvers(w, h, loc, rot=(0, 0, 0), n=5): mc.part(lambda: K['block']((w, .04, h), (0, -.008, 0)), mc.T(*loc) @ Euler(rot).to_matrix().to_4x4())
def low_fan(r, loc, rot=(0, 0, 0), depth=.1, spin=0, blades=9): mc.part(lambda: (K['lathe']([(r * .98, 0), (r * 1.12, 0), (r * 1.12, depth), (r * .98, depth)], rot=(math.pi / 2, 0, 0), seg=20), K['rod']((0, 0, 0), (0, -depth * .75, 0), r, seg=20)), mc.T(*loc) @ Euler(rot).to_matrix().to_4x4())
def low_strip(a, b, mat='cyan', r=.014, up=(0, 0, 1)): return K['rod'](a, b, r * 1.6, mat=mc.M[mat], seg=5)
def low_shell(r, a0, a1, z0, z1, mat, th=.022, bulge=.03):
    n, k = 6, 2; bm = bmesh.new(); g = [[bm.verts.new(((r + bulge * math.sin(math.pi * j / k)) * math.cos(a0 + (a1 - a0) * i / n), (r + bulge * math.sin(math.pi * j / k)) * math.sin(a0 + (a1 - a0) * i / n), z0 + (z1 - z0) * j / k)) for i in range(n + 1)] for j in range(k + 1)]; [bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])) for i in range(n) for j in range(k)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = mc._wrap(bm, 'shell', mc.M[mat]); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = th; q.offset = 1; return o
def low_merge(objs):
    for o in objs: D.objects.remove(o)
    return none()
def low_sculpt(f, lo, hi, res=200, name='sculpt', mat=None, attrs=None, block=12):
    o = K['sculpt'](f, lo, hi, 72, name, mat); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, dict(face=360, hair=200, shirt=360, hat=300, kerchief=140, fist=90)[name] / tris(o)); return o
def low_broom_head(): K['broom_head'](); K['block']((1.12, .17, .26), (0, 0, .135), taper=(.96, .85))
def full_broom_head(): K['broom_head'](); K['block']((1.1, .1, .2), (0, 0, .15), mat=mc.M['burnt'], bevel=0); K['block']((1.08, .09, .03), (0, 0, .035), mat=mc.M['cyan'], bevel=0)    # something behind the gaps between the bristles
K['broom_head'] = mc.broom_head; full_broom_head.__name__ = low_broom_head.__name__ = 'broom_head'
LOW = dict(rod=low_rod, lathe=low_lathe, cable=low_cable, ball=low_ball, block=low_block, louvers=low_louvers, fan=low_fan, strip=low_strip, shell=low_shell, merge=low_merge, decal=none, sculpt=low_sculpt, broom_head=low_broom_head)
# ------------------------------------------------------------------ the painted suit, kept in a file with its measures
if not os.path.exists(HIGH):
    reset(); make(False); w = D.materials['cabwall'].node_tree.nodes['Principled BSDF'].inputs['Emission Color']; w.default_value = (.008, .06, .075, 1); P = mc.P; old = [o for o in D.objects]; new = real(old)
    info = {k: [list(r) for r in P[k]] for k in P if isinstance(P[k], Matrix)} | {'muz': list(P['muz']), 'aim': list(P['aim'])}; bpy.context.scene['info'] = json.dumps(info)
    for o in new: s = D.objects[o.name[5:]] if o.name[5:] in D.objects else None; o['group'] = s['group']; o['decal'] = s.data.materials[0].name.startswith('dec_') if s.data.materials and s.data.materials[0] else False
    for o in old: D.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=HIGH); print('high', len(new), time.time() - t0, flush=True)
bpy.ops.wm.open_mainfile(filepath=HIGH); info = json.loads(bpy.context.scene['info']); HI = list(D.objects)
for o in HI: o.hide_set(True)
# ------------------------------------------------------------------ the plain suit: one mesh for each picture group, bones noted on its points
make(True); LO = [o for o in D.objects if o not in HI and 'group' in o]
for o in LO:
    for m in [m for m in o.modifiers if m.type == 'BEVEL']: o.modifiers.remove(m)
for i, o in enumerate(LO): o.name = f'lo_{i}'
new = real(LO); GR = {}
BN = sorted({o['bone'] for o in LO}); 
for o in new: s = D.objects[o.name[5:]]; a = o.data.attributes.new('b', 'INT', 'POINT'); a.data.foreach_set('value', np.full(len(o.data.vertices), BN.index(s['bone']), np.int32)); GR.setdefault(s['group'], []).append(o)
for o in LO: D.objects.remove(o)
def shown(objs):
    """Drops faces that nothing outside can see. Tested only against what moves with them."""
    ray = np.random.RandomState(1).normal(size=(28, 3)); ray /= np.linalg.norm(ray, axis=1)[:, None]; ray = [Vector(r) for r in ray]; T = {}
    for o in objs: a = o.data.attributes['b'].data[0].value; T.setdefault(BN[a].split('_')[0] if BN[a][:4] == 'link' else a, []).append(o)
    n = [0, 0]
    for g in T.values():
        V_, F_ = [], []
        for o in g: k = len(V_); M_ = o.matrix_world; V_ += [M_ @ v.co for v in o.data.vertices]; F_ += [[k + i for i in p.vertices] for p in o.data.polygons]
        tree = BVHTree.FromPolygons(V_, F_)
        for o in g:
            M_ = o.matrix_world; sg = -1 if M_.determinant() < 0 else 1; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bad = []
            for f in bm.faces:
                q = [M_ @ v.co for v in f.verts]; c = sum(q, Vector()) / len(q); N = (q[1] - q[0]).cross(q[2] - q[0]).normalized() * sg; hits = 0
                for p in [c] + [c.lerp(x, .8) for x in q]:
                    for r in ray:
                        d = r if r.dot(N) > 0 else -r
                        if d.dot(N) > .08 and tree.ray_cast(p + N * .002, d, 3)[0] is None: hits += 1
                    if hits > 2: break
                n[0] += 1
                if hits <= 2: bad.append(f); n[1] += 1
            bmesh.ops.delete(bm, geom=bad, context='FACES'); bm.to_mesh(o.data); bm.free()
    return n
low, LOOK = {}, {}; TINT = 'rubber lens cabwall frame grey green hairm shirt khaki felt glove skin burnt cloth redc coral brass yelc bone steel chrome'.split()    # dark to light, so that alike pieces lie side by side on the sheet and far-off views don't mix them
for g, objs in sorted(GR.items()):
    a = sum(tris(o) for o in objs); n = shown(objs); objs = [o for o in objs if len(o.data.polygons)]; m = merged(objs, g); q = [x.name.split('.')[0] if x else '' for x in m.data.materials] or ['']; LOOK[m.name] = [TINT.index(q[p.material_index]) if q[p.material_index] in TINT else 99 for p in m.data.polygons]; m.data.materials.clear(); m.data.polygons.foreach_set('use_smooth', np.ones(len(m.data.polygons), bool)); m.data.set_sharp_from_angle(angle=math.radians(20)); low[g] = m; print(f'{g:12s} objects {len(objs):4d} tris {a:6d} -> {tris(m):6d}  area {sum(p.area for p in m.data.polygons):.1f}', flush=True)
for o in new: D.objects.remove(o)
print('total', sum(tris(o) for o in low.values()), 'area', sum(p.area for o in low.values() for p in o.data.polygons), time.time() - t0, BN)
ROOM = dict(cab=3., head=1.5, torso=1.15, pauldron_l=1.3, pauldron_r=1.3, pod=1.05, cannon=1.2, barrels=1.05, foot_l=.85, foot_r=.85, upper_arm_l=.75, upper_arm_r=.75, thruster_l=.9, thruster_r=.9, pelvis=.85, chute=.7, broom_head=1.25, forearm=.9); L = list(low.values()); unwrap(L, {low[k]: v for k, v in ROOM.items()}, margin=.0011)
def repack(objs, pad):
    """Tighter sheet than Blender gives for thousands of small flat pieces: each turned upright, sorted by height, laid in rows. pad: gap as a part of the sheet."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import ConvexHull
    n0, UV, I, K_ = 0, [], [], []
    for o in objs:
        me = o.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); _, k = np.unique(np.round(uv * 2e5), axis=0, return_inverse=True); k = k.ravel(); e = np.array([(k[a], k[b]) for p in me.polygons for a, b in zip(p.loop_indices, list(p.loop_indices)[1:])]); _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (k.max() + 1,) * 2), False); UV.append(uv); I.append(c[k] + n0); n0 += c.max() + 1; K_ += [LOOK[o.name][p.index] for p in me.polygons for _ in p.loop_indices]
    U = np.concatenate(UV); I = np.concatenate(I); order = np.argsort(I, kind='stable'); parts = np.split(order, np.cumsum(np.bincount(I))[:-1]); wh = []
    for q in parts:
        x = U[q]
        try: h = x[ConvexHull(x).vertices]
        except Exception: h = x
        best = None
        for d in np.roll(h, -1, 0) - h:
            l = np.hypot(*d)
            if l < 1e-9: continue
            d = d / l; R = np.array([[d[0], -d[1]], [d[1], d[0]]]); y = h @ R; w = np.ptp(y, axis=0)
            if best is None or w[0] * w[1] < best[0]: best = (w[0] * w[1], R, w)
        if best is None: best = (0, np.eye(2), np.ptp(x, axis=0))
        R, w = best[1], best[2]
        if w[1] > w[0]: R = R @ np.array([[0, 1.], [-1, 0]])     # long side along the row; a turn, never a mirror
        y = x @ R; U[q] = y - y.min(0); wh.append(U[q].max(0))
    wh = np.array(wh); by = np.lexsort((-wh[:, 1], [K_[q[0]] for q in parts], -np.floor(np.log(np.maximum(wh[:, 1], 1e-6)) / .22)))
    def lay(k):
        at = np.zeros_like(wh); x, y, row = pad, pad, 0
        for i in by:
            w, h = wh[i] * k
            if x + w + pad > 1: x = pad; y += row + pad; row = 0
            at[i] = x, y; x += w + pad; row = max(row, h)
        return at, y + row + pad
    lo, hi = 0, 1 / max(wh.max(), 1e-9)
    for _ in range(30):
        m = (lo + hi) / 2
        if lay(m)[1] <= 1: lo = m
        else: hi = m
    at = lay(lo)[0]; U = U * lo + at[I]; print('sheet used', (wh.prod(1) * lo * lo).sum(), 'pieces', len(wh)); i = 0
    for o in objs: n = len(o.data.loops); o.data.uv_layers.active.data.foreach_set('uv', U[i:i + n].astype(np.float32).ravel()); i += n
repack(L, 3.6 / 2048)
if 'uv' in sys.argv: show_uv(L, '/tmp/uv.png', 2000); sys.exit()
# ------------------------------------------------------------------ pictures. Letters and stickers are see-through, so they get a bake of their own and go on top
def fewer(objs):
    """Blender bakes from one source object at a time, about a third of a second each. So small ones are joined, and each point remembers where it was on its own part, because the paint is laid out there. Painted plates are only joined with others that lie the same way: their photographed rust is projected along the object's axes."""
    q = np.random.RandomState(4); T = {}
    for o in objs:
        me = o.data; P = verts(o) + q.rand() * np.array([37, 71, 53.]); me.attributes.new('oc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', P.astype(np.float32).ravel()); r = o.matrix_world.to_quaternion(); r = r if r.w >= 0 else -r; paint = any(m and m.name in ('khaki', 'green', 'coral', 'grey', 'bone') for m in me.materials); T.setdefault((o['group'], bool(o['decal']), tuple(round(x, 1) for x in r) if paint else None, o.matrix_world.determinant() < 0), []).append(o)
    out = []
    for k, g in T.items():
        for o in g: o.data = o.data.copy() if o.data.users > 1 else o.data
        pick(g, g[0]); len(g) > 1 and bpy.ops.object.join(); g[0]['group'], g[0]['decal'] = k[0], k[1]; out.append(g[0])
    for m in {m for o in out for m in o.data.materials if m and m.use_nodes}:
        nt = m.node_tree
        for l in list(nt.links):
            if l.from_node.type == 'TEX_COORD' and l.from_socket.name == 'Object': to = l.to_socket; n = nt.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'oc'; nt.links.new(n.outputs['Vector'], to)
            elif l.from_node.type == 'OBJECT_INFO': to = l.to_socket; nt.links.remove(l); to.default_value = 0
    print('sources', len(objs), '->', len(out), time.time() - t0, flush=True); return out
if 'rig' not in sys.argv: HI = fewer(HI)
SRC = {g: [o for o in HI if o['group'] == g and not o['decal']] for g in low}
def decals(size):
    s = bpy.context.scene; q = [o for o in HI if o['decal']]; mats = {m for o in q for m in o.data.materials}; tn = next(n for n in L[0].data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); out = []; allo = {o: o.hide_render for o in D.objects}
    for o in D.objects: o.hide_render = True
    for kind in ('c', 'a'):
        for m in mats:
            nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(b.inputs['Base Color' if kind == 'c' else 'Alpha'].links[0].from_socket, e.inputs[0]); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
        im = D.images.new('d_' + kind, size, size, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn.image = im; s.cycles.samples = 8
        for o in q: o.hide_render = False
        for i, l in enumerate(L): l.hide_render = False; pick(q + [l], l); bpy.ops.object.bake(type='EMIT', use_clear=i == 0, cage_extrusion=.035, max_ray_distance=.05); l.hide_render = True
        for o in q: o.hide_render = True
        a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); out.append(a.reshape(size, size, 4)[::-1, :, :3].copy())
    for o, v in allo.items(): o.hide_render = v
    return out
def soft(n):
    """Dents and gloss at under half detail and metal in six steps: less than half the download. The letters are in the other picture, at full size."""
    from PIL import Image; w = n.shape[0]; half = [np.asarray(Image.fromarray(n[..., i]).resize((w * 7 // 16,) * 2, Image.BOX)) for i in range(4)]; half[3] = (np.round(half[3] / 51.) * 51).astype(np.uint8); return np.dstack([np.asarray(Image.fromarray(q).resize((w,) * 2, Image.NEAREST if i == 3 else Image.BICUBIC)) for i, q in enumerate(half)])
def finish(path, size):
    """Fills points no ray reached from their neighbours, then lays the letters on."""
    from PIL import Image; from scipy.ndimage import distance_transform_edt
    c, n = [np.asarray(Image.open(f'{path}_{k}.png')).copy() for k in 'cn']; hole = n[..., 2] < 3; ix = distance_transform_edt(hole, return_distances=False, return_indices=True); c, n = c[tuple(ix)], n[tuple(ix)]; dc, da = decals(size); a = np.clip(da[..., :1], 0, 1); e = 255 * np.where(dc <= .0031308, dc * 12.92, 1.055 * np.clip(dc, 1e-6, 1) ** (1 / 2.4) - .055)
    c[..., :3] = c[..., :3] * (1 - a) + np.clip(e, 0, 255) * a; n[..., 3:] = n[..., 3:] * (1 - a); n = soft(n); Image.fromarray(c).save(path + '_c.png'); Image.fromarray(n).save(path + '_n.png'); print('holes', hole.mean(), 'letters', (a > .3).mean(), time.time() - t0)
def show_(mats, kind, f=game._show): bpy.context.scene.render.bake.margin = 0; return f(mats, kind)     # a group's margin would run over pieces of the groups baked before it: finish() fills the gaps instead
game._show = show_
if 'rig' not in sys.argv: bake([SRC[g] for g in low], L, OUTG + '/mecha', SIZE, .04, samples=6, ao=20, ao_dist=.9, ao_dark=.5); finish(OUTG + '/mecha', SIZE)
# ------------------------------------------------------------------ skeleton: every point follows one bone
X = {k: Matrix(v) for k, v in info.items() if k not in ('muz', 'aim')}; TO = X['to']; W = lambda *p: TO @ Vector(p); hp, bt = Vector((1.76, -1.12, .02)), Vector((1.40, -.62, 3.95)); g = hp + (bt - hp).normalized() * 2.45; el = X['fa'].translation
B = {'root': ((0, 0, 0), 0, None), 'hips': ((0, 0, 1.88), 0, 'root'), 'torso': ((0, 0, 2.21), 0, 'hips'), 'head': (W(0, -.4, 1.38), 0, 'torso'), 'pod': (X['pod'].translation, 0, 'torso'), 'mouth': (X['pod'] @ Vector((0, -.5, 0)), 0, 'pod')}
for s, i, an in (('l', 1, (.80, .34, .27)), ('r', -1, (-.86, -.42, .27))): B |= {'thigh_' + s: (X[f'th{i}'].translation, 0, 'hips'), 'shin_' + s: (X[f'sh{i}'].translation, 0, 'thigh_' + s), 'foot_' + s: (an, 0, 'shin_' + s), 'jet_' + s: (W(i * 1.42, .6, 1.42), 0, 'torso'), 'nozzle_' + s: (X[f'tr{i}'] @ Vector((0, 0, -.6)), 0, 'jet_' + s), 'plume_' + s: (X[f'tr{i}'] @ Vector((0, 0, -1.6)), 0, 'jet_' + s), 'upper_' + s: (W(i * .98, .02, 1.12), 0, 'torso')}
B |= {'fore_r': (X['gun'].translation, 0, 'upper_r'), 'barrels': (X['gun'] @ Vector((0, -.02, -.8)), 0, 'fore_r'), 'muzzle': (X['gun'] @ Vector((0, -.02, -1.9)), 0, 'barrels'), 'fore_l': (el, 0, 'upper_l'), 'hand_l': (g + (el - g).normalized() * .2, 0, 'fore_l'), 'broom': (hp, 0, 'hand_l')}
ch = low['chute']; P = verts(ch); b = np.empty(len(P), np.int32); ch.data.attributes['b'].data.foreach_get('value', b)
for i in range(12): B['link_%d' % i] = (P[b == BN.index('link_%d' % i)].mean(0), 0, 'root')
N = list(B); B = {k: (tuple(float(x) for x in v[0]), 0, v[2]) for k, v in B.items()}; rig = skeleton(B)
for o in L: b = np.empty(len(o.data.vertices), np.int32); o.data.attributes['b'].data.foreach_get('value', b); bind(o, rig, np.eye(len(N))[[N.index(BN[i]) for i in b]], N); o.data.attributes.remove(o.data.attributes['b'])
one = L[0]; pick(L, one); bpy.ops.object.join(); one.name = 'mecha'
export([one], rig, OUTG + '/mecha'); print('done', time.time() - t0)
