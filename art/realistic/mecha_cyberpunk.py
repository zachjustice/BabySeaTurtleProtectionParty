"""Prototype: street-built cyberpunk exo-mech for the park ranger. python3 mecha_cyberpunk.py hero front side back contrast [--draft]"""
import sys, random
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = '/work/out/mecha_cyberpunk'; TMP = OUT + '/tmp'; os.makedirs(TMP, exist_ok=True)
R = random.Random(7); pi = math.pi; V = Vector
KHAKI, GREEN, CORAL, GUN = (.27, .21, .125), (.034, .070, .042), (.50, .05, .028), (.032, .034, .037)
CYAN, HOT, AMBER = (.05, .75, 1.), (1., .09, .06), (1., .42, .08)
M = {}

# ------------------------------------------------------------------ materials
def rcoord(m, sc=(1, 1, 1)):
    """Object coordinates in metres, shifted at random per object so that no two panels weather alike."""
    c, i, a, q = m.node('TexCoord'), m.node('ObjectInfo'), m.node('VectorMath', operation='SCALE'), m.node('VectorMath', operation='ADD'); a.inputs[0].default_value = (37, 71, 53); m.l.new(i.outputs['Random'], a.inputs['Scale']); m.l.new(c.outputs['Object'], q.inputs[0]); m.l.new(a.outputs[0], q.inputs[1])
    s = m.node('Mapping'); s.inputs['Scale'].default_value = sc; m.l.new(q.outputs[0], s.inputs[0]); return s.outputs[0]
def wet_paint(name, color, chip=.5, grime=.6, rough=.42):
    """Hand-sprayed paint over plate: chips with a primer halo, scratches, rust runs, oily dirt in the gaps, a wet film with dry patches."""
    m = Mat(name, color, rough); v = rcoord(m); big, mid, fine = m.noise(1.7, 5, .6, vec=v), m.noise(9, 10, .72, vec=v), m.noise(60, 4, .6, vec=v)
    e = m.edge(.03); w = m.math('ADD', m.math('MULTIPLY', e, 3.4), m.math('ADD', m.math('MULTIPLY', mid, .8), m.math('MULTIPLY', big, .25))); t = .83 - .22 * chip
    chipm, halo = m.ramp(w, [(t, 0.), (t + .015, 1.)]), m.ramp(w, [(t - .05, 0.), (t - .02, 1.)])
    c = m.mix(m.ramp(big, [(.32, 0.), (.68, 1.)]), tuple(x * 1.12 for x in color), tuple(x * .55 for x in color)); c = m.mix(m.math('MULTIPLY', m.ramp(mid, [(.4, 0.), (.7, 1.)]), .45), c, tuple(x * .4 + .035 for x in color))
    c = m.mix(m.math('MULTIPLY', halo, .8), c, tuple(x * .35 + .06 for x in color)); steelc = m.mix(m.ramp(fine, [(.4, 0.), (.65, 1.)]), (.23, .22, .21), (.13, .05, .02)); c = m.mix(chipm, c, steelc)
    tv = rcoord(m, (1.25, 1.25, 1.25)); ph = m.tex('metal_plate_02', 'diff', vec=tv); c = m.mix(.8, c, m.mix(1., ph, (7.2, 9.6, 9.6), 'MULTIPLY'), 'MULTIPLY'); rt = m.tex('rusty_metal_02', 'diff', vec=rcoord(m, (1.5, 1.5, 1.1))); sp = m.node('SeparateColor'); m.l.new(rt, sp.inputs[0]); rust = m.math('MULTIPLY', m.ramp(sp.outputs[2], [(.07, 1.), (.2, 0.)]), m.ramp(m.math('ADD', big, m.math('MULTIPLY', e, .7)), [(.51, 0.), (.68, 1.)])); c = m.mix(m.math('MULTIPLY', rust, .55 + .4 * chip), c, m.mix(.72, rt, (.085, .028, .012)))
    scr = m.math('MULTIPLY', m.ramp(m.noise(1., 5, .65, vec=rcoord(m, (130, 130, 5))), [(.66, 0.), (.7, 1.)]), m.ramp(big, [(.45, 0.), (.55, 1.)])); c = m.mix(m.math('MULTIPLY', scr, .5), c, (.3, .28, .25))
    bk = m.node('TexBrick', offset=.37); sx = m.node('SeparateXYZ'); cx = m.node('CombineXYZ'); m.l.new(v, sx.inputs[0]); m.l.new(sx.outputs[0], cx.inputs[0]); m.l.new(sx.outputs[2], cx.inputs[1]); m.l.new(cx.outputs[0], bk.inputs['Vector']); bk.inputs['Scale'].default_value = 1; bk.inputs['Brick Width'].default_value = .43; bk.inputs['Row Height'].default_value = .27; bk.inputs['Mortar Size'].default_value = .0028; bk.inputs['Mortar Smooth'].default_value = .2; seam = bk.outputs['Fac']; c = m.mix(m.math('MULTIPLY', seam, .85), c, (.012, .01, .008))
    runs = m.noise(1., 7, .7, vec=rcoord(m, (16, 16, .7))); rm = m.math('MULTIPLY', m.ramp(runs, [(.5, 0.), (.68, 1.)]), m.ramp(big, [(.38, 0.), (.6, 1.)])); c = m.mix(m.math('MULTIPLY', rm, .75 * grime), c, (.05, .026, .012))
    d = m.math('MULTIPLY', m.ramp(m.ao(.16), [(.35, 1.), (.9, 0.)]), grime); c = m.mix(d, c, (.012, .010, .008)); m.link(c, 'Base Color'); m.link(m.math('MULTIPLY', chipm, .9), 'Metallic')
    r = m.math('ADD', m.math('MULTIPLY', mid, .5), rough - .22); r = m.math('ADD', r, m.math('MULTIPLY', d, .15)); r = m.math('ADD', r, m.math('MULTIPLY', rust, .3)); m.link(r, 'Roughness'); m.p['Coat Roughness'].default_value = .08; m.link(m.math('MULTIPLY', m.ramp(big, [(.4, 0.), (.6, 1.)]), .55), 'Coat Weight')
    h = m.math('ADD', m.math('MULTIPLY', chipm, -1.), m.math('ADD', m.math('MULTIPLY', big, .9), m.math('MULTIPLY', fine, .12))); h = m.math('SUBTRACT', h, m.math('MULTIPLY', seam, 1.5)); h = m.math('ADD', h, m.math('MULTIPLY', rust, .35)); dent = m.bump(m.noise(4.5, 2, .4, vec=v), .3, .03); m.bump(h, .5, .006, prev=dent); return m.mat
def oily(name, color, rough=.38, metal=.9, rust=.4):
    m = Mat(name, color, rough, metal); v = rcoord(m); a, b = m.noise(4, 8, .7, vec=v), m.noise(22, 8, .7, vec=v); c = m.mix(m.math('MULTIPLY', m.ramp(a, [(.5, 0.), (.66, 1.)]), rust), color, (.11, .042, .016)); c = m.mix(m.ramp(m.ao(.12), [(.3, .9), (.85, 0.)]), c, (.01, .008, .007)); m.link(c, 'Base Color')
    m.link(m.math('ADD', m.math('MULTIPLY', b, .55), rough - .25), 'Roughness'); m.link(m.math('SUBTRACT', metal, m.math('MULTIPLY', m.ramp(a, [(.5, 0.), (.66, 1.)]), rust)), 'Metallic'); m.bump(b, .3, .004); return m.mat
def neon(color, k): return glowing(color, k, 'neon')
def materials():
    M.clear(); M.update(khaki=wet_paint('khaki', KHAKI, .62, .75), green=wet_paint('green', GREEN, .7, .6), coral=wet_paint('coral', CORAL, .7, .7), grey=wet_paint('grey', (.10, .11, .115), .55, .6), bone=wet_paint('bone', (.42, .40, .35), .6, .9),
        frame=oily('frame', GUN, .42, .75, .55), steel=oily('steel', (.30, .30, .31), .34, 1., .3), chrome=oily('chrome', (.72, .72, .74), .14, 1., .06), brass=oily('brass', (.55, .33, .10), .32, 1., .25), burnt=oily('burnt', (.24, .15, .12), .4, 1., .5),
        rubber=Mat('rubber', (.012, .012, .013), .5).mat, red=Mat('redc', (.35, .02, .015), .35).mat, yellow=Mat('yelc', (.55, .30, .02), .4).mat, arc=neon((.02, .5, 1.), 3.2), cyan=neon(CYAN, 14), hot=neon(HOT, 14), amber=neon(AMBER, 9), white=neon((.8, .92, 1), 25), flame=neon((.25, .55, 1.), 18))
    m = Mat('lens', (.005, .01, .015), .03, 0., Coat_Weight=1.); M['lens'] = m.mat
    m = Mat('glass', (.93, .97, .96), .05, 0., Transmission_Weight=1., IOR=1.1); n = m.noise(7, 9, .7); m.link(m.ramp(n, [(.55, .0), (.8, .1)]), 'Roughness'); m.bump(m.noise(45, 3), .05, .002); M['glass'] = m.mat; M['case'] = Mat('case', (.80, .50, .16), .22, 1.).mat
    m = Mat('cloth', (.5, .055, .035), .7); n = m.noise(5, 8, .7); m.link(m.mix(m.ramp(n, [(.35, 0.), (.7, 1.)]), (.52, .06, .04), (.13, .02, .015)), 'Base Color'); m.bump(m.noise(180, 2), .3, .002); m.p['Sheen Weight'].default_value = .2; M['cloth'] = m.mat

# ------------------------------------------------------------------ decals drawn here, worn by the shader
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FI = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; FC = '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
def turtle_px(d, cx, cy, s, fill, cutc=None):
    """Top-view sea turtle, head up."""
    e = lambda x, y, a, b: d.ellipse([cx + (x - a) * s, cy + (y - b) * s, cx + (x + a) * s, cy + (y + b) * s], fill=fill); e(0, 0, .52, .68); e(0, -.86, .17, .23)
    for q in (-1, 1): d.polygon([(cx + q * x * s, cy + y * s) for x, y in ((.36, -.5), (.75, -.72), (1.12, -.35), (1.25, .18), (1.0, -.02), (.72, -.22), (.44, -.2))], fill=fill); d.polygon([(cx + q * x * s, cy + y * s) for x, y in ((.25, .5), (.52, .66), (.6, .98), (.3, .82), (.1, .64))], fill=fill)
    if cutc is not None:
        w = max(1, int(s * .06)); L = lambda *p: d.line([(cx + x * s, cy + y * s) for x, y in p], fill=cutc, width=w); L((-.16, -.42), (.16, -.42), (.28, -.1), (.16, .2), (-.16, .2), (-.28, -.1), (-.16, -.42)); L((.28, -.1), (.52, -.1)); L((-.28, -.1), (-.52, -.1)); L((.16, .2), (.3, .52)); L((-.16, .2), (-.3, .52)); L((.16, -.42), (.3, -.56)); L((-.16, -.42), (-.3, -.56))
def art(key):
    p = f'{TMP}/d_{key}.png'; W = (228, 222, 205, 255); K = (14, 14, 14, 255); X = lambda w, h, bg=(0, 0, 0, 0): (lambda i: (i, ImageDraw.Draw(i)))(Image.new('RGBA', (w, h), bg)); f = lambda s, n=FI: ImageFont.truetype(n, s)
    if key == 'num': i, d = X(600, 420); d.text((300, 210), '07', W, f(400), 'mm')
    elif key == 'patrol': i, d = X(1200, 300); d.text((600, 95), 'BEACH PATROL', W, f(150), 'mm'); d.text((600, 220), 'NIGHT SHIFT  /  HATCHLING ESCORT', W, f(56), 'mm'); d.rectangle([20, 262, 1180, 274], fill=W)
    elif key == 'park': i, d = X(400, 1200); t = Image.new('RGBA', (1200, 400), (0, 0, 0, 0)); e = ImageDraw.Draw(t); e.text((600, 150), 'PARK SERVICE', W, f(150), 'mm'); e.text((600, 290), 'DUNE DIST. 07 - DO NOT TOW', W, f(62), 'mm'); i = t.rotate(90, expand=True)
    elif key == 'hot': i, d = X(700, 260); d.rectangle([6, 6, 694, 254], outline=W, width=10); d.text((350, 85), 'HOT EXHAUST', W, f(86), 'mm'); d.text((350, 185), 'KEEP SEABIRDS CLEAR', W, f(52), 'mm')
    elif key == 'step': i, d = X(500, 130); d.text((250, 65), '< NO STEP >', W, f(78), 'mm')
    elif key == 'nest': i, d = X(520, 520); d.polygon([(260, 10), (510, 260), (260, 510), (10, 260)], fill=(226, 150, 20, 255), outline=K); d.line([(260, 34), (486, 260), (260, 486), (34, 260), (260, 34)], fill=K, width=12); turtle_px(d, 260, 262, 120, K)
    elif key == 'tally':
        i, d = X(900, 300)
        for k in range(12): x, y = 75 + (k % 6) * 150, 75 + (k // 6) * 150; turtle_px(d, x, y, 50, W); 
        d.line([(20, 260), (740, 40)], fill=(200, 40, 25, 255), width=0)
    elif key == 'haz':
        i, d = X(1024, 128, (205, 140, 12, 255)); [d.polygon([(x, 128), (x + 64, 128), (x + 192, 0), (x + 128, 0)], fill=K) for x in range(-256, 1100, 128)]
    elif key == 'sticker': i, d = X(520, 300, (205, 50, 34, 255)); d.rectangle([10, 10, 510, 290], outline=W, width=8); d.text((260, 95), 'BRAKE FOR', W, f(76), 'mm'); d.text((260, 195), 'BABIES', W, f(118), 'mm')
    elif key == 'sticker2': i, d = X(400, 400); d.ellipse([5, 5, 395, 395], fill=(18, 120, 130, 255), outline=W, width=14); turtle_px(d, 200, 215, 105, W, (18, 120, 130, 255))
    elif key == 'plate': i, d = X(640, 300, (215, 210, 190, 255)); d.rectangle([8, 8, 632, 292], outline=(20, 60, 40, 255), width=10); d.text((320, 60), 'DUNE DISTRICT', (20, 60, 40, 255), f(50), 'mm'); d.text((320, 180), 'RGR-07', (20, 60, 40, 255), f(150), 'mm')
    elif key[:3] == 'mic':
        i, d = X(440, 220); q = {'0': ('LIFT POINT 400KG', 'HYD-B  210 BAR', 'CHK SEAL WEEKLY'), '1': ('SAND TRAP: DRAIN', 'TORQUE 85 NM', 'P/N DD07-2214-B'), '2': ('NO HOSE DOWN', 'SALT RINSE ONLY', 'DUNE DIST. MOTOR POOL')}[key[3]]; [d.text((10, 45 + 62 * k), t, W, f(38), 'lm') for k, t in enumerate(q)]
    elif key == 'label': i, d = X(420, 260, (210, 208, 198, 255)); d.rectangle([0, 0, 420, 60], fill=(190, 40, 28, 255)); d.text((210, 30), 'HIGH VOLTAGE', W, f(44), 'mm'); [d.rectangle([20, 80 + k * 28, 20 + (330 - (k * 97) % 160), 90 + k * 28], fill=K) for k in range(4)]; [d.rectangle([20 + k * 9, 200, 20 + k * 9 + (k * 7) % 6 + 1, 245], fill=K) for k in range(42)]
    elif key == 'holo':
        i, d = X(1400, 1400); C = (255, 255, 255); d.ellipse([60, 60, 1340, 1340], outline=(*C, 255), width=10); d.ellipse([110, 110, 1290, 1290], outline=(*C, 110), width=4); turtle_px(d, 700, 715, 370, (*C, 150), (*C, 255))
        for k in range(72): a = k * pi / 36; r0 = 1180 / 2 - (34 if k % 6 else 70); d.line([(700 + r0 * math.cos(a), 700 + r0 * math.sin(a)), (700 + 590 * math.cos(a), 700 + 590 * math.sin(a))], fill=(*C, 200), width=6)
        g = i.filter(ImageFilter.GaussianBlur(14)); i = Image.alpha_composite(g, i)
    i.save(p); return p
def quad(w, h, name='decal', bend=0., n=1):
    me = bpy.data.meshes.new(name); vs, uv, fs = [], [], []
    for k in range(n + 1): u = k / n; x = (u - .5) * w; y = bend * ((2 * u - 1) ** 2); vs += [(x, y, -h / 2), (x, y, h / 2)]; uv += [(u, 0), (u, 1)]
    for k in range(n): fs.append((2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1))
    me.from_pydata(vs, [], fs); L = me.uv_layers.new(); [setattr(L.data[l.index], 'uv', uv[l.vertex_index]) for l in me.loops]; o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def decal(key, w, h, loc, rot=(0, 0, 0), wear=.5, bend=0.):
    """Paint or sticker a hair in front of a panel. Faces -y before rot."""
    k = f'dec_{key}_{wear}'
    if k not in bpy.data.materials:
        m = Mat(k, rough=.5); t = m.node('TexImage'); t.image = bpy.data.images.load(art(key), check_existing=True); m.link(m.mix(m.ramp(m.noise(9, 6, .7, vec=rcoord(m)), [(.35, 0.), (.7, 1.)]), t.outputs[0], m.mix(.55, t.outputs[0], (.03, .025, .02))), 'Base Color')
        a = m.math('MULTIPLY', t.outputs['Alpha'], m.ramp(m.noise(16, 10, .75, vec=rcoord(m)), [(.62 - .22 * wear, 1.), (.66 - .2 * wear, 0.)])); m.link(m.math('MULTIPLY', a, .93), 'Alpha')
    o = quad(w, h, bend=bend, n=12 if bend else 1); o.data.materials.append(bpy.data.materials[k]); return place(o, loc, rot)

# ------------------------------------------------------------------ part tools
def part(fn, mat4, *a, **k):
    """Runs fn, then moves everything it made by mat4."""
    old = set(bpy.data.objects); r = fn(*a, **k); mat4 = Matrix(mat4)
    for o in set(bpy.data.objects) - old: o.matrix_world = mat4 @ o.matrix_world
    return r
T = lambda x, y, z: Matrix.Translation((x, y, z))
def RX(a): return Matrix.Rotation(a, 4, 'X')
def RY(a): return Matrix.Rotation(a, 4, 'Y')
def RZ(a): return Matrix.Rotation(a, 4, 'Z')
FX = Matrix.Scale(-1, 4, (1, 0, 0))
def bone(a, b, fwd=(0, -1, 0)):
    """Frame at a whose -z runs to b and whose -y looks along fwd."""
    a, b = V(a), V(b); z = (a - b).normalized(); y = -(V(fwd) - z * V(fwd).dot(z)).normalized(); x = y.cross(z); return Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))
