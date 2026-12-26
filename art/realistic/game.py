"""Turns a prototype into a game model: few triangles, a skeleton, and two baked pictures.
  <name>.glb          skinned mesh, one material
  <name>_c.png        colour with creases darkened; alpha = how much it glows by itself
  <name>_n.png        red, green = surface normal; blue = roughness; alpha = metal
`node ../titans.mjs <name>` then packs these into ../../models/."""
import sys, time
from kit import *

def real(objs):
    """Finished copies of objs as plain meshes: modifiers applied, curves turned into meshes. Each keeps its own place, because the paint is laid out in object space."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT'): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        if not len(me.polygons): bpy.data.meshes.remove(me); continue
        c = bpy.data.objects.new('real_' + o.name, me); bpy.context.collection.objects.link(c); c.matrix_world = o.matrix_world; out.append(c)
    return out
def merged(objs, name):
    """One mesh from copies of objs."""
    cp = []
    for o in objs: c = o.copy(); c.data = o.data.copy(); c.data.transform(o.matrix_world); o.matrix_world.determinant() < 0 and c.data.flip_normals(); c.matrix_world = Matrix(); bpy.context.collection.objects.link(c); cp.append(c)
    pick(cp, cp[0]); o = cp[0]
    if len(cp) > 1: bpy.ops.object.join()
    o.name = name; o.data.name = name; return o
def pick(objs, active):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = active
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def thin(objs, count, name, small=0., voxel=0.):
    """A copy of objs cut to about `count` triangles. Loose pieces smaller than `small` metres are dropped (they stay in the baked pictures)."""
    o = merged(objs, name); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    if voxel: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(o.data); bm.free(); remesh(o, voxel); bm = bmesh.new(); bm.from_mesh(o.data)
    if small:
        seen, bad = set(), []
        for v in bm.verts:
            if v in seen: continue
            isl, st = [], [v]; seen.add(v)
            while st:
                q = st.pop(); isl.append(q)
                for e in q.link_edges:
                    w = e.other_vert(q)
                    if w not in seen: seen.add(w); st.append(w)
            c = np.array([q.co[:] for q in isl])
            if np.linalg.norm(np.ptp(c, axis=0)) < small: bad += isl
        bmesh.ops.delete(bm, geom=bad, context='VERTS')
    bm.to_mesh(o.data); bm.free(); n = tris(o)
    if n > count:
        m = o.modifiers.new('d', 'DECIMATE'); m.ratio = count / n; pick([o], o); bpy.ops.object.modifier_apply(modifier='d')
    o.data.materials.clear(); o.data.validate(); print('thin', name, n, '->', tris(o)); return o
def remesh(o, voxel):
    """Clean closed skin: no crumbs, no inner walls. Do this to sculpts before thin()."""
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; pick([o], o); bpy.ops.object.modifier_apply(modifier='r'); return o
def unwrap(objs, scale=None, relax=None, angle=66, margin=.002, even=None):
    """One uv sheet for all objs. relax: {object: passes} cuts the sheet on a smoothed copy of a bumpy mesh, so it falls into few large pieces. -1 keeps the uv an object already has. scale: {object: more or less room than its size gives}.
    even: {object: f(places) -> room} keeps only the cuts of that sheet and flattens each piece again on the true shape, so nothing smears; f gives some places more room."""
    for o in objs:
        me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); n = (relax or {}).get(o, 0); P = verts(o)
        if n > 0:
            e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); deg = np.bincount(e.ravel(), minlength=len(P))[:, None]; Q = P.copy()
            for _ in range(n):
                S = np.zeros_like(Q); np.add.at(S, e[:, 0], Q[e[:, 1]]); np.add.at(S, e[:, 1], Q[e[:, 0]]); Q = .5 * Q + .5 * S / np.maximum(deg, 1)
            me.vertices.foreach_set('co', Q.astype(np.float32).ravel()); me.update()
        pick([o], o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); n < 0 or bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
        if n > 0: me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update()
        if even and o in even: flatten(o, even[o])
        # true size on the sheet, then the wanted share
        me.calc_loop_triangles(); t = np.array([x.loops[:] for x in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); a, b, c = uv[t[:, 0]], uv[t[:, 1]], uv[t[:, 2]]; area = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2; k = math.sqrt(sum(p.area for p in me.polygons) / max(area, 1e-9)) * (scale or {}).get(o, 1) * .02; me.uv_layers.active.data.foreach_set('uv', (uv * k).ravel())
    pick(objs, objs[0]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=margin, shape_method='CONCAVE', **({'margin_method': 'ADD'} if even else {})); bpy.ops.object.mode_set(mode='OBJECT')
def flatten(o, room):
    """Flattens the pieces of o's uv sheet again with the least stretch. room(places) -> how much more sheet each piece gets."""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    me = o.data; C = np.array([p.center[:] for p in me.polygons]); isl = mesh_linked_uv_islands(me); tag = np.zeros(len(C), int); pick([o], o)
    for i, f in enumerate(isl): tag[f] = i
    side = {}
    for p in me.polygons:
        for k in p.edge_keys: side.setdefault(k, []).append(p.index)
    keys = [e.key for e in me.edges]
    for go in range(9):
        me.edges.foreach_set('use_seam', [len({tag[f] for f in side[k]}) > 1 for k in keys]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, margin=0); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', fill_holes=False, margin=0, iterations=40); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); q, w = stretch(o, True); bad = 0
        for f in mesh_linked_uv_islands(me):      # a piece that has shrunk to a dot or smears is cut in two across its longest side
            f = np.array(f); i = [j for g in f for j in me.polygons[g].loop_indices]
            if len(f) > 3 and (np.ptp(uv[i], axis=0).max() < 1e-5 or (q[f] > 1.8) @ w[f] > .25 * w[f].sum()): ax = np.ptp(C[f], axis=0).argmax(); tag[f[C[f][:, ax] > np.median(C[f][:, ax])]] += 1000000 * (go + 1) + int(f[0]) * 100; bad += 1
        if not bad: break
    L = me.uv_layers.active.data; uv = np.empty(len(me.loops) * 2, np.float32); L.foreach_get('uv', uv); uv = uv.reshape(-1, 2); k = room(C); isl = mesh_linked_uv_islands(me)
    for f in isl: i = [j for q in f for j in me.polygons[q].loop_indices]; m = uv[i].mean(0); uv[i] = (uv[i] - m) * float(np.mean(k[f])) + m
    L.foreach_set('uv', uv.ravel()); print('pieces', o.name, len(isl), 'left bad', bad, 'stretch', stretch(o))
