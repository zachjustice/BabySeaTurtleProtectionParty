"""Shared tools for the realistic prototypes (Blender 5.3 as a Python module, Cycles on the CPU).
Blender space: x right, y away from the viewer, z up, one unit = one metre. Models face -y.
Not used by the game. Textures and skies are from Poly Haven (CC0) in /work/tex and /work/hdri."""
import bpy, bmesh, math, os, fcntl, subprocess, json
import numpy as np
from mathutils import Vector, Matrix, Euler
from numba import njit, prange
TEX, HDRI, LOCK = '/work/tex', '/work/hdri', '/work/render.lock'
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = True
    s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 12; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 6
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.threads_mode = 'FIXED'; s.render.threads = 4
    return s
def sky(name, strength=1.0, rot=0.0, tint=None, seen=None):
    """HDRI light. seen=(r,g,b) shows a flat colour to the camera instead of the sky picture."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{HDRI}/{name}.hdr'); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = rot; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Generated'], m.inputs[0]); l.new(m.outputs[0], e.inputs[0])
    b = n.new('ShaderNodeBackground'); b.inputs['Strength'].default_value = strength; col = e.outputs[0]
    if tint: x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; l.new(col, x.inputs['A']); x.inputs['B'].default_value = (*tint, 1); col = x.outputs['Result']
    l.new(col, b.inputs[0]); o = n.new('ShaderNodeOutputWorld'); out = b.outputs[0]
    if seen: f = n.new('ShaderNodeBackground'); f.inputs[0].default_value = (*seen, 1); p = n.new('ShaderNodeLightPath'); x = n.new('ShaderNodeMixShader'); l.new(p.outputs['Is Camera Ray'], x.inputs[0]); l.new(out, x.inputs[1]); l.new(f.outputs[0], x.inputs[2]); out = x.outputs[0]
    l.new(out, o.inputs[0]); return w
def fog(density=.01, color=(.6, .7, .8), aniso=.4, size=400):
    """Volume box around everything. Slow and noisy: keep the density low."""
    bpy.ops.mesh.primitive_cube_add(size=size); o = bpy.context.object; m = bpy.data.materials.new('fog'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); v = n.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = aniso; q = n.new('ShaderNodeOutputMaterial'); l.new(v.outputs[0], q.inputs['Volume']); o.data.materials.append(m); return o
def light(kind, loc, energy, color=(1, 1, 1), size=1.0, target=(0, 0, 0), spot=60):
    d = bpy.data.lights.new('l', kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = .5
    o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(loc, target, fov=30, dof=None, fstop=2.8):
    """fov is vertical, in degrees. dof: focus distance."""
    d = bpy.data.cameras.new('c'); d.sensor_fit = 'VERTICAL'; d.angle = math.radians(fov); d.clip_end = 2000; o = bpy.data.objects.new('c', d); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    if dof: d.dof.use_dof = True; d.dof.focus_distance = dof; d.dof.aperture_fstop = fstop
    return o
def render(path, w=900, h=900, samples=48, transparent=False):
    """Waits its turn: only one render runs on this machine at a time."""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; s.render.filepath = path; os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(LOCK, 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); bpy.ops.render.render(write_still=True)
    print('rendered', path)
def clear_cameras_lights():
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)

# ------------------------------------------------------------------ noise, vectorised. P is (N, 3)
@njit(parallel=True, fastmath=True, cache=True)
def _noise(P, seed):
    N = P.shape[0]; out = np.empty(N, np.float32)
    def_h = 0
    for i in prange(N):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; X, Y, Z = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - X, y - Y, z - Z
        u, v, w = fx*fx*fx*(fx*(fx*6-15)+10), fy*fy*fy*(fy*(fy*6-15)+10), fz*fz*fz*(fz*(fz*6-15)+10); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    h = (int(X+a) * 374761393 + int(Y+b) * 668265263 + int(Z+c) * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; g = h % 12; dx, dy, dz = fx-a, fy-b, fz-c
                    p = dx if g < 8 else dy; q = dy if g < 4 else (dx if g == 12 or g == 14 else dz); d = (p if h & 16 else -p) + (q if h & 32 else -q); r += (u if a else 1-u) * (v if b else 1-v) * (w if c else 1-w) * d
        out[i] = r
    return out
def noise(P, f=1., seed=0): return _noise(np.asarray(P, np.float64) * f, seed)
def fbm(P, f=1., oct=5, gain=.5, seed=0): return sum(gain**i * noise(P, f * 2.03**i, seed + i) for i in range(oct))
def ridged(P, f=1., oct=5, gain=.5, seed=0): return sum(gain**i * (1 - 2 * np.abs(noise(P, f * 2.03**i, seed + i))) for i in range(oct)) / 1.9
@njit(parallel=True, fastmath=True, cache=True)
def _cells(P, seed):
    N = P.shape[0]; o = np.empty((N, 3), np.float32)
    for i in prange(N):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; X, Y, Z = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); d1 = d2 = 9.; hid = 0
        for a in range(-1, 2):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    h = ((X+a) * 374761393 + (Y+b) * 668265263 + (Z+c) * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16
                    px, py, pz = X+a+(h & 1023)/1023., Y+b+((h >> 10) & 1023)/1023., Z+c+((h >> 20) & 1023)/1023.; d = math.sqrt((px-x)**2 + (py-y)**2 + (pz-z)**2)
                    if d < d1: d2 = d1; d1 = d; hid = h
                    elif d < d2: d2 = d
        o[i, 0] = d1; o[i, 1] = d2; o[i, 2] = (hid & 65535) / 65535.
    return o
def cells(P, f=1., seed=0):
    """Voronoi: distance to nearest seed, second nearest, id 0..1. d2 - d1 is near 0 at cell borders (scales, cracks)."""
    r = _cells(np.asarray(P, np.float64) * f, seed); return r[:, 0], r[:, 1], r[:, 2]
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ distance fields for sculpting. All take P (N,3), return (N,)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def union(ds, k=.1):
    d = ds[0]
    for e in ds[1:]: d = smin(d, e, k)
    return d
def sph(P, c, r): return np.linalg.norm(P - np.array(c), axis=1) - r
def ell(P, c, r, rot=None):
    q = P - np.array(c, float)
    if rot is not None: q = q @ np.array(Euler(rot).to_matrix())
    r = np.array(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r**2, axis=1) + 1e-9; return k0 * (k0 - 1) / k1
def cap(P, a, b, r1, r2=None):
    """Tapered capsule."""
    r2 = r1 if r2 is None else r2; a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (r1 + (r2 - r1) * t)
def box(P, c, h, r=.0, rot=None):
    q = P - np.array(c, float)
    if rot is not None: q = q @ np.array(Euler(rot).to_matrix())
    q = np.abs(q) - np.array(h, float) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def spline(pts, n=24):
    """Catmull-Rom through pts, n+1 samples."""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); m = len(p) - 3; o = []
    for t in np.linspace(0, m, n + 1): i = min(int(t), m - 1); u = t - i; a, b, c, d = p[i:i+4]; o.append(.5 * (2*b + (c-a)*u + (2*a-5*b+4*c-d)*u*u + (3*b-a-3*c+d)*u**3))
    return np.array(o)
def limb(P, pts, radii, n=24, k=None):
    """Tube through pts whose radius follows radii (any number of values). Returns (distance, position along it 0..1)."""
    c = spline(pts, n); R = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(radii)), radii); d = np.full(len(P), 1e9); u = np.zeros(len(P))
    for i in range(n):
        a, b = c[i], c[i+1]; ab = b - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); e = np.linalg.norm(P - a - t[:, None] * ab, axis=1) - (R[i] + (R[i+1] - R[i]) * t); s = e < d; d = np.where(s, e, d); u = np.where(s, (i + t) / n, u)
    return d, u
def mirror(P): Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q

def sculpt(f, lo, hi, res=200, name='sculpt', mat=None, attrs=None, block=12):
    """Mesh of f(P) = 0 inside the box lo..hi; res = cells along the longest side (200 quick, 400+ fine).
    Only blocks near the surface are evaluated finely, so f should be roughly a distance (gradient near 1, displacement included).
    attrs: {name: g(P)} stored per vertex, read in a material with attr_node(name)."""
    from skimage.measure import marching_cubes
    lo, hi = np.array(lo, float), np.array(hi, float); h = (hi - lo).max() / res; nb = np.ceil((hi - lo) / h / block).astype(int); n = nb * block + 1
    V = np.full(n, 1., np.float32); ctr = np.stack(np.meshgrid(*[lo[i] + (np.arange(nb[i]) + .5) * block * h for i in range(3)], indexing='ij'), -1).reshape(-1, 3); dc = f(ctr).reshape(nb); near = np.abs(dc) < block * h * 1.25
    V[:-1, :-1, :-1] = np.repeat(np.repeat(np.repeat(dc, block, 0), block, 1), block, 2); ix = np.argwhere(near); g = np.stack(np.meshgrid(*[np.arange(block + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    for s in range(0, len(ix), 600):
        c = ix[s:s+600]; I = (c[:, None] * block + g[None]).reshape(-1, 3); V[I[:, 0], I[:, 1], I[:, 2]] = f(lo + I * h)
    v, t, _, _ = marching_cubes(V, 0.); v = lo + v * h; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', t[:, ::-1].ravel().astype(np.int32)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, len(t) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool))
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for k, a in (attrs or {}).items(): A = me.attributes.new(k, 'FLOAT', 'POINT'); A.data.foreach_set('value', np.asarray(a(v), np.float32))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    print(name, len(t), 'tris'); return o

# ------------------------------------------------------------------ hard-surface parts
def _obj(bm, name, mat, bevel=0, seg=3, smooth_angle=35):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(28); b.harden_normals = True
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); 
    try: me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    except Exception: pass
    return o
def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1): o.matrix_world = Matrix.LocRotScale(Vector(loc), Euler(rot), Vector((scale,) * 3 if np.isscalar(scale) else scale)) @ o.matrix_world; return o
def block(size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=.02, taper=(1, 1), shear=(0, 0), name='block'):
    """Box of full size (x,y,z). taper scales the top face in x,y; shear moves it."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        top = v.co.z > 0; v.co.x = v.co.x * size[0] * (taper[0] if top else 1) + (shear[0] if top else 0); v.co.y = v.co.y * size[1] * (taper[1] if top else 1) + (shear[1] if top else 0); v.co.z *= size[2]
    return place(_obj(bm, name, mat, bevel), loc, rot)