def knee(a, b, la, lb, fwd): a, b = V(a), V(b); d = (b - a); L = min(d.length, la + lb - 1e-3); u = d.normalized(); f = V(fwd); f = (f - u * f.dot(u)).normalized(); x = (la * la - lb * lb + L * L) / (2 * L); return a + u * x + f * math.sqrt(max(la * la - x * x, 0))
def merge(objs):
    """One object from many small ones (bolts and so on), to keep the scene light."""
    bm = bmesh.new(); mats = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs: me = o.data.copy(); me.transform(o.matrix_world); bm.from_mesh(me); mats = mats or list(o.data.materials); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new('merged'); bm.to_mesh(me); bm.free(); [me.materials.append(q) for q in mats]; o = bpy.data.objects.new('merged', me); bpy.context.collection.objects.link(o); return o
def armor(outline, thick, loc=(0, 0, 0), rot=(0, 0, 0), mat='khaki', gap=.12, inset=.028, br=.0085, bevel=.012, back=True):
    """Bolted sheet: plate, a darker sub-plate standing off behind it, hex bolts round the edge. The front is -y before rot."""
    def make():
        plate(outline, thick, mat=M[mat], bevel=bevel); c = V((sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline))); q = [V(p) + (c - V(p)).normalized() * inset * 1.35 for p in outline]
        if back: plate([tuple(c + (V(p) - c) * .93) for p in outline], thick, (0, thick * 1.35, 0), mat=M['frame'], bevel=.006)
        P = []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]; n = max(1, round((b - a).length / gap)); P += [a.lerp(b, k / n) for k in range(n) if R.random() > .06]
        w_, h_ = max(p[0] for p in outline) - min(p[0] for p in outline), max(p[1] for p in outline) - min(p[1] for p in outline)
        if back and w_ > .3 and h_ > .25: decal(R.choice(('mic0', 'mic1', 'mic2')), .11, .055, (c.x + R.choice((-1, 1)) * w_ * .2, -thick / 2 - .002, c.y + h_ * .3), wear=.3)
        if P: merge([o for p in P for o in (rod((p.x, -thick / 2 + .001, p.y), (p.x, -thick / 2 - br * .35, p.y), br * 1.5, mat=M['steel'], seg=14), rod((p.x, -thick / 2, p.y), (p.x, -thick / 2 - br * 1.05, p.y), br, mat=M['steel'], seg=6))])
    part(make, T(*loc) @ Euler(rot).to_matrix().to_4x4())
def rrect(w, h, c=.04, x=0, z=0): a, b = w / 2, h / 2; return [(x - a + c, z - b), (x + a - c, z - b), (x + a, z - b + c), (x + a, z + b - c), (x + a - c, z + b), (x - a + c, z + b), (x - a, z + b - c), (x - a, z - b + c)]
def louvers(w, h, loc, rot=(0, 0, 0), n=5):
    def make(): block((w, .012, h), (0, 0, 0), mat=M['rubber'], bevel=.003); [block((w * .92, .03, h / n * .5), (0, -.012, h * ((k + .5) / n - .5)), (.6, 0, 0), M['grey'], .003) for k in range(n)]
    part(make, T(*loc) @ Euler(rot).to_matrix().to_4x4())
def handle(w, loc, rot=(0, 0, 0)):
    def make(): cable([(-w / 2, 0, 0), (-w / 2, -.04, 0), (-w * .3, -.05, 0), (w * .3, -.05, 0), (w / 2, -.04, 0), (w / 2, 0, 0)], .008, M['steel'])
    part(make, T(*loc) @ Euler(rot).to_matrix().to_4x4())
def tube(pts, rad, mat, n=60, seg=16, name='tube'):
    """Swept skin whose radius is rad(u)."""
    c = spline(pts, n); bm = bmesh.new(); rings = []; up = V((.31, .22, .93)).normalized()
    for i in range(n + 1):
        t = V(c[min(i + 1, n)] - c[max(i - 1, 0)]).normalized(); a = t.cross(up).normalized(); b = t.cross(a); r = rad(i / n); rings.append([bm.verts.new(V(c[i]) + (a * math.cos(k * 2 * pi / seg) + b * math.sin(k * 2 * pi / seg)) * r) for k in range(seg)])
    for i in range(n): [bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k])) for k in range(seg)]
    bm.faces.new(rings[0]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _wrap(bm, name, mat)
def _wrap(bm, name, mat): me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=.7); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def hose(pts, r, mat=None, rib=.022):
    L = np.linalg.norm(np.diff(spline(pts, 60), axis=0), axis=1).sum(); n = int(L / rib) * 4; tube(pts, lambda u: r * (1 + .11 * math.sin(u * n / 4 * 2 * pi)), mat or M['rubber'], n=n, seg=14)
    for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])): d = (V(q) - V(p)).normalized(); rod(V(p) - d * r * .3, V(p) + d * r * 1.3, r * 1.35, mat=M['steel'], seg=6, bevel=r * .1)
def bundle(a, b, n=6, r=.013, spread=.05, sag=.12, seed=0, mats=('rubber', 'rubber', 'rubber', 'red', 'yellow', 'frame')):
    q = random.Random(seed); a, b = V(a), V(b); j = lambda k: V([q.uniform(-k, k) for _ in range(3)])
    for i in range(n): cable([a + j(spread), a.lerp(b, .3) + j(spread * 1.6) + V((0, 0, -sag * q.uniform(.3, 1))), a.lerp(b, .7) + j(spread * 1.6) + V((0, 0, -sag * q.uniform(.3, 1))), b + j(spread)], r * q.choice((.7, 1, 1, 1.6)), M[mats[i % len(mats)]], 26)
    m = a.lerp(b, .5) + V((0, 0, -sag * .7)); 
def ram(a, b, r=.045, split=.55, mat='grey'):
    """Hydraulic cylinder: barrel, gland, polished rod, clevis eyes, feed pipe."""
    a, b = V(a), V(b); m = a.lerp(b, split); u = (b - a).normalized(); s = u.cross(V((.3, .9, .2))).normalized(); rod(a, m, r, mat=M[mat], bevel=r * .12, seg=28); rod(a.lerp(m, .88), m + u * r * .3, r * 1.2, mat=M['steel'], bevel=r * .1, seg=28); rod(a, a + u * r * .8, r * 1.15, mat=M['steel'], bevel=r * .1); rod(m, b, r * .52, mat=M['chrome'], seg=24)
    for p in (a, b): rod(p - s * r * 1.5, p + s * r * 1.5, r * .55, mat=M['steel'], seg=16, bevel=r * .08); rod(p - s * r * .75, p + s * r * .75, r * 1.12, mat=M['frame'], seg=24, bevel=r * .1)
    t = u.cross(s); o = t * r * 1.35; cable([a + u * r * .9 + t * r, a + u * r * 1.4 + o * 1.1, a.lerp(m, .5) + o, m - u * r * .9 + o * 1.05, m - u * r * .5 + t * r], r * .17, M['steel'], 20)
def greeble(size, loc, n=14, seed=0, face=(0, -1, 0)):
    """Small boxes, valves and pipes on a face of a frame."""
    q = random.Random(seed); f = V(face); a = V((0, 0, 1)); b = a.cross(f).normalized()
    for i in range(n):
        p = V(loc) + b * q.uniform(-.5, .5) * size[0] + a * q.uniform(-.5, .5) * size[1]; k = q.random(); m = M[q.choice(('frame', 'frame', 'steel', 'grey', 'brass'))]
        if k < .5: s = [q.uniform(.03, .13) for _ in range(3)]; block(s, p, (0, 0, math.atan2(b.y, b.x)), m, .006)
        elif k < .75: rod(p - f * .02, p + f * q.uniform(.03, .09), q.uniform(.015, .05), mat=m, bevel=.004, seg=20)
        else: d = (a if q.random() < .6 else b) * q.uniform(.08, .2); rod(p - d + f * .03, p + d + f * .03, q.uniform(.008, .018), mat=M[q.choice(('steel', 'brass', 'rubber'))], seg=12)
def fan(r, loc, rot=(0, 0, 0), depth=.1, spin=0, blades=9):
    """Cooling fan in a ring with a wire guard. Faces -y before rot."""
    def make():
        lathe([(r * .98, 0), (r * 1.12, 0), (r * 1.12, depth), (r * .98, depth), (r * .98, 0)], rot=(pi / 2, 0, 0), mat=M['grey'], bevel=.004); rod((0, 0, 0), (0, -depth * .8, 0), r * .26, mat=M['frame'], bevel=.006); rod((0, .02, 0), (0, .03, 0), r, mat=M['rubber'])
        for k in range(blades): part(lambda: block((r * .7, .006, r * .42), (r * .6, -depth * .4, 0), (.65, 0, 0), M['steel'], .002, taper=(.92, 1)), RY(k * 2 * pi / blades + spin))
        for q in (.32, .55, .78, .97): lathe([(r * q - .004, -.004), (r * q + .004, -.004), (r * q + .004, .004), (r * q - .004, .004), (r * q - .004, -.004)], (0, -depth - .004, 0), (pi / 2, 0, 0), M['steel'], 40)
        for k in range(4): a = k * pi / 4 + .3; rod((math.cos(a) * r, -depth - .006, math.sin(a) * r), (-math.cos(a) * r, -depth - .006, -math.sin(a) * r), .005, mat=M['steel'], seg=8)
        rod((0, -depth - .004, 0), (0, -depth - .014, 0), r * .2, mat=M['coral'], bevel=.003)
    part(make, T(*loc) @ Euler(rot).to_matrix().to_4x4())
def strip(a, b, mat='cyan', r=.014, up=(0, 0, 1)):
    """Neon tube on clips in a black channel."""
    a, b = V(a), V(b); u = (b - a).normalized(); rod(a, b, r, mat=M[mat], seg=14); [rod(p - u * .012, p + u * .012, r * 1.5, mat=M['steel'], seg=12) for p in (a.lerp(b, .3), a.lerp(b, .7))]; [rod(p - u * .025, p + u * .025, r * 1.7, mat=M['rubber'], seg=16, bevel=.003) for p in (a, b)]
def star(r, thick=.03, points=7, mat='brass', loc=(0, 0, 0), rot=(0, 0, 0)):
    def make():
        plate([(math.cos(pi / 2 + k * pi / points) * (r if k % 2 == 0 else r * .52), math.sin(pi / 2 + k * pi / points) * (r if k % 2 == 0 else r * .52)) for k in range(2 * points)], thick, mat=M[mat], bevel=.006); [ball(r * .09, M[mat], (math.cos(pi / 2 + k * 2 * pi / points) * r, -.004, math.sin(pi / 2 + k * 2 * pi / points) * r), seg=16) for k in range(points)]
        lathe([(r * .42, 0), (r * .42, .012), (r * .36, .012), (r * .36, .004), (0, .004)], (0, -thick / 2, 0), (pi / 2, 0, 0), M[mat], bevel=.002)
    part(make, T(*loc) @ Euler(rot).to_matrix().to_4x4())
def joint(r, w, loc=(0, 0, 0)):
    """Rotary actuator across x: motor drum, bolted caps."""
    x, y, z = loc; rod((x - w / 2, y, z), (x + w / 2, y, z), r, mat=M['frame'], bevel=.012, seg=48)
    for s in (-1, 1): e = x + s * w / 2; rod((e - s * .01, y, z), (e + s * .035, y, z), r * .86, mat=M['grey'], bevel=.008, seg=48); rod((e, y, z), (e + s * .06, y, z), r * .36, mat=M['steel'], bevel=.008, seg=6); merge([rod((e, y + math.cos(k * pi / 5) * r * .64, z + math.sin(k * pi / 5) * r * .64), (e + s * .05, y + math.cos(k * pi / 5) * r * .64, z + math.sin(k * pi / 5) * r * .64), r * .075, mat=M['steel'], seg=6) for k in range(10)])