def stretch(o, each=False):
    """Longest over shortest way a face is pulled on the sheet: middle, worst 10 % and worst 2 % of the surface."""
    me = o.data; me.calc_loop_triangles(); T = np.array([t.loops[:] for t in me.loop_triangles]); V = np.array([t.vertices[:] for t in me.loop_triangles]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[T].astype(float); P = verts(o)[V]; a, b = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; x = np.linalg.norm(a, axis=1) + 1e-9; e = a / x[:, None]; c = (b * e).sum(1); d = np.linalg.norm(b - c[:, None] * e, axis=1) + 1e-9
    M = np.stack([uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]], 2) @ np.linalg.inv(np.stack([np.stack([x, c], 1), np.stack([x * 0, d], 1)], 1)); s = np.linalg.svd(M, compute_uv=False); r = s[:, 0] / np.maximum(s[:, 1], 1e-9); i = np.argsort(r); w = np.cumsum((x * d)[i])
    if each: k = np.array([t.polygon_index for t in me.loop_triangles]); A = np.bincount(k, x * d); return np.bincount(k, r * x * d) / np.maximum(A, 1e-12), A
    return [round(float(r[i][np.searchsorted(w, w[-1] * q)]), 2) for q in (.5, .9, .98)]

def show_uv(objs, path, n=1000):
    """Picture of the uv sheet, one colour for each object."""
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (n, n)); d = ImageDraw.Draw(im); C = ['#e76', '#7c7', '#79e', '#dc6', '#c7d', '#6cc', '#aaa']
    for i, o in enumerate(objs):
        L = o.data.uv_layers.active.data
        for p in o.data.polygons: d.polygon([(L[k].uv[0] * n, (1 - L[k].uv[1]) * n) for k in p.loop_indices], fill=C[i % 7], outline='#222')
    im.save(path)

# ------------------------------------------------------------------ baking
def _source(inp, nt, want):
    """The socket that feeds a material input, or a node holding its constant."""
    if inp.is_linked: return inp.links[0].from_socket
    if want == 'c': n = nt.nodes.new('ShaderNodeRGB'); v = inp.default_value; n.outputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1); return n.outputs[0]
    n = nt.nodes.new('ShaderNodeValue'); n.outputs[0].default_value = inp.default_value; return n.outputs[0]