def plate(outline, thick, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=.015, name='plate'):
    """Extrudes a 2D outline [(x, z)...] by thick along y, centred. Best way to make angular armour."""
    bm = bmesh.new(); a = [bm.verts.new((x, -thick / 2, z)) for x, z in outline]; b = [bm.verts.new((x, thick / 2, z)) for x, z in outline]; n = len(a); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return place(_obj(bm, name, mat, bevel), loc, rot)
def hull(points, mat=None, bevel=.015, loc=(0, 0, 0), rot=(0, 0, 0), name='hull'):
    """Convex hull of 3D points: faceted armour, cockpits, feet."""
    bm = bmesh.new(); [bm.verts.new(p) for p in points]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert) and g.is_valid}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges); return place(_obj(bm, name, mat, bevel), loc, rot)
def rod(a, b, r, r2=None, mat=None, bevel=0, seg=32, name='rod'):
    """Cylinder or cone from a to b."""
    a, b = Vector(a), Vector(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); o = _obj(bm, name, mat, bevel); o.matrix_world = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def lathe(profile, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, seg=48, bevel=0, name='lathe'):
    """Spins [(radius, z)...] round z."""
    bm = bmesh.new(); vs = [bm.verts.new((max(r, 1e-4), 0, z)) for r, z in profile]; es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs) - 1)]; bmesh.ops.spin(bm, geom=vs + es, axis=(0, 0, 1), cent=(0, 0, 0), angle=2 * math.pi, steps=seg); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return place(_obj(bm, name, mat, bevel), loc, rot)