# ------------------------------------------------------------------ the suit. Local parts: outer side +x, front -y
def thigh():
    for x in (-.13, .13):
        o = plate([(-.15, .05), (.13, .08), (.17, -.35), (.11, -.92), (-.11, -.95), (-.19, -.4)], .05, (x, 0, 0), (0, 0, pi / 2), M['frame'], .01); [cut(o, rod((x - .1, y, z), (x + .1, y, z), r, seg=28)) for y, z, r in ((0, -.24, .075), (-.01, -.45, .085), (0, -.65, .065))]
    joint(.2, .4); greeble((.2, .5), (0, -.05, -.45), 12, 3); ram((.02, .17, -.1), (.02, .2, -.72), .055); cable([(-.05, -.1, 0), (-.08, -.16, -.3), (-.06, -.1, -.7), (-.04, 0, -.88)], .02, M['rubber']); cable([(.05, -.1, 0), (.07, -.17, -.3), (.05, -.13, -.7), (.04, 0, -.88)], .014, M['yellow'])
    armor([(-.17, .1), (.2, .14), (.25, -.1), (.2, -.36), (.08, -.43), (-.12, -.4), (-.2, -.2)], .035, (.02, -.27, 0), (.16, 0, 0), 'green'); armor([(-.1, .02), (.12, .02), (.13, -.12), (.06, -.2), (-.08, -.2)], .03, (.02, -.31, -.08), (.16, 0, 0), 'khaki', .11); [ram((x, -.2, -.28), (x * .9, -.18, -.9), .042) for x in (-.09, .1)]; armor([(-.07, 0), (.07, 0), (.05, -.16), (-.05, -.16)], .025, (.005, -.255, -.6), (.05, 0, 0), 'coral', .11, back=False); block((.24, .05, .05), (.005, -.215, -.63), mat=M['steel'], bevel=.01)
    armor([(-.24, .14), (.2, .18), (.27, -.1), (.2, -.6), (-.12, -.7), (-.27, -.35)], .035, (.25, .02, 0), (0, .04, pi / 2), 'green'); block((.12, .3, .2), (.33, .05, -.35), (0, .04, 0), M['khaki'], .02, taper=(.85, .92)); louvers(.18, .1, (.275, -.02, -.02), (0, .04, pi / 2)); handle(.12, (.4, .05, -.29), (0, .04, pi / 2))
def shin():
    joint(.17, .42); [plate([(-.1, 0), (.12, .02), (.1, -.72), (-.09, -.74)], .045, (x, .03, 0), (0, 0, pi / 2), M['frame'], .01) for x in (-.1, .1)]; ram((-.05, .2, -.12), (-.05, .17, -.7), .045); ram((.08, .2, -.12), (.08, .17, -.7), .045); greeble((.2, .45), (0, .06, -.4), 12, 5, (0, 1, 0)); hose([(.12, .1, .06), (.2, .26, -.18), (.16, .26, -.45), (.05, .2, -.7)], .028)
    hull([(-.17, -.17, .13), (.17, -.17, .13), (-.2, -.27, -.02), (.2, -.27, -.02), (-.14, -.24, -.2), (.14, -.24, -.2), (-.15, -.1, .15), (.15, -.1, .15), (-.18, -.12, -.16), (.18, -.12, -.16)], M['grey'], .014); merge(bolts([(x, -.275, -.03) for x in (-.15, -.05, .05, .15)], r=.014, mat=M['steel']))
    armor([(-.19, -.22), (.19, -.22), (.26, -.42), (.24, -.74), (.12, -.84), (-.12, -.84), (-.24, -.74), (-.26, -.42)], .04, (0, -.21, 0), (-.08, 0, 0), 'khaki'); armor([(-.09, -.3), (.09, -.3), (.12, -.7), (-.12, -.7)], .03, (0, -.255, 0), (-.08, 0, 0), 'khaki', .11)
    armor([(-.18, -.18), (.14, -.12), (.2, -.4), (.15, -.76), (-.14, -.8), (-.23, -.5)], .035, (.235, .03, 0), (0, .06, pi / 2), 'khaki'); strip((.268, -.1, -.3), (.292, -.12, -.68), 'hot', .013); louvers(.14, .16, (.27, .06, -.42), (0, .06, pi / 2), 6)
    part(lambda: nozzle(.085, .22), T(.2, .28, -.35) @ RX(.25))
def nozzle(r, L, glow='flame'):
    """Small thruster bell that points down."""
    lathe([(r * .55, L * .5), (r * .75, L * .45), (r * .8, 0), (r * .62, -L * .1), (r * 1.08, -L * .6), (r * 1.0, -L * .6), (r * .55, -L * .1), (0, -L * .05)], mat=M['burnt'], seg=40); rod((0, 0, L * .1), (0, 0, L * .62), r * .8, mat=M['grey'], bevel=.01); rod((0, 0, -L * .2), (0, 0, -L * .16), r * .5, mat=M[glow])
def foot():
    block((.42, .34, .16), (0, 0, .12), (0, 0, 0), M['frame'], .02, taper=(.75, .8)); joint(.1, .4, (0, 0, .2)); M_ = M['khaki']
    hull([(-.24, -.18, .02), (.24, -.18, .02), (-.27, -.58, .02), (.27, -.58, .02), (-.23, -.66, .05), (.23, -.66, .05), (-.24, -.62, .15), (.24, -.62, .15), (-.18, -.2, .3), (.18, -.2, .3)], M['grey'], .016); armor([(-.2, 0), (.2, 0), (.23, .32), (.13, .4), (-.13, .4), (-.23, .32)], .03, (0, -.62, .17), (-1.22, 0, 0), 'khaki', .11)
    for x in (-.15, .15): block((.2, .16, .13), (x, -.68, .08), (0, 0, 0), M['steel'], .02, taper=(.9, .7))
    hull([(-.18, .1, .02), (.18, .1, .02), (-.2, .4, .02), (.2, .4, .02), (-.15, .42, .13), (.15, .42, .13), (-.15, .12, .24), (.15, .12, .24)], M['grey'], .014); [block((.5 if y < .1 else .4, .055, .05), (0, y, .025), (0, 0, 0), M['rubber'], .01) for y in np.arange(-.64, .42, .085)]; [ram((x, -.4, .26), (x * .8, -.1, .52), .026) for x in (-.12, .12)]
def pelvis():
    block((.62, .5, .36), (0, .02, 0), mat=M['frame'], bevel=.03, taper=(1.15, 1)); rod((-.55, 0, 0), (.55, 0, 0), .13, mat=M['steel'], bevel=.02); lathe([(.36, 0), (.36, .05), (.4, .05), (.4, .11), (.3, .11), (.3, .17), (0, .17)], (0, 0, .17), mat=M['steel'], seg=64, bevel=.006); merge([rod((math.cos(a) * .345, math.sin(a) * .345, .27), (math.cos(a) * .345, math.sin(a) * .345, .3), .018, mat=M['steel'], seg=6) for a in np.arange(0, 6.28, pi / 12)])
    armor([(-.22, .14), (.22, .14), (.27, 0), (.13, -.36), (-.13, -.36), (-.27, 0)], .04, (0, -.33, 0), (-.12, 0, 0), 'green'); armor(rrect(.36, .2, .04), .035, (0, .32, -.02), (.1, 0, pi), 'green'); star(.075, .02, 7, 'brass', (0, -.375, .05), (-.12, 0, 0))
    [armor([(-.18, .12), (.18, .1), (.21, -.24), (-.1, -.3), (-.21, -.1)], .03, (s * .66, .0, .06), (0, 0, s * pi / 2), 'grey') for s in (-1, 1)]; greeble((.5, .2), (0, .3, .1), 10, 8, (0, 1, 0)); greeble((.5, .16), (0, -.27, .16), 10, 9)
def torso():
    """Origin at the waist ring. A welded tub: riveted sheets round a pilot, with the plumbing left outside."""
    rod((0, 0, .02), (0, 0, .4), .24, mat=M['frame'], bevel=.02); [ram((s * .3, -.17, .02), (s * .42, -.3, .5), .05) for s in (-1, 1)]; [ram((s * .3, .2, .02), (s * .4, .32, .52), .05) for s in (-1, 1)]; [hose([(x, -.24, .0), (x * 1.5, -.42, .18), (x * 1.2, -.36, .42)], .035) for x in (-.13, .02, .15)]; bundle((-.2, -.2, .05), (-.25, -.35, .5), 7, seed=4, sag=0); bundle((.2, -.2, .05), (.28, -.35, .5), 6, seed=5, sag=0)
    block((1.18, .86, .95), (0, .06, .86), mat=M['frame'], bevel=.03, taper=(1.12, .9))
    # lower chin tub
    o = hull([(-.42, -.62, .42), (.42, -.62, .42), (-.52, -.2, .36), (.52, -.2, .36), (-.62, -.72, .72), (.62, -.72, .72), (-.66, -.3, .74), (.66, -.3, .74), (-.6, -.64, .92), (.6, -.64, .92), (-.6, -.3, .92), (.6, -.3, .92)], M['khaki'], .018); 
    armor([(-.27, -.13), (.27, -.13), (.3, .02), (.25, .15), (-.25, .15), (-.3, .02)], .03, (0, -.71, .575), (.32, 0, 0), 'khaki', .11); [rod((x, -.715, .5), (x, -.745, .5), .03, mat=M['frame'], bevel=.004) for x in (-.36, .36)]
    # pocket panels, like a uniform shirt
    for s in (-1, 1): armor([(-.17, -.17), (.17, -.17), (.19, .0), (.17, .14), (-.17, .14), (-.19, .0)], .035, (s * .42, -.735, .72), (.02, 0, s * .12), 'khaki', .11); armor([(-.18, .07), (.18, .07), (.18, 0), (0, -.06), (-.18, 0)], .03, (s * .42, -.77, .8), (-.05, 0, s * .12), 'khaki', .3, back=False)
    # windshield and cab
    block((.98, .1, .05), (0, -.65, .90), mat=M['frame'], bevel=.012); block((.98, .14, .08), (0, -.52, 1.27), mat=M['frame'], bevel=.015); [block((.07, .1, .40), (x, -.605, 1.085), (-.32, 0, 0), M['frame'], .012) for x in (-.47, .47)]
    block((.88, .035, .37), (0, -.61, 1.085), (-.32, 0, 0), M['glass'], .004); cabin()
    for x in (-.2, .2): rod((x, -.68, .92), (x, -.555, 1.25), .012, mat=M['steel'])
    [armor([(-.2, -.16), (.16, -.2), (.2, .16), (-.14, .2)], .04, (s * .67, -.4, 1.12), (-.12, 0, s * .95), 'khaki', .11) for s in (-1, 1)]
    for s in (-1, 1): armor([(-.36, -.2), (.3, -.28), (.4, .1), (.32, .36), (-.3, .36), (-.4, .1)], .04, (s * .69, .08, .85), (0, s * .12, s * pi / 2), 'green'); louvers(.3, .16, (s * .725, .12, .72), (0, s * .12, s * pi / 2)); greeble((.6, .3), (s * .62, .0, .45), 14, 20 + s, (s, 0, 0)); bundle((s * .55, -.1, .35), (s * .6, .3, 1.3), 6, seed=30 + s, sag=-.1)
    # collar: coral-red ring where a kerchief would sit
    lathe([(.36, 0), (.5, .02), (.54, .1), (.47, .17), (.36, .15)], (0, -.2, 1.32), (.18, 0, 0), M['coral'], 10, .012); block((1.25, .75, .12), (0, .1, 1.36), mat=M['grey'], bevel=.03, taper=(.9, .85)); greeble((1, .16), (0, .48, 1.4), 16, 11, (0, 1, 0))
    # flood lamps
    for s in (-1, 1): block((.17, .12, .11), (s * .52, -.66, 1.36), (-.1, 0, s * .15), M['grey'], .015); block((.13, .02, .07), (s * .53, -.725, 1.355), (-.1, 0, s * .15), M['white'], .004)
PZ = -.025
def cabin():
    """The ranger at the sticks: campaign hat, dark bob, khaki shirt, coral kerchief, gloved fists. Lit by a warm cab lamp against a teal back wall."""
    o = np.array([.0, -.385, 1.13 + PZ]); C = [(0, 0, 0)]
    was = set(bpy.data.objects); turn = Matrix.Rotation(.22, 3, 'Z'); tn = np.array(turn)
    H = lambda P_: (P_ - o) @ tn  # head frame, face to -y
    def face(P_):
        Q = H(P_); q = Q.copy(); q[:, 0] = np.abs(q[:, 0]); d = union([ell(q, (0, .012, .02), (.068, .084, .085)), ell(q, (0, -.022, -.045), (.047, .052, .052)), ell(q, (.034, -.045, -.018), (.026, .026, .024))], .03)
        d = smin(d, cap(q, (0, -.078, .012), (0, -.096, -.017), .007, .0105), .014); d = smax(d, -ell(q, (.029, -.092, .012), (.02, .016, .011)), .014); d = smin(d, ell(q, (.029, -.068, .012), (.0135, .0125, .0125)), .003); d = smin(d, ell(q, (.0, -.074, -.047), (.021, .010, .0065)), .006); d = smin(d, ell(q, (.03, -.076, .032), (.02, .007, .005)), .008)
        return smin(d, cap(P_, tuple(o + [0, .02, -.06]), tuple(o + [0, .035, -.16]), .043), .02)
    def hair(P_): Q = H(P_); q = Q.copy(); q[:, 0] = np.abs(q[:, 0]); d = union([ell(q, (0, .03, .025), (.082, .085, .088)), cap(q, (.066, .012, .02), (.071, .012, -.07), .024, .017), cap(q, (.03, .075, .0), (.035, .07, -.075), .045, .03)], .025); return d + .003 * np.sin(q[:, 0] * 260 + q[:, 2] * 30) * (q[:, 2] < .05)
    def body(P_):
        q = P_ - o; f = q * [1, 1, 1]; f[:, 0] = np.abs(f[:, 0]); d = union([ell(f, (0, .05, -.27), (.165, .10, .15)), cap(f, (.03, .045, -.135), (.165, .045, -.165), .045, .058), cap(f, (.175, .04, -.175), (.215, -.03, -.29), .055, .045)], .035); return d + .004 * noise(P_, 22., 4) + .0025 * np.sin(f[:, 2] * 120 + f[:, 0] * 60) * smooth(.12, .18, f[:, 0])
    A, B = lambda m, k: tuple(o + np.array(m) - k), lambda m, k: tuple(o + np.array(m) + k); sk = Mat('skin', (.50, .27, .17), .5, Subsurface_Weight=.15, Subsurface_Scale=.01); ey = sk.attr('eye'); lp = sk.attr('lip'); sk.link(sk.mix(ey, sk.mix(lp, (.50, .27, .17), (.42, .11, .09)), (.02, .014, .012)), 'Base Color'); sk = sk.mat
    E = lambda P_: (ell(mirror(H(P_)), (.029, -.079, .0115), (.0125, .013, .0105)) < 0) | (ell(mirror(H(P_)), (.03, -.079, .031), (.019, .02, .0032)) < 0); LP = lambda P_: ell(H(P_) - np.c_[np.zeros((len(P_), 2)), 14 * H(P_)[:, 0] ** 2], (0, -.08, -.049), (.021, .016, .0055)) < 0
    sculpt(face, A((0, 0, -.03), .15), B((0, 0, -.03), .15), 170, 'face', sk, attrs={'eye': lambda v: E(v).astype(float), 'lip': lambda v: LP(v).astype(float)}); sculpt(hair, A((0, .03, 0), .14), B((0, .03, 0), .14), 150, 'hair', Mat('hairm', (.045, .018, .010), .42).mat); sculpt(body, (-.33, -.52, .70), (.33, -.18, 1.05), 170, 'shirt', Mat('shirt', (.30, .235, .12), .8).mat)
    F_ = Matrix.Translation(V(o)) @ turn.to_4x4() @ RX(-.06); h = Mat('felt', (.33, .24, .125), .8).mat; hb = Mat('band', (.07, .03, .015), .5).mat
    def crown(P_): q = P_.copy(); q[:, 0] = np.abs(q[:, 0]); d = union([ell(q, (0, .012, .085), (.077, .092, .075))], .01); d = smax(d, -q[:, 2] + .06, .004); d = smax(d, -cap(q, (.052, -.075, .175), (.03, -.02, .17), .028), .02); r = np.hypot(q[:, 0], q[:, 1] - .01); br = np.maximum(np.abs(q[:, 2] - .064 + .010 * np.cos(np.arctan2(q[:, 1], q[:, 0]) * 2 + pi)) - .003, r - .152); return smin(d, br, .008)
    part(lambda: sculpt(crown, (-.17, -.17, .03), (.17, .19, .18), 170, 'hat', h), F_); part(lambda: lathe([(.081, .068), (.0835, .068), (.081, .084), (.077, .084)], (0, .012, 0), mat=hb), F_ @ Matrix.Diagonal((1, 1.17, 1, 1)))
    sculpt(lambda P_: union([np.maximum(np.abs(ell(P_, tuple(o + [0, .015, -.115]), (.066, .068, .034))) - .008, -(P_[:, 2] - o[2] + .15)), ell(P_, tuple(o + [.0, -.055, -.128]), (.022, .017, .017)), cap(P_, tuple(o + [.0, -.06, -.13]), tuple(o + [.035, -.075, -.175]), .012, .02), cap(P_, tuple(o + [.0, -.06, -.13]), tuple(o + [-.028, -.075, -.18]), .012, .02)], .012), A((0, 0, -.13), .11), B((0, 0, -.13), .11), 120, 'kerchief', M['cloth'])
    gl = Mat('glove', (.24, .11, .045), .6).mat
    for s in (-1, 1):  # gloved fists closed round the sticks, sleeves behind them
        g_ = o + [s * .185, -.115, -.125]; sculpt(lambda P_: union([ell(P_, tuple(g_), (.030, .030, .034))] + [cap(P_, tuple(g_ + [-.02, -.026, .024 - .016 * i]), tuple(g_ + [.018, -.030, .024 - .016 * i]), .0095) for i in range(4)] + [cap(P_, tuple(g_ + [0, .01, -.005]), tuple(g_ + [s * .02, .07, -.03]), .024, .03)], .006), g_ - .08, g_ + .08, 90, 'fist', gl); rod(V(g_) + V((0, -.004, -.14)), V(g_) + V((0, -.004, .055)), .011, mat=M['frame']); ball(.013, M['hot'], tuple(g_ + [0, -.004, .06]), seg=14); cable([tuple(g_ + [s * .012, .05, -.02]), tuple(g_ + [s * .035, .12, -.07]), tuple(o + [s * .20, .03, -.17])], .042, bpy.data.materials['shirt'], 12)
    Z = Matrix.Translation(V(o)) @ Matrix.Scale(.94, 4) @ Matrix.Translation(-V(o))
    for x in set(bpy.data.objects) - was: x.matrix_world = Z @ x.matrix_world
    m = Mat('cabwall', (.006, .009, .010), .9); m.p['Specular IOR Level'].default_value = 0.; m.glow((.03, .24, .30), .5); P['wall'] = m.p['Emission Strength']; block((.9, .02, .5), (0, -.13, 1.08), mat=m.mat, bevel=0); [block((.018, .03, .42), (x, -.15, 1.08), mat=M['frame'], bevel=.004) for x in (-.36, -.24, .26, .38)]; [ball(.007, M[c], (x, -.17, z), seg=10) for x, z, c in ((-.31, 1.17, 'amber'), (-.31, 1.13, 'hot'), (.32, 1.18, 'cyan'), (.32, 1.14, 'amber'), (.32, 1.1, 'amber'))]
    block((.7, .05, .03), (0, -.555, .905), mat=M['frame'], bevel=.008); [block((.08, .008, .02), (x, -.575, .928), (-.5, 0, 0), M['cyan' if x < .2 else 'amber'], 0) for x in (-.33, -.12, .1, .33)]
    P['cab'] = [((-.17, -.55, 1.17), 5., (1, .66, .38), .05), ((.12, -.55, .96), 1.4, (1., .75, .5), .04), ((.09, -.2, 1.24), 3., (.5, .85, 1), .04)]; P['cabL'] = [light('POINT', *q) for q in P['cab']]
