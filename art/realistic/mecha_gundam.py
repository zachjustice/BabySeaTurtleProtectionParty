"""RS-18 LOGGERHEAD: the ranger's 18 m "real robot" war machine. python3 mecha_gundam.py hero front side back contrast [--draft]
Every limb is built in its own space (outside = +x, front = -y, joint at the origin) and then put on a posed skeleton."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit import *
import random
OUT = '/work/out/mecha_gundam'
R = random.Random(7)
V = Vector
M = {}      # materials
ALL = []    # every object of the mecha

# ------------------------------------------------------------------ paint
ROOT = {}   # 'mecha' empty and the damage empties: shaders read their coordinates, so rain runs straight down on every part
def paint(name, color, grime=.5, chip=.5, rough=.46, metal=0., under=(.36, .35, .33), primer=(.30, .15, .09)):
    """Weathered military paint on steel. Face attributes made by finish(): tone (panel to panel), line (panel gaps), ztop (top of the panel, where rain runs start)."""
    m = Mat(name, color, rough); tone, line = m.attr('tone'), m.attr('line'); oi = m.node('ObjectInfo').outputs['Random']; M_ = lambda a, b: m.math('MULTIPLY', a, b); A_ = lambda a, b: m.math('ADD', a, b)
    tc = m.node('TexCoord'); tc.object = ROOT['mecha']; P = tc.outputs['Object']; xyz = m.node('SeparateXYZ'); m.l.new(P, xyz.inputs[0]); lo = m.node('SeparateXYZ'); m.l.new(m.node('TexCoord').outputs['Object'], lo.inputs[0])
    def st(sx, sz, **k): q = m.node('Mapping'); q.inputs['Scale'].default_value = (sx, sx, sz); m.l.new(P, q.inputs[0]); return m.noise(1., vec=q.outputs[0], **k)
    n = m.noise(1.6, 9, .72, vec=P); fine = m.noise(13, 6, .7, vec=P); big = m.noise(.42, 5, .6, vec=P)
    dk, lt = tuple(c * .66 for c in color), tuple(min(1, c * 1.10 + .02) for c in color)
    c = m.mix(m.ramp(A_(M_(tone, .60), A_(M_(big, .45), M_(oi, .10))), [(.2, 0.), (.85, 1.)]), dk, lt); g_ = sum(color) / 3
    c = m.mix(M_(m.ramp(n, [(.42, 0.), (.70, 1.)]), .20), c, tuple(x * .5 + g_ * .62 + .012 for x in color))   # chalky fading
    # rain runs: thin, start at the seam above, die out at different lengths
    drop = m.math('SUBTRACT', m.attr('ztop'), lo.outputs[2]); L = A_(.25, M_(m.ramp(st(3., .02, detail=2), [(.38, 0.), (.68, 1.)]), 2.4)); fade = m.math('POWER', m.math('MAXIMUM', m.math('SUBTRACT', 1., m.math('DIVIDE', m.math('ABSOLUTE', drop), L)), 0.), 1.3)
    r1 = M_(m.ramp(st(13., .05, detail=3), [(.52, 0.), (.66, 1.)]), fade); r2 = M_(m.ramp(st(17., .06, detail=3), [(.56, 0.), (.68, 1.)]), fade)
    c = m.mix(M_(r1, min(1, 1.15 * grime)), c, (.050, .046, .041)); c = m.mix(M_(r2, .75 * grime), c, (.44, .43, .40))
    ao = m.ramp(m.ao(.5), [(.25, 1.), (.90, 0.)]); c = m.mix(M_(M_(ao, A_(.45, M_(n, .9))), min(1, .7 * grime + .15)), c, (.034, .031, .027))
    # edge chips and battle damage: shell pits (sparse cells) and claw slashes (empties put on the armour in build)
    vo = m.node('TexVoronoi'); vo.inputs['Scale'].default_value = .62; m.l.new(P, vo.inputs['Vector']); co = m.node('SeparateColor'); m.l.new(vo.outputs['Color'], co.inputs[0]); hit = m.math('GREATER_THAN', co.outputs[0], .72); d = A_(vo.outputs['Distance'], M_(m.math('SUBTRACT', fine, .5), .10))
    pit = M_(m.ramp(d, [(.055, 1.), (.075, 0.)]), hit); rim = M_(m.ramp(d, [(.085, 1.), (.105, 0.)]), hit); soot = M_(m.ramp(d, [(.06, 1.), (.40, 0.)]), hit); sl = 0.; sh = 0.
    for k in ('cut0', 'cut1', 'cut2'):
        t = m.node('TexCoord'); t.object = ROOT[k]; q = m.node('SeparateXYZ'); m.l.new(t.outputs['Object'], q.inputs[0]); u, dp, v = q.outputs; ab = lambda x: m.math('ABSOLUTE', x)
        w = m.math('SUBTRACT', 1., M_(u, u)); v2 = A_(v, A_(M_(m.math('SUBTRACT', n, .5), .10), M_(M_(u, u), .12))); e = ab(m.math('SUBTRACT', m.math('FLOORED_MODULO', A_(v2, .17), .34), .17)); ok = M_(m.math('LESS_THAN', ab(v2), .50), m.math('LESS_THAN', ab(dp), 1.1)); jag = A_(.6, M_(fine, .8))
        sl = m.math('MAXIMUM', sl, M_(ok, m.math('LESS_THAN', e, M_(M_(w, .026), jag)))); sh = m.math('MAXIMUM', sh, M_(ok, m.math('LESS_THAN', e, M_(M_(w, .044), jag))))
    e = A_(M_(m.edge(.09), 4.6), A_(M_(n, .62), M_(fine, .42))); a = .985 - .26 * chip; w1 = m.math('MAXIMUM', m.math('MAXIMUM', m.ramp(e, [(a - .06, 0.), (a - .04, 1.)]), rim), sh); w2 = m.math('MAXIMUM', m.math('MAXIMUM', m.ramp(e, [(a + .02, 0.), (a + .04, 1.)]), pit), sl)
    c = m.mix(M_(soot, .72), c, (.020, .018, .017)); c = m.mix(M_(w1, .85), c, primer); c = m.mix(w2, c, under)
    c = m.mix(M_(line, m.ramp(m.noise(.9, 4, .6, vec=P), [(.36, .30), (.64, .88)])), c, (.034, .030, .027))
    # below the knees: wet and dark, with a crust of salt at the tide line
    zz = A_(xyz.outputs[2], M_(m.math('SUBTRACT', st(1.6, .5, detail=6), .5), 2.6)); wet = m.ramp(m.math('DIVIDE', zz, 10.), [(.24, 1.), (.40, 0.)]); tide = M_(m.ramp(m.math('DIVIDE', zz, 10.), [(.24, 0.), (.31, 1.), (.36, .5), (.47, 0.)]), m.ramp(fine, [(.44, 0.), (.60, 1.)])); c = m.mix(M_(wet, .75), c, m.mix(1., c, (.36, .35, .33), 'MULTIPLY')); c = m.mix(M_(tide, .30), c, (.55, .54, .51))
    m.link(c, 'Base Color'); m.link(M_(w2, .95), 'Metallic')
    r = A_(M_(n, .30), A_(M_(tone, .26), A_(rough - .26, M_(r1, .15)))); r = m.math('SUBTRACT', r, M_(wet, .30)); r = m.math('SUBTRACT', r, M_(w2, .12)); m.link(m.math('MAXIMUM', A_(r, M_(soot, .2)), .12), 'Roughness')
    m.bump(m.math('SUBTRACT', A_(M_(fine, .09), M_(big, 1.0)), A_(M_(w1, .5), M_(w2, .9))), .30, .014); return m.mat
def materials():
    M.clear()
    M.update(khaki=paint('khaki', (.215, .188, .114)), green=paint('green', (.028, .070, .042), .5, .55), bone=paint('bone', (.52, .485, .40), .55, .45), coral=paint('coral', (.50, .062, .032), .4, .6),
        dark=paint('dark', (.040, .042, .044), .4, .5, .4), brown=paint('brown', (.085, .046, .026), .5, .5),
        frame=steel('frame', (.085, .088, .092), .42, .6), steel=steel('steel', (.42, .42, .43), .28, .5), bronze=steel('bronze', (.36, .22, .11), .32, .6), black=Mat('black', (.006, .006, .007), .75).mat,
        eye=glowing((.22, 1., .72), 9, 'eye'), hot=glowing((1., .30, .10), 7, 'hot'), lens=Mat('lens', (.02, .10, .09), .05, 0., Coat_Weight=1.).glow((.05, .6, .45), .8).mat,
        white=Mat('stencil', (.70, .67, .58), .6).mat, ink=Mat('ink', (.018, .018, .017), .6).mat, red=Mat('redink', (.55, .06, .03), .55).mat, yellow=Mat('yellow', (.70, .42, .04), .55).mat, amber=glowing((1., .5, .1), 6, 'amber'))
    h = Mat('bell', (.30, .25, .20), .35, 1.); g = h.node('SeparateXYZ'); h.l.new(h.coord(), g.inputs[0]); n = h.noise(5, 8, .7); h.link(h.mix(h.ramp(h.math('ADD', h.math('MULTIPLY', g.outputs[2], .9), h.math('MULTIPLY', n, .3)), [(.05, (.05, .045, .045)), (.35, (.22, .13, .08)), (.6, (.10, .12, .2)), (.95, (.33, .3, .27))]), (1, 1, 1), (1, 1, 1), 'MULTIPLY') if False else h.ramp(h.math('ADD', h.math('MULTIPLY', g.outputs[2], .9), h.math('MULTIPLY', n, .3)), [(.05, (.05, .045, .045)), (.35, (.22, .13, .08)), (.6, (.10, .12, .2)), (.95, (.33, .3, .27))]), 'Base Color'); M['bell'] = h.mat

# ------------------------------------------------------------------ armour with panel lines
BOLT = True
def finish(bm, mat, bevel=.05, cuts=1., amin=.22, style=None, name='arm', gw=.0075):
    """Bevels the hard edges, cuts big faces into panels, and gives each panel a groove, a raised plate or a sunk plate."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.dissolve_limit(bm, angle_limit=.03, verts=bm.verts, edges=bm.edges)
    tone, line, ztop = (bm.faces.layers.float.new(q) for q in ('tone', 'line', 'ztop')); BL = [min(v.co[i] for v in bm.verts) - .06 for i in range(3)]; BH = [max(v.co[i] for v in bm.verts) + .06 for i in range(3)]
    ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .17]
    if bevel and ed: bmesh.ops.bevel(bm, geom=ed, offset=bevel, offset_type='OFFSET', segments=2, profile=.6, affect='EDGES', clamp_overlap=True)
    bm.normal_update()
    for f in bm.faces: f[tone] = .5; f[ztop] = max(v.co.z for v in f.verts)
    todo = [f for f in bm.faces if f.calc_area() > amin]; out = []
    while todo:
        f = todo.pop(); A = f.calc_area(); co = [v.co.copy() for v in f.verts]; c = f.calc_center_median(); n = f.normal.copy()
        L = max(((a - b) for a in co for b in co), key=lambda d: d.length); wide = A / max(L.length, 1e-6)
        if A * cuts > 1.1 and L.length > .9 and R.random() < .93:
            d = L.normalized(); up = V((0, 0, 1)) - n * n.z
            if up.length > .3 and R.random() < .75: up.normalize(); d = up if abs(L.dot(up)) > .55 * L.length else n.cross(up).normalized()
            if R.random() < .3: d = (d + n.cross(d) * R.choice([-.5, .5])).normalized()
            p = c + d * L.length * R.uniform(-.2, .2); r = bmesh.ops.bisect_plane(bm, geom=[f] + list(f.edges) + list(f.verts), dist=1e-4, plane_co=p, plane_no=d)
            nf = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]
            if len(nf) > 1: todo += [g for g in nf if g.calc_area() > amin * .6]; continue
        out.append(f)
    for f in out:
        if not f.is_valid: continue
        A = f.calc_area(); per = sum(e.calc_length() for e in f.edges); w = 2 * A / per
        if w < .12: continue
        vs = [v.co for v in f.verts]; ang = min((vs[i-1] - vs[i]).angle(vs[(i+1) % len(vs)] - vs[i], 0) for i in range(len(vs)))
        if ang < .5 or min(e.calc_length() for e in f.edges) < .05: f[tone] = R.random(); continue
        zt = f[ztop] = max(v.co.z for v in f.verts); lk = .25 + .75 * ((f.calc_center_median().x * 7.3 + zt * 3.1) % 1)
        f[tone] = R.random(); t0 = f[tone]; s = style or R.choices(['seam', 'line', 'raise', 'sink', 'flat', 'double'], [56, 5, 15, 5, 17, 2])[0]; m = .008 if s == 'seam' else min(.075, w * .2); g = min(gw, w * .07)
        src = [v.co.copy() for v in f.verts]; lo_ = [min(c[i] for c in src) - .07 for i in range(3)]; hi_ = [max(c[i] for c in src) + .07 for i in range(3)]
        def ins(t, d, ln):
            r = bmesh.ops.inset_individual(bm, faces=[f], thickness=t, depth=d, use_even_offset=True)
            for v in f.verts:   # a corner that shot out of its panel goes back to the nearest original corner
                if any(v.co[i] < lo_[i] or v.co[i] > hi_[i] for i in range(3)): v.co = min(src, key=lambda c: (c - v.co).length)
            for q in r['faces']: q[line] = ln * lk; q[tone] = t0 * .6 + .2; q[ztop] = zt
        if BOLT and w > .42 and R.random() < .62:   # fasteners in the panel corners
            cc = f.calc_center_median(); nn = f.normal.copy(); q3 = nn.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            for v in list(f.verts):
                d = cc - v.co
                if d.length < .3: continue
                r3 = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.034, radius2=.030, depth=.03, matrix=Matrix.Translation(v.co + d.normalized() * .17 + nn * .012) @ q3)
                for fc in {fc for vv in r3['verts'] for fc in vv.link_faces}: fc[tone] = .1; fc[line] = .35
        if s == 'flat': continue
        ins(m, 0, 0)
        if s in ('seam', 'line', 'double'):
            ins(g, -g * 1.3, 1); ins(g, g * 1.3, 1)
            if s == 'double' and w > .5: ins(w * .16, 0, 0); ins(g, -g * 1.6, 1); 
        elif s == 'raise': ins(g * .7, -g, 1); ins(g * .6, g * 2.6, .15); ins(g, g * .35, 0)
        elif s == 'sink': ins(g, -g * 1.9, .55)
        f[tone] = R.random()
    for v in bm.verts:
        for i in range(3): v.co[i] = min(max(v.co[i], BL[i]), BH[i])
    return _done(bm, name, mat)