def _show(mats, kind):
    """Makes every material shine with one of its own properties: kind 'colour', or 'rest' = (roughness, metal, own light). Returns an undo."""
    undo = []
    for m in mats:
        nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output); old = out.inputs[0].links[0].from_socket if out.inputs[0].is_linked else None; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); e = nt.nodes.new('ShaderNodeEmission'); em = next((n for n in nt.nodes if n.type == 'EMISSION' and n != e), None)
        if b is None or (em is not None and old is not None and old.node.type != 'BSDF_PRINCIPLED'):    # pure light
            c = em.inputs[0].default_value if em is not None and not em.inputs[0].is_linked else (1, 1, 1, 1)
            e.inputs[0].default_value = tuple(c) if kind == 'colour' else (.5, 0, 1, 1)
        else:
            lit = b.inputs['Emission Strength'].default_value > .05 and (b.inputs['Emission Color'].is_linked or max(b.inputs['Emission Color'].default_value[:3]) > .02)
            if kind == 'colour': nt.links.new(_source(b.inputs['Emission Color' if lit else 'Base Color'], nt, 'c'), e.inputs[0])
            else:
                k = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(_source(b.inputs['Roughness'], nt, 'v'), k.inputs[0]); nt.links.new(_source(b.inputs['Metallic'], nt, 'v'), k.inputs[1]); k.inputs[2].default_value = 1. if lit else 0.; nt.links.new(k.outputs[0], e.inputs[0])
        nt.links.new(e.outputs[0], out.inputs[0]); undo.append((nt, out, old))
    def back():
        for nt, out, old in undo:
            if old is not None: nt.links.new(old, out.inputs[0])
    return back
def bake(high, low, path, size=2048, reach=.12, samples=8, ao=24, ao_dist=1.5, ao_dark=.75):
    """Bakes high onto low (which has a uv map) and writes <path>_c.png and <path>_n.png. reach: how far, in metres, the two surfaces may be apart (one number, or one for each group).
    high and low may be equal-length lists of groups: each group is baked only from its own sources, so neighbours don't bleed into each other."""
    from PIL import Image
    if not isinstance(low, (list, tuple)): high, low = [high], [low]
    reach = list(reach) if isinstance(reach, (list, tuple)) else [reach] * len(low)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.use_denoising = False; s.render.bake.use_selected_to_active = True; s.render.bake.margin = 0; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; s.view_settings.exposure = 0
    if s.world is None: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = ao_dist; mats = {m for g in high for o in g for m in o.data.materials if m and m.use_nodes}; tm = bpy.data.materials.new('target'); tm.use_nodes = True; tn = tm.node_tree.nodes.new('ShaderNodeTexImage'); tm.node_tree.nodes.active = tn; I = {}
    for l in low: l.data.materials.clear(); l.data.materials.append(tm)
    allo = [o for g in high for o in g] + list(low); hid = {o: o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects: o.hide_render = True
    def run(kind, typ, n, **k):
        im = bpy.data.images.new('b_' + kind, size, size, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn.image = im; s.cycles.samples = n; t = time.time()
        for i, (g, l, far) in enumerate(zip(high, low, reach)):
            for o in g: o.hide_render = False
            l.hide_render = False; pick(list(g) + [l], l); bpy.ops.object.bake(type=typ, use_clear=i == 0, cage_extrusion=far, max_ray_distance=far * 2.2, **k)
            for o in list(g) + [l]: o.hide_render = True
        a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); I[kind] = a.reshape(size, size, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); print('baked', kind, f'{time.time() - t:.0f}s', flush=True)
    b = _show(mats, 'colour'); run('colour', 'EMIT', samples); b(); b = _show(mats, 'rest'); run('rest', 'EMIT', samples); b(); run('normal', 'NORMAL', samples, normal_space='TANGENT'); run('ao', 'AO', ao)
    for o, v in hid.items(): o.hide_render = v
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt      # paint runs past every edge, but never onto a neighbour
    k = Image.new('L', (size, size)); d = ImageDraw.Draw(k)
    for l in low:
        L = l.data.uv_layers.active.data
        for p in l.data.polygons: d.polygon([(L[i].uv[0] * size - .5, (1 - L[i].uv[1]) * size - .5) for i in p.loop_indices], fill=1)
    near = distance_transform_edt((np.asarray(k) == 0) | (I['colour'].sum(-1) <= 0) | (I['rest'].sum(-1) <= 0), return_distances=False, return_indices=True)      # a pixel on an edge that no ray reached is black: it is filled too, or it shows as a dark seam
    for n in I: I[n] = I[n][near[0], near[1]]
    enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055); q = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); glow = I['rest'][..., 2:]; shade = np.maximum(1 - ao_dark * (1 - I['ao'][..., :1]), glow)
    Image.fromarray(q(np.dstack([enc(I['colour'] * shade), glow])), 'RGBA').save(path + '_c.png'); Image.fromarray(q(np.dstack([I['normal'][..., :2], I['rest'][..., 0], I['rest'][..., 1]])), 'RGBA').save(path + '_n.png')