def head():
    """Sensor cluster under a plated steel campaign hat."""
    rod((0, .02, -.2), (0, 0, .1), .13, mat=M['frame'], bevel=.01); [cable([(x, .1, -.2), (x * 1.5, .16, -.05), (x, .1, .08)], .02, M['rubber']) for x in (-.12, -.05, .05, .12)]
    hull([(-.2, -.24, .02), (.2, -.24, .02), (-.15, -.27, .2), (.15, -.27, .2), (-.26, .02, 0), (.26, .02, 0), (-.27, 0, .24), (.27, 0, .24), (-.17, .24, .03), (.17, .24, .03), (-.18, .24, .24), (.18, .24, .24), (-.12, -.25, -.06), (.12, -.25, -.06)], M['grey'], .014)
    def eye(x, z, r, m): lathe([(r, 0), (r * 1.25, 0), (r * 1.25, .08), (r * 1.05, .1), (r * .95, .06), (r * .9, .05)], (x, -.25, z), (pi / 2, 0, 0), M['steel'], 40, .002); ball(r * .98, M['lens'], (x, -.285, z), (1, .4, 1)); lathe([(r * .5, 0), (r * .62, 0), (r * .62, .006), (r * .5, .006), (r * .5, 0)], (x, -.285 - r * .36, z), (pi / 2, 0, 0), M[m], 32)
    eye(.045, .1, .085, 'hot'); eye(-.125, .14, .042, 'cyan'); eye(-.13, .045, .03, 'cyan'); eye(.175, .13, .028, 'amber'); eye(.17, .055, .024, 'amber')
    block((.3, .06, .05), (0, -.25, -.035), mat=M['frame'], bevel=.008); [block((.01, .02, .04), (x, -.285, -.035), mat=M['steel'], bevel=0) for x in np.arange(-.12, .13, .03)]; [rod((s * .27, 0, .1), (s * .34, 0, .1), .08, mat=M['frame'], bevel=.01) for s in (-1, 1)]; cable([(.33, .02, .1), (.45, .1, .3), (.44, .16, .8), (.45, .19, 1.0)], .006, M['steel']); cable([(.33, .05, .1), (.5, .2, .3), (.52, .3, .62)], .005, M['steel'])
    part(hat, T(0, .02, .27) @ RX(.09))
def hat():
    """Armour hood with the lines of a campaign hat: eight bent steel plates for a brim, low pinched crown, coral band."""
    n = 8; O = [(.80, .06), (.62, .0), (.60, -.10), (.70, -.035)]  # half-outline by angle: side, front quarter, front, back
    def edge(a): c, q = math.cos(a), math.sin(a); return .54 + .17 * abs(c) ** 1.5 + .05 * max(0, q), .09 * abs(c) ** 3 - .085 * max(0, -q) ** 1.5 - .05 * max(0, q)
    for k in range(n):
        a0, a1 = [(k + d) * 2 * pi / n + pi / n * 0 for d in (-.02, 1.03)]; o = .014 * (k % 2); mt = 'khaki' if k not in (6,) else 'green'; pts = []
        for a in (a0, (a0 + a1) / 2, a1):
            rr, z = edge(a); c, q = math.cos(a), math.sin(a); pts.append([(.24 * c, .25 * q, .03 + o), (.24 * c + (rr - .24) * c * .55, .25 * q + (rr - .25) * q * .55, z * .35 + o + .012), (rr * c, rr * q, z + o)])
        bm = bmesh.new(); v = [[bm.verts.new(p) for p in row] for row in (pts[0], pts[2])]; [bm.faces.new((v[0][j], v[1][j], v[1][j + 1], v[0][j + 1])) for j in (0, 1)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('brim'); bm.to_mesh(me); bm.free(); me.materials.append(M[mt]); ob = bpy.data.objects.new('brim', me); bpy.context.collection.objects.link(ob); q_ = ob.modifiers.new('s', 'SOLIDIFY'); q_.thickness = .035; q_.offset = 0; w = ob.modifiers.new('b', 'BEVEL'); w.width = .008; w.segments = 3; w.limit_method = 'ANGLE'; w.harden_normals = True; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        P = [V(pts[i][1]).lerp(V(pts[i][2]), t) + V((0, 0, .016)) for i in (0, 2) for t in (.12, .5, .88)]; m_ = V(pts[1][2]); P = [p.lerp(V((m_.x * .75, m_.y * .75, p.z)), .09) for p in P]; merge(bolts(P, (0, 0, 1), .015, M['steel']))
        if k in (5, 6, 4, 7): A, B = V(pts[0][2]) * .93, V(pts[2][2]) * .93; strip(A + V((0, 0, -.045)), B + V((0, 0, -.045)), 'cyan', .009) if k in (5, 6) else None
    P = []
    for i in range(8): a = i * pi / 4 + pi / 8; P += [(.285 * math.cos(a), .30 * math.sin(a), 0), (.245 * math.cos(a), .27 * math.sin(a), .2)]
    hull(P, M['khaki'], .012); lathe([(.302, 0), (.318, .0), (.306, .05), (.29, .05)], (0, 0, .03), (0, 0, pi / 8), M['coral'], 8, .004)
    for q in (-1, 1):  # two canted roof plates meet along a ridge: the pinch
        hull([(q * .01, -.24, .17), (q * .24, -.13, .16), (q * .24, .14, .16), (q * .01, .27, .17), (q * .015, -.13, .345), (q * .12, -.09, .30), (q * .13, .12, .29), (q * .015, .17, .33)], M['khaki'], .012); merge(bolts([(q * .19, y, .235) for y in (-.09, .01, .11)], (q * .8, 0, .6), .014, M['steel']))
    block((.05, .3, .05), (0, .02, .335), mat=M['frame'], bevel=.01); block((.07, .12, .05), (0, .1, .37), mat=M['grey'], bevel=.01); ball(.026, M['hot'], (0, .1, .41), seg=16); star(.062, .018, 7, 'brass', (0, -.305, .085), (-.16, 0, 0))
def upper_arm(L=.72):
    ball(.2, M['steel']); joint(.17, .3); [plate([(-.12, .0), (.12, .0), (.09, -L), (-.09, -L)], .05, (x, 0, 0), (0, 0, pi / 2), M['frame'], .01) for x in (-.1, .1)]; ram((0, .16, -.05), (0, .15, -L + .02), .05); ram((0, -.14, -.12), (0, -.12, -L + .05), .035, mat='coral'); greeble((.16, .4), (0, -.03, -.38), 8, 14); hose([(-.08, .1, .05), (-.2, .2, -.25), (-.14, .16, -.6)], .03); bundle((.05, .12, -.05), (.02, .14, -L), 5, seed=3, spread=.03, sag=0)
    armor([(-.15, -.12), (.15, -.12), (.17, -.4), (.1, -.6), (-.1, -.6), (-.17, -.4)], .035, (.17, 0, 0), (0, .03, pi / 2), 'khaki', .11); joint(.15, .34, (0, 0, -L))
def pauldron(mat='khaki'):
    """Canted shoulder shield: three layered sheets on struts. Outer side +x."""
    armor([(-.38, -.42), (.34, -.42), (.44, -.1), (.36, .3), (-.3, .34), (-.44, .08)], .05, (.34, 0, -.02), (0, -.2, pi / 2), mat, .13, br=.011); armor([(-.26, -.22), (.24, -.22), (.27, .12), (-.27, .16)], .035, (.395, 0, -.03), (0, -.2, pi / 2), mat, .16); armor([(-.24, -.18), (.24, -.18), (.32, .1), (.22, .24), (-.22, .24), (-.32, .1)], .04, (.16, -.02, .36), (-1.35, 0, pi / 2), mat, .15); armor([(-.2, -.3), (.16, -.34), (.22, .12), (-.12, .2)], .035, (.13, -.42, .02), (0, 0, .25), mat, .15); handle(.16, (.13, -.45, .1), (0, 0, .25)); louvers(.2, .08, (.43, .02, -.2), (0, -.2, pi / 2), 4); [rod((0, y, .05), (.32, y, .1), .035, mat=M['steel']) for y in (-.18, .18)]
def cannon():
    """Six-barrel rotary gun slung under the forearm. Elbow at the origin, barrels run to -z."""
    joint(.15, .32); block((.3, .34, .46), (0, 0, -.28), mat=M['frame'], bevel=.025, taper=(1, .9)); rod((0, -.02, -.45), (0, -.02, -.74), .2, mat=M['grey'], bevel=.02, seg=40); lathe([(.215, 0), (.235, 0), (.235, .05), (.215, .05), (.215, 0)], (0, -.02, -.62), mat=M['steel'], seg=40, bevel=.004)
    c = V((0, -.02, 0)); rod((0, -.02, -.74), (0, -.02, -1.7), .035, mat=M['frame'])
    for k in range(6): a = k * pi / 3 + .2; p = V((math.cos(a) * .11, math.sin(a) * .11 - .02, 0)); rod(p + V((0, 0, -.7)), p + V((0, 0, -1.82)), .032, mat=M['steel'], seg=20); lathe([(.045, 0), (.045, .13), (.032, .15), (.022, .15), (.022, 0), (.045, 0)], p + V((0, 0, -1.88)), mat=M['burnt'], seg=24, bevel=.003); [merge([rod(p + V((math.cos(q) * .036, math.sin(q) * .036, -1.8 + z)), p + V((math.cos(q) * .047, math.sin(q) * .047, -1.8 + z)), .008, mat=M['rubber'], seg=8) for q in np.arange(0, 6.28, pi / 3) for z in (0, .03)])]
    for z in (-1.02, -1.36, -1.68): lathe([(.165, 0), (.165, .045), (.15, .055), (.0, .055), (0, 0), (.165, 0)], (0, -.02, z), mat=M['frame'], seg=36, bevel=.004)
    armor(rrect(.42, .62, .08, 0, -.32), .04, (.22, 0, 0), (0, 0, pi / 2), 'khaki', .11); armor(rrect(.38, .5, .08, 0, -.3), .04, (-.21, 0, 0), (0, 0, -pi / 2), 'green', .11); armor([(-.17, -.02), (.17, -.02), (.2, -.4), (.12, -.62), (-.12, -.62), (-.2, -.4)], .04, (0, -.23, 0), (0, 0, 0), 'khaki', .11)
    rod((.13, .15, -.4), (.13, .15, -.85), .06, mat=M['coral'], bevel=.01); hose([(.13, .15, -.4), (.16, .26, -.25), (.05, .24, -.05)], .025); block((.14, .16, .2), (0, .24, -.42), mat=M['steel'], bevel=.012); ram((-.12, .16, -.15), (-.12, .17, -.6), .03)
    rod((-.19, -.18, -.55), (-.19, -.18, -.85), .035, mat=M['frame'], bevel=.005); rod((-.19, -.18, -.85), (-.19, -.18, -.855), .026, mat=M['hot'])
def forearm(L=.8):
    joint(.15, .32); block((.24, .26, L * .85), (0, 0, -L * .5), mat=M['frame'], bevel=.02, taper=(1, 1)); ram((0, .16, -.08), (0, .13, -L + .06), .04); armor([(-.17, .1), (.17, .1), (.22, -.2), (.17, -.62), (-.17, -.62), (-.22, -.2)], .04, (.2, 0, 0), (0, .03, pi / 2), 'khaki', .11); armor([(-.16, -.08), (.16, -.08), (.19, -.3), (.14, -.6), (-.14, -.6), (-.19, -.3)], .04, (0, -.19, 0), (.03, 0, 0), 'green', .11); greeble((.2, .5), (-.12, 0, -.4), 14, 17, (-1, 0, 0)); bundle((-.1, .1, -.05), (-.05, .08, -L), 7, seed=9, spread=.03, sag=0); block((.09, .26, .3), (.27, 0, -.28), (0, .03, 0), M['grey'], .015); block((.02, .2, .22), (.32, 0, -.28), (0, .03, 0), M['cyan'], .004); block((.03, .235, .03), (.32, 0, -.28), (0, .03, 0), M['grey'], .004); rod((0, 0, -L + .06), (0, 0, -L - .03), .11, mat=M['steel'], bevel=.01)
def hand(grip=.055):
    """Closed hand. The held shaft runs along x at the origin; the wrist comes in from +y."""
    block((.36, .13, .26), (0, .15, 0), mat=M['frame'], bevel=.025); armor(rrect(.32, .24, .05), .03, (0, .13, .15), (-pi / 2, 0, 0), 'khaki', .11)
    for i, x in enumerate((-.135, -.045, .045, .135)):
        q = [(x, .13, .12), (x, -.02, .14), (x, -.13, .06), (x, -.13, -.05), (x, -.03, -.11)]
        for a, b in zip(q, q[1:]): d = V(b) - V(a); c = (V(a) + V(b)) / 2; block((.072, d.length * .82, .062), c, (math.atan2(d.z, d.y), 0, 0), M['steel'], .012); rod((x - .042, *a[1:]), (x + .042, *a[1:]), .034, mat=M['frame'], bevel=.004, seg=20)
        block((.074, .1, .025), (x, -.175, .015), (pi / 2, 0, 0), M['khaki'], .008)
    [rod(a, b, .04, mat=M['steel'], bevel=.01) for a, b in (((-.2, .12, -.08), (-.24, 0, -.12)), ((-.24, 0, -.12), (-.18, -.09, -.1)))]
def pod():
    """Rocket box: 3 x 4 tubes, loaded, with one tube fired. Opens to -y."""
    w, h, L = .66, .5, .95; o = block((w, L, h), mat=M['green'], bevel=.02); st = .152; cx = [(i - 1.5) * st for i in range(4)]; cz = [(j - 1) * st for j in range(3)]
    for x in cx:
        for z in cz: cut(o, rod((x, -L / 2 - .1, z), (x, .3, z), .062, seg=28))
    for i, x in enumerate(cx):
        for j, z in enumerate(cz):
            lathe([(.062, 0), (.071, 0), (.071, .03), (.062, .03), (.062, 0)], (x, -L / 2 + .012, z), (pi / 2, 0, 0), M['steel'], 28, .002)
            if (i, j) in ((3, 2), (1, 0)): rod((x, .25, z), (x, .26, z), .06, mat=M['burnt'])
            else: lathe([(.05, 0), (.05, .16), (.038, .24), (.02, .29), (0, .3)], (x, -L / 2 + .2, z), (pi / 2, 0, 0), M['bone'], 28); lathe([(.0405, .222), (.0385, .24), (.022, .288), (0, .304)], (x, -L / 2 + .199, z), (pi / 2, 0, 0), M['coral'], 28)
    [block((w + .06, .06, h + .06), (0, y, 0), mat=M['frame'], bevel=.012) for y in (-.12, .32)]; block((.06, L * .8, .05), (0, .05, h / 2 + .03), mat=M['steel'], bevel=.01); rod((w / 2 + .05, -.3, .12), (w / 2 + .05, .1, .12), .035, mat=M['frame'], bevel=.005); ball(.03, M['hot'], (w / 2 + .05, -.3, .12), (1, .5, 1)); armor(rrect(w * .98, L * .72, .06), .035, (0, -.06, h / 2 + .07), (-pi / 2, 0, 0), 'khaki', .11); [armor(rrect(L * .7, h * .5, .06), .03, (q * (w / 2 + .03), -.02, -.1), (0, 0, q * pi / 2), 'green', .11) for q in (-1, 1)]; hose([(-.2, L / 2 - .02, 0), (-.25, L / 2 + .16, -.1), (-.3, L / 2 + .05, -.4)], .04)
def shell(r, a0, a1, z0, z1, mat, th=.022, bulge=.03):
    """Curved bolted cowl: part of a barrel round z."""
    n, k = 14, 5; bm = bmesh.new(); g = [[bm.verts.new(((r + bulge * math.sin(pi * j / k)) * math.cos(a0 + (a1 - a0) * i / n), (r + bulge * math.sin(pi * j / k)) * math.sin(a0 + (a1 - a0) * i / n), z0 + (z1 - z0) * j / k)) for i in range(n + 1)] for j in range(k + 1)]; [bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])) for i in range(n) for j in range(k)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = _wrap(bm, 'shell', M[mat]); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = th; q.offset = 1; b = o.modifiers.new('b', 'BEVEL'); b.width = .005; b.limit_method = 'ANGLE'; b.segments = 2
    rr = r + th; merge([rod(((rr - .01) * math.cos(a), (rr - .01) * math.sin(a), z), ((rr + .012) * math.cos(a), (rr + .012) * math.sin(a), z), .009, mat=M['steel'], seg=6) for a in np.linspace(a0 + .1, a1 - .1, 7) for z in (z0 + .025, z1 - .025)])