def _done(bm, name, mat):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(M[mat] if isinstance(mat, str) else mat)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(24)); return o
def loft(secs, mat, bevel=.05, cap=True, **k):
    """Skin through rings of 3D points (same count each)."""
    bm = bmesh.new(); r = [[bm.verts.new(p) for p in s] for s in secs]; n = len(r[0])
    for a, b in zip(r, r[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    if cap: bm.faces.new(r[0][::-1]); bm.faces.new(r[-1])
    return finish(bm, mat, bevel, **k)
def oc(z, w, d, cx=0, cy=0, ch=.28, fw=1, bw=1, nose=0):
    """Chamfered rectangle ring at height z. fw, bw: width factor in front and at the back. nose: pushes the middle of the front forward."""
    f, b, x = w * fw / 2, w * bw / 2, w / 2; c = ch; p = [(-b + c, d/2), (-x, d/2 - c), (-x, -d/2 + c), (-f + c, -d/2), (0, -d/2 - nose), (f - c, -d/2), (x, -d/2 + c), (x, d/2 - c), (b - c, d/2), (0, d/2 + .001)]
    return [(cx + a, cy + e, z) for a, e in p]
def shell(outline, t, mat, axis='x', core=.6, s=.86, at=(0, 0, 0), bevel=.05, sh=(0, 0), **k):
    """Side profile made thick: full outline in the middle, smaller on both faces, so it has chamfered facets.
    axis x: outline is (y, z). axis y: outline is (x, z). axis z: outline is (x, y)."""
    o = np.array(outline, float); c = o.mean(0); q = c + (o - c) * s + np.array(sh)
    f = {'x': lambda p, h: (h, p[0], p[1]), 'y': lambda p, h: (p[0], h, p[1]), 'z': lambda p, h: (p[0], p[1], h)}[axis]
    return place(loft([[f(p, h) for p in r] for r, h in ((q, -t/2), (o, -t/2*core), (o, t/2*core), (q, t/2))], mat, bevel, **k), at)
def hullp(pts, mat, bevel=.05, **k):
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert) and g.is_valid}), context='VERTS'); return finish(bm, mat, bevel, **k)
def sym(pts): return pts + [(-x, y, z) for x, y, z in pts]
def band(path, wdir, w, t, mat, **k):
    """Flat strap through path. wdir: width direction per point."""
    P = [V(p) for p in path]; S = []
    for i, p in enumerate(P):
        d = (P[min(i+1, len(P)-1)] - P[max(i-1, 0)]).normalized(); a = V(wdir[i] if isinstance(wdir[0], (tuple, list)) else wdir); a = (a - d * a.dot(d)).normalized(); n = d.cross(a); ww = w[i] if isinstance(w, (tuple, list)) else w
        S.append([p + a * ww / 2 * u + n * t * v for u, v in ((-1, -.5), (-1, .2), (-.8, .5), (.8, .5), (1, .2), (1, -.5))])
    return loft(S, mat, .02, **k)
def bell(r, l, loc=(0, 0, 0), rot=(0, 0, 0), lit=False):
    """Rocket nozzle, mouth towards -z."""
    o = [lathe([(r*.40, 0), (r*.46, -l*.12), (r*.46, -l*.2), (r*.62, -l*.42), (r*.86, -l*.75), (r, -l), (r*.95, -l*1.0), (r*.80, -l*.74), (r*.55, -l*.4), (r*.3, -l*.18)], mat=M['bell'], seg=40), lathe([(r*.95, -l*.70), (r*.99, -l*.72), (r*.99, -l*.78), (r*.93, -l*.80)], mat=M['frame']), lathe([(0, -l*.22), (r*.42, -l*.24)], mat=M['hot'] if lit else M['black'])]
    for i in range(12): a = i * math.pi / 6; o.append(rod((r*.5*math.cos(a), r*.5*math.sin(a), -l*.22), (r*.97*math.cos(a), r*.97*math.sin(a), -l*.86), r*.035, mat=M['frame'], seg=8))
    return [place(x, loc, rot) for x in o]
def louvre(w, h, n, loc, rot=(0, 0, 0), mat='dark', deep=.22, frame='bone'):
    """Vent in the xz plane, facing -y."""
    o = [block((w, .04, h), (0, deep * .6, 0), mat=M['black'], bevel=0)]; s = h / n
    for i in range(n): o.append(block((w, deep, s * .30), (0, .02, -h/2 + s * (i + .5)), (.55, 0, 0), M[mat], .008))
    for sx in (-1, 1): o.append(block((.07, deep * 1.3, h + .14), (sx * (w/2 + .03), 0, 0), mat=M[frame], bevel=.012))
    for sz in (-1, 1): o.append(block((w + .13, deep * 1.3, .07), (0, 0, sz * (h/2 + .03)), mat=M[frame], bevel=.012))
    return [place(x, loc, rot) for x in o]
def joint(r, w, loc=(0, 0, 0), axis='x', m='frame'):
    """Hinge drum with end caps and bolts."""
    o = [rod((-w/2, 0, 0), (w/2, 0, 0), r, mat=M[m], bevel=r*.08)]
    for s in (-1, 1): o += [rod((s*w/2, 0, 0), (s*(w/2 + r*.22), 0, 0), r*.72, mat=M['dark'], bevel=r*.06), rod((s*w/2, 0, 0), (s*(w/2 + r*.32), 0, 0), r*.34, mat=M['steel'], bevel=r*.05)] + [rod((s*(w/2 + r*.2), r*.54*math.cos(a), r*.54*math.sin(a)), (s*(w/2 + r*.29), r*.54*math.cos(a), r*.54*math.sin(a)), r*.07, mat=M['steel'], seg=6) for a in np.arange(6) * math.pi / 3]
    ro = {'x': (0, 0, 0), 'y': (0, 0, math.pi/2), 'z': (0, math.pi/2, 0)}[axis]; return [place(x, loc, ro) for x in o]

# ------------------------------------------------------------------ skeleton
def frame(o, down, fwd, side=1):
    """Matrix with the limb along -z = down and its front (-y) near fwd. side -1 mirrors it."""
    z = -V(down).normalized(); y = -V(fwd); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); m = Matrix.Identity(4)
    for i, c in enumerate((x * side, y, z)): m.col[i][:3] = c
    m.translation = V(o); return m
def ik(a, c, l1, l2, pole):
    a, c, pole = V(a), V(c), V(pole); d = c - a; L = min(d.length, (l1 + l2) * .9995); u = d.normalized(); x = (l1*l1 - l2*l2 + L*L) / (2*L); h = math.sqrt(max(l1*l1 - x*x, 0)); p = (pole - u * pole.dot(u)).normalized(); return a + u * x + p * h
def put(mat, *parts):
    fl = []
    def rec(p):
        for q in p: rec(q) if isinstance(q, (list, tuple)) else fl.append(q)
    rec(parts)
    for o in fl: o.matrix_world = mat @ o.matrix_world; ALL.append(o)
    return fl