def heal(o, path, wide=7.):
    """Hides the cuts of o's uv sheet in <path>_c.png: along a cut both sides are drawn toward their middle colour, fading out over `wide` pixels. What another piece owns stays as it is."""
    from PIL import Image, ImageDraw; from scipy.ndimage import distance_transform_edt, map_coordinates; from scipy.spatial import cKDTree; from bpy_extras.mesh_utils import mesh_linked_uv_islands
    me = o.data; im = np.asarray(Image.open(path + '_c.png')).astype(float); n = im.shape[0]; L = me.uv_layers.active.data; px = lambda i: np.array([L[i].uv[0] * n - .5, (1 - L[i].uv[1]) * n - .5]); k = Image.new('I', (n, n)); d = ImageDraw.Draw(k); side = {}; at = [tuple(round(x, 4) for x in v.co) for v in me.vertices]
    for t, f in enumerate(mesh_linked_uv_islands(me), 1):
        for q in f:
            I = list(me.polygons[q].loop_indices); U = [px(i) for i in I]; d.polygon([tuple(u) for u in U], fill=t); c = np.mean(U, 0)
            for a, b in zip(range(len(I)), [*range(1, len(I)), 0]): e = sorted([(at[me.loops[I[a]].vertex_index], a), (at[me.loops[I[b]].vertex_index], b)]); side.setdefault((e[0][0], e[1][0]), []).append((U[e[0][1]], U[e[1][1]], c, t))
    P, D, T = [], [], []; look = lambda p: np.stack([map_coordinates(im[..., j], [p[:, 1], p[:, 0]], order=1, mode='nearest') for j in range(3)], 1)
    for v in side.values():
        if len(v) != 2 or max(np.abs(v[0][j] - v[1][j]).max() for j in (0, 1)) < .05: continue
        m = max(2, int(2 * max(np.linalg.norm(w[1] - w[0]) for w in v))); u = np.linspace(0, 1, m)[:, None]; E = [w[0] * (1 - u) + w[1] * u for w in v]; C = []
        for w, e in zip(v, E): r = (w[1] - w[0])[::-1] * (-1, 1); r = r / max(np.linalg.norm(r), 1e-9); C.append(look(e + r * np.sign((w[2] - w[0]) @ r) * .6))
        for w, e, j in zip(v, E, (0, 1)): P.append(e); D.append((C[1 - j] - C[j]) / 2); T.append(np.full(m, w[3]))
    P, D, T = map(np.concatenate, (P, D, T)); k = np.asarray(k); y, x = np.nonzero(k); g, i = cKDTree(P).query(np.c_[x, y], 24, distance_upper_bound=wide); ok = np.isfinite(g); i[~ok] = 0; ok &= T[i] == k[y, x][:, None]; near = np.where(ok, g, 99).min(1); w = np.where(ok, 1 / (.3 + g) ** 2, 0) * (g < near[:, None] + 1.5); s = np.maximum(w.sum(1), 1e-9)
    im[y, x, :3] += (D[i] * w[..., None]).sum(1) / s[:, None] * (np.clip(1 - near / wide, 0, 1) ** 1.5)[:, None]; far, j = distance_transform_edt(k == 0, return_indices=True); edge = (far > 0) & (far < 3); im[edge, :3] = im[j[0][edge], j[1][edge], :3]; Image.fromarray((np.clip(im, 0, 255) + .5).astype(np.uint8), 'RGBA').save(path + '_c.png'); print('healed', o.name, len(P))

# ------------------------------------------------------------------ skeleton and file
def skeleton(bones):
    """bones: {name: (head, tail, parent or None)}. All bones have no roll of their own: in the game every bone's axes match the model's (x right, y up, z forward)."""
    a = bpy.data.objects.new('rig', bpy.data.armatures.new('rig')); bpy.context.collection.objects.link(a); pick([a], a); bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, _, p) in bones.items():
        b = a.data.edit_bones.new(n); b.head = h; b.tail = Vector(h) + Vector((0, 0, .5)); b.roll = 0      # upright: export turns this into an unrotated joint
        if p: b.parent = a.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return a
def bind(o, rig, W, names):
    """W: (vertices, bones) weights. Keeps the strongest four."""
    W = np.asarray(W, float).copy(); k = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, k, 0, 1); W /= np.maximum(W.sum(1, keepdims=True), 1e-9); o.vertex_groups.clear()
    for j, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for i in np.nonzero(W[:, j] > .004)[0]: g.add([int(i)], float(W[i, j]), 'REPLACE')
    o.parent = rig; m = o.modifiers.new('rig', 'ARMATURE'); m.object = rig
def verts(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def export(objs, rig, path):
    pick(list(objs) + [rig], rig); os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path + '.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE', export_tangents=False, export_skins=True, export_def_bones=False); print('wrote', path + '.glb', sum(tris(o) for o in objs), 'triangles')