def thruster():
    """Scrap-built vectoring jet: bare engine core, half a cowl, petal nozzle. Intake up, bell down. Outer side +x, origin mid-duct."""
    lathe([(0, .5), (.16, .5), (.2, .42), (.2, .3), (.15, .27), (.15, .12), (.19, .1), (.19, -.02), (.16, -.05), (.16, -.2), (.21, -.24), (.21, -.34), (.14, -.4), (0, -.4)], mat=M['frame'], seg=40, bevel=.004); [lathe([(r_, 0), (r_ + .016, 0), (r_ + .016, .025), (r_, .025), (r_, 0)], (0, 0, z), mat=M['steel' if i % 2 else 'burnt'], seg=40, bevel=.002) for i, (r_, z) in enumerate(((.15, .14), (.15, .18), (.15, .22), (.19, .03), (.16, -.09), (.16, -.14), (.21, -.3)))]
    for k in range(9): a = k * 2 * pi / 9; part(lambda: (cable([(.19, 0, .33), (.235, .02, .22), (.215, .05, .05), (.23, 0, -.1), (.2, 0, -.27)], .013 if k % 3 else .024, M[('burnt', 'steel', 'brass')[k % 3]], 24), rod((.17, .06, -.19), (.17, .06, -.05), .035, mat=M['burnt'], bevel=.008)), RZ(a))
    lathe([(.2, .4), (.215, .56), (.25, .62), (.285, .56), (.28, .42), (.2, .4)], mat=M['grey'], seg=48, bevel=.004); lathe([(.262, .585), (.29, .565), (.288, .5), (.278, .5), (.262, .585)], mat=M['coral'], seg=48); rod((0, 0, .44), (0, 0, .46), .21, mat=M['rubber']); lathe([(0, .64), (.04, .6), (.065, .5), (.065, .45)], mat=M['steel'], seg=32); [part(lambda: block((.15, .012, .1), (.135, 0, .5), (.7, 0, 0), M['steel'], .002), RZ(k * 2 * pi / 14)) for k in range(14)]
    shell(.265, -2.0, -.35, -.3, .36, 'khaki'); shell(.265, -.2, .9, -.16, .36, 'khaki'); shell(.272, 1.3, 2.3, -.1, .3, 'green'); [plate([(-.03, .4), (.03, .4), (.03, -.4), (-.03, -.4)], .03, (math.cos(a) * .25, math.sin(a) * .25, 0), (0, 0, a + pi / 2), M['frame'], .006) for a in (-.27, 1.1, 2.6, 4.0)]
    plate([(0, .2), (.26, .02), (.3, -.24), (.2, -.26), (0, -.12)], .03, (.28, .05, 0), mat=M['green'], bevel=.008); strip((.5, .03, -.02), (.56, .03, -.2), 'hot', .01)
    lathe([(.18, -.36), (.23, -.4), (.24, -.47), (.19, -.5), (0, -.46)], mat=M['steel'], seg=48, bevel=.004)
    for k in range(12): a = k * 2 * pi / 12; part(lambda: (plate([(-.058, 0), (.058, 0), (.074, -.2), (.05, -.34), (-.05, -.34), (-.074, -.2)], .014, (0, 0, 0), (0, 0, pi / 2), M['burnt'], .003), block((.012, .035, .22), (.015, 0, -.14), mat=M['steel'], bevel=.003)), RZ(a) @ T(.215, 0, -.46) @ RY(-.16)); part(lambda: rod((.24, 0, -.42), (.285, 0, -.62), .011, mat=M['chrome'], seg=10), RZ(a + .1))
    rod((0, 0, -.54), (0, 0, -.52), .19, mat=M['flame']); [lathe([(q, 0), (q + .015, 0), (q + .015, .012), (q, .012), (q, 0)], (0, 0, -.56), mat=M['burnt'], seg=32) for q in (.06, .12)]
def backpack():
    """Power pack in the torso frame: fans, battery, ammo drum, thruster yoke."""
    block((1.0, .42, .95), (0, .68, .95), mat=M['grey'], bevel=.03, taper=(.9, .8)); fan(.265, (-.17, .885, 1.08), (.1, 0, pi), spin=.2); fan(.13, (.3, .91, .74), (.05, 0, pi), spin=.9); armor([(-.2, -.2), (.16, -.2), (.2, -.1), (.2, .2), (-.12, .2), (-.2, .1)], .035, (.29, .885, 1.12), (.1, 0, pi), 'khaki'); louvers(.24, .16, (.29, .915, 1.12), (.1, 0, pi), 6); armor(rrect(.5, .2, .05), .035, (-.16, .92, .66), (0, 0, pi), 'green')
    rod((-.42, .72, .3), (.42, .72, .3), .2, mat=M['green'], bevel=.02, seg=40); [lathe([(.205, 0), (.22, 0), (.22, .04), (.205, .04), (.205, 0)], (x, .72, .3), (0, pi / 2, 0), M['steel'], 40, .003) for x in (-.3, -.02, .26)]
    rod((-1.45, .6, 1.42), (1.45, .6, 1.42), .08, mat=M['steel'], bevel=.01); [ram((s * .4, .75, .95), (s * .85, .66, 1.36), .045) for s in (-1, 1)]; strip((-.42, .87, 1.4), (.42, .87, 1.4), 'hot', .016); greeble((.8, .5), (.0, .88, .95), 18, 40, (0, 1, 0))
    for i, z in enumerate((.0, .1)): rod((-.3 + i * .1, 1.0 - i * .05, .08 + z * .5), (.25 + i * .1, 1.0 - i * .05, .08 + z * .5), .05, mat=M['coral' if i else 'yellow'], bevel=.02)
    hose([(.34, .95, .74), (.48, 1.05, .6), (.44, .95, .4), (.36, .8, .3)], .035); hose([(-.42, .9, .8), (-.6, 1.0, .7), (-.62, .85, .4), (-.5, .7, .2)], .03); bundle((.45, .85, 1.3), (.42, .9, .5), 7, seed=77, sag=-.05)
def broom(a, b):
    """Shock broom: riot baton the shape of a push broom. a = head on the ground, b = butt."""
    a, b = V(a), V(b); u = (b - a).normalized(); rod(a + u * .22, b, .036, mat=M['steel'], seg=24); rod(b - u * .02, b + u * .12, .05, mat=M['coral'], bevel=.01); [rod(a + u * k, a + u * (k + .22), .045, mat=M['rubber'], seg=20, bevel=.005) for k in (2.0, 2.35)]; [rod(a + u * k, a + u * (k + .05), .05, mat=M['coral'], seg=20, bevel=.005) for k in (.5, .62, 1.55)]
    L = (b - a).length; cable([a + u * .3 + V((.05, 0, 0))] + [a + u * (L * t) + V((math.cos(t * 30) * .05, math.sin(t * 30) * .05, 0)) for t in np.linspace(.1, .55, 26)], .011, M['yellow'], 160)
def broom_head():
    block((1.15, .2, .11), (0, 0, .3), mat=M['coral'], bevel=.02); block((1.05, .15, .09), (0, 0, .38), mat=M['frame'], bevel=.015, taper=(.85, .7)); rod((-.2, 0, .43), (.2, 0, .43), .06, mat=M['steel'], bevel=.01); [rod((s * .22, 0, .42), (0, 0, .75), .022, mat=M['steel']) for s in (-1, 1)]; merge(bolts([(x, -.1, .3) for x in np.arange(-.5, .55, .125)], r=.014, mat=M['steel'])); q = random.Random(2); E = []; W = []
    for x in np.arange(-.54, .55, .036):
        for y in (-.07, -.025, .02, .065): p = V((x + q.uniform(-.008, .008), y, .25)); e = p + V((q.uniform(-.03, .03) + x * .06, q.uniform(-.03, .03) + y * .3, -.23)); rod_ = rod(p, e, .0065, .004, mat=M['brass'], seg=6); W.append(rod_); (E.append(rod(p.lerp(e, .82), e, .0075, .005, mat=M['cyan'], seg=6)) if q.random() < .55 else None)
    merge(W); merge(E)
    for x0, x1, h in ((-.5, -.2, .13), (-.12, .22, .17), (.1, .5, .12), (-.36, .02, .07)):  # four arcs that leap from bristle to bristle
        pts = [(x0 + (x1 - x0) * t + q.uniform(-.014, .014), -.12 - .07 * math.sin(pi * t), .04 + h * math.sin(pi * t) + q.uniform(-.016, .016)) for t in np.linspace(0, 1, 9)]; cable(pts, .0042, M['arc'], 60).visible_shadow = False
def chute(pts, n=30):
    """Linked ammunition feed."""
    c = spline(pts, n)
    for i in range(n): a, b = V(c[i]), V(c[i + 1]); F_ = bone(b, a, (1, 0, .2)); part(lambda: (block((.15, .075, (b - a).length * .72), (0, 0, -(b - a).length / 2), mat=M['steel' if i % 5 else 'yellow'], bevel=.008), block((.12, .055, (b - a).length * 1.05), (0, 0, -(b - a).length / 2), mat=M['rubber'], bevel=.004)), F_)