def Rz(d): return Matrix.Rotation(math.radians(d), 4, 'Z')
def Rx(d): return Matrix.Rotation(math.radians(d), 4, 'X')
def Ry(d): return Matrix.Rotation(math.radians(d), 4, 'Y')
def T(*p): return Matrix.Translation(V(p))
def on(mat, o, d, dist=6):
    """Finds the armour surface from local point o looking along local d. Returns world hit and normal."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); O = mat @ V(o); D = (mat.to_3x3() @ V(d)).normalized(); r = bpy.context.scene.ray_cast(dg, O, D, distance=dist); return (r[1], r[2]) if r[0] else (None, None)
def onto(mat, o, d, up=(0, 0, 1)):
    """World matrix sitting on the surface: -y out of it, z near up (world)."""
    p, n = on(mat, o, d)
    if p is None: print('miss', o, d); return None
    y = -n.normalized(); z = V(up); z = z - y * z.dot(y); z = z.normalized() if z.length > .1 else y.orthogonal().normalized(); x = y.cross(z); m = Matrix.Identity(4)
    for i, c in enumerate((x, y, z)): m.col[i][:3] = c
    m.translation = p; return m
FONT = {}
def text(s, size, mat='white', align='CENTER', font='DejaVuSans-Bold'):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.space_line = .85
    f = FONTS.get(font)
    if f: c.font = bpy.data.fonts.load(f, check_existing=True)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); me.materials.clear(); me.materials.append(M[mat]); o.matrix_world = Matrix.Translation((0, -.022, 0)) @ Matrix.Rotation(math.pi/2, 4, 'X'); return o
FONTS = {}
for _f in subprocess.run(['fc-list', '-f', '%{file}\n'], capture_output=True, text=True).stdout.split(): FONTS.setdefault(os.path.basename(_f).rsplit('.', 1)[0], _f)
def decal(mat, o, d, s, size, m='white', up=(0, 0, 1), **k):
    w = onto(mat, o, d, up)
    if w: put(w, text(s, size, m, **k))
def star_pts(r, r2=.42, n=5): return [((r if i % 2 == 0 else r * r2) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * r2) * math.cos(i * math.pi / n)) for i in range(2 * n)]
def star(r, mat='bronze', t=.08):
    """Faceted badge star facing -y."""
    bm = bmesh.new(); p = star_pts(r); c = bm.verts.new((0, -t * 2.2, 0)); a = [bm.verts.new((x, -t * .6, z)) for x, z in p]; b = [bm.verts.new((x, t, z)) for x, z in p]; n = len(p)
    for i in range(n): bm.faces.new((c, a[(i+1) % n], a[i])); bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.faces.layers.float.new('tone'); bm.faces.layers.float.new('line'); return _done(bm, 'star', mat)
def flat(poly, mat, y=-.02):
    bm = bmesh.new(); bm.faces.new([bm.verts.new((x, y, z)) for x, z in poly]); return _done(bm, 'flat', mat)
def chevrons(w, h, n, mat='yellow'):
    """Hazard stripes."""
    o = [flat([(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)], 'ink', -.014)]; s = w / n
    for i in range(n): x = -w/2 + s * i; o.append(flat([(x, -h/2), (x + s*.5, -h/2), (min(x + s*.5 + h*.5, w/2), h/2), (min(x + h*.5, w/2), h/2)], mat, -.019))
    return o

# ------------------------------------------------------------------ parts, in limb space
def foot():
    o = []
    for x0, x1 in ((-.80, -.06), (.06, .84)):   # split toe
        def r(y, zt, a=1.): c = (x0 + x1) / 2; w = (x1 - x0) / 2 * a; return [(c - w, y, -1.38), (c - w, y, zt - .16), (c - w * .62, y, zt), (c + w * .62, y, zt), (c + w, y, zt - .16), (c + w, y, -1.38)]
        o += [loft([r(-2.75, -1.12, .72), r(-2.45, -.92, .92), r(-1.65, -.52, 1.), r(-1.05, -.20, 1.)], 'dark', .05), loft([[(p[0], p[1], p[2]) for p in s] for s in ([(x0+.06, -2.98, -1.42), (x0+.06, -2.98, -1.30), (x1-.06, -2.98, -1.30), (x1-.06, -2.98, -1.42)], [(x0+.02, -2.62, -1.42), (x0+.02, -2.62, -.96), (x1-.02, -2.62, -.96), (x1-.02, -2.62, -1.42)])], 'bone', .03)]
    o.append(shell([(-1.95, -1.30), (-1.75, -.36), (-.55, .28), (.45, .22), (.95, -.35), (1.05, -1.30)], 1.86, 'green', core=.72, s=.84, cuts=1.4))
    o.append(shell([(.62, -1.40), (.55, -.45), (.95, .05), (1.55, -.45), (1.70, -1.40)], 1.35, 'dark', core=.7, s=.84))
    o.append(shell([(-2.45, -1.52), (-2.45, -1.36), (1.55, -1.36), (1.55, -1.52)], 1.52, 'frame', s=.96, cuts=0))
    o += [block((.62, .10, .16), (0, -1.42, -.12), (-.5, 0, 0), M['coral'], .02)]
    for s in (-1, 1): o += [*joint(.36, .16, (s*.88, .12, -.52)), shell([(-.95, -1.28), (-.7, -.72), (.35, -.72), (.6, -1.28)], .24, 'khaki', at=(s*.98, 0, 0), s=.86)]
    o += joint(.42, 1.05, (0, 0, 0)); o += piston((.32, .55, .7), (.32, 1.1, -.55), .10, M['frame'], M['steel']); o += piston((-.32, .55, .7), (-.32, 1.1, -.55), .10, M['frame'], M['steel']); return o
def shin():
    L = 3.6; o = [loft([oc(.1, .8, .8), oc(-1.5, .95, 1.), oc(-3.4, .72, .72)], 'frame', .04)]; o += joint(.56, 1.10)
    # side shells flare to a bell bottom, open slot at the back for the thrusters
    o.append(loft([oc(-.62, 1.30, 1.25, 0, .05, .3, .8), oc(-1.05, 1.86, 1.95, 0, .18, .42, .74), oc(-1.75, 1.98, 2.18, 0, .30, .46, .74, .8), oc(-2.55, 1.72, 1.80, 0, .16, .4, .78, .85), oc(-3.05, 1.84, 1.86, 0, .1, .4, .8, .9), oc(-3.62, 2.26, 2.34, 0, .08, .46, .8, .9)], 'bone', .06, cuts=1.5))
    # keel plate on the front
    def k(z, w, y, n): return [(-w, y + .30, z), (-w * .80, y, z), (0, y - n, z), (w * .80, y, z), (w, y + .30, z), (0, y + .5, z)]
    o.append(loft([k(-.95, .40, -.98, .16), k(-1.45, .60, -1.00, .26), k(-2.5, .50, -.86, .24), k(-3.15, .42, -.98, .20), k(-3.78, .66, -1.24, .20)], 'bone', .04, cuts=1.2)); o.append(loft([k(-1.10, .16, -1.13, .13), k(-1.55, .26, -1.18, .15), k(-2.35, .10, -1.04, .13)], 'coral', .02, cuts=0))
    # knee guard: turtle head wedge, pointed top
    o.append(hullp([(0, -.98, 1.25), (-.16, -.70, 1.12), (.16, -.70, 1.12), (.72, -.82, .42), (-.72, -.82, .42), (.80, -.40, .30), (-.80, -.40, .30), (.66, -.90, -.58), (-.66, -.90, -.58), (0, -1.40, .22), (0, -1.42, -.42), (.24, -1.16, -1.02), (-.24, -1.16, -1.02), (.62, -.5, -.6), (-.62, -.5, -.6)], 'green', .045, cuts=.6)); o.append(place(star(.24), (0, -1.43, -.10), (.0, 0, 0)))
    o.append(shell([(-.55, .45), (-.80, -.1), (-.5, -.75), (.35, -.70), (.62, -.05), (.35, .48)], .20, 'dark', at=(.72, 0, 0)));  o.append(shell([(-.55, .45), (-.80, -.1), (-.5, -.75), (.35, -.70), (.62, -.05), (.35, .48)], .20, 'dark', at=(-.72, 0, 0)))
    # outer calf binder with its own thrusters
    o.append(shell([(-.35, -.72), (.75, -.50), (1.75, -1.10), (2.05, -2.0), (1.45, -3.05), (.55, -3.25), (-.15, -2.2)], .42, 'khaki', at=(1.10, 0, 0), s=.84, cuts=1.3)); o.append(shell([(.25, -1.25), (1.15, -1.0), (1.55, -1.75), (1.05, -2.55), (.4, -2.4)], .14, 'green', at=(1.33, 0, 0), s=.88)); o.append(shell([(.0, -.8), (.75, -.62), (1.45, -1.1), (1.6, -1.8), (1.15, -2.7), (.45, -2.9)], .26, 'bone', at=(-1.04, 0, 0), s=.86))
    o += louvre(.62, .95, 5, (.33, 1.42, -1.55), (0, 0, math.pi), frame='khaki') + louvre(.62, .95, 5, (-.33, 1.42, -1.55), (0, 0, math.pi), frame='khaki'); 
    for s in (-.42, .42): o += bell(.36, .72, (s, 1.18, -2.45), (.42, 0, 0))
    o += piston((.0, .62, .55), (0, .75, -.9), .13, M['frame'], M['steel']); 
    for s in (-1, 1): o.append(cable([(s*.45, .5, .5), (s*.62, .75, 0), (s*.5, .72, -.7)], .05, M['black']))
    return o
def thigh():
    o = [loft([oc(.2, .8, .8), oc(-3.6, .8, .85)], 'frame', .04)]; o += joint(.62, 1.0)
    o.append(loft([oc(-.35, 1.22, 1.35, .04, 0, .3), oc(-1.05, 1.62, 1.72, .08, -.02, .4, .86), oc(-2.05, 1.55, 1.72, .05, -.03, .4, .82), oc(-2.85, 1.24, 1.42, 0, 0, .34, .8), oc(-3.12, 1.30, 1.45, 0, 0, .34, .8)], 'khaki', .055, cuts=1.4))
    o.append(shell([(-.55, -1.1), (-.35, -.75), (.4, -.75), (.55, -1.2), (.35, -2.5), (-.3, -2.6)], .22, 'bone', at=(.84, 0, 0), s=.84)); o.append(block((.46, .12, 1.0), (0, -.86, -1.75), (-.02, 0, 0), M['dark'], .03))
    for s in (-1, 1): o += piston((s*.36, .72, -2.0), (s*.36, .72, -3.75), .10, M['frame'], M['steel'])
    return o
def forearm():
    L = 2.6; o = [loft([oc(.15, .62, .62), oc(-2.55, .62, .62)], 'frame', .04)]; o += joint(.44, .86)
    o.append(loft([oc(-.42, 1.02, 1.05, .03, 0, .26), oc(-.80, 1.40, 1.46, .08, .04, .36, .85), oc(-1.65, 1.42, 1.50, .08, .06, .36, .82), oc(-2.22, 1.10, 1.18, .02, 0, .28, .85), oc(-2.42, 1.14, 1.22, .02, 0, .28, .85)], 'khaki', .05, cuts=1.4))
    o.append(shell([(-.40, .30), (-.62, -.3), (-.48, -1.75), (0, -2.3), (.42, -1.75), (.60, -.25), (.35, .34)], .30, 'bone', at=(.80, 0, 0), s=.8, cuts=1.2)); o.append(shell([(-.50, .52), (-.62, -.1), (0, -.55), (.62, -.1), (.50, .52), (0, .80)], .34, 'green', at=(.55, 0, .08), s=.8))
    o += louvre(.5, .6, 4, (0, .84, -1.2), (0, 0, math.pi)); return o
def upperarm():
    o = [loft([oc(.3, .7, .7), oc(-2.4, .66, .66)], 'frame', .04)]; o += joint(.6, 1.1, axis='x')
    o.append(loft([oc(-.75, .98, 1.02, 0, 0, .24), oc(-1.15, 1.18, 1.22, 0, 0, .3), oc(-1.85, 1.10, 1.16, 0, 0, .3), oc(-2.05, .92, .95, 0, 0, .24)], 'bone', .045, cuts=1.2)); o.append(loft([oc(-1.62, 1.22, 1.27, 0, 0, .32), oc(-1.76, 1.22, 1.27, 0, 0, .32)], 'coral', .02, cuts=0))
    for s in (-1, 1): o += piston((s*.30, .55, -1.3), (s*.30, .50, -2.5), .08, M['frame'], M['steel'])
    return o
def fist(grip=.24):
    """Closed round a bar that runs along y through (-.12, 0, -.80)."""
    o = [loft([oc(.05, .55, .6), oc(-.18, .7, .85, .05), oc(-.62, .50, 1.05, .22)], 'dark', .04), loft([oc(-.14, .24, .80, .43, 0, .06), oc(-.62, .20, .98, .50, 0, .06)], 'bone', .03, cuts=0)]; c = V((-.12, 0, -.80)); r = grip + .13
    for i in range(4):
        y = -.39 + i * .26; a = [V((c.x + (r+.03) * math.cos(t), y, c.z + (r+.03) * math.sin(t))) for t in (.55, -.55, -1.65, -2.75, -3.6)]
        for j in range(4):
            p, q = a[j], a[j+1]; d = q - p; m = (p + q) / 2; b = block((.22, .225, d.length + .03), mat=M['frame' if j % 2 else 'dark'], bevel=.03); b.matrix_world = Matrix.Translation(m) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.append(b); o.append(rod(p - V((0, .11, 0)), p + V((0, .11, 0)), .095, mat=M['steel'], seg=16))
    for p, q in (((.0, -.52, -.35), (-.34, -.55, -.55)), ((-.34, -.55, -.55), (-.50, -.46, -.92))): d = V(q) - V(p); b = block((.24, .24, d.length + .06), mat=M['dark'], bevel=.035); b.matrix_world = Matrix.Translation((V(p) + V(q)) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.append(b)
    return o
def pauldron():
    """Shoulder armour in three layers. Origin: shoulder joint."""
    def r(x, d, zt, zb, cy=0): return [(x, cy - d/2, (zt + zb) / 2 + .15), (x, cy - d*.30, zt), (x, cy + d*.30, zt), (x, cy + d/2, (zt + zb) / 2 + .15), (x, cy + d*.42, zb), (x, cy - d*.42, zb)]
    o = [loft([r(-.35, 1.7, .95, -.55), r(.25, 2.45, 1.30, -.70), r(1.15, 2.75, 1.32, -.95), r(1.75, 2.35, .92, -.95), r(1.98, 1.6, .5, -.8)], 'khaki', .07, cuts=1.6)]
    o.append(loft([[(.45, -1.02, 1.30), (.45, -.62, 1.62), (.45, .62, 1.62), (.45, 1.02, 1.30)], [(1.25, -1.05, 1.34), (1.25, -.6, 1.60), (1.25, .6, 1.60), (1.25, 1.05, 1.34)], [(2.12, -.80, .70), (2.12, -.5, .86), (2.12, .5, .86), (2.12, .80, .70)]], 'green', .04, cuts=1.4))
    # outer shield plate that hangs down to a point
    o.append(shell([(-.95, .55), (-1.15, -.2), (-.80, -1.35), (0, -1.95), (.80, -1.35), (1.15, -.2), (.95, .55), (0, .82)], .30, 'bone', at=(2.02, 0, -.05), s=.86, cuts=1.4)); o.append(shell([(-.50, -.95), (0, -1.38), (.50, -.95), (.5, -.75), (0, -1.15), (-.5, -.75)], .08, 'coral', at=(2.20, 0, -.05), s=.95, cuts=0))
    o += louvre(.75, .42, 3, (.95, -1.40, .10), (-.12, 0, 0)) + louvre(.75, .5, 3, (.95, 1.42, .10), (-.1, 0, math.pi)); 
    for y in (-.42, .42): o += bell(.27, .42, (1.05, y, -.80), (0, -.15, 0))
    return o
def pelvis():
    o = [loft([oc(-.55, 1.0, 1.1), oc(.1, 1.75, 1.5), oc(.75, 1.45, 1.35), oc(1.35, 1.15, 1.15)], 'frame', .05)]
    o.append(shell([(-.62, .62), (-.75, .1), (-.42, -.85), (0, -1.15), (.42, -.85), (.75, .1), (.62, .62)], .55, 'bone', 'y', at=(0, -.95, .0), s=.74)); o.append(shell([(-.30, .1), (0, -.2), (.30, .1), (.30, -.18), (0, -.62), (-.30, -.18)], .16, 'coral', 'y', at=(0, -1.25, .05), s=.9, cuts=0))
    o.append(loft([oc(.52, 2.45, 2.05, 0, 0, .45), oc(.92, 2.40, 2.0, 0, 0, .45)], 'brown', .04, cuts=1.6)); o.append(shell([(-.42, .30), (-.52, 0), (-.42, -.30), (.42, -.30), (.52, 0), (.42, .30)], .22, 'bronze', 'y', at=(0, -1.10, .72), cuts=0)); o.append(place(star(.22, 'steel'), (0, -1.24, .72))); return o
def skirt(kind):
    """Hanging hip armour; origin at the top edge, hangs to -z, faces -y."""
    P = {'front': ([(-.62, .1), (-.70, -.4), (-.60, -1.75), (.05, -2.20), (.66, -1.85), (.78, -.5), (.62, .1)], .26), 'side': ([(-.85, .15), (-1.05, -.6), (-.75, -2.2), (0, -2.75), (.75, -2.2), (1.05, -.6), (.85, .15)], .34), 'rear': ([(-.68, .1), (-.75, -.5), (-.62, -1.7), (.0, -2.0), (.62, -1.7), (.75, -.5), (.68, .1)], .28)}[kind]
    p, t = P; o = [shell(p, t, 'green', 'y', s=.84, cuts=1.5)]; q = [(x * .55, z * .5 - .5) for x, z in p]; o.append(shell(q, .10, 'khaki' if kind != 'rear' else 'dark', 'y', at=(0, -t/2 - .02, 0), s=.88, cuts=.8)); o.append(rod((-.5, .1, .05), (.5, .1, .05), .13, mat=M['steel'], bevel=.02))
    e = [(x * .99, z) for x, z in p if z < -1.2]; lo = sorted(e); o.append(shell(lo + [(x * .92, z + .16) for x, z in reversed(lo)], t * 1.18, 'bone', 'y', s=.97, cuts=0)); return o
def torso():
    o = []; b = lambda *a, **k: o.append(loft(*a, **k))
    # waist and cockpit
    b([oc(-.1, 1.25, 1.2), oc(1.7, 1.5, 1.5)], 'frame', .05); 
    for z in (.18, .48, .78): b([oc(z, 1.62, 1.55, 0, 0, .4), oc(z + .16, 1.62, 1.55, 0, 0, .4)], 'dark', .04, cuts=0)
    b([oc(.12, .85, .9, 0, -.45, .2, .6, 1, .12), oc(.62, 1.35, 1.5, 0, -.45, .34, .62, 1, .2), oc(1.30, 1.72, 1.9, 0, -.45, .42, .66, 1, .26), oc(1.78, 1.55, 1.6, 0, -.40, .4, .66, 1, .2)], 'bone', .045, cuts=1.6)
    b([[(x, y, z) for x, y, z in ((-.30, -1.50, 1.42), (0, -1.76, 1.42), (.30, -1.50, 1.42), (.30, -1.2, 1.42), (-.30, -1.2, 1.42))], [(x, y, z) for x, y, z in ((-.34, -1.50, 1.18), (0, -1.76, 1.18), (.34, -1.50, 1.18), (.34, -1.2, 1.18), (-.34, -1.2, 1.18))]], 'dark', .02, cuts=0); o.append(hullp(sym([(.04, -1.77, 1.35), (.26, -1.58, 1.35), (.26, -1.58, 1.25), (.04, -1.77, 1.25), (.1, -1.4, 1.3)]), 'amber', .004, amin=9))
    for s in (-1, 1): o.extend(piston((s*.95, -.45, .05), (s*1.15, -.35, 1.75), .11, M['frame'], M['steel']) + piston((s*.85, .6, .05), (s*1.15, .55, 1.8), .13, M['frame'], M['steel'])); o.append(cable([(s*.6, .8, -.1), (s*.95, 1.05, .6), (s*.7, .9, 1.5)], .07, M['black']))
    # thorax core
    b([oc(1.55, 1.9, 1.7, 0, .1, .4), oc(2.2, 3.1, 2.3, 0, .1, .5), oc(3.6, 3.7, 2.45, 0, .15, .5), oc(4.35, 2.6, 2.0, 0, .2, .5)], 'dark', .06)
    half = []
    def pec(z, xi, xm, xo, yi, ym, yo, yb): return [(xi, yb, z), (xi, yi, z), (xm, ym, z), (xo, yo, z), (xo, yb, z)]
    half.append(loft([pec(1.95, .42, 1.0, 1.42, -1.62, -1.52, -1.10, -.4), pec(2.45, .30, 1.35, 2.08, -2.12, -1.98, -1.28, -.4), pec(3.30, .26, 1.45, 2.32, -2.18, -1.98, -1.22, -.4), pec(3.95, .30, 1.25, 2.05, -1.62, -1.42, -.80, -.3), pec(4.42, .62, 1.1, 1.62, -.75, -.65, -.3, .3)], 'khaki', .07, cuts=1.5))
    half += louvre(.80, .56, 4, (1.02, -1.96, 2.62), (-.06, 0, .10), frame='bone')
    half.append(shell([(-.9, 1.35), (-1.15, 2.2), (-.85, 3.2), (.5, 3.5), (1.2, 2.7), (.9, 1.6), (0, 1.15)], .5, 'khaki', at=(1.75, 0, .05), s=.84, cuts=1.2)); half += louvre(.9, .5, 4, (2.02, .15, 2.4), (0, 0, math.pi/2))
    half += [band([(1.28, .85, 4.66), (1.10, -.72, 4.66)], (1, -.1, -.35), [.62, .84], .34, 'coral', cuts=.8), band([(1.02, -.86, 4.62), (.24, -2.22, 3.56)], (.85, .1, .42), [.80, .40], .30, 'coral', cuts=.8), band([(1.02, -.80, 4.50), (.22, -2.12, 3.48)], (.85, .1, .42), [1.06, .62], .22, 'bone', cuts=0)]
    half.append(hullp([(.98, -2.24, 3.12), (1.5, -2.13, 3.12), (2.34, -1.42, 3.12), (2.10, -.98, 3.92), (1.30, -1.58, 3.95), (1.05, -1.62, 3.95), (1.0, -1.9, 3.12), (2.2, -1.1, 3.12), (1.95, -.7, 3.9), (1.1, -1.3, 3.9)], 'khaki', .045, cuts=1.)); half.append(block((.34, .10, .16), (1.0, -1.35, 2.15), (.1, 0, 0), M['amber'], .02))
    half.append(shell([(-.02, 3.34), (.20, 3.30), (.42, 2.86), (.20, 2.56), (.02, 2.80)], .16, 'coral', 'y', at=(.07, -2.36, 0), s=.86, cuts=0)); half += joint(.66, .5, (2.25, .05, 3.65)); o.extend(half); o.extend(flip(half))
    b([[(x, y, 2.05) for x, y in ((-.28, -1.6), (0, -1.9), (.28, -1.6), (.28, -1.2), (-.28, -1.2))], [(x, y, 2.75) for x, y in ((-.24, -2.16), (0, -2.35), (.24, -2.16), (.24, -1.5), (-.24, -1.5))], [(x, y, 3.3) for x, y in ((-.22, -2.2), (0, -2.35), (.22, -2.2), (.22, -1.5), (-.22, -1.5))]], 'bone', .03, cuts=0)
    o.append(hullp(sym([(.26, -2.28, 3.50), (.30, -2.25, 3.22), (.16, -2.52, 3.42), (.14, -2.50, 3.24), (.2, -2.0, 3.36)]), 'bronze', .03, cuts=0))
    o += joint(.3, .5, (0, .1, 4.55), 'z'); b([oc(4.3, 1.5, 1.4, 0, .25, .4), oc(4.72, 1.2, 1.1, 0, .2, .3)], 'dark', .05); return o
def head():
    """Campaign hat brim as a swept blade, turtle beak for a face."""
    o = [loft([oc(-.15, .6, .7, 0, .1, .2), oc(.35, .85, 1.0, 0, .1, .24), oc(1.2, 1.12, 1.35, 0, .06, .3)], 'black', .02, cuts=0)]
    # beak mask
    c = [(0, -1.04, .98), (0, -1.16, .60), (0, -1.10, .28), (.10, -1.0, .24), (.17, -.92, .98), (.36, -.80, .66), (.33, -.72, .30), (.22, -.62, .10), (.38, -.55, .96), (.45, -.5, .4)]; o.append(hullp(sym(c), 'bone', .018, cuts=0, amin=.02, style='flat')); o.append(hullp(sym([(0, -.98, .20), (.16, -.86, .20), (.20, -.62, .02), (.0, -.86, .02), (.24, -.5, .16)]), 'dark', .015, cuts=0, style='flat'))
    h = [hullp([(.13, -.97, 1.06), (.52, -.70, 1.20), (.52, -.68, 1.09), (.19, -.95, .97), (.14, -.86, 1.08), (.45, -.6, 1.12)], 'eye', .004, amin=9)]
    h.append(hullp([(.10, -.99, 1.25), (.60, -.68, 1.36), (.60, -.60, 1.24), (.10, -.99, 1.13), (.1, -.7, 1.3), (.5, -.4, 1.3)], 'dark', .01, amin=9))
    h.append(hullp([(.40, -.86, .84), (.62, -.62, 1.08), (.66, -.05, 1.15), (.66, -.1, .45), (.52, -.46, .10), (.40, -.76, .22), (.50, -.1, .35)], 'khaki', .025, cuts=.5, amin=.05)); h.append(hullp([(.62, -.30, 1.02), (.76, -.12, 1.05), (.78, .38, .95), (.72, .45, .40), (.68, -.1, .30), (.58, .1, .5)], 'green', .02, amin=.05))
    h += louvre(.20, .22, 3, (.475, -.80, .50), (0, 0, .72), deep=.08, frame='dark'); h += [rod((.70, .22, .72), (.86, .22, .72), .17, mat=M['steel'], bevel=.02), rod((.8, .22, .72), (.88, .22, .72), .10, mat=M['lens'])]
    # brim: two flat blades that sweep back, open at the brow
    def pl(P, t, mat, bv=.014, **k): return hullp([(x, y, z + d) for x, y, z in P for d in (-t, t)], mat, bv, **k)
    h.append(pl([(.20, -1.22, 1.27), (.80, -1.26, 1.30), (1.45, -.60, 1.46), (2.25, .78, 1.90), (1.15, .55, 1.60), (.45, -.35, 1.42)], .035, 'green', cuts=.8, amin=.1, gw=.007)); h.append(pl([(.80, -1.30, 1.31), (1.48, -.62, 1.475), (2.34, .88, 1.935), (1.38, -.52, 1.475), (.78, -1.16, 1.33)], .055, 'bone', .012, amin=9)); h.append(pl([(.24, -1.10, 1.21), (.74, -1.14, 1.24), (1.25, -.5, 1.38), (.6, -.2, 1.36)], .03, 'dark', .01, amin=9))
    # brow crest: turtle head seen from above, holds the main camera
    o.append(hullp(sym([(0, -1.36, 1.22), (.17, -1.20, 1.18), (.20, -.95, 1.52), (.10, -.80, 1.86), (.24, -.8, 1.40), (.0, -1.02, 1.80)]), 'bone', .018, amin=9)); o += [rod((0, -1.08, 1.60), (0, -1.21, 1.545), .095, mat=M['dark'], bevel=.01), rod((0, -1.18, 1.56), (0, -1.225, 1.54), .07, mat=M['lens'])]
    # crown: two ridges with a sunk channel, the pinch of a campaign hat
    h.append(hullp([(.10, -.86, 1.40), (.44, -.78, 1.42), (.72, -.2, 1.46), (.68, .5, 1.46), (.34, .92, 1.42), (.10, .95, 1.42), (.16, -.62, 1.92), (.40, -.55, 1.80), (.55, -.05, 1.92), (.50, .45, 1.88), (.17, .05, 2.22), (.30, .02, 2.18), (.17, .62, 2.05), (.32, .60, 1.95)], 'khaki', .028, cuts=.9, amin=.06, gw=.007)); h.append(hullp([(.45, -.80, 1.40), (.76, -.2, 1.44), (.72, .54, 1.44), (.36, .97, 1.40), (.45, -.78, 1.50), (.74, -.2, 1.55), (.70, .52, 1.55), (.36, .95, 1.50)], 'coral', .012, amin=9))
    h.append(louvre(.30, .16, 3, (.61, .22, 1.70), (.2, 0, 1.45), deep=.06, frame='khaki')); o.append(hullp([(x, y, z) for x in (-.13, .13) for y, z in ((-.8, 1.4), (-.55, 1.8), (.05, 2.05), (.6, 1.92), (.9, 1.45))], 'dark', .02, amin=9)); o.append(hullp(sym([(.03, -.45, 1.85), (.03, .15, 2.40), (.03, .62, 2.30), (.03, .72, 1.9)]), 'bone', .012, amin=9))
    h += [hullp([(.045, -1.13, .74), (.12, -1.07, .80), (.12, -1.05, .75), (.05, -1.12, .70), (.08, -1., .75)], 'black', .002, amin=9), hullp([(.02, -1.135, .37), (.26, -.90, .47), (.26, -.90, .44), (.02, -1.13, .34), (.1, -.9, .4)], 'black', .002, amin=9)]
    # neck guard and cheeks
    h.append(hullp([(.45, .72, 1.42), (.72, .30, 1.40), (.88, .55, .72), (.55, 1.05, .70), (.40, .62, 1.38), (.66, .22, 1.34), (.80, .48, .72), (.5, .95, .70)], 'khaki', .02, cuts=.5, amin=.08)); o.append(hullp(sym([(.42, .82, 1.42), (.50, 1.12, .66), (.40, .72, 1.4), (.45, 1.0, .66)]), 'green', .02, amin=9)); h.append(rod((.74, .42, 1.2), (.86, .75, 2.65), .032, .011, mat=M['steel']))
    out = []
    for q in h: out += q if isinstance(q, list) else [q]
    o += out + flip(out); return o
def flipper(n=1.):
    """Wing binder shaped like a front flipper. Root at the origin, grows along +x, hooks down at the tip. Flat in xz, 7.5 m long."""
    lead = [(0, .55), (1.4, 1.10), (3.0, 1.42), (4.7, 1.22), (6.2, .45), (7.25, -.85)]; trail = [(0, -.55), (1.2, -.85), (2.7, -.55), (4.3, -.25), (5.7, -.55), (7.0, -1.45)]; th = [.62, .66, .56, .42, .28, .08]; o = []
    def st(i, a0, a1, t): (lx, lz), (tx, tz) = lead[i], trail[i]; g = lambda f: (lx + (tx - lx) * f, lz + (tz - lz) * f); p, q = g(a0), g(a1); return p, q, t
    S = []
    for i in range(6):
        (lx, lz), (tx, tz), t = st(i, 0, 1, th[i]); g = lambda f, y: (lx + (tx - lx) * f, y, lz + (tz - lz) * f); S.append([g(0, -t*.12), g(.18, -t*.5), g(.62, -t*.42), g(1, -t*.06), g(1, t*.06), g(.62, t*.42), g(.18, t*.5), g(0, t*.12)])
    o.append(loft(S, 'green', .035, cuts=2.2, amin=.15))
    # leading edge guard in bone, overlapping scales on the front and back
    E = []
    for i in range(6): (lx, lz), (tx, tz), t = st(i, 0, 1, th[i]); g = lambda f, y: (lx + (tx - lx) * f, y, lz + (tz - lz) * f + (.07 if f <= 0 else 0)); E.append([g(-.03, 0), g(.0, -t*.36), g(.24, -t*.60), g(.26, -t*.45), g(.26, t*.45), g(.24, t*.60), g(.0, t*.36)])
    o.append(loft(E, 'bone', .025, cuts=2.4, amin=.12))
    for s in (-1, 1):
        for i, (x, z, r) in enumerate([(.9, -.05, .52), (1.95, .12, .60), (3.05, .22, .60), (4.1, .22, .52), (5.05, -.02, .42), (5.85, -.35, .33)]):
            y = s * (np.interp(x, [p[0] for p in lead], th) * .46 + .03); r *= 1.07; o.append(shell([(x + r * a * .95, z + r * b * .84) for a, b in ((-.9, .25), (-.35, .8), (.6, .7), (1., 0), (.55, -.7), (-.45, -.75))], .07, 'khaki', 'y', at=(0, y, 0), s=.88, cuts=0, amin=.1))
    for i in range(5): x = 1.25 + i * .72; z = np.interp(x, [p[0] for p in trail], [p[1] for p in trail]); o += bell(.17 - .012 * i, .36, (x, 0, z + .02))
    o += joint(.42, .55, (0, 0, 0), 'y'); return o
def shield():
    """Carapace. Plates over a dome, x across, z up, bulges to -y. 7.2 m tall."""
    H = 3.7; dome = lambda x, z: -(1.05 * max(0, 1 - (x / 2.7) ** 2 * .9 - (z / 4.6) ** 2 * .75))
    W = lambda z: 2.45 * math.sqrt(max(0, 1 - (max(z, -9) / 3.75) ** 2)) if z > .3 else 2.45 * math.sqrt(max(0, 1 - (.3/3.75)**2)) * max(0, 1 - ((.3 - z) / 4.35) ** 1.75)
    o = []
    def scute(P, mat, lift=.0, ridge=.16, inset=.80):
        c = np.mean(P, 0); f = lambda p, l: (p[0], dome(*p) - l, p[1]); a = [f(p, lift - .25) for p in P]; b = [f(p, lift + .03) for p in P]; e = [f(c + (np.array(p) - c) * inset, lift + ridge * .8) for p in P]; g = [f(c + (np.array(p) - c) * .34 + np.array((0, .06)), lift + ridge) for p in P]; o.append(loft([a, b, e, g], mat, .022, cuts=.5, amin=.16, gw=.009))
    g = .045; zs = [3.05, 1.85, .60, -.72, -2.05, -3.25]; hw = [.42, .78, .88, .85, .66, .30]; md = [.62, 1.06, 1.12, 1.05, .80]
    for i in range(5):
        a, b = zs[i] - g, zs[i+1] + g; m = (a + b) / 2; scute([(-hw[i]+g, a), (hw[i]-g, a), (md[i]-g, m), (hw[i+1]-g, b), (-hw[i+1]+g, b), (-md[i]+g, m)], 'khaki' if i % 2 else 'green', .05, .22)
    for s in (-1, 1):
        for i in range(4):   # costals
            z0, z1 = (zs[i] + zs[i+1]) / 2 - g, (zs[i+1] + zs[i+2]) / 2 + g; e = lambda z: W(z) * .84; P = [(md[i]+g, z0), (e(z0), z0 + .18), (e(z1), z1 + .10), (md[i+1]+g, z1), (hw[i+1]+g*1.5, zs[i+1])]; scute([(s * x, z) for x, z in P], 'green', 0, .17)
        zz = np.linspace(3.35, -3.65, 10)
        for i in range(9):   # rim, saw toothed towards the tail
            a, b = zz[i] - .025, zz[i+1] + .025; k = .10 + .05 * i; P = [(W(a) * .86, a + .12), (W(a) * 1.0, a), (W(b) * 1.0 + k, b - .06), (W(b) * .86, b + .10)]; P = [(s * max(x, .06), z) for x, z in P]; scute(P, 'bone' , -.05, .12, .74)
    scute([(-.40, 3.10), (.40, 3.10), (1.1, 3.38), (.55, 3.80), (0, 3.98), (-.55, 3.80), (-1.1, 3.38)], 'coral', -.02, .16)
    # back plate, frame and grip
    o.append(shell([(x * .84, z) for x, z in [(0, 3.5), (1.5, 2.7), (2.4, .8), (2.2, -1.0), (1.2, -2.7), (0, -3.7), (-1.2, -2.7), (-2.2, -1.0), (-2.4, .8), (-1.5, 2.7)]], .30, 'dark', 'y', at=(0, .16, 0), cuts=2.2)); 
    for x in (-.8, .8): o.append(shell([(.1, 2.4), (.5, 2.0), (.55, -2.0), (.1, -2.5)], .24, 'frame', at=(x, .2, 0)))
    for z in (-1.2, 0, 1.2): o.append(rod((-1.4, .45, z), (1.4, .45, z), .12, mat=M['steel']))
    return o
def rifle():
    """Long gun along -y, origin at the trunnion."""
    o = [shell([(-1.9, .30), (-2.2, .0), (-1.8, -.42), (.9, -.50), (1.9, -.30), (2.1, .15), (1.6, .42), (-.3, .52)], .62, 'dark', s=.82, cuts=1.6), shell([(-1.5, .36), (-1.7, .1), (-1.2, -.1), (.8, -.1), (1.2, .2), (.7, .44)], .74, 'khaki', s=.84, cuts=1.4), shell([(-3.5, .16), (-3.5, -.26), (-1.8, -.36), (-1.8, .24)], .46, 'bone', s=.84), rod((0, -1.9, .02), (0, -5.3, .02), .15, .13, M['frame'], .01), rod((0, -5.1, .02), (0, -5.75, .02), .23, .20, M['steel'], .03), rod((0, -5.70, .02), (0, -5.77, .02), .12, mat=M['black']), rod((0, -1.8, -.28), (0, -4.3, -.28), .07, mat=M['steel']), block((.42, .7, .9), (0, .35, -.85), (.12, 0, 0), M['dark'], .04), rod((0, -.9, .72), (0, .3, .72), .17, mat=M['dark'], bevel=.02), rod((0, -.9, .72), (0, -.94, .72), .13, mat=M['lens'])]
    for y in (-5.25, -5.45, -5.62): o.append(block((.52, .07, .12), (0, y, .02), mat=M['black'], bevel=0))
    for y in (-2.4, -2.9, -3.4): o.append(block((.5, .12, .5), (0, y, -.04), mat=M['dark'], bevel=.02))
    return o
def pod():
    """Eight rockets, facing -y."""
    o = [loft([[(x, y, z) for x, z in ((-.95, -.55), (-.75, -.72), (.75, -.72), (.95, -.55), (.95, .5), (.75, .7), (-.75, .7), (-.95, .5))] for y in (-1.15, .55)] + [[(x * .8, 1.1, z * .75) for x, z in ((-.95, -.55), (-.75, -.72), (.75, -.72), (.95, -.55), (.95, .5), (.75, .7), (-.75, .7), (-.95, .5))]], 'khaki', .06, cuts=1.4)]
    for i in range(4):
        for j in range(2): x, z = -.66 + i * .44, -.30 + j * .60; o += [rod((x, -1.05, z), (x, -1.21, z), .205, mat=M['dark'], bevel=.02), rod((x, -1.2, z), (x, -1.215, z), .165, mat=M['black']), lathe([(0, .30), (.05, .24), (.12, .06), (.135, -.1)], (x, -1.12, z), (math.pi/2, 0, 0), M['coral'])]
    o.append(shell([(-.9, .1), (.9, .1), (.78, .34), (-.78, .34)], 1.7, 'green', 'y', at=(0, -.25, .55), cuts=1.2)); return o
def naginata():
    """Polearm along +z with its grip at the origin. The head is a broom: seven emitter tines whose beams make one curved blade."""
    o = [rod((0, 0, -8.3), (0, 0, 4.3), .17, mat=M['dark'], bevel=.02), lathe([(.0, -8.9), (.10, -8.7), (.26, -8.35), (.26, -8.0), (.18, -7.9)], mat=M['steel'])]
    for z, l, m in ((-7.2, .5, 'coral'), (-3.6, .3, 'steel'), (-1.1, .12, 'steel'), (1.1, .12, 'steel'), (2.3, .3, 'steel'), (3.2, .55, 'coral')): o.append(rod((0, 0, z), (0, 0, z + l), .215, mat=M[m], bevel=.03))
    for i in range(9): o.append(rod((0, 0, -.9 + i * .2), (0, 0, -.8 + i * .2), .195, mat=M['black'], bevel=.02))
    o.append(loft([[(x * w + .0, y * d, z) for x, y in ((-1, .5), (-.8, 1), (.8, 1), (1, .5), (1, -.5), (.8, -1), (-.8, -1), (-1, -.5))] for z, w, d in ((4.0, .24, .24), (4.45, .42, .30), (4.95, .85, .32), (5.35, .98, .28))], 'bone', .04, cuts=1.2, amin=.12)); o.append(loft([[(x * w, y * d, z) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for z, w, d in ((4.98, .90, .36), (5.14, .97, .35))], 'coral', .02, cuts=0))
    beam = []
    for i in range(7):
        x = -.78 + i * .26; o.append(rod((x, 0, 5.3), (x * 1.04, 0, 5.72), .10, .075, M['steel'], .01)); L = 2.0 + i * .52 ; n = 14; P = []
        for k in range(n + 1): u = k / n; P.append((x * 1.04 + (.42 * u + 1.05 * u * u) * (-1) * (.55 + .07 * i) - .10 * i * u, 0, 5.7 + L * u))
        beam.append(P)
    bm = bmesh.new(); g = [[bm.verts.new(p) for p in P] for P in beam]
    for a, b in zip(g, g[1:]):
        for k in range(14): bm.faces.new((a[k], a[k+1], b[k+1], b[k]))
    o.append(_done(bm, 'sheet', 'sheet'))
    for P in beam:
        for r, m in ((.032, 'beam'), (.15, 'halo')):
            c = cable(P, r, M[m], 30); q = c.data.splines[0].points
            for k, p in enumerate(q): p.radius = max(.04, (1 - (k / (len(q) - 1)) ** 2.4))
            o.append(c)
    return o
def beams():
    """Light blade: hot core, soft coral halo, faint sheet between the tines. Mixed, not added, so it survives a transparent film."""
    M['beam'] = glowing((1., .40, .22), 24, 'beam')
    for name, col, st in (('halo', (1., .10, .035), 9.), ('sheet', (1., .13, .045), 5.)):
        m = Mat(name); n, l = m.n, m.l; e, t, a = n.new('ShaderNodeEmission'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st
        if name == 'halo': lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; l.new(m.math('MULTIPLY', m.math('POWER', m.math('SUBTRACT', 1., lw.outputs['Facing']), 1.6), .8), a.inputs[0])
        else: a.inputs[0].default_value = .30
        l.new(t.outputs[0], a.inputs[1]); l.new(e.outputs[0], a.inputs[2]); l.new(a.outputs[0], next(x for x in n if x.type == 'OUTPUT_MATERIAL').inputs[0]); M[name] = m.mat

# ------------------------------------------------------------------ the whole machine
def build(pose='stand'):
    R.seed(7); ALL.clear(); J = {}; fly = pose == 'fly'
    for k in ('mecha', 'cut0', 'cut1', 'cut2'): ROOT[k] = bpy.data.objects.new(k, None); bpy.context.collection.objects.link(ROOT[k])
    materials(); beams()
    LS = 1.10; P = T(.1, .0, 9.35) @ (Rz(4) @ Ry(7) @ Rx(24) if fly else Rz(7) @ Ry(-2.5)); J['pelvis'] = P; put(P, pelvis())
    legs = {1: ((2.35, -1.9, 1.68), 16, (.28, -1, 0)), -1: ((-2.45, 1.35, 1.68), -36, (-.55, -1, 0))}   # its left leg leads, its right leg carries
    if fly: P3 = P.to_3x3(); legs = {1: (P @ V((2.1, 2.9, -6.6)), 0, P3 @ V((.45, -1, .1))), -1: (P @ V((-1.9, 2.0, -7.75)), 0, P3 @ V((-.35, -1, 0)))}   # left knee bent, right leg trails
    for s, (an, yaw, pole) in legs.items():
        hip = P @ V((s * 1.08, 0, -.15)); K = ik(hip, an, 3.9 * LS, 3.6 * LS, pole); fw = V(pole); th = frame(hip, K - hip, fw, s); sh = frame(K, V(an) - K, fw, s); y = math.radians(yaw); ft = frame(an, (0, 0, -1), (math.sin(y), -math.cos(y), 0), s)
        if fly: sd = (V(an) - K).normalized(); f_ = (sd * .75 + fw.normalized() * .8).normalized(); ft = frame(an, sd - f_ * sd.dot(f_), f_, s)   # toes hang
        J['thigh', s], J['shin', s], J['foot', s] = th, sh, ft; G = Matrix.Diagonal((1.08, 1.08, LS, 1)); put(th @ G, thigh()); put(sh @ G, shin()); put(ft @ Matrix.Scale(1.12, 4), foot())
        lift = -math.degrees(math.asin(max(-1, min(1, (K - hip).normalized().dot(P.to_3x3() @ V((0, -1, 0)))))))
        F = P @ Matrix.Scale(s, 4, (1, 0, 0)); J['fsk', s] = put(F @ T(.78, -1.12, .55) @ Rz(8) @ Rx(min(-9, lift * 1.0 - 8)), skirt('front')) and F @ T(.78, -1.12, .55) @ Rz(8) @ Rx(min(-9, lift - 8)); J['ssk', s] = F @ T(1.52, 0, .62) @ Rz(90) @ Rx(-20); put(J['ssk', s], skirt('side')); put(F @ T(.68, 1.10, .55) @ Rz(180 - 6) @ Rx(-16 if s > 0 else -26), skirt('rear'))
    B = Matrix.Translation(P @ V((0, -.05, 1.25))) @ Rz(-10) @ Ry(9) @ Rx(32) if fly else T(.1, -.05, 10.6) @ Rz(-15) @ Ry(4) @ Rx(5); J['torso'] = B; put(B, torso()); J['head'] = B @ T(0, -.12, 4.86) @ (Rz(12) @ Rx(-22) if fly else Rz(24) @ Rx(4) @ Ry(-2)); HS = 1.12; put(J['head'] @ Matrix.Scale(HS, 4), head())
    # arms: s = 1 is its left (shield), -1 its right (polearm)
    arms = {1: ((4.85, -2.15, 10.8), (.8, .9, -.4)), -1: ((-5.25, -2.6, 12.5), (-.55, .6, -1.))}
    if fly: arms = {1: (B @ V((5.0, -1.6, 1.3)), (.8, .9, -.4)), -1: (B @ V((-6.3, -1.9, 3.3)), (-.3, .8, -1.))}
    AX = V(FLY['ax']) if fly else V((-.20, .10, 1.))   # polearm: butt swung clear of the leg
    for s, (wr, pole) in arms.items():
        sh = B @ V((s * 2.95, .05, 3.65)); E = ik(sh, wr, 2.5, 2.6, pole); wr = V(wr); fw = V((s * .25, -1, .3)); ua = frame(sh, E - sh, fw, s); fa = frame(E, wr - E, (0, -1, .6) if s < 0 else (-.5, -1, .3), s); J['uarm', s], J['farm', s] = ua, fa; put(ua, upperarm()); put(fa, forearm())
        PA = B @ Matrix.Scale(s, 4, (1, 0, 0)) @ T(2.75, .05, 3.78) @ Ry(10 if s < 0 else 16) @ Rx(-6); J['pauld', s] = PA; put(PA, pauldron())
        if s < 0:   # hand square to the shaft
            ax = AX.normalized(); d = (wr - E).normalized(); hd = frame(wr, d, -ax, s) if abs(d.dot(ax)) < .6 else frame(wr, d - ax * d.dot(ax), -ax, s); d2 = (d - ax * d.dot(ax)).normalized(); hd = frame(wr, d2, -ax, s); J['hand', s] = hd; put(hd, fist()); g = hd @ V((-.12, 0, -.80)); N = frame(g + ax.normalized() * (FLY['slide'] if fly else 0), -ax, (.25, -1, 0), 1); J['nag'] = N; put(N, naginata())
        else:
            hd = frame(wr, wr - E, (-.5, -1, .3), s); put(hd, fist(.12)); put(hd @ T(-.12, 0, -.8), rod((0, -.7, 0), (0, .7, 0), .11, mat=M['steel'])); mid = E.lerp(wr, .55); nrm = V((.52, -.86, .10)).normalized(); SH = frame(mid + nrm * .98, (-.10, .02, -1), nrm, 1); J['shield'] = SH; put(SH @ T(0, .30, -.25) @ Matrix.Scale(.93, 4), shield())
    # back unit
    BK = B @ T(0, 1.35, 3.0); J['back'] = BK; put(BK, loft([oc(-1.25, 1.7, .9, 0, .35, .3), oc(-.7, 2.5, 1.5, 0, .5, .4), oc(.7, 2.7, 1.6, 0, .5, .42), oc(1.45, 2.0, 1.1, 0, .3, .35)], 'dark', .06, cuts=1.6), shell([(.9, .9), (1.45, .5), (1.55, -.6), (1.0, -1.1), (.7, 0)], 1.1, 'khaki', s=.84), louvre(.8, .7, 5, (0, 1.52, .1), (0, 0, math.pi)))
    for s in (-1, 1):
        put(BK, bell(.80, 1.45, (s * .92, 1.05, -.85), (FLY['bell'], s * -.50, 0) if fly else (.98, s * -.16, 0), True)); F = BK @ Matrix.Scale(s, 4, (1, 0, 0)); put(F, piston((.8, .6, .3), (1.6, .75, .85), .16, M['frame'], M['steel']), loft([[(1.0, .3, .2), (1.0, .9, .2), (1.0, .9, .9), (1.0, .3, .9)], [(1.75, .5, .7), (1.75, 1.0, .7), (1.75, 1.0, 1.2), (1.75, .5, 1.2)]], 'frame', .04))
        a = F @ T(1.85, .85, .95) @ Rz(26) @ Ry((-20 if s > 0 else -14) if fly else (-50 if s > 0 else -43)) @ Rx(-14); J['flip', s] = a; put(a, flipper()); b = F @ T(1.0, .95, -.55) @ Rz(38) @ Ry(48) @ Rx(-12) @ Matrix.Scale(.52, 4); put(b, flipper())
    put(B @ T(-2.35, .85, 5.75) @ Rz(4) @ Rx(-8) @ Matrix.Scale(.9, 4), pod()); put(B, piston((-1.5, .9, 3.9), (-2.1, .8, 5.1), .16, M['frame'], M['steel'])); RF = B @ (T(2.85, 1.2, 4.9) @ Rz(42) @ Rx(-52) if fly else T(2.55, .75, 5.95) @ Rz(7) @ Rx(-24)); J['rifle'] = RF; put(RF, rifle()); put(B, piston((1.35, 1.2, 3.9), (2.4, .8, 5.2), .16, M['frame'], M['steel']))
    decals(J)
    # claw slashes: across the shield, the chest and one thigh
    for k, m in (('cut0', J['shield'] @ T(-.75, -.6, 1.55) @ Ry(-52) @ Matrix.Scale(1.75, 4)), ('cut1', B @ T(-1.35, -1.9, 3.0) @ Ry(38) @ Matrix.Scale(1.0, 4)), ('cut2', J['thigh', 1] @ T(0, -.8, -1.9) @ Ry(-60) @ Matrix.Scale(.9, 4))): put(m, ROOT[k])
    if fly: plumes(J, BK); salvo()
    g = ROOT['mecha']; bpy.context.view_layer.update()
    for o in ALL: o.parent = g
    return g, J
def plume(mw, r, L):
    """Rocket flame in bell space: runs to -z. Three nested skins, hot in the middle, that fade along their length."""
    for i, (rr, ll) in enumerate(((.42, .55), (.72, .8), (1.02, 1.))):
        z = np.linspace(0, 1, 22); pr = [(r * rr * (.80 + .42 * math.sin(min(1, u * 3.2) * math.pi / 2)) * (1 - u) ** .62 + .004, -L * ll * u) for u in z]; o = lathe(pr, mat=M[f'flame{i}'], seg=28); o.scale = (1, 1, 1)
        a = o.data.attributes.new('u', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.array([-v.co.z / (L * ll) for v in o.data.vertices], np.float32)); o.visible_shadow = False; put(mw, o)
def salvo():
    """Two rockets just out of the shoulder pod, diving at whatever stands down the beach."""
    m = Mat('smoke'); n, l = m.n, m.l; em, tr, mx = n.new('ShaderNodeEmission'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'); em.inputs[0].default_value = (.80, .76, .70, 1); em.inputs[1].default_value = .9; lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .4
    f = m.math('MULTIPLY', m.math('MULTIPLY', m.math('SUBTRACT', 1., lw.outputs['Facing']), m.math('SUBTRACT', 1., m.attr('u'))), m.ramp(m.noise(1.1, 6, .65), [(.36, .1), (.62, 1.)])); l.new(m.math('MINIMUM', m.math('MULTIPLY', f, 1.3), 1.), mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], next(x for x in n if x.type == 'OUTPUT_MATERIAL').inputs[0]); keep = [M[f'flame{i}'] for i in range(3)]
    for at, d in (((-10.2, -3.2, 6.6), (-.80, -.25, -.55)), ((-13.6, -2.2, 9.0), (-.86, -.25, -.42))):
        mw = Matrix.Translation(V(at)) @ V(d).to_track_quat('Z', 'Y').to_matrix().to_4x4(); put(mw, lathe([(0, 1.25), (.10, 1.10), (.22, .75), (.26, .45)], mat=M['coral']), rod((0, 0, -.9), (0, 0, .45), .26, mat=M['bone'], bevel=.02), rod((0, 0, -1.05), (0, 0, -.85), .20, mat=M['dark'], bevel=.02), *[_fin(k) for k in range(4)])
        plume(mw @ T(0, 0, -1.05), .30, 3.6); M.update({f'flame{i}': m.mat for i in range(3)}); plume(mw @ T(0, 0, -2.2), .75, 7.5); M.update({f'flame{i}': q for i, q in enumerate(keep)})
def _fin(k): o = hullp([(x, y, z) for x, z in ((.2, -.95), (.62, -1.05), (.62, -.75), (.2, -.25)) for y in (-.03, .03)], 'coral', .008); o.matrix_world = Rz(45 + 90 * k) @ o.matrix_world; return o
def plumes(J, BK):
    for i, (c, e, al) in enumerate((((1., .74, .36), 3.2, 1.), ((1., .30, .05), 2.2, .95), ((1., .12, .02), 1.6, .80))):
        m = Mat(f'flame{i}'); n, l = m.n, m.l; em, tr, mx = n.new('ShaderNodeEmission'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = e; lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .4
        u = m.attr('u'); f = m.math('MULTIPLY', m.math('POWER', m.math('SUBTRACT', 1., lw.outputs['Facing']), .6), m.math('POWER', m.math('SUBTRACT', 1., u), .8)); f = m.math('MULTIPLY', f, m.ramp(m.noise(1.6, 4, .6), [(.3, .55), (.6, 1.)])); l.new(m.math('MINIMUM', m.math('MULTIPLY', f, al * 1.6), 1.), mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], next(x for x in n if x.type == 'OUTPUT_MATERIAL').inputs[0]); M[f'flame{i}'] = m.mat
    for s in (-1, 1):
        plume(BK @ T(s * .92, 1.05, -.85) @ Matrix.LocRotScale(None, Euler((FLY['bell'], s * -.50, 0)), None) @ T(0, 0, -1.0), .88, 12.)
        for x in (-.42, .42): plume(J['shin', s] @ Matrix.Diagonal((1.08, 1.08, 1.10, 1)) @ T(x, 1.18, -2.45) @ Rx(24) @ T(0, 0, -.5), .50, 9.)
def decals(J):
    B = J['torso']; m = onto(B, (1.45, -5, 3.42), (0, 1, 0)); m and put(m, star(.27)); decal(B, (-1.35, -5, 3.45), (0, 1, 0), 'RS-18', .30, 'ink'); decal(B, (-1.35, -5, 3.18), (0, 1, 0), 'NEST PATROL', .12, 'ink')
    for s in (-1, 1):
        P = J['pauld', s]; decal(P, (2.6, -.05, .18), (-1, 0, 0), '18', .85, 'green'); decal(P, (2.6, 0, -.42), (-1, 0, 0), 'PARK RANGER', .15, 'ink'); decal(P, (.95, -1.9, .82), (0, 1, 0), 'LOGGERHEAD', .15, 'white')
        S = J['shin', s]; decal(S, (6, .85, -2.0), (-1, 0, 0), 'NO STEP', .16, 'white'); decal(S, (.75, -5, -2.0), (0, 1, 0), 'CAUTION\nHATCHLINGS\nUNDERFOOT', .10, 'red'); m = onto(S, (.62, -5, -3.35), (0, 1, 0)); m and put(m, chevrons(.4, .14, 5))
        decal(J['fsk', s], (.0, -4, -1.45), (0, 1, 0), 'LIGHTS OUT\nFOR TURTLES', .13, 'white'); decal(J['foot', s], (.0, -1.2, 4), (0, 0, -1), '18', .4, 'white', up=(0, 1, 0))
        m = onto(J['farm', s], (5, 0, -1.2), (-1, 0, 0)); m and put(m, chevrons(.6, .16, 6)) if s < 0 else None
    decal(J['ssk', -1], (0, -4, -1.6), (0, 1, 0), 'DANGER\nROCKET BLAST', .16, 'yellow'); S = J['shield']; m = onto(S, (0, -5, -.55), (0, 1, 0)); m and put(m, star(.55, 'bone', .05)); decal(S, (1.4, -5, 1.05), (0, 1, 0), 'RS-18', .32, 'white'); decal(J['flip', 1], (2.6, -4, .75), (0, 1, 0), 'RESCUE', .3, 'ink'); decal(J['flip', -1], (2.6, -4, .75), (0, 1, 0), 'RESCUE', .3, 'ink')
    TXT = ['CAUTION', 'NO STEP', 'LIFT HERE', 'RS-18/04', 'HYD PRESS', 'INSPECT', 'RESCUE >', 'GND', 'HOT SURFACE', 'FUEL', 'LOCK', 'UNIT 18']
    boxes = [(k, J[k, s], s) for k in ('shin', 'thigh', 'farm', 'uarm', 'pauld') for s in (-1, 1)] + [('torso', J['torso'], 1)]
    for k, m, s in boxes:
        z0, z1 = {'shin': (-3.4, -1.), 'thigh': (-2.8, -.8), 'farm': (-2.2, -.6), 'uarm': (-1.7, -.8), 'pauld': (-.7, .9), 'torso': (2.1, 4.)}[k]
        for i in range(8 if k != 'uarm' else 4):
            a = R.uniform(-1.3, 1.3) if s > 0 else R.uniform(-1.3, 1.3); d = V((math.sin(a), -math.cos(a), 0)); z = R.uniform(z0, z1); c = V((1.0 if k == 'pauld' else 0, 0, z)); w = onto(m, c + d * 1.9, -d)
            if w: put(w @ T(0, 0, 0), text(R.choice(TXT), .09, R.choice(['white', 'ink', 'red']) if k in ('uarm', 'shin') else R.choice(['white', 'ink'])))
def rescale(f):
    """Bevel and AO radii are in world units: keep the wear looking the same when the model is shrunk."""
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.type == 'BEVEL': n.inputs['Radius'].default_value *= f
            elif n.type == 'AMBIENT_OCCLUSION': n.inputs['Distance'].default_value *= f
            elif n.type == 'BUMP': n.inputs['Distance'].default_value *= f

# ------------------------------------------------------------------ scenes
def studio(view, draft, w=800, h=900, ang=None, tgt=(-.6, 0, 10.6), dist=62, fov=24.5, out=None, up=2.):
    clear_cameras_lights(); sky('studio_small_09', .35, seen=(.012, .014, .017)); a = math.radians({'front': 0, 'side': 90, 'back': 180}.get(view, ang or 0)); d = V((math.sin(a), -math.cos(a), 0)); r = V((-d.y, d.x, 0)); t = V(tgt); camera(t + d * dist + V((0, 0, up)), t, fov)
    bpy.ops.mesh.primitive_plane_add(size=300); f = bpy.context.object; f.data.materials.append(Mat('floor', (.012, .013, .016), .5).mat)
    light('AREA', t + d * 22 - r * 20 + V((0, 0, 20)), 14000, (1, .93, .84), 9, t); light('AREA', t + d * 16 + r * 26 + V((0, 0, 4)), 3500, (.6, .75, 1), 14, t); light('AREA', t - d * 24 + r * 14 + V((0, 0, 20)), 16000, (1, .72, .5), 6, t); light('AREA', t - d * 22 - r * 18 + V((0, 0, 9)), 9000, (.55, .8, 1), 6, t)
    s = .5 if draft and not out else 1; render(out or f'{OUT}/{view}.png', int(w * s), int(h * s), 24 if draft else 64); bpy.data.objects.remove(f)
def hazed(m, col, D, k=1.):
    """Blends a material into the air with distance from the camera."""
    n, l = m.node_tree.nodes, m.node_tree.links; o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); src = o.inputs[0].links[0].from_socket; c = n.new('ShaderNodeCameraData'); q = n.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = -D; l.new(c.outputs['View Distance'], q.inputs[0]); e = n.new('ShaderNodeMath'); e.operation = 'EXPONENT'; l.new(q.outputs[0], e.inputs[0]); s = n.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[0].default_value = 1; l.new(e.outputs[0], s.inputs[1]); em = n.new('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = k; x = n.new('ShaderNodeMixShader'); l.new(s.outputs[0], x.inputs[0]); l.new(src, x.inputs[1]); l.new(em.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
def grid(xs, ys, f, mat, attrs=None, name='grid'):
    X, Y = np.meshgrid(xs, ys); P = np.c_[X.ravel(), Y.ravel(), np.zeros(X.size)]; P[:, 2] = f(P); nx, ny = len(xs), len(ys); i = np.arange((ny - 1) * (nx - 1)); a = i // (nx - 1) * nx + i % (nx - 1); F = np.c_[a, a + 1, a + nx + 1, a + nx]; me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for k, g in (attrs or {}).items(): A = me.attributes.new(k, 'FLOAT', 'POINT'); A.data.foreach_set('value', g(P).astype(np.float32))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def person(loc, yaw, kind):
    """Onlooker seen from behind against the light: coat with folds, hat, hood or hair, boots. Faces -y, feet at z = 0."""
    h = {'ranger': 1.84, 'long': 1.70, 'hood': 1.78, 'child': 1.18}[kind]; k = h / 1.8
    def f(P):
        P = P / k; x, y, z = P.T; ang = np.arctan2(y, x); fold = .016 * np.sin(ang * 7 + 3 * noise(P, 2.2, 1) * 2) * smooth(1.25, .75, z) + .016 * fbm(P, 5., 3)
        hem = {'ranger': .80, 'long': .50, 'hood': .74, 'child': .62}[kind]; w0 = {'ranger': .245, 'long': .30, 'hood': .25, 'child': .30}[kind]; t = np.clip((1.45 - z) / (1.45 - hem), 0, 1)
        # jacket: shoulders, waist, flared hem blown to one side
        cx = .10 * t ** 2 * (1.6 if kind == 'long' else .5); rx = np.interp(t, [0, .10, .5, 1], [.10, .215, .185, w0]); ry = np.interp(t, [0, .12, .5, 1], [.085, .125, .135, w0 * .72]); q = np.hypot((x - cx) / rx, y / ry); coat = smax((q - 1) * ry * .8, np.maximum(z - 1.47, hem + .05 * noise(P, 3.) - z), .04) + fold
        st = {'ranger': (.15, .02, -.05, -.10), 'long': (.07, .10, .06, -.12), 'hood': (.13, -.10, -.10, .16), 'child': (.09, .05, -.08, .0)}[kind]
        L = [union([cap(P, (-.09, 0, .90), (-st[0], st[1] - .04, .48), .10, .078), cap(P, (-st[0], st[1] - .04, .48), (-st[0] - .02, st[1], .06), .080, .068), cap(P, (.09, 0, .90), (st[0], st[2] - .03, .48), .10, .078), cap(P, (st[0], st[2] - .03, .48), (st[0] + .02, st[3], .06), .080, .068)], .03) + fold * .6]
        A = {'ranger': (((-.21, 0, 1.38), (-.34, .03, 1.12), (-.22, -.10, .95)), ((.21, 0, 1.38), (.36, -.10, 1.22), (.17, -.20, 1.56))), 'long': (((-.20, 0, 1.36), (-.33, -.03, 1.13), (-.30, -.20, .95)), ((.20, 0, 1.36), (.29, -.12, 1.15), (.10, -.24, 1.30))), 'hood': (((-.20, 0, 1.37), (-.35, .06, 1.14), (-.20, .0, .93)), ((.20, 0, 1.37), (.35, .06, 1.14), (.21, .0, .93))), 'child': (((-.19, 0, 1.34), (-.32, -.02, 1.18), (-.42, -.02, 1.36)), ((.19, 0, 1.34), (.28, .0, 1.12), (.27, -.05, .92)))}[kind]
        ar = [union([cap(P, a, b, .072, .060), cap(P, b, c, .060, .046), sph(P, c, .044)], .03) + fold for a, b, c in A]; head = [cap(P, (0, .0, 1.42), (0, -.02, 1.58), .062), ell(P, (0, -.025, 1.67), (.084, .102, .12))]; d = smin(union(ar, .02), union([coat] + L, .03), .035)
        if kind == 'hood': head.append(ell(P, (0, .01, 1.655), (.128, .145, .165)) + .01 * noise(P, 9.)); head.append(ell(P, (0, .05, 1.46), (.17, .13, .09))); head.append(box(P, (0, .20, 1.17), (.13, .075, .20), .06))
        elif kind == 'ranger': return np.minimum(union([d] + head + [ell(P, (0, .01, 1.46), (.13, .11, .06))], .05), np.minimum(ell(P, (0, -.02, 1.735 ), (.235, .245, .020)) + .012 * np.sin(ang * 2), union([ell(P, (0, -.02, 1.79), (.098, .115, .10)), cap(P, (0, -.06, 1.85), (0, -.02, 1.86), .035)], .05)))
        elif kind == 'long': hr = [ell(P, (0, .0, 1.69), (.108, .125, .135))] + [cap(P, (.02 * i, .06, 1.66), (.13 + .055 * i, .15, 1.40 - .035 * i + .05 * (i % 2)), .060, .014) for i in range(-2, 5)]; head.append(union(hr, .05) + .010 * noise(P * np.array((1, 1, .3)), 26.))
        else: head += [ell(P, (0, -.0, 1.70), (.13, .135, .13)), sph(P, (0, .0, 1.85), .045), cap(P, (-.13, .10, 1.50), (.13, .10, 1.50), .06)]
        return union([d] + head, .045)
    g = lambda P: f(P) * k; c = {'ranger': (.040, .038, .028), 'long': (.030, .028, .034), 'hood': (.026, .034, .040), 'child': (.085, .040, .022)}[kind]; pm = Mat('cloth', c, .92); xyz = pm.node('SeparateXYZ'); pm.l.new(pm.coord(), xyz.inputs[0]); top = pm.ramp(pm.math('DIVIDE', xyz.outputs[2], 2 * k), [(0., (.012, .011, .011)), (.30, (.016, .017, .021)), (.40, c), (.84, c)]); pm.link(top, 'Base Color'); pm.bump(pm.noise(30, 5, .7), .35, .01)
    return place(sculpt(g, (-.75 * k, -.6 * k, -.02), (.75 * k, .6 * k, 2.02 * k), 230, 'person', pm.mat), loc, (0, 0, yaw))
def palm(loc, h, lean, seed):
    q = random.Random(seed); top = V(loc) + V((lean, 0, h)); o = [cable([loc, V(loc) + V((lean * .2, 0, h * .4)), V(loc) + V((lean * .6, 0, h * .75)), top], .17, M['bark'], 20)]; bm = bmesh.new()
    for i in range(17):
        a = i * 2.4 + q.random(); L = q.uniform(2.6, 3.6); up = q.uniform(-.2, .8); d = V((math.cos(a), math.sin(a), 0)); sd = V((-d.y, d.x, 0)); prev = None
        for k in range(15): u = k / 14; c = top + d * L * u * (1 - .12 * u) + V((0, 0, up * u * 1.6 - 2.6 * u * u)); w = .75 * math.sin(math.pi * min(1, .12 + u * .88)) ; [bm.faces.new([bm.verts.new(p) for p in (c, c + d * .16, c + sd * s * w + d * .35 - V((0, 0, .35 * w)), )]) for s in (-1, 1)] if k else None
    o.append(_done(bm, 'fronds', 'frond')); return o
def tower(loc, yaw):
    o = []; W = Mat('wood', (.22, .20, .17), .7).mat; b = lambda *a, **k: o.append(block(*a, mat=W, bevel=.01, **k))
    for x in (-1.2, 1.2):
        for y in (-1.2, 1.2): b((.16, .16, 2.4), (x, y, 1.2))
    b((3.2, 3.6, .14), (0, -.3, 2.4)); b((2.3, 2.1, 2.0), (0, .3, 3.45)); b((3.2, 3.4, .12), (0, .1, 4.6), (.12, 0, 0)); o.append(block((1.7, .05, .8), (0, -.76, 3.7), mat=M['black'], bevel=0))
    for x in (-1.5, 1.5): b((.07, 1.2, .07), (x, -1.45, 3.3)); b((.07, .07, .9), (x, -2.0, 2.9))
    b((3.0, .07, .07), (0, -2.02, 3.3)); o.append(block((1.1, 3.4, .1), (0, -3.6, 1.2), (.72, 0, 0), W, .01)); o.append(rod((1.1, 1.1, 4.5), (1.1, 1.1, 6.8), .04, mat=W)); o.append(block((1.1, .03, .6), (1.68, 1.1, 6.4), (0, .1, 0), M['flag'], 0)); [place(x, loc, (0, 0, yaw)) for x in o]; return o
FEET = [(2.55, -3.1), (-3.1, .5)]; WL = .34
PEOPLE = [(7.0, -7.4, .12, 'ranger'), (7.72, -7.15, .30, 'long'), (6.42, -7.75, -.10, 'child'), (-4.9, -6.6, -.45, 'hood')]
def wade(P): return np.min([np.hypot(P[:, 0] - a, P[:, 1] - b) for a, b, _, _ in PEOPLE], 0)   # distance to the nearest person's legs
def shore(P): x, y = P[:, 0], P[:, 1]; return -.030 * (y + 1.) + .9 * smooth(13, 34, x - .25 * y) * smooth(-40, 10, y) * 1.6 + .10 * fbm(np.c_[x, y, 0 * x], .12, 3) + .02 * fbm(np.c_[x, y, 0*x], 1.4, 3) - .8 * smooth(4, 30, y) * (1 - smooth(16, 36, x - .25 * y))
def breaker(P): x, y = P[:, 0], P[:, 1]; c = 15 + 2.2 * noise(np.c_[x, 0*x, 0*x], .07, 3) - .08 * x; c2 = 38 + 5 * noise(np.c_[x, 0*x, 0*x], .04, 5); return y - c, y - c2
def ripple(P): return np.min([np.hypot(P[:, 0] - a, P[:, 1] - b) for a, b in FEET], 0)
def sea_h(P):
    x, y = P[:, 0], P[:, 1]; Q = np.c_[x, y * 1.7, 0*x]; dp = smooth(-14, 14, y); d, d2 = breaker(P); w = .35 + .65 * smooth(-.35, .1, noise(np.c_[x, 0*x, 0*x], .06, 9)); r = ripple(P)
    h = WL + dp * (.30 * fbm(Q, .10, 3) + .16 * ridged(Q, .33, 4)) - .05 * dp + .05 * fbm(Q, 1.1, 4) * (.3 + .7 * dp) + w * 1.25 * np.where(d < 0, np.exp(-(d / .85) ** 2), np.exp(-(d / 3.) ** 2)) + .9 * np.where(d2 < 0, np.exp(-(d2 / 1.2) ** 2), np.exp(-(d2 / 5) ** 2)); return h + .10 * np.sin(r * 2.6) * np.exp(-r / 5) + .28 * np.exp(-((r - 1.9) / .5) ** 2) * (1 + noise(P, 1.2, 4)) + .022 * np.sin(wade(P) * 11) * np.exp(-wade(P) / .9)
def foam_a(P):
    x, y = P[:, 0], P[:, 1]; n = fbm(np.c_[x, y, 0*x], .55, 5); d1, d2c, _ = cells(np.c_[x + n, y * 1.3 + n, 0*x], .9); lace = 1 - smooth(.0, .22, d2c - d1); d, d2 = breaker(P); r = ripple(P); dep = sea_h(P) - shore(P); w = smooth(-.35, .1, noise(np.c_[x, 0*x, 0*x], .06, 9))
    a = w * (np.exp(-((d + .5) / .9) ** 2) * 1.5 + .9 * smooth(-9, -.5, d) * (d < 0)) + 1.1 * np.exp(-(d2 / 2.0) ** 2) + 1.6 * np.exp(-((r - 1.7) / 1.0) ** 2) + .75 * np.exp(-r / 4.5) + 1.3 * np.exp(-(dep / .10) ** 2) + .35 * np.exp(-((dep - .28) / .08) ** 2); a = a + 1.5 * np.exp(-((wade(P) - .27) / .17) ** 2) + .55 * np.exp(-((wade(P) - .85) / .13) ** 2); return np.clip(a * (.35 + .75 * lace) + .5 * n * (a > .15) - .12, 0, 1)
def hero_scene(g):
    HC = (.95, .60, .42); M['bark'] = Mat('bark', (.10, .07, .05), .9).mat; M['frond'] = Mat('frond', (.035, .06, .025), .55).mat; M['flag'] = Mat('flag', (.7, .10, .05), .7).mat
    az = math.radians(107.5); w = sky('belfast_sunset_puresky', .15, math.radians(-37.7) - az, (1.0, .74, .60)); sd = V((math.cos(az), math.sin(az), .075)); light('SUN', sd * 100, 8., (1, .46, .20), .012); light('SUN', V((.80, .62, .42)) * 100, 14., (1, .50, .24), .02); light('SUN', V((-.72, .66, .50)) * 100, 11., (1, .47, .25), .02)   # warm rims from behind, both sides and above
    light('AREA', (-14, -34, 24), 7000, (.34, .54, 1.), 15, (0, 0, 9)); light('AREA', (26, -20, 8), 1600, (.42, .60, 1.), 12, (0, 0, 11)); N = g.matrix_world; light('POINT', (-9.2, -3.2, 21.5), 2200, (1, .25, .10), 1.2)
    # sand
    m = Mat('sand', (.3, .22, .15), .8); wet = m.attr('wet'); t = m.tex('coast_sand_rocks_02', 'diff', .22); fine = m.noise(9, 8, .7); m.link(m.mix(wet, m.mix(.65, t, (.36, .25, .17)), (.055, .040, .030)), 'Base Color'); m.link(m.ramp(wet, [(.0, .85), (.6, .30), (1., .10)]), 'Roughness'); m.bump(m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', 1., wet), m.math('ADD', fine, m.math('MULTIPLY', m.noise(1.3, 5, .6), 1.6))), m.math('MULTIPLY', fine, .08)), .6, .06)
    xs = np.linspace(-45, 60, 420); ys = np.linspace(-42, 60, 420); grid(xs, ys, shore, m.mat, {'wet': lambda P: 1 - smooth(.10, .62, shore(P) - WL + .10 * noise(P, .4, 2))}, 'sand')
    # sea
    q = Mat('sea', (.018, .050, .052), .05, 0., IOR=1.33); fo = q.attr('foam'); fn = q.noise(5, 8, .7); q.link(q.mix(fo, (.014, .040, .044), (.80, .76, .72)), 'Base Color'); q.link(q.ramp(fo, [(0., .045), (.35, .5), (1., .85)]), 'Roughness'); q.bump(q.math('ADD', q.math('ADD', q.math('MULTIPLY', q.noise(1.1, 6, .55, 1.), .7), q.math('MULTIPLY', q.noise(4.5, 5, .6, .4), .2)), q.math('MULTIPLY', q.math('MULTIPLY', fo, fn), 1.4)), .55, .16)
    xs = np.r_[np.linspace(-2000, -62, 60), np.linspace(-60, 70, 900), np.linspace(72, 2000, 60)]; ys = np.r_[np.linspace(-32, 32, 760), np.geomspace(32.2, 3500, 260)]; grid(xs, ys, sea_h, q.mat, {'foam': foam_a}, 'sea')
    # far headland, palms, tower, people, gulls
    hl = Mat('land', (.03, .032, .028), .9).mat; grid(np.linspace(-190, 420, 200), np.linspace(330, 620, 60), lambda P: -4 + 46 * smooth(-160, 120, P[:, 0]) * np.sin(np.clip((P[:, 1] - 330) / 290, 0, 1) * math.pi) * (.8 + .7 * fbm(P, .012, 5)), hl)
    LX, LY = -62, 440; lz = 14.; o_ = [rod((LX, LY, lz - 24), (LX, LY, lz + 17), 3.0, 2.0, hl), rod((LX, LY, lz + 17), (LX, LY, lz + 18), 3.2, 3.2, hl), rod((LX, LY, lz + 18), (LX, LY, lz + 21), 1.6, 1.6, M['amber']), rod((LX, LY, lz + 21), (LX, LY, lz + 24), 2., .2, hl)]
    bt = [place(hull([(-6, 0, 2.2), (-5.5, -1.8, 1.7), (-5.5, 1.8, 1.7), (5, -1.6, 1.9), (5, 1.6, 1.9), (7.5, 0, 2.8), (-5, 0, -.8), (5, 0, -.8)], hl, .05)), block((3.2, 2.2, 2.2), (-1.5, 0, 2.9), mat=hl), block((3.8, 2.6, .2), (-1.4, 0, 4.1), mat=hl), rod((.6, 0, 2), (.6, 0, 9.5), .09, .05, hl), rod((-4.5, 0, 2), (-4.5, 0, 7), .07, .05, hl), rod((.6, 0, 8), (6.5, 0, 3), .04, .04, hl), rod((.7, -1.2, 3.3), (.7, 1.2, 3.3), .25, .25, M['amber'])]; [place(q, (-41, 80, WL - .3), (.03, -.02, -.45)) for q in bt]
    for i, (x, y, h, l) in enumerate(((21, 12, 10.5, -1.6), (24, 17, 12.5, 1.2), (28, 11, 9, 1.5), (31, 24, 13, -1), (36, 20, 11, 2.), (19, 26, 11, -1.2))): palm((x, y, float(shore(np.array([[x, y, 0.]]))[0]) - .2), h, l, i)
    tower((15.2, 4.5, float(shore(np.array([[15.2, 4.5, 0.]]))[0])), .45); gz = lambda x, y: float(shore(np.array([[x, y, 0.]]))[0])
    for x, y, yaw, kd in PEOPLE: person((x, y, gz(x, y)), yaw + math.pi, kd)
    q2 = random.Random(3)
    for c, yw, bk, fl in (((-10.5, 34, 27.5), .5, .35, .30), ((-7.6, 38, 29.2), .7, .15, -.05), ((11.5, 46, 25.), -.6, -.3, .42)):   # three gulls, wings with a wrist and a tapered hand
        bm = bmesh.new()
        for sd in (-1, 1):
            W = [(0, -.10, .13, .05), (.30, -.17, .12, .05 + fl * .32), (.62, -.10, .13, .05 + fl * .40), (1.0, .10, .13, fl * .30)]; r = [(bm.verts.new((sd * a, b, z)), bm.verts.new((sd * a * .97, max(d_, b + .01) , z))) for a, b, d_, z in W]
            for a, b in zip(r, r[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
        ws = _done(bm, 'gull', 'dark'); bd = ball(.5, M['dark'], scale=(.13, .62, .13), seg=16); bd.location.z += .03
        for o in (ws, bd): place(o, c, (0, bk, yw), .8)
    # spray: droplets thrown up round the feet and off the breaker, plus soft mist cards
    rs = np.random.default_rng(4); D, VV = [], []
    for (fx, fy) in FEET:
        n = 9000; a = rs.uniform(0, 2 * math.pi, n); jet = .55 + .9 * np.maximum(0, np.sin(a * 4 + 1 + 1.5 * np.sin(a * 2))) ** 2; v = np.minimum(rs.gamma(2.6, 1., n), 6.5) * 1.05 * jet; el = rs.normal(1.12, .16, n); t = rs.uniform(.02, 1., n) ** 1.3 * 2 * v * np.sin(el) / 9.8; vh, vz = v * np.cos(el), v * np.sin(el); ca, sa = np.cos(a), np.sin(a)
        D.append(np.c_[fx + ca * (1.35 + vh * t), fy + sa * (1.75 + vh * t), WL + .1 + np.maximum(0, vz * t - 4.9 * t * t)]); VV.append(np.c_[ca * vh, sa * vh, vz - 9.8 * t])
    n = 5000; x = rs.uniform(-40, 40, n); y0 = 15 + 2.2 * noise(np.c_[x, 0*x, 0*x], .07, 3) - .08 * x; D.append(np.c_[x, y0 + rs.normal(0, .6, n), WL + 1. + rs.gamma(1.4, .30, n)]); VV.append(np.c_[rs.normal(0, 1, n), rs.normal(-2, 1, n), rs.normal(1, 1.5, n)]); D, VV = np.vstack(D), np.vstack(VV); rad = np.minimum(rs.gamma(1.6, .0036, len(D)) + .0025, .020)
    tb = bmesh.new(); bmesh.ops.create_icosphere(tb, subdivisions=1, radius=1); tb.verts.ensure_lookup_table(); ico = np.array([v.co[:] for v in tb.verts]); fc = np.array([[v.index for v in q.verts] for q in tb.faces]); tb.free(); sp = np.linalg.norm(VV, axis=1); u = VV / np.maximum(sp, 1e-3)[:, None]; st = 1 + rs.uniform(.6, 1.5, len(D)) * sp * .010 / rad   # 1/50 s of motion blur, drawn as length
    vv = D[:, None] + rad[:, None, None] * (ico[None] + u[:, None] * ((ico @ u.T).T * (np.minimum(st, 9) - 1)[:, None])[..., None]); vv = vv.reshape(-1, 3); ff = (fc[None] + len(ico) * np.arange(len(D))[:, None, None]).reshape(-1, 3); me = bpy.data.meshes.new('spray'); me.from_pydata(vv.tolist(), [], ff.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(ff), bool)); dm = Mat('drop', (.9, .86, .82), .25); dm.link(.55, 'Alpha') if False else dm.p['Alpha'].__setattr__('default_value', .6); me.materials.append(dm.mat); bpy.context.collection.objects.link(bpy.data.objects.new('spray', me))
    mi = Mat('mist'); n_, l_ = mi.n, mi.l; al = mi.node('TexCoord'); gr = mi.node('TexGradient', gradient_type='SPHERICAL'); mp = mi.node('Mapping'); l_.new(al.outputs['Object'], mp.inputs[0]); l_.new(mp.outputs[0], gr.inputs[0]); oi = mi.node('ObjectInfo'); vm = mi.node('VectorMath', operation='ADD'); l_.new(al.outputs['Object'], vm.inputs[0]); l_.new(oi.outputs['Location'], vm.inputs[1]); ns = mi.noise(1.8, 8, .62, vec=vm.outputs[0]); f = mi.math('MULTIPLY', mi.ramp(gr.outputs[1], [(0., 0.), (.75, 1.)]), mi.ramp(ns, [(.38, 0.), (.72, 1.)])); mi.link((1., .80, .66, 1) if False else mi.math('MULTIPLY', f, .62), 'Alpha'); mi.p['Base Color'].default_value = (.95, .84, .76, 1); mi.p['Roughness'].default_value = 1; mi.p['Emission Color'].default_value = (1., .66, .46, 1); mi.p['Emission Strength'].default_value = .16
    cam = V(CAM); av = Mat('aura'); tc = av.node('TexCoord'); gr = av.node('TexGradient', gradient_type='QUADRATIC_SPHERE'); av.l.new(tc.outputs['Object'], gr.inputs[0]); av.link(av.math('MULTIPLY', av.math('POWER', gr.outputs[1], 1.3), .46), 'Alpha'); av.p['Base Color'].default_value = (0, 0, 0, 1); av.glow((1., .16, .06), 1.6)
    bl = [o for o in ALL if o.name.startswith('sheet')][0]; c = sum((bl.matrix_world @ v.co for v in bl.data.vertices), V((0, 0, 0))) / len(bl.data.vertices); bpy.ops.mesh.primitive_plane_add(size=2); q0 = bpy.context.object; q0.data.materials.append(av.mat); d = (c - cam).normalized(); q0.location = c + d * 1.5; q0.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler(); q0.scale = (6, 6, 1); q0.visible_shadow = False
    def card(p, s, sz=.6): bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; o.data.materials.append(mi.mat); o.location = p; o.rotation_euler = (cam - V(p)).to_track_quat('Z', 'Y').to_euler(); o.scale = (s, s * sz, 1); o.visible_shadow = False
    for (fx, fy) in FEET:
        for i in range(7): a = i * .5 - .1; card((fx + math.cos(a) * 2.6, fy + abs(math.sin(a)) * 2.8 + 1.2, WL + q2.uniform(.2, 1.0)), q2.uniform(1.2, 2.2), .6)
        for i in range(6): a = -.35 - i * .48; card((fx + math.cos(a) * 1.9, fy + math.sin(a) * 2.7 - .6, WL + q2.uniform(.25, .7)), q2.uniform(.8, 1.5), .62)   # low mist in front of the foot
    for i in range(26): x = -34 + i * 2.8; card((x, 14.4 - .08 * x + q2.uniform(-1, 1), WL + 1.4), q2.uniform(2.2, 4.4), .5)
    for i in range(12): card((-40 + i * 8, 34 + q2.uniform(-4, 6), WL + 2.), q2.uniform(6, 10), .32)
    for mt in bpy.data.materials:
        if mt.name.split('.')[0] in ('beam', 'halo', 'sheet', 'mist', 'aura', 'eye', 'fog') or not mt.node_tree: continue
        far = mt.name.split('.')[0] in ('sea', 'land', 'sand', 'frond', 'bark', 'wood'); hazed(mt, HC if far else (.62, .46, .42), 420 if far else 520, .62 if far else .4)
CAM = (10.5, -33.0, 2.5)
def grade(path, bloom=.55, seed=1):
    """Lens bloom, slight vignette and grain."""
    from PIL import Image, ImageFilter
    im = Image.open(path).convert('RGB'); a = np.asarray(im, np.float32) / 255; k = im.width / 1200; hi = np.clip(a - .72, 0, 1) * 2.2; I = Image.fromarray((np.clip(hi, 0, 1) * 255).astype('u1')); b = sum(np.asarray(I.filter(ImageFilter.GaussianBlur(r * k)), np.float32) / 255 * w for r, w in ((6, .35), (24, .35), (90, .45))); a = 1 - (1 - a) * (1 - np.clip(b * bloom, 0, 1)); h, w, _ = a.shape; y, x = np.mgrid[0:h, 0:w]; v = 1 - .34 * np.clip(((x / w - .5) ** 2 + (y / h - .5) ** 2) * 2, 0, 1) ** 1.2; a = a * v[..., None]; a = a + .10 * np.sin((a - .5) * 2 * math.pi) * .8; g_ = a.mean(2, keepdims=True); a = g_ + (a - g_) * 1.10; a = a + np.random.default_rng(seed).normal(0, .008, (h, w, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(path)
def hero(g, draft, crop=None, f=None, samples=None, out=None):
    clear_cameras_lights(); hero_scene(g); camera(CAM, (-.2, 0, 10.7), 41.5); f = f or (.6 if draft else 1); p = out or (f'{OUT}/wip/hero_draft.png' if draft else f'{OUT}/hero.png'); rd = bpy.context.scene.render
    if crop: rd.use_border = rd.use_crop_to_border = True; rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = crop[0] / 1200, crop[2] / 1200, 1 - crop[3] / 1500, 1 - crop[1] / 1500
    render(p, int(1200 * f), int(1500 * f), samples or (24 if draft else 64))
    if not crop: grade(p)
FLY = dict(k=5.5 / 19., at=(-5.2, .67, .84), yaw=-.36, ax=(-.72, .10, .47), slide=2.9, bell=.12)
def contrast_shot(g, draft, w=1200, samples=None, out=None):
    k = FLY['k']
    def tint(n, c, e, a=None):
        for x in M[n].node_tree.nodes:
            if x.type == 'EMISSION': x.inputs[0].default_value = (*c, 1); x.inputs[1].default_value = e
            elif x.type == 'BSDF_PRINCIPLED': x.inputs['Emission Color'].default_value = (*c, 1); x.inputs['Emission Strength'].default_value = e
            elif x.type == 'MIX_SHADER' and a: x.inputs[0].default_value = a
    def place_in():
        bpy.context.scene.cycles.transparent_max_bounces = 48; rescale(k); tint('beam', (1., .62, .45), 3.2); tint('halo', (1., .05, .02), 1.7); tint('sheet', (1., .07, .03), 1.3, .72); g.scale = (k,) * 3; g.location = three(*FLY['at']); g.rotation_euler = (0, 0, -math.pi / 2 + FLY['yaw']); light('AREA', three(-14, 4, -5), 260, (.7, .85, 1), 4, three(-5, 2.5, 0))
        sky('kloofendal_overcast_puresky', .35); light('SUN', three(-26, 38, 20), 4.6, (1, .93, .8), .05); blown_sand(g); bpy.ops.mesh.primitive_plane_add(size=60, location=three(-6, .1, 0)); b = bpy.context.object; b.visible_camera = False; b.data.materials.append(Mat('bounce', (.80, .66, .42), .9).mat)   # a wide sun: the shadow of a flying thing has soft edges
    f = .55 if draft else 1; contrast('mecha', out or (f'{OUT}/wip/contrast_draft.png' if draft else f'{OUT}/contrast.png'), place_in, int(w * f), int(w * .75 * f), samples or (24 if draft else 64), light_match=False, catcher=False)
def blown_sand(g):
    """Ring of dust and grains pushed out by the rocket wash."""
    bpy.context.view_layer.update(); rs = np.random.default_rng(2); q2 = random.Random(5); mi = Mat('dust', (.84, .62, .34), 1.); tc = mi.node('TexCoord'); gr = mi.node('TexGradient', gradient_type='SPHERICAL'); mi.l.new(tc.outputs['Object'], gr.inputs[0]); oi = mi.node('ObjectInfo'); vm = mi.node('VectorMath', operation='ADD'); mi.l.new(tc.outputs['Object'], vm.inputs[0]); mi.l.new(oi.outputs['Location'], vm.inputs[1])
    mi.link(mi.math('MULTIPLY', mi.math('MULTIPLY', mi.ramp(gr.outputs[1], [(0., 0.), (.8, 1.)]), mi.ramp(mi.noise(2.2, 7, .62, vec=vm.outputs[0]), [(.36, 0.), (.70, 1.)])), .55), 'Alpha'); mi.glow((.90, .66, .36), .30); c = g.matrix_world @ V((0, 4.5, 0)); gd = DUST['z']
    for i in range(24):
        a = i * 2.399; r = q2.uniform(.5, 1.9); s = q2.uniform(.35, .75); bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; o.data.materials.append(mi.mat); p = V((c.x + math.cos(a) * r, c.y + math.sin(a) * r, gd + s * .33)); o.location = p; d = V((-1, 0, .12)); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = (s, s * .45, 1); o.visible_shadow = False
    sm = Mat('shade', (.10, .055, .025), 1.); tc = sm.node('TexCoord'); gr = sm.node('TexGradient', gradient_type='SPHERICAL'); vm = sm.node('VectorMath', operation='ADD'); sm.l.new(tc.outputs['Object'], vm.inputs[0]); sm.link(sm.math('MULTIPLY', sm.ramp(gr.outputs[1], [(0., 0.), (.62, 1.)]), .80), 'Alpha')
    sm.l.new(tc.outputs['Object'], gr.inputs[0])
    for dx, dy, sx, sy, ro in ((-.1, .25, 1.0, 1.35, 0), (.05, -.75, .55, 1.25, .25), (.0, 1.15, .40, .95, -.2)):   # soft shadow of a body well clear of the sand: trunk, wing side, polearm side
        bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; o.data.materials.append(sm.mat); o.location = (c.x + dx - 1.2, c.y + dy, gd + .005 * dy); o.rotation_euler = (0, .035, ro); o.scale = (sx, sy, 1)
    n = 1500; a = rs.uniform(0, 2 * math.pi, n); r = rs.gamma(5., .30, n); D = np.c_[c.x + np.cos(a) * r, c.y + np.sin(a) * r, gd + rs.gamma(1.4, .10, n) * np.clip(r, .3, 1.6)]; bm = bmesh.new()
    for p, an in zip(D, a): m = Matrix.Translation(V(p)) @ V((math.cos(an), math.sin(an), .35)).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, q2.uniform(1.5, 6), 1)); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=q2.uniform(.003, .009), matrix=m)
    me = bpy.data.meshes.new('grains'); bm.to_mesh(me); bm.free(); me.materials.append(Mat('grain', (.52, .37, .20), .9).mat); o = bpy.data.objects.new('grains', me); bpy.context.collection.objects.link(o); o.visible_shadow = False
DUST = dict(z=.12)
if __name__ == '__main__':
    a = sys.argv[1:]; draft = '--draft' in a; todo = [x for x in a if not x.startswith('-')]
    reset(); g, J = build(); print('parts', len(ALL))
    for v in todo:
        if v in ('front', 'side', 'back'): studio(v, draft)
        elif v == 'hero': hero(g, draft); reset(); g, J = build()
        elif v == 'contrast': reset(); g, J = build('fly'); contrast_shot(g, draft); reset(); g, J = build()
        elif v.startswith('look'):   # look,angle,x,y,z,fov
            q = [float(x) for x in v.split(',')[1:]]; studio('look', True, 640, 760, q[0], tuple(q[1:4]), 60, q[4], f'{OUT}/wip/{v}.png', q[5] if len(q) > 5 else 2)
