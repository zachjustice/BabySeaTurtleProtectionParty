"""Weapon and gear concepts: one function per design, built from parts in Blender, then
  python3 <file>.py <design> hero turn game     (add --draft for quick pictures)
hero: big picture, turn: front/side/back, game: a light mesh for the browser stage (stage.mjs).
Blender space: grip at the origin, business end up (+z), cutting edge or striking face toward +x, front toward -y. One unit = one metre in the ranger's own space (she is 1.9 tall).
Pictures go to /work/out/gear/, game meshes to art/gear/models/<design>.json."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'realistic'))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Euler
import kit
from kit import Mat, block, plate, hull, rod, lathe, cable, ball, bolts, cut, place, flip, sculpt
OUT = '/work/out/gear'
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i+2], 16) / 255 for i in (1, 3, 5)))

def mat(name, color, kind='paint', game=None, **k):
    """color: '#rrggbb' for the big picture; game: the flat colour in the browser (default: the same).
    kind: steel, brass, paint (chipped), wood, leather, cloth, plastic, rubber, bone, glow (strength=8), glass."""
    c = lin(color)
    if kind == 'steel': m = kit.steel(name, c, k.get('rough', .3), k.get('grime', .35))
    elif kind == 'brass': m = kit.steel(name, c, k.get('rough', .28), .5)
    elif kind == 'paint': m = kit.painted(name, c, k.get('chip', .35), k.get('grime', .35), k.get('rough', .42), k.get('scale', 3.), edge=k.get('edge', .008))
    elif kind == 'glow': m = kit.glowing(c, k.get('strength', 8.), name)
    else:
        rough = {'wood': .55, 'leather': .6, 'cloth': .9, 'plastic': .3, 'rubber': .7, 'bone': .5, 'glass': .08}[kind]; q = Mat(name, c, k.get('rough', rough)); dark = tuple(v * .5 for v in c)
        if kind == 'wood':
            co, mp = q.node('TexCoord'), q.node('Mapping'); mp.inputs['Scale'].default_value = (22, 22, 1.6); q.l.new(co.outputs['Object'], mp.inputs[0]); n = q.noise(2., 8, .65, .8, mp.outputs[0]); q.link(q.mix(q.ramp(n, [(.35, 0.), (.7, 1.)]), dark, tuple(min(1, v * 1.15) for v in c)), 'Base Color'); q.bump(n, .35, .003)
        elif kind == 'leather': n = q.noise(60, 6, .6); q.link(q.mix(q.ramp(q.noise(7), [(.3, 0.), (.7, 1.)]), dark, c), 'Base Color'); q.bump(n, .4, .002)
        elif kind == 'cloth': n = q.noise(140, 3, .5); q.bump(n, .5, .002); q.p['Sheen Weight'].default_value = .4
        elif kind == 'bone': n = q.noise(9, 9, .65); q.link(q.mix(q.ramp(n, [(.35, 0.), (.6, 1.)]), tuple(v * .6 for v in c), c), 'Base Color'); q.bump(n, .4, .006); q.p['Subsurface Weight'].default_value = .15
        elif kind == 'glass': q.p['Transmission Weight'].default_value = .85; q.p['IOR'].default_value = 1.4
        elif kind == 'plastic': q.p['Coat Weight'].default_value = .4; q.bump(q.noise(30, 4), .05, .002)
        elif kind == 'rubber': q.bump(q.noise(80, 4), .2, .002)
        m = q.mat
    m['game'] = game or color; m['glow'] = 1 if kind == 'glow' else 0; return m

def _parts(): return [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and not o.hide_render]
def _soup(segs=None):
    """All parts as world-space triangles: verts, faces, material per face."""
    if segs:
        for o in _parts():
            for m in o.modifiers:
                if m.type == 'BEVEL': m.segments = segs
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, C, n = [], [], [], 0
    for o in _parts():
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); w = np.array(o.matrix_world); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('material_index', mi)
        if np.linalg.det(w[:3, :3]) < 0: t = t[:, ::-1]
        V.append(v); F.append(t + n); C += [o.material_slots[i].material.name if o.material_slots else '' for i in mi]; n += len(v); e.to_mesh_clear()
    return np.concatenate(V), np.concatenate(F), C
def game(id, budget=2600):
    """Light mesh for the browser: flat colours, at most about `budget` triangles. The alpha channel is 0 where the part glows (unlit), 255 elsewhere."""
    V, F, C = _soup(1); names = sorted(set(C)); me = bpy.data.meshes.new('g'); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    for n in names: me.materials.append(bpy.data.materials[n])
    me.polygons.foreach_set('material_index', np.array([names.index(c) for c in C], np.int32)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'}); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o); n0 = len(me.polygons)
    if n0 > budget: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = budget / n0; d.delimit = {'MATERIAL'}; bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me = me2
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(38)); me.calc_loop_triangles(); L = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lv = np.empty(L, np.int32); me.loops.foreach_get('vertex_index', lv); N = np.empty(L * 3, np.float32); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    pal = [[int(m['game'][i:i+2], 16) for i in (1, 3, 5)] + [0 if m['glow'] else 255] for m in me.materials]; lm = np.empty(L, np.int32)
    for p in me.polygons: lm[p.loop_start:p.loop_start + p.loop_total] = p.material_index
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); row = np.c_[co[lv][:, [0, 2, 1]] * [1, 1, -1], N[:, [0, 2, 1]] * [1, 1, -1], np.array(pal)[lm]].round(4); u, inv = np.unique(row, axis=0, return_inverse=True); inv = inv.ravel()
    os.makedirs(f'{HERE}/models', exist_ok=True); json.dump({'p': u[:, :3].round(4).ravel().tolist(), 'n': u[:, 3:6].round(3).ravel().tolist(), 'c': u[:, 6:].astype(int).ravel().tolist(), 'i': inv[tri].tolist()}, open(f'{HERE}/models/{id}.json', 'w'), separators=(',', ':'))
    bpy.data.objects.remove(o); print('game mesh', id, n0, '->', len(tri) // 3, 'triangles,', len(u), 'vertices')

def _fit(dir, w, h, fov=16, pad=.93, roll=0):
    """Camera looking along -dir that just frames every part."""
    V, _, _ = _soup(); d = Vector(dir).normalized(); o = kit.camera(d * 9, (0, 0, 0), fov); R = o.rotation_euler.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z'); o.rotation_euler = R.to_euler(); q = V @ np.array(R); t = math.tan(math.radians(fov / 2)) * pad; tx = t * w / h
    # smallest distance and centre, axis by axis
    D = 0; c = [0, 0]
    for ax, T in ((0, tx), (1, t)):
        a, b = (q[:, ax] + T * q[:, 2]).max(), (-q[:, ax] + T * q[:, 2]).max(); D = max(D, (a + b) / (2 * T)); c[ax] = (a - b) / 2
    o.location = R @ Vector((c[0], c[1], D)); o.data.clip_start = .01; return o
def studio(strength=.45, key=75, warm=(1, .9, .76), rim=(.55, .8, 1)):
    kit.sky('studio_small_08', strength); bpy.context.scene.view_settings.look = 'AgX - Punchy'; s = max(np.ptp(_soup()[0], 0).max(), .5)
    kit.light('AREA', (-1.6 * s, -2.2 * s, 2.4 * s), key * s * s, warm, 1.2 * s, (0, 0, .4 * s)); kit.light('AREA', (2.4 * s, 1.6 * s, 1.4 * s), key * 1.3 * s * s, rim, .8 * s, (0, 0, .4 * s))
def shoot(id, build, views, hero=(-.55, -1, .25), roll=-28, budget=2600, draft=False):
    os.makedirs(OUT, exist_ok=True); q = .5 if draft else 1; S = 16 if draft else 56
    for v in views:
        kit.reset(); kit.LOCK = '/work/render.lock'; build()
        if v == 'game': game(id, budget); continue
        studio()
        if v == 'hero': _fit(hero, 800, 1000, roll=roll); kit.render(f'{OUT}/{id}_hero.png', int(800 * q), int(1000 * q), S, True)
        if v == 'turn':
            for n, d in (('front', (0, -1, .06)), ('side', (1, 0, .06)), ('back', (0, 1, .06))): _fit(d, 260, 420); kit.render(f'{OUT}/{id}_{n}.png', int(260 * q), int(420 * q), S, True)
def main(designs):
    """designs: {id: (build function, options for shoot)}"""
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; ids = [x for x in a if x in designs] or list(designs); views = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; bad = [x for x in a if x not in ids and x not in views]; assert not bad, bad
    for i in ids: shoot(i, designs[i][0], views, draft='--draft' in sys.argv, **designs[i][1])