P = {}
def build(aim=(-.22, -.95, -.19)):
    """Whole suit, feet on z = 0, facing -y. Returns the parent empty."""
    old = set(bpy.data.objects); materials(); R.seed(7)
    hipz = 1.88; H = {-1: V((-.46, .0, hipz)), 1: V((.46, .0, hipz))}; AN = {-1: V((-.86, -.42, .27)), 1: V((.80, .34, .27))}; FW = {-1: V((-.3, -1, 0)), 1: V((.42, -1, 0))}
    part(pelvis, T(0, 0, hipz) @ RZ(.06))
    for s in (-1, 1):
        k = knee(H[s], AN[s], .88, .84, FW[s]); A, B = bone(H[s], k, FW[s]), bone(k, AN[s], FW[s]); m = FX if s < 0 else Matrix(); G = Matrix.Diagonal((1.28, 1.25, 1, 1)); part(thigh, A @ m @ G); part(shin, B @ m @ G); part(foot, T(AN[s].x, AN[s].y, 0) @ RZ(math.atan2(FW[s].x, -FW[s].y)) @ m @ Matrix.Diagonal((1.35, 1.25, 1.2, 1))); P[f'th{s}'], P[f'sh{s}'] = A @ G, B @ G
        ram(H[s] + V((s * -.02, .3, .1)), A @ V((0, .22, -.5)), .05); hose([H[s] + V((s * .12, .25, .1)), H[s] + V((s * .2, .42, -.2)), A @ V((s * .1, .3, -.6)), B @ V((s * .12, .2, -.1))], .03)
    TO = T(0, 0, hipz + .33) @ RZ(-.09) @ RX(.17); P['to'] = TO; part(torso, TO); part(backpack, TO); part(head, TO @ T(0, -.40, 1.56) @ RZ(-.22) @ RX(.05)); W = lambda x, y, z: TO @ V((x, y, z))
    for s in (-1, 1): SH = W(s * .82, .04, 1.16); rod(W(s * .5, .04, 1.16), SH, .14, mat=M['steel'], bevel=.02)
    # right arm (viewer's left): rotary cannon
    a, b = W(-.98, .02, 1.12), V((-1.40, .1, 2.64)); c = b + V(aim).normalized() * 1.4; A = bone(a, b, (-.2, -1, 0)); B = bone(b, c, (-.2, 0, 1)); part(upper_arm, A @ FX, (b - a).length); part(cannon, B @ RZ(pi) @ FX); P['gun'] = B @ RZ(pi); P['muz'], P['aim'] = B @ V((0, .02, -1.9)), V(aim).normalized(); part(pauldron, TO @ T(-1.02, .02, 1.2) @ RY(.12) @ FX)
    chute([W(-.42, .75, .32), W(-.80, .9, .02), W(-1.05, .65, -.02), b + (c - b).normalized() * .12 + V((.16, .10, -.34)), b + (c - b).normalized() * .45 + V((.03, .0, -.20))], 34)
    # left arm: hand and shock broom
    head_p, butt = V((1.76, -1.12, .02)), V((1.40, -.62, 3.95)); u = (butt - head_p).normalized(); butt = head_p + u * 3.22; g = head_p + u * 2.45; a, b = W(.98, .02, 1.12), V((1.72, .12, 2.68)); wr = g + (b - g).normalized() * .2; A = bone(a, b, (.2, -1, 0)); part(upper_arm, A, (b - a).length); B = bone(b, wr, (.3, -.2, 1)); part(forearm, B, (wr - b).length); P['fa'] = B
    y = (b - g).normalized(); x = (u - y * u.dot(y)).normalized(); z = x.cross(y); part(hand, Matrix(((x.x, y.x, z.x, g.x), (x.y, y.y, z.y, g.y), (x.z, y.z, z.z, g.z), (0, 0, 0, 1)))); broom(head_p, butt); part(broom_head, T(head_p.x, head_p.y, 0) @ RZ(.12))
    part(pauldron, TO @ T(1.0, .02, 1.14) @ RY(-.05), 'green'); PO = TO @ T(1.38, .36, 1.76) @ RZ(.06) @ RX(-.1); part(pod, PO); P['pod'] = PO; rod(W(1.1, .36, 1.2), W(1.26, .36, 1.6), .08, mat=M['steel'], bevel=.01); ram(W(.8, .5, 1.3), W(1.12, .55, 1.58), .035)
    for s in (-1, 1): TH = TO @ T(s * 1.66, 1.0, 1.46) @ RY(-s * .42) @ RX(-.1) @ Matrix.Scale(1.18, 4); part(thruster, TH @ (FX if s < 0 else Matrix())); P[f'tr{s}'] = TH; rod(W(s * 1.42, .6, 1.42), TH @ V((0, -.2, .1)), .06, mat=M['steel'], bevel=.01)
    marks(TO); M_hol = holo(); part(lambda: M_hol, Matrix())
    new = [o for o in bpy.data.objects if o not in old]; g = join(new); return g
def marks(TO):
    D = lambda F_, *a, **k: part(lambda: decal(*a, **k), F_)
    D(TO, 'plate', .3, .14, (0, -.752, .6), (.32, 0, 0), .2); part(lambda: star(.095, .025, 7), TO @ T(.44, -.80, .70) @ RZ(.12)); D(TO, 'patrol', .33, .083, (-.42, -.758, .625), (.02, 0, -.12), .35)
    D(TO, 'haz', .96, .046, (0, -.702, .90), wear=.6)
    for s in (-1, 1): D(P[f'sh{s}'], 'haz', .3, .045, (0, -.300, -.345), (-.08, 0, 0), .8)
    D(P['th-1'], 'num', .15, .105, (-.02, -.345, -.16), (.16, 0, 0), .5); D(P['th1'], 'tally', .17, .057, (.025, -.345, -.13), (.16, 0, 0), .4); D(P['th1'], 'num', .22, .155, (.29, .02, -.5), (0, .04, pi / 2), .5)
    PR = TO @ T(-1.02, .02, 1.2) @ RY(.12); D(PR, 'num', .4, .28, (-.421, 0, -.03), (0, .2, -pi / 2), .5); D(PR, 'haz', .62, .06, (-.45, 0, -.34), (0, .2, -pi / 2), .7); PL = TO @ T(1.0, .02, 1.14) @ RY(-.05); D(PL, 'patrol', .46, .115, (.421, 0, -.03), (0, -.2, pi / 2), .5); D(PL, 'nest', .17, .17, (.13, -.443, -.05), (0, 0, .25), .3); D(PR, 'sticker2', .2, .2, (-.13, -.443, .02), (0, .1, -.25), .2)
    D(P['pod'], 'patrol', .5, .125, (.379, .0, -.1), (0, 0, pi / 2), .5); D(P['pod'], 'hot', .22, .08, (.379, -.2, -.2), (0, 0, pi / 2), .5); G = P['gun']; D(G, 'park', .12, .36, (-.245, .02, -.33), (0, 0, -pi / 2), .5); D(G, 'sticker2', .13, .13, (.232, .05, -.28), (0, 0, pi / 2), .2)
    for s in (-1, 1): D(P[f'tr{s}'], 'hot', .22, .08, (-.06, -.328, .02), wear=.5)
    D(TO, 'label', .11, .07, (.02, .942, .71), (0, 0, pi), .2); D(TO, 'patrol', .40, .1, (-.17, .942, .64), (0, 0, pi), .4); D(TO, 'num', .24, .17, (.722, .1, 1.0), (0, .12, pi / 2), .5); D(TO, 'nest', .22, .22, (-.722, .1, .92), (0, -.12, -pi / 2), .3)
def holo():
    """Projected nesting-zone notice, thrown from the left forearm."""
    m = Mat('holo'); n = m.n; t = m.node('TexImage'); t.image = bpy.data.images.load(art('holo'), check_existing=True); uv = m.node('TexCoord'); w = m.node('TexWave', bands_direction='Y'); w.inputs['Scale'].default_value = 28; m.l.new(uv.outputs['UV'], w.inputs[0]); e, tr, x = m.node('Emission'), m.node('BsdfTransparent'), m.node('MixShader'); e.inputs[0].default_value = (.08, .8, 1, 1); e.inputs[1].default_value = 5.; P['glow'] = e.inputs[1]
    a = m.math('MULTIPLY', t.outputs['Alpha'], m.math('ADD', m.math('MULTIPLY', w.outputs[1], .5), .35)); gd = m.node('TexGradient', gradient_type='SPHERICAL'); gm = m.node('Mapping'); gm.inputs['Location'].default_value = (-1.1, -1.1, 0); gm.inputs['Scale'].default_value = (2.2, 2.2, 1); m.l.new(uv.outputs['UV'], gm.inputs[0]); m.l.new(gm.outputs[0], gd.inputs[0]); bk = m.math('MULTIPLY', m.ramp(gd.outputs[0], [(.0, 0.), (.03, 1.)]), .0); P['back'] = bk.node.inputs[1]; ec = m.mix(t.outputs['Alpha'], (.004, .05, .075), (.08, .8, 1)); m.l.new(ec, e.inputs[0]); a = m.math('MAXIMUM', a, bk); m.l.new(a, x.inputs[0]); m.l.new(tr.outputs[0], x.inputs[1]); m.l.new(e.outputs[0], x.inputs[2]); o = next(q for q in n if q.type == 'OUTPUT_MATERIAL'); m.l.new(x.outputs[0], o.inputs[0]); q = quad(.84, .84, 'holo', .06, 14); q.data.materials.append(m.mat); q.visible_shadow = False
    p = P['fa'] @ V((.33, -.05, -.28)); place(q, (1.36, -1.05, 1.52), (.04, 0, .1)); P['holo'] = q; return q

# ------------------------------------------------------------------ pictures
def studio(view, draft):
    build(); P['holo'].visible_diffuse = False; sky('studio_small_09', .28, seen=(.012, .014, .017)); bpy.ops.mesh.primitive_plane_add(size=60); f = Mat('floor', (.025, .027, .03), .32); n = f.noise(2, 8, .7); f.link(f.ramp(n, [(.3, .2), (.7, .5)]), 'Roughness'); bpy.context.object.data.materials.append(f.mat)
    a = {'front': 0, 'side': -pi / 2 * .93, 'back': pi * .93}[view]; r = lambda x, y, z: Matrix.Rotation(a, 3, 'Z') @ V((x, y, z)); light('AREA', r(-4.5, -5, 6.5), 620, (1, .95, .88), 3, (0, 0, 2.4)); light('AREA', r(5, 3.5, 4.5), 650, (.45, .8, 1), 2.5, (0, 0, 2.6)); light('AREA', r(-5, 4, 3), 380, (1, .45, .3), 2, (0, 0, 2.4)); light('AREA', r(3, -7, 2), 160, (.8, .9, 1), 4, (0, 0, 2)); cx = {'side': .08, 'front': .2, 'back': .33}[view]; camera(r(0, -13.5, 2.3) + V((cx, 0, 0)), (cx, 0, 2.3), 23.5 if view == 'side' else 25.5); hide_lamps(); render(f'{OUT}/{"draft_" if draft else ""}{view}.png', *((640, 720, 20) if draft else (800, 900, 80)))
def hatchling(mat):
    """Sea turtle hatchling, .3 m long here, head up, mid-stroke, head to -y."""
    def shell(P_):
        x, y = np.abs(P_[:, 0]), P_[:, 1]; w = .1 * np.sqrt(np.clip(1 - (y / .14) ** 2, 0, 1)) * (1 - .9 * np.clip(y, 0, 1)); d = ell(P_, (0, 0, .05), (.098, .135, .042)); q = np.c_[P_[:, 0], y, np.zeros(len(P_))]; mid = .034 + .012 * np.cos(y * 48); ln = np.abs(x - mid); row = np.abs(((y + .017 * (x > mid)) / .046) % 1 - .5) * .046; g = np.minimum(ln, np.where(x > mid, .023 - row, .023 - row)); rim = smooth(.012, .0, np.abs(P_[:, 2] - .04)) * .006
        return d - .0055 * smooth(.0, .007, g) - .007 * np.exp(-(x / .007) ** 2) - rim
    def f(P_):
        Q = mirror(P_); body = union([ell(Q, (0, 0, .034), (.09, .125, .026)), ell(Q, (0, -.195, .088), (.030, .040, .029)), ell(Q, (0, -.225, .080), (.016, .018, .015)), cap(Q, (0, -.11, .05), (0, -.17, .08), .024)], .018); a, b, _ = cells(P_, 75., 3); skin = .0009 * smooth(0, .2, b - a)
        A = limb(P_ * [1, 1, 1.5], [(.07, -.085, .07), (.14, -.15, .09), (.2, -.13, .06), (.26, -.05, .02)], [.020, .030, .026, .007], 14)[0] * .75; B_ = limb(P_ * [1, 1, 1.5], [(-.07, -.075, .07), (-.15, -.08, .07), (-.2, -.02, .035), (-.225, .06, .01)], [.020, .030, .026, .007], 14)[0] * .75; C_ = limb(Q * [1, 1, 1.6], [(.05, .105, .045), (.09, .155, .04), (.105, .2, .02)], [.016, .024, .009], 8)[0] * .75
        d = union([body, A, B_, C_], .01) - skin; e = ell(Q, (.0235, -.205, .095), (.0085, .010, .010)); return np.minimum(smin(shell(P_), d, .004), e)
    return sculpt(f, (-.29, -.25, -.01), (.29, .23, .13), 300, 'hatchling', mat, attrs={'shell': lambda v: (shell(v) < .004).astype(float), 'eye': lambda v: (ell(mirror(v), (.0235, -.205, .095), (.0085, .010, .010)) < .0015).astype(float)})
def hatch_mat():
    m = Mat('hatch', (.05, .06, .045), .5, 0., Coat_Weight=.12, Coat_Roughness=.25); n = m.noise(30, 6, .7); cv = m.ramp(m.curvature(), [(.44, 0.), (.55, 1.)]); sk = m.mix(cv, (.17, .22, .13), (.030, .055, .040)); sh = m.mix(cv, (.10, .095, .055), m.mix(n, (.060, .040, .016), (.016, .022, .010))); c = m.mix(m.attr('shell'), sk, sh); m.link(m.mix(m.attr('eye'), c, (.002, .002, .002)), 'Base Color'); m.link(m.mix(m.attr('eye'), m.mix(m.attr('shell'), (.5, .5, .5), (.62, .62, .62)), (.02, .02, .02)), 'Roughness'); m.bump(n, .3, .002); return m.mat
def ripple(U, W, n, seed, amp=.006):
    """Rain rings and a slow chop on the flood water."""
    q = np.random.RandomState(seed); P_ = np.c_[U.ravel(), W.ravel(), np.zeros(U.size)]; Z = (.006 * noise(P_ * [.6, 1.5, 1], 1., 2) + .0012 * noise(P_, 4., 5)).reshape(U.shape); x0, y0, dx, dy = U[0, 0], W[0, 0], U[0, 1] - U[0, 0], W[1, 0] - W[0, 0]
    for _ in range(n):
        cx, cy, r, a = q.uniform(U.min(), U.max()), q.uniform(W.min(), W.max()), q.uniform(.03, .28), amp * q.uniform(.4, 1); i, j, k, l = int((cx - .4 - x0) / dx), int((cx + .4 - x0) / dx), int((cy - .4 - y0) / dy), int((cy + .4 - y0) / dy); i, k = max(i, 0), max(k, 0); S = np.s_[k:l, i:j]
        if Z[S].size: d = np.hypot(U[S] - cx, W[S] - cy); Z[S] += a * (1 - r * 2.6) * np.cos((d - r) * 95) * np.exp(-((d - r) / .035) ** 2)
    return Z