def cable(pts, r=.02, mat=None, n=40, name='cable'):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True; q = spline(pts, n); s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.points.foreach_set('co', np.c_[q, np.ones(len(q))].ravel()); s.use_smooth = True; o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    if mat: c.materials.append(mat)
    return o
def piston(a, b, r, outer, inner, split=.55):
    a, b = Vector(a), Vector(b); m = a.lerp(b, split); return [rod(a, m, r, mat=outer, bevel=r * .15), rod(m, b, r * .6, mat=inner), rod(a.lerp(m, .9), m, r * 1.18, mat=outer, bevel=r * .1), place(ball(r * 1.3, outer), a), place(ball(r * 1.2, outer), b)]
def ball(r, mat=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=40):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); return place(_obj(bm, 'ball', mat, smooth_angle=180), loc, (0, 0, 0), scale)
def bolts(points, normal=(0, -1, 0), r=.02, mat=None): return [rod(Vector(p), Vector(p) + Vector(normal) * r * .8, r, mat=mat, seg=6, bevel=r * .1) for p in points]
def cut(o, tool, bevel_after=False):
    """Boolean: removes tool from o, then deletes tool. Apply before the object is copied or mirrored."""
    m = o.modifiers.new('cut', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = tool; bpy.context.view_layer.update(); o.modifiers.move(len(o.modifiers) - 1, 0); dg = bpy.context.evaluated_depsgraph_get(); b = [(x.name, x.show_viewport) for x in o.modifiers if x != m]
    for x in o.modifiers: x.show_viewport = x == m
    dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.remove(m); o.data = me
    for x in o.modifiers: x.show_viewport = True
    bpy.data.objects.remove(tool); return o
def flip(objs):
    """Mirrored copies of parts across x = 0 (left arm from right arm)."""
    out = []
    for o in objs: c = o.copy(); c.data = o.data; bpy.context.collection.objects.link(c); c.matrix_world = Matrix.Scale(-1, 4, (1, 0, 0)) @ o.matrix_world; out.append(c)
    return out
def join(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, name='group'):
    """Parents objs to an empty and moves it. Returns the empty."""
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (scale,) * 3; return e

# ------------------------------------------------------------------ materials
class Mat:
    """Small wrapper on a Principled BSDF node tree. m.p[...] are the Principled inputs; m.link(socket, 'Roughness')."""
    def __init__(s, name='m', color=(.5, .5, .5), rough=.5, metal=0., **kw):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links; s.b = next(x for x in s.n if x.type == 'BSDF_PRINCIPLED'); s.p = s.b.inputs; s.p['Base Color'].default_value = (*color, 1); s.p['Roughness'].default_value = rough; s.p['Metallic'].default_value = metal
        for k, v in kw.items(): s.p[k.replace('_', ' ')].default_value = v
    def node(s, t, **k): x = s.n.new('ShaderNode' + t); [setattr(x, a, b) for a, b in k.items()]; return x
    def link(s, out, inp): s.l.new(out, s.p[inp] if isinstance(inp, str) else inp)
    def coord(s, scale=1., space='Object'): c, m = s.node('TexCoord'), s.node('Mapping'); m.inputs['Scale'].default_value = (scale,) * 3; s.l.new(c.outputs[space], m.inputs[0]); return m.outputs[0]
    def noise(s, scale=5., detail=8., rough=.6, dist=0., vec=None): x = s.node('TexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist; s.l.new(vec or s.coord(), x.inputs['Vector']); return x.outputs[0]
    def ramp(s, f, stops): r = s.node('ValToRGB'); e = r.color_ramp.elements; [e.new(.5) for _ in range(len(stops) - 2)]; [(setattr(e[i], 'position', p), setattr(e[i], 'color', (c, c, c, 1) if np.isscalar(c) else (*c, 1))) for i, (p, c) in enumerate(stops)]; s.l.new(f, r.inputs[0]); return r.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.node('Mix', data_type='RGBA', blend_type=mode)
        for v, i in ((f, x.inputs['Factor']), (a, x.inputs['A']), (b, x.inputs['B'])):
            if hasattr(v, 'node'): s.l.new(v, i)
            else: i.default_value = v if i.type == 'VALUE' else ((*v, 1) if len(v) == 3 else v)
        return x.outputs['Result']
    def math(s, op, a, b=0.): x = s.node('Math', operation=op); [s.l.new(v, x.inputs[i]) if hasattr(v, 'node') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
    def tex(s, name, kind='diff', scale=1., vec=None):
        """Poly Haven picture, box-projected. kind: diff, rough, nor_gl, disp."""
        x = s.node('TexImage', projection='BOX', projection_blend=.3); x.image = bpy.data.images.load(f'{TEX}/{name}_{kind}.jpg', check_existing=True)
        if kind != 'diff': x.image.colorspace_settings.name = 'Non-Color'
        s.l.new(vec or s.coord(scale), x.inputs[0]); return x.outputs[0]
    def bump(s, height, strength=.5, dist=.02, prev=None): x = s.node('Bump'); x.inputs['Strength'].default_value = strength; x.inputs['Distance'].default_value = dist; s.l.new(height, x.inputs['Height']); prev and s.l.new(prev, x.inputs['Normal']); s.l.new(x.outputs[0], s.p['Normal']); return x.outputs[0]
    def attr(s, name): x = s.node('Attribute', attribute_name=name); return x.outputs['Fac']
    def ao(s, dist=.3): x = s.node('AmbientOcclusion', samples=6); x.inputs['Distance'].default_value = dist; return x.outputs['AO']
    def edge(s, r=.02):
        """1 on hard edges, 0 on flat faces: for chipped paint. Slow; use one per material."""
        b, g = s.node('Bevel', samples=4), s.node('NewGeometry'); b.inputs['Radius'].default_value = r; d = s.node('VectorMath', operation='DOT_PRODUCT'); s.l.new(b.outputs[0], d.inputs[0]); s.l.new(g.outputs['Normal'], d.inputs[1]); return s.math('SUBTRACT', 1., d.outputs['Value'])
    def curvature(s): return s.node('NewGeometry').outputs['Pointiness']  # sculpted meshes: about .5 flat, more on ridges
    def glow(s, color, strength): s.p['Emission Color'].default_value = (*color, 1); s.p['Emission Strength'].default_value = strength; return s
    @property
    def mat(s): return s.m
def painted(name, color, chip=.5, grime=.5, rough=.45, scale=1., under=(.18, .17, .16), edge=.025):
    """Painted steel: chipped edges down to metal, streaks of dirt, uneven gloss."""
    m = Mat(name, color, rough); n = m.noise(6 * scale, 10, .7); w = m.math('ADD', m.math('MULTIPLY', m.edge(edge), 2.2), m.math('MULTIPLY', n, .9)); w = m.ramp(w, [(max(.02, .95 - .3 * chip), 0.), (min(.99, 1.0 - .3 * chip), 1.)])
    fade = m.mix(m.ramp(m.noise(1.3 * scale, 6, .65), [(.3, 0.), (.75, 1.)]), color, tuple(c * .72 for c in color)); c = m.mix(w, fade, under)
    dirt = m.math('MULTIPLY', m.ramp(m.ao(.35), [(.35, 1.), (.95, 0.)]), grime); s = m.noise(3 * scale, 8, .7, vec=_stretch(m, scale)); dirt2 = m.math('MULTIPLY', m.ramp(s, [(.5, 0.), (.72, 1.)]), grime * .55); c = m.mix(m.math('MAXIMUM', dirt, dirt2), c, (.055, .045, .035)); m.link(c, 'Base Color'); m.link(m.math('MULTIPLY', w, .85), 'Metallic'); m.link(m.math('ADD', m.math('MULTIPLY', n, .35), rough - .15), 'Roughness'); m.bump(m.math('SUBTRACT', m.math('MULTIPLY', n, .06), w), .25, .004); return m.mat
def _stretch(m, scale): c, q = m.node('TexCoord'), m.node('Mapping'); q.inputs['Scale'].default_value = (3 * scale, 3 * scale, .35 * scale); m.l.new(c.outputs['Object'], q.inputs[0]); return q.outputs[0]
def steel(name='steel', color=(.32, .32, .33), rough=.35, grime=.4): m = Mat(name, color, rough, 1.); n = m.noise(9, 10, .7); m.link(m.math('ADD', m.math('MULTIPLY', n, .4), rough - .18), 'Roughness'); m.link(m.mix(m.math('MULTIPLY', m.ramp(m.ao(.2), [(.3, 1.), (.9, 0.)]), grime), color, (.05, .035, .025)), 'Base Color'); m.bump(n, .12, .004); return m.mat
def glowing(color, strength=8., name='glow'): return Mat(name, color).glow(color, strength).mat
def water(name='water', color=(.02, .06, .07), rough=.06, waves=1.): m = Mat(name, color, rough, 0., IOR=1.33); a = m.noise(.55 * waves, 6, .55, 1.); b = m.noise(3.2 * waves, 5, .6, .5); m.bump(m.math('ADD', a, m.math('MULTIPLY', b, .25)), .7, .25); return m.mat

# ------------------------------------------------------------------ inside the cartoon game
def three(x, y, z): return (x, -z, y)  # game space to Blender space
def contrast(scene, out, place_in, w=1200, h=900, samples=64, light_match=True, catcher=True):
    """Composite: cartoon beach behind, the realistic model, cartoon characters in front.
    scene: a view in contrast.js ('god' looks out to sea; 'mecha' looks along the beach). place_in(): call with your model already built; it must move the model
    into game space (three(x, y, z)) and hide its own ground, sky and props. Model facing: -y in Blender is +z in the game; the 'god' and 'mecha' cameras look along +x, so rotate by -90 degrees about z to face them (rotation_euler z = -pi/2)."""
    d = os.path.dirname(out); os.makedirs(d, exist_ok=True); t = os.path.splitext(os.path.basename(out))[0]
    r = subprocess.run(['node', f'{HERE}/toon.mjs', d, t, scene, str(w), str(h)], capture_output=True, text=True); assert r.returncode == 0, r.stderr; c = json.loads(r.stdout.strip().splitlines()[-1])
    clear_cameras_lights(); place_in(); camera(three(*c['pos']), three(*c['at']), c['fov'])
    if light_match: sky('kloofendal_overcast_puresky', .35); light('SUN', three(-27, 40, 24), 4.2, (1, .93, .8), .02)
    if catcher: bpy.ops.mesh.primitive_plane_add(size=60, location=three(-6, c['ground'], 0)); bpy.context.object.is_shadow_catcher = True; bpy.context.object.rotation_euler = (0, .035, 0)
    tmp = f'{d}/{t}_real.png'; render(tmp, w, h, samples, True)
    from PIL import Image
    im = Image.open(f'{d}/{t}_bg.png').convert('RGBA'); im.alpha_composite(Image.open(tmp).convert('RGBA')); im.alpha_composite(Image.open(f'{d}/{t}_fg.png').convert('RGBA')); im.convert('RGB').save(out); print('composited', out)