def grid_mesh(U, W, Z, mat):
    n, k = U.shape[1], U.shape[0]; ix = np.arange(n * k).reshape(k, n); F_ = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('grid'); me.vertices.add(n * k); me.vertices.foreach_set('co', np.stack([U, W, Z], -1).astype(np.float32).ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel().astype(np.int32)); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(0, F_.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.materials.append(mat); o = bpy.data.objects.new('grid', me); bpy.context.collection.objects.link(o); return o
def sign(text, size, loc, rot, color, k=16, r=.022, font=FI, back=True):
    """Bent-glass neon lettering on a dark backing board."""
    c = bpy.data.curves.new('sign', 'FONT'); c.body = text; c.size = size; c.font = bpy.data.fonts.load(font, check_existing=True); c.fill_mode = 'NONE'; c.bevel_depth = r; c.bevel_resolution = 2; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_line = .82; o = bpy.data.objects.new('sign', c); bpy.context.collection.objects.link(o); c.materials.append(neon(color, k)); F_ = T(*loc) @ Euler(rot).to_matrix().to_4x4(); o.matrix_world = F_ @ RX(pi / 2); bpy.context.view_layer.update(); d = o.dimensions
    if back: part(lambda: (block((d.x + .3, .1, d.y + .3), (0, .1, 0), mat=M['frame'], bevel=.02), [rod((x, .1, d.y / 2 + .1), (x, .1, d.y / 2 + .6), .02, mat=M['steel']) for x in (-d.x * .3, d.x * .3)]), F_)
    return o
def facade_mat(lit, seed, zmin=3.4, face=(.010, .016, .022)):
    m = Mat('facade', (.03, .035, .04), .5); v = rcoord(m); n = m.noise(1.2, 8, .7, vec=v); m.link(m.mix(m.ramp(n, [(.35, 0.), (.7, 1.)]), (.05, .055, .06), (.015, .013, .012)), 'Base Color'); b = m.node('TexBrick', offset=0.); g = m.node('NewGeometry'); sx, cx = m.node('SeparateXYZ'), m.node('CombineXYZ'); m.l.new(g.outputs['Position'], sx.inputs[0]); m.l.new(m.math('ADD', sx.outputs[0], sx.outputs[1]), cx.inputs[0]); m.l.new(sx.outputs[2], cx.inputs[1]); m.l.new(cx.outputs[0], b.inputs['Vector']); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = .8; b.inputs['Row Height'].default_value = 1.05; b.inputs['Mortar Size'].default_value = .26; b.inputs['Mortar Smooth'].default_value = 0; b.inputs['Color1'].default_value = (0, 0, 0, 1); b.inputs['Color2'].default_value = (1, 1, 1, 1); b.inputs['Mortar'].default_value = (0, 0, 0, 1)
    w = m.math('MULTIPLY', m.ramp(b.outputs['Color'], [(1 - lit, 0.), (1 - lit + .02, 1.)]), m.math('GREATER_THAN', sx.outputs[2], zmin)); m.link(m.mix(w, face, m.mix(m.ramp(n, [(.4, 0.), (.6, 1.)]), (1, .55, .2), (.3, .7, 1))), 'Emission Color'); m.p['Emission Strength'].default_value = .5; return m.mat
def steam(w, h, loc, yaw=0, seed=0, k=.5):
    m = Mat('steam', (.75, .8, .85), 1.); u = m.node('TexCoord'); g = m.node('Mapping'); g.inputs['Location'].default_value = (-1, -1, 0); g.inputs['Scale'].default_value = (2, 2, 1); m.l.new(u.outputs['UV'], g.inputs[0]); gr = m.node('TexGradient', gradient_type='SPHERICAL'); m.l.new(g.outputs[0], gr.inputs[0]); q = m.node('Mapping'); q.inputs['Location'].default_value = (seed * 3.1, seed * 1.7, 0); q.inputs['Scale'].default_value = (w, h * .6, 1); m.l.new(u.outputs['UV'], q.inputs[0]); n = m.noise(1.3, 7, .55, 1.2, vec=q.outputs[0]); a = m.math('MULTIPLY', m.math('MULTIPLY', m.ramp(n, [(.36, 0.), (.72, 1.)]), m.ramp(gr.outputs[0], [(0., 0.), (.7, 1.)])), k); d, tl, ad, tr, x = m.node('BsdfDiffuse'), m.node('BsdfTranslucent'), m.node('MixShader'), m.node('BsdfTransparent'), m.node('MixShader'); m.l.new(d.outputs[0], ad.inputs[1]); m.l.new(tl.outputs[0], ad.inputs[2]); m.l.new(a, x.inputs[0]); m.l.new(tr.outputs[0], x.inputs[1]); m.l.new(ad.outputs[0], x.inputs[2]); o = next(z for z in m.n if z.type == 'OUTPUT_MATERIAL'); m.l.new(x.outputs[0], o.inputs[0]); c = quad(w, h, 'steam'); c.data.materials.append(m.mat); c.visible_shadow = False; return place(c, loc, (0, 0, yaw))
def beam(a, b, r0, r1, color, k):
    """Light shaft from a lamp: an open cone that glows and fades along its length."""
    m = Mat('beam'); g = m.node('TexCoord'); sx = m.node('SeparateXYZ'); m.l.new(g.outputs['Generated'], sx.inputs[0]); lw = m.node('LayerWeight'); lw.inputs[0].default_value = .5; e, tr, x = m.node('Emission'), m.node('BsdfTransparent'), m.node('AddShader'); e.inputs[0].default_value = (*color, 1); f_ = m.math('SUBTRACT', 1., sx.outputs[2]); f_ = m.math('POWER', f_, 2.2); c = m.math('POWER', m.math('SUBTRACT', 1., lw.outputs['Facing']), 2.5); m.l.new(m.math('MULTIPLY', m.math('MULTIPLY', f_, c), k), e.inputs[1]); m.l.new(e.outputs[0], x.inputs[0]); m.l.new(tr.outputs[0], x.inputs[1]); o = next(z for z in m.n if z.type == 'OUTPUT_MATERIAL'); m.l.new(x.outputs[0], o.inputs[0]); q = rod(a, b, r0, r1, mat=m.mat, seg=48); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(q.data); bm.free(); return q
def boardwalk():
    q = random.Random(5); wood = Mat('wood', (.07, .05, .035), .3); v = rcoord(wood, (.7, 14, 14)); g = wood.noise(3, 8, .7, .4, vec=v); wood.link(wood.mix(wood.ramp(g, [(.35, 0.), (.65, 1.)]), (.035, .024, .017), (.10, .078, .058)), 'Base Color'); wood.link(wood.math('ADD', wood.math('MULTIPLY', g, .4), .06), 'Roughness'); wood.bump(g, .6, .01); wood = wood.mat; y = -9.
    while y < 26: w = .19; x = -8.; [(L := q.uniform(2.6, 4.2), block((L - .012, w - .016, .06), (x + L / 2, y, -.032 + q.uniform(-.012, .016) + (.02 if q.random() < .1 else 0)), (0, q.uniform(-.003, .003), 0), wood, .006), x := x + L) for x_ in range(4)]; y += w
    wm = Mat('flood'); fr = wm.node('Fresnel'); fr.inputs[0].default_value = 1.33; gl, tr, x = wm.node('BsdfGlossy'), wm.node('BsdfTransparent'), wm.node('MixShader'); gl.inputs['Roughness'].default_value = .025; gl.inputs['Color'].default_value = (1, 1, 1, 1); tr.inputs[0].default_value = (.55, .62, .62, 1); wm.l.new(wm.math('ADD', wm.math('MULTIPLY', fr.outputs[0], 1.25), .02), x.inputs[0]); wm.l.new(tr.outputs[0], x.inputs[1]); wm.l.new(gl.outputs[0], x.inputs[2]); o = next(z for z in wm.n if z.type == 'OUTPUT_MATERIAL'); wm.l.new(x.outputs[0], o.inputs[0])
    U, W = np.meshgrid(np.linspace(-5, 5, 800), np.linspace(-7.5, 3, 840)); grid_mesh(U, W, ripple(U, W, 900, 3) + .004, wm.mat); U, W = np.meshgrid(np.linspace(-8, 8, 320), np.linspace(3, 27, 500)); grid_mesh(U, W, ripple(U, W, 500, 4) + .004, wm.mat)
    sea = water('sea', (.004, .01, .014), .08, .6); bpy.ops.mesh.primitive_plane_add(size=300, location=(150 + 6, 40, -1.6)); bpy.context.object.data.materials.append(sea); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 177, -.6)); bpy.context.object.data.materials.append(sea)
    for y in np.arange(-2, 26, 2.2): rod((5.6, y, 0), (5.6, y, 1.1), .045, mat=M['frame'])
    [rod((5.6, -4, z), (5.6, 26, z), .03, mat=M['steel']) for z in (.4, .75, 1.1)]
def burst(kind):
    """Muzzle flash seen from the side, the same from the front, a tracer: light painted with noise."""
    p = f'{TMP}/f_{kind}.png'; n = 512; Y, X = np.mgrid[1:-1:n * 1j, 0:1:n * 1j]; q = np.c_[X.ravel() * 5, Y.ravel() * 5, np.zeros(n * n)]; f1, f2 = fbm(q * [.8, 1.6, 1], 1., 5, .55, 3).reshape(n, n), fbm(q, 2.2, 5, .6, 9).reshape(n, n)
    if kind == 'plume': y = Y + f1 * .16 * X; w = .10 + .40 * np.sqrt(np.clip(X, 0, 1)) * (1 - X) ** .7 + f2 * .13 * X; v = 1.3 * np.clip(1 - np.abs(y) / np.maximum(w, .01), 0, 1) ** 1.6 * smooth(1., .35, X + f2 * .35) * smooth(0, .05, X) * (1.15 + f1 * .9); v = v + .16 * np.exp(-((X - .3) / .2) ** 2 - (Y / .3) ** 2)
    elif kind == 'star': x = X * 2 - 1; rr, a = np.hypot(x, Y), np.arctan2(Y, x); th = a + f1 * .10; ray = .20 + sum(k_ * np.abs(np.cos((th - o_) / 2)) ** 110 for k_, o_ in ((.62, .5), (.45, 1.35), (.66, 2.5), (.40, 3.3), (.60, 4.2), (.38, 5.0), (.55, 5.75))) + f2 * .10; v = 1.9 * np.clip(1 - rr / np.maximum(ray, .05), 0, 1) ** 1.3 + .9 * np.exp(-(rr / .13) ** 2) + .20 * np.exp(-(rr / .36) ** 2) * smooth(1, .7, rr)
    else: v = np.exp(-(Y / .10) ** 2) * smooth(0, .75, X) * smooth(1., .93, X) * 1.2 + .28 * np.exp(-(Y / .33) ** 2) * smooth(0, .6, X) * smooth(1., .8, X)
    v = np.clip(v * smooth(1., .8, np.abs(Y)), 0, 1.2); c = np.stack([np.ones_like(v), np.clip(.56 + .50 * v, 0, 1), np.clip(v * 1.25 - .15, .12, 1)], -1); Image.fromarray((np.dstack([np.clip(c, 0, 1), np.clip(v * 1.25, 0, 1)]) * 255).astype(np.uint8)).save(p)
    m = Mat('burst_' + kind); t = m.node('TexImage', extension='CLIP'); t.image = bpy.data.images.load(p, check_existing=True); e, tr, x = m.node('Emission'), m.node('BsdfTransparent'), m.node('MixShader'); m.l.new(m.mix(1., t.outputs[0], (1., .92, .75), 'MULTIPLY'), e.inputs[0]); m.l.new(m.math('MULTIPLY', m.math('ADD', m.math('MULTIPLY', m.math('POWER', t.outputs[1], 4.), 6.), 1.), P['hot']), e.inputs[1]); m.l.new(t.outputs[1], x.inputs[0]); m.l.new(tr.outputs[0], x.inputs[1]); m.l.new(e.outputs[0], x.inputs[2]); m.l.new(x.outputs[0], next(o for o in m.n if o.type == 'OUTPUT_MATERIAL').inputs[0]); return m.mat
def fire(G, cam, shots, hot=2.6, power=420, floor=None, big=1.):
    """The gun going off: flash, tracers (metres from the muzzle, length, sideways, up), falling cases, warm light. G: model to world."""
    P['hot'] = hot; k = G.to_scale().x; m = G @ P['muz']; d = (G.to_3x3() @ P['aim']).normalized(); cam = V(cam); up = V((0, 0, 1)); q = random.Random(4); mats = {b: burst(b) for b in ('plume', 'star', 'tracer')}
    def board(kind, p, w, h, ax=None, roll=0.):
        n = (cam - p).normalized(); x = ax or up.cross(n).normalized(); z = n.cross(x).normalized() if ax is None else x.cross(-n).normalized(); y = z.cross(x)
        if ax is None: x, z = x * math.cos(roll) + z * math.sin(roll), z * math.cos(roll) - x * math.sin(roll)
        o = quad(w, h, 'burst'); o.data.materials.append(mats[kind]); o.matrix_world = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))); o.visible_shadow = o.visible_diffuse = False
    board('plume', m + d * .52 * k * big, 1.1 * k * big, .85 * k * big, d); board('star', m + d * .16 * k, .95 * k * big, .95 * k * big, None, .3); s = d.cross(up).normalized()
    for t, L, a, b in shots: board('tracer', m + d * (t + L / 2) * k + s * a * k + up * b * k, L * k, .11 * k, d)
    light('POINT', m + d * .3 * k + V((0, -.05, .05)), power, (1, .56, .2), .12); e = G @ P['gun'] @ V((.05, -.25, -.55)); g0 = floor if floor is not None else 0
    for i in range(12):
        t = .06 + i * .052; p = e + V((q.uniform(-.1, .1) + .55 * t, -.25 - .5 * t + q.uniform(-.1, .1), .5 * t - 4.9 * t * t)) * k
        if p.z < g0 + .03: p.z = g0 + .02
        A = Euler([q.uniform(0, 6.3) for _ in range(3)]).to_matrix().to_4x4(); part(lambda: (lathe([(0, 0), (.021, 0), (.021, .008), (.017, .012), (.019, .018), (.019, .095), (.013, .11), (.013, .135), (.010, .135), (.010, .02)], mat=M['case'], seg=20)), Matrix.Translation(p) @ A @ Matrix.Scale(1.15 * k, 4))
def shot_box():
    """CROP=x0,y0,x1,y1 (fractions, from the top left) renders only that window: for tests."""
    c = os.environ.get('CROP')
    if c: a = [float(x) for x in c.split(',')]; r_ = bpy.context.scene.render; r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = a[0], a[2], 1 - a[3], 1 - a[1]
    return bool(c)
def where(names):
    from bpy_extras.object_utils import world_to_camera_view as f; bpy.context.view_layer.update(); r_ = bpy.context.scene; [print('AT', n, [round(x, 3) for x in (lambda c: (c.x, 1 - c.y, c.z))(f(r_, r_.camera, V(p)))]) for n, p in names]
def town():
    q = random.Random(11); sh = Mat('shutter', rough=.45); t = sh.tex('painted_metal_shutter', 'diff', .5); sh.link(sh.mix(1., t, (.35, .42, .45), 'MULTIPLY'), 'Base Color'); sh.bump(sh.tex('painted_metal_shutter', 'disp', .5), .6, .03); y = -1.
    for i in range(6):
        d = q.uniform(3.6, 5); h = q.uniform(5.5, 10); x = -5.6 - q.uniform(0, .5); block((4, d, h), (x - 2, y + d / 2, h / 2), mat=facade_mat(.25, i), bevel=.03); block((.12, d * .7, 2.4), (x + .02, y + d / 2, 1.3), mat=sh.mat, bevel=.01); block((.9, d * .85, .06), (x + .45, y + d / 2, 2.85), (0, .2, 0), M['coral' if i % 2 else 'green'], .01); rod((x + .1, y + .15, 0), (x + .1, y + .15, h), .05, mat=M['frame'])
        for k in range(3): block((.35, .7, .5), (x + .15, y + q.uniform(.6, d - .6), q.uniform(3.4, h - .5)), mat=M['bone'], bevel=.02)
        light('AREA', (x + .5, y + d / 2, 2.7), 40, q.choice(((1, .5, .2), (.2, .8, 1), (1, .15, .12))), 1.2, (x + 1.5, y + d / 2, 0)); y += d + .1
    A = (0, 0, pi / 2 - .15); sign('ARCADE', .62, (-3.42, 6.4, 4.75), (0, 0, .2), (1, .07, .10), 13); sign('H\nO\nT\nE\nL', .8, (-6.6, 14, 6.4), (0, 0, .2), (.04, .7, 1), 12); sign('NOODLES', .55, (-4.5, 9.5, 1.9), (0, 0, .25), (1, .4, .05), 9, .016); sign('OPEN LATE', .5, (-3.6, 17, 5), (0, 0, .1), (1, .08, .3), 12)
    sign('OYSTERS', .62, (3.6, 10, 4.1), (0, 0, -.22), (1, .10, .05), 12); sign('BAIT', .6, (3.1, 7, 2.6), (0, 0, -.3), (.05, .8, .9), 9); [rod((x, y_, 0), (x, y_, z), .06, mat=M['frame']) for x, y_, z in ((3.6, 10.15, 3.9), (3.1, 7.15, 2.4))]
    for y_ in (7., 14, 21): rod((5.3, y_, 0), (5.3, y_, 5.2), .07, .05, mat=M['frame']); block((.7, .2, .1), (5., y_, 5.2), mat=M['frame']); block((.5, .14, .02), (4.95, y_, 5.14), mat=neon((1, .6, .25), 30), bevel=0); beam((4.95, y_, 5.1), (4.7, y_ - .2, 0), .12, 1.9, (1, .55, .22), .22); light('SPOT', (4.95, y_, 5.05), 260, (1, .58, .25), .1, (4.6, y_, 0), 80)
    for i, (y0, y1) in enumerate(((3, 3.6), (6, 7), (11, 14))): c = [(-5.6, y0, 5.6), (-2, (y0 * .7 + y1 * .3), 4.8 + .3 * i), (2.5, (y0 * .3 + y1 * .7), 4.75 + .3 * i), (5.3, y1, 5.2)]; cable(c, .012, M['rubber']); S_ = spline(c, 22); mt = neon((1, .55, .2), 14); merge([ball(.045, mt, tuple(p + [0, 0, -.06]), seg=10) for p in S_])
    for i in range(9): x = -26 + i * 6 + q.uniform(-1, 1); h = q.uniform(12, 34); block((q.uniform(4, 6), 5, h), (x if x < 2 else x - 30, 52 + q.uniform(0, 16), h / 2), mat=facade_mat(.3, i, 11.5, (.035, .058, .080)), bevel=0)
    C = V((7.5, 58, 13.5)); Rw = 9.5; b1, b2, b3 = [], [], []
    for z_ in (Rw, Rw * .93, Rw * .4): lathe([(z_, 0), (z_ + .1, 0), (z_ + .1, .3), (z_, .3), (z_, 0)], tuple(C), (pi / 2, 0, .0), M['steel'], 80)
    for k in range(20):
        a = k * pi / 10; u = V((math.cos(a), 0, math.sin(a))); rod(C, C + u * Rw, .05, mat=M['steel'], seg=8); g = C + u * Rw; block((1., 1, 1.1), (g.x, g.y, g.z - .8), mat=M['coral'], bevel=.1); b1 += [ball(.10, None, tuple(C + u * r_ + V((0, -.3, 0))), seg=8) for r_ in np.linspace(1.4, Rw, 5)]
    for k in range(90): a = k * pi / 45; b2.append(ball(.12, None, tuple(C + V((math.cos(a), 0, math.sin(a))) * Rw * 1.02 + V((0, -.35, 0))), seg=8))
    for b_, c_, k_ in ((b1, (.05, .7, 1), 2), (b2, (1, .1, .12), 14)): merge(b_).data.materials.append(neon(c_, k_))
    [rod(C, (C.x + s_ * 5, C.y + 1, -1), .3, mat=M['steel']) for s_ in (-1, 1)]; block((44, 8, .6), (26, 44, .6), mat=M['frame']); [rod((x, 41, -2), (x, 41, 1), .2, mat=M['frame'], seg=8) for x in range(6, 48, 3)]; merge([ball(.09, None, (x, 40, 2.6 + .3 * math.cos(x * 2)), seg=8) for x in np.arange(5, 48, .8)]).data.materials.append(neon((1, .6, .25), 12)); [block((5, 4, 4 + i % 2), (14 + i * 8, 46, 3), mat=facade_mat(.5, 40 + i), bevel=.05) for i in range(3)]
def hero(draft):
    g = build(); boardwalk(); town(); sky('satara_night_no_lamps', .25, tint=(.5, .8, 1.2), seen=(.004, .009, .014)); g.rotation_euler = (0, 0, .06)
    h = hatchling(hatch_mat()); bpy.context.view_layer.update()
    for x, y, a, k in ((-.75, -5.0, .35, 1.5), (.35, -5.35, .7, 1.5), (1.3, -4.9, -.25, 1.4), (-1.75, -3.4, .8, 1.5), (1.5, -3.6, .7, 1.4), (.2, -3.2, .5, 1.4)): o = h.copy(); bpy.context.collection.objects.link(o); o.matrix_world = T(x, y, .012) @ RZ(a) @ Matrix.Scale(k, 4)
    bpy.data.objects.remove(h); G0 = Matrix()
    light('AREA', (-4.5, -7, 6), 540, (1, .72, .45), 1.6, (0, 0, 2.6)); light('AREA', (4.6, 3.8, 5.6), 900, (.12, .75, 1.), 1.6, (0, 0, 2.7)); light('AREA', (-4.4, 3.0, 3.9), 900, (1, .10, .09), 1.8, (0, 0, 2.7)); light('AREA', (2.5, -8.5, 4.6), 480, (.5, .75, 1), 2.5, (0, 0, 3)); light('AREA', (.8, 3.4, 7.2), 700, (.45, .85, 1), 1.5, (0, 0, 3.8)); light('AREA', (-5, -3.4, 1.4), 170, (.55, .8, 1), 1, (-1.7, -.6, 2)); light('SPOT', (-2.6, -7.5, 5.8), 700, (1, .84, .64), .3, G0 @ V((0, -.4, 3.9)), 20); light('POINT', (1.75, -1.35, .3), 45, (.15, .8, 1), .15); light('AREA', (2.6, -6.2, 1.8), 60, (.35, .85, 1), .7, (.3, -5.0, 0)); light('AREA', (-2.0, -6.8, 2.0), 75, (1, .85, .7), .7, (-.3, -5.0, 0))
    G = g.matrix_basis.copy(); G = Matrix.LocRotScale(None, Euler((0, 0, .06)), None)
    for s in (-1, 1): a = G @ P['to'] @ V((s * .53, -.74, 1.35)); b = a + G.to_3x3() @ V((s * 1.0, -3.6, -2.0)); beam(a, b, .06, .75, (.75, .92, 1), .28); light('SPOT', a, 160, (.8, .93, 1), .04, b, 40); N = G @ P[f'tr{s}']; e = N @ V((0, 0, -.55)); f = N @ V((0, 0, -2.6)); beam(e, f, .17, .34, (.2, .45, 1), 3.2); beam(e, N @ V((0, 0, -1.25)), .12, .02, (.55, .8, 1), 9); light('POINT', N @ V((0, 0, -.9)), 60, (.3, .6, 1), .15)
    for i, (w, h_, x, y, z, k) in enumerate(((5, 3.4, -3.2, 2.2, 1.1, .5), (5, 3, 3.4, 3., .9, .4), (3.4, 2.2, -2.1, -.9, .7, .32), (3, 2, 2.4, .6, .6, .3), (8, 4, 0, 8, 1.6, .45), (2, 2.6, 1.6, 1.7, 2.2, .4), (2, 2.6, -1.7, 1.7, 2.2, .4))): steam(w, h_, (x, y, z), 0, i, k)
    q = random.Random(9); merge([ball(q.uniform(.004, .011), M['glass'], (q.gauss(0, 2.2), q.uniform(-6, 1), abs(q.gauss(0, .05)) + .01), seg=8) for _ in range(420)])
    light('SPOT', (1.3, 3.2, 5.9), 1500, (.10, .75, 1.), .15, G @ P['to'] @ V((0, -.35, 1.95)), 16)
    cam = (.65, -9.9, 1.05); fire(G, cam, ((.55, .28, .12, .17), (.88, .30, -.10, -.15), (1.02, .34, .02, .05)), power=1100); camera(cam, (-.18, 0, 2.08), 41); hide_lamps(); w, h_, sp = (480, 600, 24) if draft else (1200, 1500, 64); raw = f'{TMP}/hero_raw.png'
    where((('muzzle', G @ P['muz']), ('t1', G @ (P['muz'] + P['aim'])), ('t2', G @ (P['muz'] + P['aim'] * 2)), ('broom', G @ V((2.4, -1.1, .3))), ('elbow', G @ V((-1.5, .1, 2.6)))))
    if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'])
    if shot_box(): render(f'{TMP}/crop.png', w, h_, int(os.environ.get('SPP', 20))); return
    render(raw, w, h_, sp); depth(cam, f'{TMP}/hero_z.png', w, h_); grade(raw, f'{TMP}/hero_z.png', f'{OUT}/{"draft_" if draft else ""}hero.png')
def hide_lamps(): [(setattr(o, 'visible_camera', False), setattr(o, 'visible_transmission', False)) for o in bpy.data.objects if o.type == 'LIGHT']
def depth(cam, path, w, h):
    """Second quick pass: distance to camera, 40 m = white. Everything see-through is left out."""
    for o in bpy.data.objects:
        if o.name.startswith(('steam', 'holo', 'burst')) or (o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('beam')): o.hide_render = True
        if o.type == 'LIGHT': o.hide_render = True
    m = Mat('z'); g = m.node('CameraData'); e = m.node('Emission'); m.l.new(m.math('DIVIDE', g.outputs['View Distance'], 60.), e.inputs[1]); o = next(z for z in m.n if z.type == 'OUTPUT_MATERIAL'); m.l.new(e.outputs[0], o.inputs[0]); s = bpy.context.scene; bpy.context.view_layer.material_override = m.mat; w_ = bpy.data.worlds.new('z'); w_.use_nodes = True; w_.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); s.world = w_; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.cycles.use_denoising = False; render(path, w, h, 4)
def grade(raw, zp, out):
    """Haze by distance, glow round bright things, rain at many depths, lens falloff and grain."""
    from scipy.ndimage import gaussian_filter as gf
    a = (np.asarray(Image.open(raw).convert('RGB'), np.float32) / 255) ** 2.2; z = np.asarray(Image.open(zp).convert('RGB'), np.float32)[..., 0] / 255 * 60; h, w = z.shape; u = h / 1500; B = lambda x, s: np.stack([gf(x[..., c], s * u) for c in range(3)], -1)
    haze = B(a, 150) * .85 + B(a, 45) * .45 + np.array([.004, .016, .024]); t = (1 - np.exp(-np.maximum(z - 7.5, 0) * .017))[..., None]; a = a * (1 - t * .75) + haze * t; br = np.maximum(a - .5, 0); a = a + B(br, 7) * .7 + B(br, 28) * .9 + B(br, 90) * 1.1; amb = B(a, 30) * 1.5 + .02
    q = np.random.RandomState(3); rain = np.zeros((h, w), np.float32)
    for d, n, L, wd, k in ((2.5, 60, 210, 3.2, .13), (5, 300, 120, 1.7, .2), (9, 900, 66, 1.1, .19), (16, 1700, 34, 1., .17)):
        im = Image.new('L', (w * 2, h * 2)); dr = ImageDraw.Draw(im)
        for _ in range(n): x, y, l = q.uniform(-60, w * 2 + 60), q.uniform(-200, h * 2), L * 2 * u * q.uniform(.6, 1.3); dr.line([(x, y), (x - l * .13, y + l)], fill=int(q.uniform(70, 255)), width=max(1, round(wd * 2 * u)))
        r = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; r = gf(r, .5 if d > 4 else 1.6 * u); rain += r * k * (z > d)
    a = a + rain[..., None] * (amb * 1.6 + np.array([.03, .04, .045])); Y, X = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; a *= (1 - .34 * np.clip(X ** 2 * .8 + Y ** 2 * .8, 0, 1.4) ** 1.5)[..., None]; a = np.clip(a, 0, None); a = a / (1 + np.maximum(a - .75, 0) * .55); s = np.clip(a, 0, 1) ** (1 / 2.2); l_ = s.mean(-1, keepdims=True); s = np.clip(l_ + (s - l_) * 1.18, 0, 1); s = s - .16 * s * (1 - s) * (1 - s) * 2; s = s + .16 * (s - .5) * (1 - np.abs(2 * s - 1)); s += q.normal(0, .011, (h, w, 1)); Image.fromarray((np.clip(s, 0, 1) * 255).astype(np.uint8)).save(out); print('graded', out)
def do_contrast(draft):
    g = build((-.74, -.42, .30)); P['holo'].hide_render = True
    def put():
        k = 1.30; g.location = three(-4.7, .235, .50); g.rotation_euler = (0, 0, -pi / 2 + .3); g.scale = (k,) * 3; bpy.context.view_layer.update(); G = g.matrix_world.copy(); M['arc'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.2; P['wall'].default_value = 1.1
        for p, e, c, r_ in P['cab']: light('POINT', G @ P['to'] @ V(p), e * 14, c, r_)
        light('AREA', three(-17, 5, 4), 900, (1, .95, .85), 5, three(-5.5, 2.4, .3)); fire(G, three(-17, 3, 0), ((.80, .32, .16, .13), (1.02, .34, -.10, -.16), (1.32, .3, .05, .10)), 1.0, 700, .1, .95)
        m = Mat('contact'); u = m.node('TexCoord'); c = m.node('Mapping'); c.inputs['Location'].default_value = (-1, -1, 0); c.inputs['Scale'].default_value = (2, 2, 1); gr = m.node('TexGradient', gradient_type='SPHERICAL'); m.l.new(u.outputs['UV'], c.inputs[0]); m.l.new(c.outputs[0], gr.inputs[0]); m.link(m.math('MULTIPLY', m.ramp(gr.outputs[0], [(0., 0.), (.45, 1.)]), .92), 'Alpha'); m.p['Base Color'].default_value = (.03, .015, .01, 1); m.p['Roughness'].default_value = 1.; m.p['Specular IOR Level'].default_value = 0.
        for x, y, w, h in ((-.86, -.55, 1.5, 2.1), (.80, .2, 1.5, 2.1), (1.76, -1.12, 1.8, .8)): o = quad(w, h, 'contact'); o.data.materials.append(m.mat); o.visible_shadow = False; p = G @ V((x, y, 0)); o.matrix_world = T(p.x, p.y, .2682 - .035 * (p.x + 6) + .012) @ RY(.035) @ RZ(-pi / 2 + .3 + (.3 if x > 0 else -.25)) @ RX(-pi / 2) @ Matrix.Scale(k, 4)
        hide_lamps(); shot_box()
    out = f'{OUT}/{"draft_" if draft else ""}contrast.png'
    try: contrast('mecha', out, put, *((600, 450, 20) if draft else (1200, 900, 64)))
    except ValueError:  # a cropped test cannot be composited
        if not os.environ.get('CROP'): raise
        return
    from scipy.ndimage import gaussian_filter as gf  # glow round the arcs and lamps, on top of the kit's picture and under the characters
    L = [np.asarray(Image.open(out[:-4] + e).convert('RGBA'), np.float32) / 255 for e in ('_bg.png', '_real.png', '_fg.png')]; b, a, f = L; h = b.shape[0]; c = b[..., :3] * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]; cy = np.clip((a[..., 2] - a[..., 0] - .25) * 3, 0, 1) * a[..., 3] * (a[..., 2] > .75); gl = sum(gf(cy, s_ * h / 900) * k_ for s_, k_ in ((3, .8), (10, .9))); c = 1 - (1 - c) * (1 - np.clip(gl, 0, .9)[..., None] * np.array([.12, .75, 1.])); c = c * (1 - f[..., 3:]) + f[..., :3] * f[..., 3:]; Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(out)
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a[0] != '-']; draft = '--draft' in sys.argv
    for a in A:
        reset()
        if a == 'hero': hero(draft)
        elif a == 'contrast': do_contrast(draft)
        else: studio(a, draft)
