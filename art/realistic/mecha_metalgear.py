"""Park unit 07 "LONGNECK": a Cold War walking weapons platform built like a snapping turtle, for the park ranger.
python3 mecha_metalgear.py hero front side back contrast [--draft]"""
import sys, random
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
NAME = 'mecha_metalgear'; OUT = f'/work/out/{NAME}'; TMP = f'/tmp/{NAME}'; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
DRAFT = '--draft' in sys.argv; RES = 200 if DRAFT else 340
R = random.Random(7); ROOT = None; M = {}; CELLS = {}

# ------------------------------------------------------------------ materials, all in the space of the root so rust runs down the machine
def rootvec(m, sc=(1, 1, 1)):
    c, q = m.node('TexCoord', object=ROOT), m.node('Mapping'); q.inputs['Scale'].default_value = sc; m.l.new(c.outputs['Object'], q.inputs[0]); return q.outputs[0]
def armour(name, color, chip=.5, grime=.7, rough=.42, primer=(.16, .06, .035), cast=0.):
    m = Mat(name, color, rough); v = rootvec(m); fine = m.noise(7, 10, .72, vec=v); broad = m.noise(.55, 6, .6, vec=v); mid = m.noise(2.1, 8, .68, .4, vec=v)
    tint = m.node('ObjectInfo').outputs['Random']; k = m.math('ADD', m.math('MULTIPLY', tint, .34), m.math('MULTIPLY', broad, .75)); base = m.mix(m.ramp(k, [(.25, 0.), (.85, 1.)]), tuple(c * .62 for c in color), tuple(min(1, c * 1.28 + .012) for c in color))
    base = m.mix(m.math('MULTIPLY', m.ramp(mid, [(.5, 0.), (.7, 1.)]), .45), base, tuple(.5 * c + .5 * g for c, g in zip(color, (.17, .19, .19))))      # chalky, sun-bleached
    e = m.edge(.085); w = m.math('ADD', m.math('MULTIPLY', e, 2.9), fine); hi = 1.06 - .32 * chip
    pr = m.ramp(w, [(hi - .09, 0.), (hi - .07, 1.)]); st = m.ramp(w, [(hi, 0.), (hi + .03, 1.)]); c = m.mix(pr, base, primer); c = m.mix(st, c, (.23, .235, .24))
    streak = m.noise(1.15, 7, .72, vec=rootvec(m, (3.4, 3.4, .28))); s = m.ramp(streak, [(.5, 0.), (.68, 1.)]); rusty = m.ramp(m.noise(1.7, 7, .7, vec=rootvec(m, (3, 3, .22))), [(.54, 0.), (.68, 1.)])
    c = m.mix(m.math('MULTIPLY', s, .62 * grime), c, (.022, .022, .02)); c = m.mix(m.math('MULTIPLY', rusty, .72 * grime), c, (.15, .052, .018))
    ao = m.ramp(m.ao(.45), [(.35, 1.), (.92, 0.)]); c = m.mix(m.math('MULTIPLY', ao, .9 * grime), c, (.016, .014, .012)); m.link(c, 'Base Color')
    m.link(m.math('MULTIPLY', st, .9), 'Metallic'); r = m.math('ADD', m.math('MULTIPLY', fine, .42), rough - .24); r = m.math('SUBTRACT', r, m.math('MULTIPLY', s, .12)); m.link(r, 'Roughness')
    h = m.math('SUBTRACT', m.math('MULTIPLY', mid, .35), pr)
    if cast: h = m.math('ADD', h, m.math('MULTIPLY', m.noise(22, 6, .7, vec=v), cast))
    m.bump(h, .35, .012); return m.mat
def metal(name, color=(.2, .2, .21), rough=.4, rust=.4):
    m = Mat(name, color, rough, 1.); v = rootvec(m); n = m.noise(8, 9, .7, vec=v); r = m.ramp(m.noise(2.3, 9, .74, .5, vec=v), [(.62 - .2 * rust, 0.), (.75 - .1 * rust, 1.)])
    ao = m.ramp(m.ao(.35), [(.3, 1.), (.95, 0.)]); c = m.mix(m.math('MULTIPLY', r, .8), color, (.085, .036, .016)); c = m.mix(m.math('MULTIPLY', ao, .85), c, (.012, .01, .009)); m.link(c, 'Base Color'); m.link(m.math('SUBTRACT', 1., m.math('MULTIPLY', r, .9)), 'Metallic')
    m.link(m.math('ADD', m.math('MULTIPLY', r, .3), m.math('ADD', m.math('MULTIPLY', n, .35), rough - .17)), 'Roughness'); m.bump(n, .25, .008); return m.mat
def materials():
    M['green'] = armour('green', (.105, .122, .094), .95, 1.); M['green2'] = armour('green2', (.047, .058, .056), .85, 1.); M['pale'] = armour('pale', (.2, .21, .175), .55); M['cast'] = armour('cast', (.092, .11, .084), .95, 1., cast=.6)
    M['dark'] = metal('dark', (.055, .058, .062), .5, .35); M['steel'] = metal('steel', (.3, .3, .31), .34, .25); M['chrome'] = metal('chrome', (.62, .63, .65), .16, .0); M['gun'] = metal('gun', (.075, .078, .085), .36, .15); M['rust'] = metal('rust', (.2, .14, .1), .55, .9)
    M['burnt'] = metal('burnt', (.19, .13, .11), .38, .3); M['rubber'] = Mat('rubber', (.014, .014, .015), .62).mat; M['coraltip'] = armour('coraltip', (.42, .085, .045), .3, .6); M['white'] = armour('white', (.42, .42, .38), .4, .8)
    M['lens'] = Mat('lens', (.01, .02, .025), .04, 0., Coat_Weight=1.).mat; M['eye'] = glowing((1., .62, .28), 4.5, 'eye'); M['lure'] = glowing((1., .13, .05), 8, 'lure'); M['cabin'] = glowing((1., .4, .13), 1.1, 'cabin'); M['hot'] = glowing((1., .33, .1), 2., 'hot'); M['strobe'] = glowing((1., .1, .05), 30, 'strobe')
    c = Mat('cloth', (.5, .09, .05), .85); v = rootvec(c); n = c.noise(3, 8, .7, vec=v); c.link(c.mix(c.ramp(n, [(.35, 0.), (.7, 1.)]), (.56, .13, .075), (.2, .035, .025)), 'Base Color'); w = c.node('TexWave'); w.inputs['Scale'].default_value = 30; c.l.new(v, w.inputs[0]); c.bump(w.outputs[0], .2, .005); M['cloth'] = c.mat

# ------------------------------------------------------------------ armour carved from side, front and top drawings
@njit(parallel=True, fastmath=True, cache=True)
def _poly(X, Y, p):
    out = np.empty(len(X), np.float64); n = len(p)
    for i in prange(len(X)):
        x, y = X[i], Y[i]; d = 1e18; s = 1.
        j = n - 1
        for k in range(n):
            ex, ey = p[j, 0] - p[k, 0], p[j, 1] - p[k, 1]; wx, wy = x - p[k, 0], y - p[k, 1]; t = (wx*ex + wy*ey) / (ex*ex + ey*ey); t = min(1., max(0., t)); bx, by = wx - ex*t, wy - ey*t; d = min(d, bx*bx + by*by)
            a, b, c = y >= p[k, 1], y < p[j, 1], ex*wy > ey*wx
            if (a and b and c) or (not a and not b and not c): s = -s
            j = k
        out[i] = s * math.sqrt(d)
    return out
def poly(X, Y, p): return _poly(np.ascontiguousarray(X), np.ascontiguousarray(Y), np.array(p, float))
def wid(ax, v, tab):
    t = np.array(tab, float); w = np.interp(v, t[:, 0], t[:, 1]); g = np.gradient(t[:, 1], t[:, 0]) if len(t) > 2 else np.array([0, 0]); return (ax - w) / np.sqrt(1 + min(1.5, np.abs(g).max())**2 * .4)
def carve(name, side, front=None, top=None, mat='green', k=.05, lines=(), more=None, res=None, pad=.12):
    """side [(y,z)], front half-widths [(z,w)], top half-widths [(y,w)]. lines: (normal, offset) engraved panel gaps. more(P, d) can add or cut."""
    s = np.array(side); wm = min(max(w for _, w in t) for t in (front, top) if t)
    def f(P):
        ax = np.abs(P[:, 0]); d = poly(P[:, 1], P[:, 2], side)
        if front: d = smax(d, wid(ax, P[:, 2], front), k)
        if top: d = smax(d, wid(ax, P[:, 1], top), k)
        if more: d = more(P, d)
        d0 = d
        for n, o in lines: g = np.maximum(np.abs(P @ np.array(n, float) / np.linalg.norm(n) - o) - .022, -(d0 + .06)); d = np.maximum(d, -g)
        return d
    return sculpt(f, (-wm - pad, s[:, 0].min() - pad, s[:, 1].min() - pad), (wm + pad, s[:, 0].max() + pad, s[:, 1].max() + pad), res or RES, name, M[mat])
def frame(a, b, up=(1, 0, 0)):
    """Local z runs a to b, local x follows `up`, so local y is forwards on a part that points down."""
    a, b = Vector(a), Vector(b); z = (b - a).normalized(); x = Vector(up); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = a; return m
def put(objs, m):
    objs = objs if isinstance(objs, (list, tuple)) else [objs]
    for o in objs: o.matrix_world = m @ o.matrix_world
    return objs
def drum(c, r, w, mat='green2', bolt=10, axis=(1, 0, 0), hub='steel'):
    """Bearing housing: rim, recess, hub cap and bolts on both ends."""
    a = Vector(axis).normalized(); c = Vector(c); q = a.to_track_quat('Z', 'Y').to_matrix().to_4x4(); q.translation = c; h = w / 2
    pr = [(0, -h*.8), (r*.34, -h*.8), (r*.34, -h*1.06), (r*.42, -h*1.06), (r*.46, -h*.82), (r*.74, -h*.82), (r*.8, -h), (r*.94, -h), (r, -h*.9), (r, -h*.5), (r*.95, -h*.46), (r*.95, h*.46), (r, h*.5), (r, h*.9), (r*.94, h), (r*.8, h), (r*.74, h*.82), (r*.46, h*.82), (r*.42, h*1.06), (r*.34, h*1.06), (r*.34, h*.8), (0, h*.8)]
    o = [lathe(pr, mat=M[mat], bevel=r*.02)]
    for s in (-1, 1):
        o.append(lathe([(0, 0), (r*.26, 0), (r*.3, -s*r*.1), (0, -s*r*.1)], (0, 0, s*h*.98), mat=M[hub], seg=24))
        for i in range(bolt): t = i / bolt * 2 * math.pi; o.append(rod((r*.6*math.cos(t), r*.6*math.sin(t), s*h*.8), (r*.6*math.cos(t), r*.6*math.sin(t), s*h*.93), r*.055, mat=M[hub], seg=6))
    return put(o, q)
def ram(a, b, r, split=.55): return piston(a, b, r, M['dark'], M['chrome'], split)

# ------------------------------------------------------------------ detail stuck to surfaces by ray casting
def hit(o, d, far=60):
    dg = bpy.context.evaluated_depsgraph_get(); ok, p, n, i, ob, _ = bpy.context.scene.ray_cast(dg, Vector(o), Vector(d).normalized(), distance=far); return (p, n if n.dot(Vector(d)) < 0 else -n, ob) if ok else None
def onto(p, n, up=(0, 0, 1), lift=0.):
    n = Vector(n).normalized(); u = Vector(up); u = (u - n * u.dot(n)); u = u.normalized() if u.length > .05 else n.orthogonal().normalized(); x = u.cross(n); m = Matrix((x, -n, u)).transposed().to_4x4(); m.translation = Vector(p) + n * lift; return m
def hatch(s=.5, mat='green'):   # built facing -y
    return [block((s, .05, s * .8), mat=M[mat], bevel=.02), *[block((s * .16, .09, .07), (x * s * .3, -.02, s * .42), mat=M['dark'], bevel=.01) for x in (-1, 1)], cable([(-s*.15, -.03, -s*.2), (-s*.13, -.11, -s*.2), (s*.13, -.11, -s*.2), (s*.15, -.03, -s*.2)], .014, M['steel'], 12), *bolts([(x*s*.42, -.02, z*s*.32) for x in (-1, 1) for z in (-1, 1)], r=.022, mat=M['steel'])]
def vent(s=.6): return [block((s, .08, s * .62), mat=M['green2'], bevel=.02), *[block((s * .84, .1, .03), (0, -.03, s * (-.22 + .11 * i)), (.6, 0, 0), M['dark'], .006) for i in range(5)]]
def greeble(s=.4):
    o = [block((s, .14 * s + .04, s * R.uniform(.4, .9)), mat=M[R.choice(('green2', 'dark', 'green'))], bevel=.02)]
    for _ in range(3): o.append(block((s * R.uniform(.15, .4), s * R.uniform(.2, .5), s * R.uniform(.12, .4)), (s * R.uniform(-.3, .3), -.05, s * R.uniform(-.25, .25)), mat=M[R.choice(('dark', 'steel', 'green2'))], bevel=.012))
    return o
def rail(w=.7): return [cable([(-w/2, 0, 0), (-w/2, -.13, 0), (-w*.4, -.16, 0), (w*.4, -.16, 0), (w/2, -.13, 0), (w/2, 0, 0)], .022, M['steel'], 20)]
def ladder(n=5, w=.42): return [x for i in range(n) for x in put(rail(w), Matrix.Translation((0, 0, i * .34)))]
def stick(kind, o, d, up=(0, 0, 1), lift=0., only=None):
    h = hit(o, d)
    if h: return put(kind, onto(h[0], h[1], up, lift))
    for k in kind: bpy.data.objects.remove(k)
    return []

def stencil(name, w, h, draw, wear=.5, seed=0):
    """Worn paint picture with alpha."""
    im = Image.new('L', (w, h), 0); draw(ImageDraw.Draw(im), im); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255; y, x = np.mgrid[:h, :w]; P = np.c_[x.ravel() / 60., y.ravel() / 60., np.full(w * h, seed * 3.7)]
    n = (fbm(P, 1.6, 6, .62, seed)).reshape(h, w); a = a * smooth(-.55 + wear * .55, -.35 + wear * .55, n + .1) * (.86 + .14 * np.clip(n * 2 + .5, 0, 1)); f = f'{TMP}/{name}.png'; Image.fromarray(np.dstack([np.full((h, w, 3), 255, np.uint8), (a * 255).astype(np.uint8)])).save(f); return f
def decal(img, o, d, size, up=(0, 0, 1), color=(.55, .55, .48), n=26, lift=.012, rough=.6):
    """Projects a picture along d onto whatever is there."""
    o, d = Vector(o), Vector(d).normalized(); u = Vector(up); u = (u - d * u.dot(d)).normalized(); r = d.cross(u); W, H = size; ny = max(4, int(n * H / W)); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); V = {}
    for i in range(n + 1):
        for j in range(ny + 1):
            h = hit(o + r * W * (i / n - .5) + u * H * (j / ny - .5), d)
            if h: V[i, j] = bm.verts.new(h[0] - d * lift)
    for i in range(n):
        for j in range(ny):
            k = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if all(q in V for q in k) and max((V[a].co - V[b].co).length for a in k for b in k) < 3.2 * W / n:
                f = bm.faces.new([V[q] for q in k])
                for l, q in zip(f.loops, k): l[uv].uv = (q[0] / n, q[1] / ny)
    m = Mat('decal', color, rough); t = m.node('TexImage'); t.image = bpy.data.images.load(img); m.link(t.outputs['Alpha'], 'Alpha'); s = m.ramp(m.noise(1.2, 7, .7, vec=rootvec(m, (3.4, 3.4, .28))), [(.45, 0.), (.7, 1.)]); m.link(m.mix(m.math('MULTIPLY', s, .6), color, (.03, .03, .025)), 'Base Color')
    me = bpy.data.meshes.new('decal'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('decal', me); bpy.context.collection.objects.link(ob); me.materials.append(m.mat); ob.visible_shadow = False; return ob
def font(s): return ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', s)
def text(t, s, cut=True):
    def d(D, im):
        w, h = im.size; D.multiline_text((w / 2, h / 2), t, 255, font(s), 'mm', s * .1, 'center')
        if cut:
            for x in range(int(s * .32), w, int(s * .62)): D.rectangle((x, 0, x + max(2, s * .035), h), 0)
    return d
def star(D, im):
    w = im.size[0]; c = w / 2; p = [(c + math.sin(i * math.pi / 5) * w * (.47 if i % 2 == 0 else .19), c - math.cos(i * math.pi / 5) * w * (.47 if i % 2 == 0 else .19)) for i in range(10)]; D.polygon(p, 255)
    for i in range(5): t = (i * 2 + 1) * math.pi / 5; D.line((c, c, c + math.sin(t) * w * .3, c - math.cos(t) * w * .3), 0, int(w * .03))
def tally(D, im):
    """Hatchlings saved, painted like bomber mission marks."""
    for i in range(27):
        x, y = 34 + (i % 9) * 56, 40 + (i // 9) * 66
        if i > 24: continue
        D.ellipse((x - 13, y - 16, x + 13, y + 16), 255); D.ellipse((x - 7, y - 29, x + 7, y - 15), 255); D.polygon([(x - 9, y - 10), (x - 27, y + 2), (x - 24, y + 9), (x - 9, y)], 255); D.polygon([(x + 9, y - 10), (x + 27, y + 2), (x + 24, y + 9), (x + 9, y)], 255); D.polygon([(x - 9, y + 9), (x - 18, y + 20), (x - 5, y + 14)], 255); D.polygon([(x + 9, y + 9), (x + 18, y + 20), (x + 5, y + 14)], 255); D.line((x, y - 14, x, y + 14), 0, 3)

# ------------------------------------------------------------------ the shell: a dome of stepped armour scutes, like growth rings
A, B, YC, ZR, HD = 4.8, 5.5, .6, 8.8, 2.95
def dome(x, y): r = math.sqrt((x / A)**2 + ((y - YC) / B)**2); return ZR + HD * (1 - min(r, .86)**2.3) - max(0, r - .86) * 1.9
def rim(t, r): return (A * r * math.sin(t), YC - B * r * math.cos(t))
def scute(pts, peak=.7, back=(.0, .25), mat='green', steps=4, thick=.22, gap=.05):
    """pts: outline seen from above. Terraces climb to a ridge pushed backwards and outwards."""
    P = np.array(pts, float); c = P.mean(0); e = c + np.array(back) * (np.ptp(P, 0).max() * .5); n = len(P); L = np.linalg.norm(P - c, axis=1, keepdims=True); P = c + (P - c) * (1 - gap / L); rings = []
    def ring(s, z): q = c + (e - c) * (1 - s) + (P - c) * s; return [(a, b, dome(a, b) + z) for a, b in q]
    rings.append(ring(.97, -thick)); rings.append(ring(1, -.03))
    for i in range(steps): s0 = 1 - .8 * (i + .12) / steps; s1 = 1 - .8 * (i + 1) / steps; h = peak * (i / steps)**1.15; h1 = peak * ((i + .72) / steps)**1.15; rings.append(ring(s0, h + .035)); rings.append(ring(s1, h1 + .035))
    rings.append(ring(.12, peak)); bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rings]
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    bm.faces.new(V[-1]); bm.faces.new(V[0][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    from kit import _obj
    return _obj(bm, 'scute', M[mat], .022, 2, 25)
def shell():
    o = []; ys = [-4.45, -2.75, -.75, 1.25, 3.15, 5.0]; mid = [(ys[i] + ys[i+1]) / 2 for i in range(5)]; th = [.42, .93, 1.42, 1.93, 2.5]; I = .8
    for i in range(5):
        h = 1.55 - .1 * abs(i - 2); w = [1.0, 1.1, 1.1, 1.05, .85, .6]; o.append(scute([(-w[i], ys[i]), (w[i], ys[i]), (h, mid[i]), (w[i+1], ys[i+1]), (-w[i+1], ys[i+1]), (-h, mid[i])], [.12, .12, .2, 1.0, .85][i], (0, .5)))
    hatches = {(1, 1), (-1, 1), (-1, 3)}
    for s in (1, -1):
        for i in range(4):
            a, b = 1.55 - .1 * abs(i - 2), 1.55 - .1 * abs(i - 1); w = [1.0, 1.1, 1.1, 1.05, .85, .6][i + 1]; arc = [rim(th[i] + (th[i+1] - th[i]) * k / 3, I) for k in range(4)]
            P = [(a, mid[i]), *arc, (b, mid[i+1]), (w, ys[i+1])]; P = [(s * x, y) for x, y in P]; sc = scute(P, [.8, 1.1, 1.2, .95][i], (s * .28, .45), steps=5)
            if (s, i) in hatches: o += cell(sc, P, s, i)
            else: o.append(sc)
        N = 11
        for i in range(N):
            t0 = .36 + (math.pi - .42) * i / N; t1 = .36 + (math.pi - .42) * (i + 1) / N; q = smooth(1.3, 2.7, (t0 + t1) / 2); out = 1.07 + .03 * R.random()
            if s < 0 and i == 4: continue                                           # one marginal plate shot away
            P = [rim(t0, .815), rim(t0, out - .02), rim(t0 + (t1 - t0) * .72, out + .05 + .17 * float(q)), rim(t1, out), rim(t1, .815)]; o.append(scute([(s * x, y) for x, y in P], .2 + .22 * float(q), (s * .3 * math.sin(t0), -.3 * math.cos(t0)), steps=3, thick=.3, mat='green' if R.random() < .8 else 'green2'))
    r = [(rr * 1., ZR - .3 + HD * (1 - rr**2.3)) for rr in np.linspace(0, 1.02, 14)]; d = lathe([(x, z) for x, z in r] + [(1.02, ZR - .6), (0, ZR - .6)], mat=M['dark'], seg=64); d.matrix_world = Matrix.Translation((0, YC, 0)) @ Matrix.Diagonal((A, B, 1, 1)) @ d.matrix_world; o.append(d)
    # front mantle under which the neck disappears
    for s in (1, -1): o.append(hull([(s*x, y, z) for x, y, z in [(.1, -4.75, 9.95), (1.95, -4.45, 9.5), (.1, -4.2, 10.75), (1.6, -3.9, 10.35), (2.1, -4.05, 9.35), (.1, -4.2, 9.9), (1.6, -3.7, 9.4)]], M['green'], .03))
    return o
def cell(sc, P, s, i):
    """Missile well under one open shell scute."""
    c = np.mean(P, 0); z = dome(*c); g = .05; nx = (dome(c[0] + g, c[1]) - dome(c[0] - g, c[1])) / (2*g); ny = (dome(c[0], c[1] + g) - dome(c[0], c[1] - g)) / (2*g); n = Vector((-nx, -ny, 1)).normalized(); f = Vector((0, -1, 0)); f = (f - n * f.dot(n)).normalized(); x = f.cross(n); m = Matrix((x, -f, n)).transposed().to_4x4(); m.translation = Vector((c[0], c[1], z)); o = []; CELLS[s, i] = m.copy()
    o += put([block((1.62, 1.5, .5), (0, 0, -.12), mat=M['green2'], bevel=.03)], m)
    for a in range(3):
        for b in range(2):
            px, py = (a - 1) * .5, (b - .5) * .66; fired = (a + b * 3 + i) % 5 == 0; tube = [lathe([(.16, .05), (.205, .05), (.215, .1), (.215, .26), (.195, .28), (.165, .26), (.165, -.2)], (px, py, .1), mat=M['steel'], seg=28), lathe([(0, .0), (.165, .0)], (px, py, .06), mat=M['rubber'], seg=20)]
            if not fired: tube += [lathe([(.14, 0), (.14, .22), (.12, .36), (.075, .5), (.03, .58), (0, .6)], (px, py, .12), mat=M['white'], seg=24), lathe([(.142, .2), (.142, .25)], (px, py, .12), mat=M['coraltip'], seg=24), lathe([(.077, .5), (.03, .582), (0, .605)], (px, py, .12), mat=M['coraltip'], seg=20)]
            o += put(tube, m)
    o += put([y for q in (-1, 1) for y in (block((.1, 1.6, .75), (q * .84, 0, .02), mat=M['green'], bevel=.02), block((1.7, .1, .7), (0, q * .8, 0), mat=M['green'], bevel=.02))], m)
    # the scute itself swings back on its rear edge
    h0, h1 = Vector((*P[4], dome(*P[4]) + .05)), Vector((*P[5], dome(*P[5]) + .05)); ax = (h1 - h0).normalized(); hm = (h0 + h1) / 2; q = Vector((c[0], c[1], z)); rot = max((Matrix.Translation(hm) @ Matrix.Rotation(math.radians(e), 4, ax) @ Matrix.Translation(-hm) for e in (68, -68)), key=lambda M4: (M4 @ q).z); lid = [sc]
    under = scute(P, -.12, (0, 0), 'pale', 2, .3, .22); lid.append(under)
    q = Vector((c[0], c[1], z - .3)); put(lid, rot); o += lid
    for dx in (-.86, .86): o += ram(m @ Vector((dx, -.1, .2)), rot @ (m @ Vector((dx * .75, .1, -.12))), .05)
    return o

# ------------------------------------------------------------------ head: beak, brow, gape
def head():
    up = [(-4.62, -1.02), (-4.72, -.35), (-4.55, .3), (-4.1, .66), (-3.3, .86), (-2.55, 1.32), (-1.7, 1.55), (-.5, 1.5), (.25, 1.15), (.35, -.1), (-.3, -.42), (-1.5, -.3), (-2.6, -.02), (-3.5, -.08), (-4.0, -.22), (-4.3, -.48)]
    def soc(P, d):
        Q = mirror(P); d = smax(d, -box(Q, (1.52, -2.62, .56), (.6, .5, .2), .08, (0, -.1, .35)), .05)       # eye slot
        d = smax(d, -box(Q, (.62, -4.35, .3), (.16, .28, .07), .04, (.5, 0, .3)), .03)                     # nostril intake
        d = smax(d, -box(Q, (1.95, -1.2, .3), (.25, .55, .42), .06), .04)                                  # cheek recess
        d = smax(d, -cap(P, (-.5, -3.9, 1.0), (.75, -3.5, .72), .09, .05), .04)                             # scar across the beak
        g = np.abs(np.sin(P[:, 1] * 9)); return d + .0 * g
    o = [carve('head', up, [(-1.1, .75), (-.45, 1.5), (.1, 1.72), (.6, 1.6), (1.05, 1.12), (1.55, .62)], [(-4.75, .2), (-4.45, .5), (-3.7, .86), (-2.9, 1.22), (-2.1, 1.66), (-.9, 1.72), (.35, 1.25)], 'cast', .1, [((0, 1, .15), -3.35), ((0, 1, -.3), -1.75), ((0, 1, .0), -.55), ((1, 0, 0), 0)], soc)]
    # brow plates and crest: the angry line
    for s in (1, -1):
        o.append(hull([(s*x, y, z) for x, y, z in [(.62, -3.45, .98), (1.38, -3.02, .72), (1.92, -2.0, .92), (1.98, -1.0, 1.0), (1.1, -.55, 1.72), (.55, -1.9, 1.72), (1.28, -3.0, .9), (1.84, -2.0, 1.08), (1.9, -1.0, 1.18)]], M['green'], .03))
        o.append(hull([(s*x, y, z) for x, y, z in [(1.66, -1.9, .12), (1.86, -.9, .3), (1.84, -.2, .1), (1.6, -.1, -.62), (1.5, -1.3, -.5), (1.76, -1.0, -.42), (1.95, -.6, -.1)]], M['green2'], .03))
        e = Matrix.Translation((s * 1.3, -2.92, .55)) @ Matrix.Rotation(s * .62, 4, 'Z') @ Matrix.Rotation(-s * .2, 4, 'Y'); o += put([block((.92, .3, .36), (0, .12, 0), mat=M['gun'], bevel=.04), block((.74, .05, .075), (0, -.04, .05), mat=M['eye'], bevel=.02), *[block((.035, .1, .13), (x, -.05, .05), mat=M['gun'], bevel=.006) for x in (-.2, 0.02, .2)], block((.8, .14, .05), (0, -.07, .13), (.3, 0, 0), M['steel'], .01), *[lathe([(0, .03), (.05, .03), (.065, 0), (.065, .08)], (x, -.03, -.09), (math.pi / 2, 0, 0), M['lens'], 20) for x in (-.24, -.08, .08)]], e)
        for i in range(3): o.append(hull([(s*x, y + i * .62, z) for x, y, z in [(.42, -1.75, 1.5), (.72, -1.7, 1.38), (.5, -1.05, 1.95 + .08 * i), (.44, -1.2, 1.5), (.74, -1.15, 1.35)]], M['green2'], .02))
        o += drum((s * 1.62, -.55, -.38), .42, .5, 'green2', 8)
    # beak edge: bare forged steel
    ed = [(-4.76, -1.1), (-4.84, -.4), (-4.7, .05), (-4.52, -.25), (-4.05, -.12), (-3.5, .02), (-2.7, .1), (-2.65, -.1), (-3.5, -.2), (-4.0, -.36), (-4.32, -.6)]
    o.append(carve('beak', ed, None, [(-4.85, .16), (-4.45, .54), (-3.7, .9), (-2.9, 1.25), (-2.5, 1.45)], 'steel', .05, more=lambda P, d: smax(d, -(np.abs(P[:, 0]) - np.interp(P[:, 1], [-4.55, -4.35, -3.7, -2.5], [-.6, .1, .6, 1.2])), .05)))
    # inside the upper jaw: a small armoured cab with a lit window, seen only when the mouth is open
    o += [block((2.0, 2.5, .5), (0, -1.75, -.35), mat=M['dark'], bevel=.05), block((1.5, .3, .62), (0, -2.1, -.72), (-.3, 0, 0), M['green2'], .04, (.9, 1)), *[block((.34, .05, .13), (x, -2.27, -.72), (-.3, 0, 0), M['cabin'], .01) for x in (-.45, 0, .45)]]
    for x in (-.75, .75): o += [cable([(x, -.2, -.5), (x * 1.1, -1.2, -.75), (x * .9, -2.4, -.45), (x * .8, -3.2, -.3)], .045, M['rubber']), cable([(x * .7, -.2, -.4), (x * .7, -1.6, -.7), (x * .5, -3.4, -.25)], .03, M['steel'])]
    # lower jaw, hinged at the cheek drums
    lo = [(.25, .0), (.1, -.72), (-1.0, -.98), (-2.3, -.86), (-3.3, -.6), (-3.95, -.2), (-4.12, .28), (-3.9, .3), (-3.7, .02), (-3.2, -.1), (-1.5, -.14), (-.6, .12)]
    jaw = [carve('jaw', lo, [(-1.0, .8), (-.6, 1.25), (0, 1.45), (.3, 1.4)], [(-4.15, .14), (-3.8, .48), (-3.0, .9), (-1.9, 1.32), (-.6, 1.5), (.25, 1.35)], 'cast', .08, [((0, 1, 0), -2.7), ((0, 1, .2), -1.1)], lambda P, d: smax(d, -smax(smax(np.abs(P[:, 0]) - np.interp(P[:, 1], [-3.8, -3, -1.9, 0], [.25, .68, 1.08, 1.15]), -(P[:, 2] + .5), .05), P[:, 1] + .3, .05), .05))]
    jaw += [carve('jawedge', [(-4.2, .36), (-4.0, .44), (-3.75, .1), (-3.2, .0), (-2.2, -.02), (-2.2, -.16), (-3.2, -.16), (-3.95, -.12)], None, [(-4.2, .14), (-3.8, .52), (-3.0, .94), (-2.2, 1.24)], 'steel', .04, more=lambda P, d: smax(d, -(np.abs(P[:, 0]) - np.interp(P[:, 1], [-4.05, -3.85, -3, -2.2], [-.6, .12, .74, 1.05])), .04))]
    jaw += [cable([(x * (1 + .2 * abs(x)), -.4, -.35), (x, -1.4, -.44), (x * .8, -2.4, -.42)], .06, M['rubber']) for x in (-.7, -.45, .45, .7)] + [block((.9, 1.8, .16), (0, -1.6, -.44), mat=M['dark'], bevel=.03), *[block((1.0, .08, .1), (0, -.9 - .28 * i, -.38), mat=M['steel'], bevel=.01) for i in range(6)]]
    jaw += [cable([(0, -1.8, -.4), (0, -2.4, -.22), (0, -2.8, -.05), (0, -3.05, .0)], .075, M['dark']), lathe([(0, 0), (.15, 0), (.19, .06), (.19, .2), (.15, .24)], (0, -3.02, -.0), (math.pi / 2 - .25, 0, 0), M['gun'], 24), ball(.14, M['lure'], (0, -3.24, .05), (1, .6, 1))]     # the snapper's lure: a coral designator lamp on its tongue
    for s in (1, -1): jaw += [*bolts([(s * (1.18 + .1 * i), -2.4 + .45 * i, -.5) for i in range(4)], (s, 0, 0), .05, M['steel']), hull([(s*x, y, z) for x, y, z in [(1.1, -2.6, -.5), (1.42, -1.6, -.45), (1.4, -.7, -.5), (1.05, -.7, -.95), (1.0, -2.2, -.85), (1.2, -1.4, -.95)]], M['green'], .03)]
    piv = Matrix.Translation((0, -.45, -.4)); put(jaw, piv @ Matrix.Rotation(math.radians(27), 4, 'X') @ piv.inverted()); o += jaw
    for s in (1, -1): o += ram((s * 1.72, .1, .15), (s * 1.42, -1.25, -1.15), .085, .5)
    # crown furniture
    o += [*put(hatch(.7, 'green'), onto((0, -1.1, 1.56), (0, .05, 1), (0, 1, 0))), rod((-.35, -.3, 1.45), (-.42, -.1, 3.1), .018, .006, M['gun']), rod((.95, -.35, 1.3), (1.05, -.15, 2.4), .015, .006, M['gun'])]
    return o
def neck(a, b):
    o = []; a, b = Vector(a), Vector(b); L = (b - a).length; m = frame(a, b)
    pr = []; n = 26
    for i in range(n + 1): pr.append((1.0 + (.12 if i % 2 else 0), L * i / n))
    o += put([lathe([(0, 0)] + pr + [(0, L)], mat=M['rubber'], seg=40)], m)
    for i in range(3):
        z = L * (.12 + .3 * i); r = 1.42 - .1 * i; seg = [lathe([(r - .12, 0), (r, .04), (r + .05, .3), (r - .03, .5), (r - .16, .5)], (0, 0, z), mat=M['green'], seg=8, bevel=.02)]; o += put(seg, m @ Matrix.Rotation(math.pi / 8, 4, 'Z'))
        for k in range(8): t = k * math.pi / 4; o += put(bolts([((r + .0) * math.cos(t) * .96, (r + .0) * math.sin(t) * .96, z + .2)], (math.cos(t), math.sin(t), 0), .06, M['steel']), m)
    for s in (1, -1):
        o += ram(m @ Vector((s * 1.45, -.5, -.2)), m @ Vector((s * 1.25, -.55, L * 1.0)), .13); o += ram(m @ Vector((s * 1.2, .9, -.1)), m @ Vector((s * 1.05, .95, L * .95)), .1)
        for k in range(3): o.append(cable([m @ Vector((s * (.6 + .25 * k), 1.0, 0)), m @ Vector((s * (.7 + .28 * k), 1.55 - .2 * k, L * .5)), m @ Vector((s * (.5 + .22 * k), 1.0, L))], .055 - .01 * k, M['rubber']))
    return o

# ------------------------------------------------------------------ legs
def leg(s, hip, knee, hock, ankle, yaw=0.):
    o = []; hip, knee, hock, ankle = map(Vector, (hip, knee, hock, ankle))
    o += drum(hip, 1.28, 1.7, 'green2', 14); o += drum(knee, .72, 2.0, 'green2', 10); o += drum(hock, .66, 1.75, 'green2', 10); o += drum(ankle, .55, 1.9, 'green2', 8)
    # thigh
    L = (knee - hip).length; m = frame(hip, knee); th = [(-1.5, -.5), (-1.1, -1.25), (.7, -1.35), (1.42, -.4), (1.4, .9), (1.05, L * .78), (.7, L - .12), (-.4, L - .3), (-.85, L * .7), (-1.45, .9)]
    o += put([carve('thigh', th, [(-1.4, .55), (-.5, .98), (.5, 1.22), (L * .6, 1.08), (L, .72)], None, 'green', .1, [((0, .25, 1), .35), ((0, -.2, 1), L * .62), ((0, 1, .12), .55)], lambda P, d: smax(d, -box(mirror(P), (1.2, -.35, 1.3), (.14, .42, .5), .05), .04)), block((1.1, .6, L * .6), (0, -.95, L * .45), mat=M['dark'], bevel=.05)], m)
    o += put([hull([(s*x, y, z) for x, y, z in [(.95, -1.0, -.9), (.95, .9, -1.0), (1.02, 1.2, .3), (1.05, -1.1, .5), (1.4, -.6, -.6), (1.42, .6, -.65), (1.42, .75, .3), (1.4, -.7, .35), (1.0, .8, 1.5), (1.25, .5, 1.2), (1.0, -.7, 1.3), (1.25, -.45, 1.0)]], M['green'], .04), *bolts([(s * 1.41, y, z) for y in (-.5, .5) for z in (-.45, .2)], (s, 0, 0), .07, M['steel'])], m)
    # knee cap, spiked like the front of a shell
    o.append(hull([tuple(knee + Vector(p)) for p in [(-.62, -.45, .75), (.62, -.45, .75), (-.78, -.7, .1), (.78, -.7, .1), (-.5, -.6, -.75), (.5, -.6, -.75), (-.2, -1.25, .25), (.2, -1.25, .25), (-.6, -.2, .5), (.6, -.2, .5), (-.5, -.2, -.6), (.5, -.2, -.6)]], M['green'], .04))
    # shin
    L = (hock - knee).length; m = frame(knee, hock); sh = [(-.5, .1), (.35, .25), (1.02, .75), (1.12, 1.5), (.85, L * .7), (.62, L - .35), (-.3, L - .2), (-.72, L * .72), (-1.25, L * .42), (-1.15, .9)]
    o += put([carve('shin', sh, [(0, .7), (.8, 1.05), (L * .5, 1.0), (L, .6)], None, 'green', .09, [((0, .5, 1), 1.55), ((0, -.35, 1), L * .72), ((1, 0, 0), .42), ((1, 0, 0), -.42)], lambda P, d: smax(d, -box(mirror(P), (1.06, -.35, L * .45), (.16, .3, .6), .05), .04)), block((.9, 1.3, L * .95), (0, 0, L * .5), mat=M['dark'], bevel=.05)], m)
    # jump jet on the calf
    o += put(nozzle(.42, .8), m @ Matrix.Translation((0, -1.15, L * .55)) @ Matrix.Rotation(math.radians(38), 4, 'X') )
    # metatarsal
    L = (ankle - hock).length; m = frame(hock, ankle); me = [(-.62, .1), (.4, .15), (.78, .8), (.8, L * .7), (.55, L - .1), (-.45, L - .05), (-.72, L * .7), (-.85, .8)]
    o += put([carve('meta', me, [(0, .5), (.8, .78), (L * .7, .84), (L, .6)], None, 'green2', .08, [((0, .3, 1), L * .5)]), block((1.2, .9, L), (0, 0, L * .5), mat=M['dark'], bevel=.05)], m)
    # hydraulics across the joints
    f = lambda A, Bb, t, x, y: frame(A, Bb) @ Vector((x, y, t * (Bb - A).length))
    for x in (-.55, .55): o += ram(f(hip, knee, .45, x, -1.25), f(knee, hock, .38, x, -1.2), .15, .56); o += ram(f(knee, hock, .62, x, .95), f(hock, ankle, .62, x, .9), .12, .5); o += ram(f(knee, hock, .9, x * .9, -.75), f(hock, ankle, .85, x, -.85), .11)
    for k in range(4): x = (-.33 + .22 * k); o.append(cable([f(hip, knee, .7, x, -1.1), f(hip, knee, 1.05, x * 1.3, -1.35 - .12 * k), f(knee, hock, .3, x, -1.3)], .05, M['rubber'])); o.append(cable([f(knee, hock, .8, x, .75), f(knee, hock, 1.08, x * 1.3, 1.05 + .08 * k), f(hock, ankle, .35, x, .85)], .04, M['rubber']))
    o += foot(ankle, s, yaw); return o
def foot(c, s, yaw):
    """Three broad toes and a heel spur, a webbed turtle foot in cast steel."""
    o = [hull([(x, y, z) for x, y, z in [(-1.15, -1.0, 0.05), (1.15, -1.0, .05), (-1.0, 1.0, .05), (1.0, 1.0, .05), (-1.15, -1.0, .42), (1.15, -1.0, .42), (-.72, -.55, 1.12), (.72, -.55, 1.12), (-.62, .55, 1.12), (.62, .55, 1.12), (-1, 1, .4), (1, 1, .4)]], M['green'], .05)]
    toe = [(-2.35, .02), (-2.3, .3), (-1.5, .72), (-.4, .98), (.35, .85), (.35, .02)]
    for a, l, x in ((-.62, .95, -.85), (0, 1.15, 0), (.62, .95, .85)):
        t = [carve('toe', toe, [(0, .56), (.5, .5), (1, .3)], [(-2.4, .34), (-1.4, .52), (.4, .42)], 'green', .06, [((0, 1, .25), -1.0)], res=RES // 2), hull([(-.3, -2.0, .02), (.3, -2.0, .02), (-.26, -2.0, .5), (.26, -2.0, .5), (0, -3.15, .0), (-.1, -2.75, .32), (.1, -2.75, .32), (-.3, -2.3, .52), (.3, -2.3, .52)], M['steel'], .03), *ram((-.0, -.2, 1.15), (0, -1.45, .78), .1)]
        o += put(t, Matrix.Translation((x, -.45, 0)) @ Matrix.Rotation(a * -1, 4, 'Z') @ Matrix.Diagonal((1, l, 1, 1)))
    o += [hull([(-.4, .7, .02), (.4, .7, .02), (-.32, .8, .75), (.32, .8, .75), (0, 2.35, .0), (-.1, 1.9, .4), (.1, 1.9, .4)], M['steel'], .04)]
    return put(o, Matrix.Translation((c[0], c[1], 0)) @ Matrix.Rotation(yaw, 4, 'Z'))
def nozzle(r, l):
    """Bell nozzle opening along +z... built pointing down its own -y after placing."""
    pr = [(r*.42, 0), (r*.5, l*.12), (r*.62, l*.35), (r*.84, l*.7), (r, l), (r*1.05, l), (r*1.05, l*.93), (r*.92, l*.72), (r*.74, l*.42), (r*.62, l*.1), (r*.72, -l*.02), (r*.72, -l*.3), (0, -l*.3)]; o = [lathe(pr, mat=M['burnt'], seg=48)]
    for i in range(18): t = i / 18 * 2 * math.pi; o.append(rod((r*.68*math.cos(t), r*.68*math.sin(t), l*.1), (r*1.02*math.cos(t), r*1.02*math.sin(t), l*.9), r*.028, mat=M['dark'], seg=8))
    o += [lathe([(r*.9, l*.62), (r*.97, l*.62), (r*.97, l*.68), (r*.92, l*.7)], mat=M['steel'], seg=40), lathe([(0, l*.1), (r*.44, l*.1)], mat=M['hot'], seg=24)]
    return put(o, Matrix.Rotation(math.pi / 2, 4, 'X'))

# ------------------------------------------------------------------ guns
def rotary(L=3.4, r=.3, n=6):
    """Six-barrel gun pointing to -y."""
    o = [lathe([(0, 0), (r*1.35, 0), (r*1.5, .15), (r*1.5, .7), (r*1.25, .85), (r*1.25, 1.2), (r*.9, 1.3), (0, 1.3)], mat=M['gun'], seg=32, bevel=.015)]
    for i in range(n): t = i / n * 2 * math.pi; x, y = r*.68*math.cos(t), r*.68*math.sin(t); o += [lathe([(.05, 0), (r*.235, 0), (r*.235, L - 1.3), (r*.14, L - 1.3), (r*.14, L - 1.6)], (x, y, 1.3), mat=M['gun'], seg=16)]
    for z in (1.9, L * .78, L - .12): o.append(lathe([(r*.3, 0), (r*1.0, 0), (r*1.0, .09), (r*.3, .09)], (0, 0, z), mat=M['steel'], seg=28, bevel=.01))
    o += [block((r*2.6, r*2.2, 1.1), (0, -r * .5, .1), mat=M['green2'], bevel=.04), rod((r*1.1, r*.9, -.3), (r*1.1, r*.9, .9), r*.42, mat=M['dark'])]
    return put(o, Matrix.Rotation(math.pi / 2, 4, 'X'))
def main_gun():
    """Spine gun: the breech lies along the keel of the shell and the barrel clears the head."""
    zc = 12.25; o = []; m = Matrix.Translation((0, -1.2, zc)) @ Matrix.Rotation(math.radians(2.0), 4, 'X')
    side = [(-3.1, -.42), (-3.2, .1), (-2.5, .5), (-.9, .62), (.5, .6), (1.3, .2), (1.6, -.55), (1.0, -1.0), (-1.5, -1.0)]
    o += put([carve('breech', side, [(-1.0, .86), (-.2, .8), (.3, .62), (.65, .36)], [(-3.2, .46), (-2.2, .7), (0, .84), (1.0, .76), (1.6, .5)], 'green', .07, [((0, 1, .0), -1.4), ((0, 1, .3), .5)], lambda P, d: smax(d, -box(mirror(P), (.82, -.5, .0), (.2, .55, .2), .04), .03))], m)
    b = lambda y, r: (r, y); q = [(0, 0), (.55, 0), (.58, .1), (.58, .55), (.48, .65), (.4, .7), (.4, 1.9), (.44, 1.95), (.44, 2.05), (.37, 2.1), (.36, 3.7), (.42, 3.75), (.5, 3.9), (.5, 4.75), (.42, 4.95), (.32, 5.0), (.3, 7.5), (.3, 7.55), (.46, 7.6), (.46, 7.75), (.4, 7.8), (.4, 8.05), (.46, 8.1), (.46, 8.25), (.4, 8.3), (.4, 8.6), (.44, 8.65), (.44, 8.8), (.19, 8.8), (.19, 8.0)]
    bar = [lathe(q, mat=M['gun'], seg=40, bevel=.01), *[lathe([(.41, z), (.43, z), (.43, z + .06), (.41, z + .06)], mat=M['steel'], seg=32) for z in (.85, 1.2, 1.55, 2.4, 2.9, 3.4)], lathe([(0, 8.1), (.2, 8.1)], mat=M['rubber'])]
    for s in (1, -1): bar += [block((.3, .14, .95), (s * .38, 0, 8.02), mat=M['gun'], bevel=.02), *[block((.12, .3, .11), (s * .44, 0, 7.75 + .22 * i), mat=M['rubber'], bevel=.01) for i in range(3)]]
    bar += [rod((0, .52, -.5), (0, .52, 2.6), .14, mat=M['dark'], bevel=.02), rod((0, .52, 2.6), (0, .5, 3.0), .09, mat=M['chrome']), block((.3, .3, .2), (0, .45, 3.0), mat=M['gun'], bevel=.02)]
    o += put(bar, m @ Matrix.Translation((0, -3.0, .02)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    # coaxial searchlight and sight box
    o += put([block((.5, .7, .42), (-.86, -1.9, .4), mat=M['green2'], bevel=.03), lathe([(0, .02), (.15, .02), (.19, .0), (.19, .12)], (-.86, -2.24, .4), (math.pi / 2, 0, 0), M['lens'], 24), lathe([(0, .1), (.1, .22), (.28, .3), (.31, .42), (.28, .42)], (.88, -1.9, .4), (math.pi / 2, 0, 0), M['green2'], 32), *put(ladder(4), onto((0, 1.55, -.5), (0, 1, .3)))], m)
    return o, m @ Vector((0, -7.2, 0))
def dish():
    """Tracking dish on a lattice mast at the back of the shell."""
    b = Vector((2.35, 3.5, 11.0)); o = []; q = [Vector((x, y, 0)) for x, y in ((-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3))]
    for i in range(4): o += [rod(b + q[i], b + q[i] * .6 + Vector((0, 0, 1.7)), .04, mat=M['steel'], seg=10), *[rod(b + q[i] * (1 - .12 * k) + Vector((0, 0, .42 * k)), b + q[(i+1) % 4] * (.88 - .12 * k) + Vector((0, 0, .42 * (k + 1))), .022, mat=M['steel'], seg=8) for k in range(4)]]
    d = [lathe([(.0, 0), (.5, .1), (.95, .36), (1.3, .72), (1.36, .72), (.98, .3), (.5, .03), (0, -.06)], mat=M['pale'], seg=48), *[cable([(math.cos(t) * r, math.sin(t) * r, .4 * r * r - .1) for r in (.15, .5, .9, 1.33)], .022, M['steel'], 14) for t in np.arange(12) * math.pi / 6], lathe([(0, 1.25), (.1, 1.25), (.14, 1.05), (0, 1.0)], mat=M['gun'], seg=20), *[rod((1.2 * math.cos(t), 1.2 * math.sin(t), .62), (.08 * math.cos(t), .08 * math.sin(t), 1.15), .018, mat=M['steel'], seg=8) for t in (.5, 2.6, 4.7)], block((.5, .4, .4), (0, 0, -.25), mat=M['green2'], bevel=.03)]
    o += put(d, Matrix.Translation(b + Vector((0, -.1, 2.1))) @ Matrix.Rotation(math.radians(24), 4, 'Z') @ Matrix.Rotation(math.radians(74), 4, 'X')); o += drum(b + Vector((0, 0, 1.75)), .3, .7, 'dark', 6)
    return o

# ------------------------------------------------------------------ flippers, tail, hull
def flipper(s, root, tip, broken=False):
    root, tip = Vector(root), Vector(tip); o = drum(root, .95, 1.5, 'green2', 12, axis=(s, -.15, .1)); m = frame(root, tip, (0, -1, .15) if False else (s * .5, -.62, .6)); L = (tip - root).length
    # local z along the flipper, local x is the thin way, local y the chord
    e = -1 if m.to_3x3().col[1].y > 0 else 1; ed = [(e * .75, .2), (e * 1.3, L * .2), (e * 1.42, L * .4), (e * 1.05, L * .62), (e * .35, L * .84), (-e * .6, L), (-e * .9, L * .96), (-e * .85, L * .74), (-e * 1.3, L * .5), (-e * 1.6, L * .25), (-e * .8, .1)]
    if broken: ed = ed[:4] + [(e * .5, L * .76), (e * .1, L * .7), (-e * .2, L * .82), (-e * .5, L * .72), (-e * .8, L * .74)] + ed[-3:]
    def holes(P, d):
        for y, z, r in ((e * .3, L * .5, .13), (e * .1, L * .56, .07), (-e * .55, L * .42, .09)): d = smax(d, -(np.hypot(P[:, 1] - y, P[:, 2] - z) - r * (1 + .3 * np.sin(5 * np.arctan2(P[:, 1] - y, P[:, 2] - z)))), .02)
        return d
    fan = [((0, 1, .28 * k), .18 * k * e + (L * .5) * .28 * k / math.hypot(1, .28 * k)) for k in (-1.6, -.5, .6, 1.8)] + [((0, .15, 1), L * .27), ((0, -.2, 1), L * .56)]
    o += put([carve('flipper', ed, [(0, .34), (L * .3, .27), (L * .7, .15), (L, .06)], None, 'green', .05, fan, holes if broken else None)], m)
    for k in range(4): z = L * (.24 + .12 * k); y = e * (1.3 - .1 * k); o += put([hull([(-.12, y - e*.1, z - .3), (.12, y - e*.1, z - .3), (-.12, y - e*.25, z + .3), (.12, y - e*.25, z + .3), (0, y + e * .42, z + .42)], M['steel'], .02)], m)
    o += put([rod((.33, e * .35, .3), (.2, e * .15, L * .72), .06, mat=M['dark']), rod((-.33, e * .35, .3), (-.2, e * .15, L * .72), .06, mat=M['dark']), hull([(x, y, z) for x in (-.42, .42) for y, z in ((e * .8, 0), (-e * .7, 0), (e * .7, L * .26), (-e * .6, L * .24))], M['green2'], .05)], m)
    o += ram(root + Vector((-s * .9, .9, -.9)), m @ Vector((0, -e * .5, L * .3)), .13)
    # wing-root gun pod
    g = root + Vector((s * .62, -.55, -1.28)); o += put(rotary(3.7, .33), Matrix.Translation(g)); o += [block((.5, 1.0, .9), g + Vector((0, .3, .55)), mat=M['green2'], bevel=.05)]
    o.append(block((.85, 1.1, .95), g + Vector((s * .1, 1.35, .05)), mat=M['green'], bevel=.06)); o.append(cable([g + Vector((-s * .3, .9, -.1)), g + Vector((-s * .9, .8, -.5)), g + Vector((-s * 1.3, 1.2, .2))], .12, M['steel'], 30))
    return o
def tail():
    p = spline([(0, 5.4, 8.35), (0, 7.0, 8.15), (0, 8.7, 8.65), (0, 10.3, 9.9)], 9); o = []
    for i in range(9):
        a, b = Vector(p[i]), Vector(p[i+1]); r = .82 - .068 * i; m = frame(a, b); L = (b - a).length; o += put([lathe([(r * .7, -.05), (r * .72, L)], mat=M['rubber'], seg=20), lathe([(r*.78, .02), (r, .07), (r*.93, L*.8), (r*.72, L*.86)], mat=M['green' if i % 3 else 'green2'], seg=8, bevel=.02)], m)
        up = m.to_3x3() @ Vector((0, 1, 0)); up = up if up.z > 0 else -up; c = (a + b) / 2; d = (b - a).normalized()
        if i < 8: o.append(hull([c + up * r * .8 - d * .3 + Vector((x, 0, 0)) for x in (-.13, .13)] + [c + up * r * .8 + d * .35 + Vector((x, 0, 0)) for x in (-.13, .13)] + [c + up * (r * 1.75) + d * .5], M['green'], .02))
    e = Vector(p[-1]); d = (Vector(p[-1]) - Vector(p[-2])).normalized(); o += [rod(e, e + d * 1.9, .1, .07, M['gun']), rod(e + d * 1.9, e + d * 2.7, .16, .12, M['pale'], .03), ball(.09, M['strobe'], e + d * 2.75)]
    return o
def body():
    o = []; side = [(-4.0, 8.9), (-4.35, 8.2), (-3.4, 7.05), (-1.5, 6.5), (3.2, 6.55), (5.1, 7.3), (5.4, 8.9)]
    o.append(carve('belly', side, [(6.5, 1.55), (7.2, 2.5), (8.2, 3.35), (8.9, 3.5)], [(-4.4, 2.2), (-3, 3.0), (1, 3.4), (4, 3.0), (5.4, 2.3)], 'green2', .12, [((0, 1, 0), -2.2), ((0, 1, 0), .2), ((0, 1, 0), 2.6), ((0, .2, 1), 7.55)]))
    o.append(block((5.4, 2.4, 1.5), (0, .55, 6.9), mat=M['dark'], bevel=.12)); o += drum((0, .55, 6.95), 1.05, 5.8, 'dark', 14)
    # plastron keel plates and intakes under the lip of the shell
    for i in range(4): o.append(hull([(x, y + i * 1.15, z) for x, y, z in [(-1.5, -3.2, 7.0 - .12 * i), (1.5, -3.2, 7.0 - .12 * i), (-1.35, -2.1, 6.75 - .1 * i), (1.35, -2.1, 6.75 - .1 * i), (-.9, -2.9, 6.62 - .06 * i), (.9, -2.9, 6.62 - .06 * i), (-1.2, -2.1, 7.1), (1.2, -2.1, 7.1), (0, -2.75, 6.4 - .05 * i)]], M['green'], .04))
    for s in (1, -1):
        o += [block((.9, .5, .75), (s * 2.35, -4.0, 8.55), (.25, 0, -s * .45), M['green2'], .05), *[block((.72, .08, .05), (s * 2.44, -4.24, 8.33 + .13 * k), (.7, 0, -s * .45), M['dark'], .01) for k in range(5)]]
        n = put(nozzle(1.0, 1.7), Matrix.Translation((s * 2.15, 5.5, 8.0)) @ Matrix.Rotation(math.radians(-22), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Z')); o += n; o += [rod((s * 2.15, 4.2, 8.35), (s * 2.15, 5.5, 8.0), 1.0, .85, M['green2'], .04), *drum((s * 1.05, 5.5, 8.2), .4, .5, 'dark', 6)]
        for k in range(5): o.append(cable([(s * (1.2 + .3 * k), -2.5, 7.0 + .12 * k), (s * (1.8 + .35 * k), -1.0, 6.5 + .2 * k), (s * (1.8 + .3 * k), 1.6, 6.45 + .2 * k), (s * (1.3 + .3 * k), 3.6, 6.9)], .05 + .02 * (k % 2), M[['rubber', 'steel', 'rubber', 'dark', 'rubber'][k]]))
    # chin gun under the neck, helicopter style
    o += drum((0, -3.75, 7.0), .5, .7, 'green2', 8, (0, 0, 1)); o += put(rotary(2.3, .2, 4), Matrix.Translation((0, -3.95, 6.5)) @ Matrix.Rotation(math.radians(6), 4, 'X'))
    return o
def scarf(p):
    """The ranger's coral neckerchief, knotted round the barrel, torn and blowing back."""
    p = Vector(p); o = [lathe([(.36, -.24), (.45, -.18), (.47, 0), (.44, .19), (.36, .24)], p, (math.pi / 2, 0, 0), M['cloth'], 28), ball(.2, M['cloth'], p + Vector((.32, 0, -.34)), (1, .8, 1.2))]
    for q, (L, W, sd) in enumerate(((3.3, .85, 3), (2.3, .6, 9))):
        n, k = 60, 14; bm = bmesh.new(); V = []
        for i in range(n + 1):
            u = i / n; row = []
            for j in range(k + 1):
                v = j / k - .5; N = np.array([[u * 3.2, v * 1.1, sd]]); a = float(noise(N, 1.4, sd)[0]); w = W * (.35 + .65 * min(1, u * 4)) * (1 - .25 * u)
                row.append(bm.verts.new(p + Vector((.32 + .28 * math.sin(u * 7.5 + v * 2 + sd) * u + a * .3 * u + v * w * .35, u * L * .72 + .12 * math.sin(v * 5), -.36 - u * L * .72 + .18 * math.sin(u * 9 + sd + v * 3) * u + v * w * .9))))
            V.append(row)
        for i in range(n):
            for j in range(k):
                u, v = i / n, j / k
                if u > .72 + .26 * float(noise(np.array([[v * 5.1, sd, .3]]))[0] + .5) or (abs(v - .7) < .08 and abs(u - .55) < .06): continue
                bm.faces.new((V[i][j], V[i+1][j], V[i+1][j+1], V[i][j+1]))
        from kit import _obj
        c = _obj(bm, 'scarf', M['cloth'], smooth_angle=180); s = c.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02; o.append(c)
    return o

# ------------------------------------------------------------------ all of it
HEADM = None
def build():
    global ROOT, HEADM
    random.seed(7); ROOT = bpy.data.objects.new('ROOT', None); bpy.context.collection.objects.link(ROOT); materials(); before = set(bpy.data.objects)
    shell(); body(); nk = (0, -3.4, 8.85), (.1, -6.1, 8.55); neck(*nk); HEADM = Matrix.Translation((.14, -6.0, 8.5)) @ Euler((math.radians(9), 0, math.radians(7))).to_matrix().to_4x4(); put(head(), HEADM)
    g, muzzle = main_gun(); dish(); scarf(muzzle + Vector((0, .9, 0)))
    leg(1, (3.35, .7, 7.2), (3.75, -2.1, 5.1), (3.85, 1.55, 3.05), (3.95, -.6, .95), .16); leg(-1, (-3.35, .7, 7.2), (-3.75, -1.2, 4.75), (-3.95, 2.75, 3.15), (-4.05, 1.3, .95), -.2)
    flipper(1, (4.0, -2.7, 8.1), (8.1, .5, 4.1)); flipper(-1, (-4.0, -2.7, 8.1), (-8.0, .9, 4.6), True); tail()
    bpy.context.view_layer.update(); surface(); objs = [o for o in bpy.data.objects if o not in before and o is not ROOT]
    for o in objs:
        if o.parent is None: o.parent = ROOT
    bpy.context.view_layer.update(); return ROOT
def patch(w, h, mat='green', t=.07): return [block((w, t, h), mat=M[mat], bevel=.018), *bolts([(x * w * .42, -t * .45, z * h * .4) for x in (-1, 0, 1) for z in (-1, 1)], r=.032, mat=M['steel'])]
def era(n=2, k=2, w=.34, h=.24): return [q for i in range(n) for j in range(k) for q in (block((w * .94, .2, h * .92), ((i - (n-1)/2) * w, -.05, (j - (k-1)/2) * h), mat=M['green' if (i * 3 + j * 5) % 4 else 'pale'], bevel=.02), *bolts([((i - (n-1)/2) * w, -.15, (j - (k-1)/2) * h)], r=.03, mat=M['steel']))]
def hook(): return [cable([(-.1, 0, .1), (-.1, -.16, .1), (0, -.22, -.08), (.1, -.16, .1), (.1, 0, .1)], .035, M['steel'], 20), block((.34, .06, .16), (0, 0, .1), mat=M['dark'], bevel=.015)]
def surface():
    """Everything that gives it a size: hatches, handles, ladders, bolts, markings."""
    H = HEADM; hd = lambda p: H @ Vector(p); hv = lambda v: H.to_3x3() @ Vector(v)
    D = {'n07': stencil('n07', 700, 420, text('07', 400), .45, 1), 'n07b': stencil('n07b', 700, 420, text('07', 400), .6, 5), 'star': stencil('star', 512, 512, star, .5, 2), 'tally': stencil('tally', 520, 220, tally, .3, 3), 'park': stencil('park', 700, 190, text('RANGER', 150), .2, 4), 'unit': stencil('unit', 900, 160, text('BEACH UNIT 07', 100), .4, 6), 'warn': stencil('warn', 700, 200, text('KEEP CLEAR', 104), .4, 7), 'name': stencil('name', 640, 380, text('SHE\nBITES', 150, False), -.1, 8)}
    for s in (1, -1):
        for y, z in ((-2.3, 1.0), (-.4, .6), (1.6, .9), (3.2, .5)): stick(rail(.5), (s * 9, y, 7.4 + z * .2), (-s, 0, 0))
        for i in range(16): stick(greeble(R.uniform(.25, .5)), (s * 8, R.uniform(-3, 4.4), R.uniform(6.6, 8.5)), (-s, R.uniform(-.2, .2), .1))
        for y in (-1.2, .8): stick(vent(.7), (s * 9, y, 7.95), (-s, 0, 0))
        stick(ladder(6), (s * 1.6, 9, 7.2), (0, -1, 0))
        for i in range(12): stick(bolts([(0, 0, 0)], (0, -1, 0), .042, M['steel']), hd((s * 5, -4.1 + .33 * i, .12)), hv((-s, 0, 0)))
        stick(hatch(.5, 'green2'), hd((s * 5, -.35, .75)), hv((-s, 0, -.2)))
        # rows of lifting eyes and bolts along the shell rim
        for i in range(22): t = .45 + 2.4 * i / 21; x, y = rim(t, .99); stick(bolts([(0, 0, 0)], (0, -1, 0), .055, M['steel']), (s * x, y, 16), (0, 0, -1))
        x = s * 3.85; F = (0, 1, 0); bk = (0, -1, 0)
        for z, k in ((6.0, era(3, 2)), (4.35, era(3, 3, .36, .26)), (3.7, vent(.6)), (2.6, patch(.9, .5, 'green2')), (1.9, hook()), (5.45, hook())): stick(k, (x, -9, z), F)
        for i in range(9): stick(greeble(R.uniform(.2, .4)) if i % 2 else rail(.4), (x + R.uniform(-.7, .7), -9, R.uniform(1.6, 6.4)), F)
        for i in range(12): stick(greeble(R.uniform(.2, .42)), (x + R.uniform(-.7, .7), 9, R.uniform(1.6, 6.4)), bk)
        for i in range(16): stick((greeble(R.uniform(.18, .36)) if i % 3 == 0 else rail(.4) if i % 3 == 1 else patch(.5, .34)), (s * 9, R.uniform(-2.2, 2.6), R.uniform(1.4, 6.6)), (-s, 0, 0))
        for i in range(5): stick(ladder(3, .36) if i == 0 else bolts([(0, 0, 0)], (0, -1, 0), .09, M['steel']), (s * 9, -.6 + .4 * i, 3.6), (-s, 0, 0))
        stick(patch(.62, .34, 'green2', .06), hd((s * 5, -1.45, .62)), hv((-s, 0, 0))); stick(patch(.7, .42), hd((s * 5, -1.5, -.75)), hv((-s, 0, 0))); stick(rail(.4), hd((s * .5, -2.9, 5)), hv((0, 0, -1)), (1, 0, 0)); stick(vent(.42), hd((s * 5, -.75, .1)), hv((-s, 0, 0)))
        for i in range(8): stick(greeble(R.uniform(.12, .22)), hd((s * 5, R.uniform(-1.9, 0), R.uniform(-.2, 1.1))), hv((-s, 0, -.1)))
        for i in range(8): stick(greeble(R.uniform(.25, .5)), (s * R.uniform(.5, 2.4), R.uniform(-3, 4), 3), (0, 0, 1), (0, 1, 0))
        for i in range(9): stick(greeble(R.uniform(.12, .3)) if i % 2 else patch(.4, .26, 'green2'), (s * 14, R.uniform(-2.4, 1), R.uniform(5, 8)), (-s, .25, 0))
    for i in range(26): x, y = R.uniform(-3.4, 3.4), R.uniform(-3, 4.6); stick(greeble(R.uniform(.18, .34)) if i % 3 else rail(.45), (x, y, 18), (0, 0, -1), (0, 1, 0))
    for i in range(14): stick(greeble(R.uniform(.25, .5)), (R.uniform(-2.2, 2.2), 12, R.uniform(7.2, 8.6)), (0, -1, 0))
    bpy.context.view_layer.update()
    decal(D['n07'], hd((6, -1.95, -.62)), hv((-1, 0, .0)), (1.1, .62), color=(.66, .66, .58)); decal(D['tally'], hd((-6, -1.75, -.68)), hv((1, 0, .0)), (1.35, .57), color=(.64, .62, .54))
    for s in (1, -1): decal(D['name'], hd((s * 6, -3.68 + s * .19, .41)), hv((-s, 0, 0)), (.77, .457), color=(.7, .7, .62))
    decal(D['star'], (9, -.7, 5.9), (-1, .0, 0), (1.1, 1.1)); decal(D['n07b'], (-9, -.1, 5.95), (1, 0, 0), (1.7, 1.05)); decal(D['star'], (0, 12, 7.9), (0, -1, 0), (.8, .8))
    decal(D['unit'], (9, -2.95, 12.18), (-1, 0, 0), (1.2, .21)); decal(D['park'], (-9, -2.95, 12.18), (1, 0, 0), (1.15, .31)); decal(D['warn'], (3.9, -9, 4.35), (0, 1, 0), (.9, .26)); decal(D['n07'], (-3.7, -9, 3.9), (0, 1, 0), (.8, .5))

# ------------------------------------------------------------------ fire and smoke, as real volumes
def volume(name, lo, h, grids, dens=1., fire=1., col=(.8, .8, .8)):
    """OpenVDB cloud. grids: density and flame, arrays on the same lattice."""
    if hasattr(bpy.utils, 'expose_bundled_modules'): bpy.utils.expose_bundled_modules()
    import openvdb as vdb
    G = []
    for k, a in grids.items(): g = vdb.FloatGrid(); g.copyFromArray(a.astype(np.float64), tolerance=1e-3); g.name = k; T = vdb.createLinearTransform(voxelSize=h); T.postTranslate(tuple(float(q) for q in lo)); g.transform = T; g.gridClass = vdb.GridClass.FOG_VOLUME; G.append(g)
    f = f'{TMP}/{name}.vdb'; vdb.write(f, G); v = bpy.data.volumes.new(name); v.filepath = f; o = bpy.data.objects.new(name, v); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new(name); m.use_nodes = True; N, l = m.node_tree.nodes, m.node_tree.links; N.clear(); at = lambda k: (lambda x: (setattr(x, 'attribute_name', k), x.outputs['Fac'])[1])(N.new('ShaderNodeAttribute'))
    def mth(op, a, b): x = N.new('ShaderNodeMath'); x.operation = op; [l.new(q, x.inputs[i]) if hasattr(q, 'node') else setattr(x.inputs[i], 'default_value', q) for i, q in enumerate((a, b))]; return x.outputs[0]
    fl = at('flame'); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e.new(.5); e.new(.75)
    for i, (q, c) in enumerate(((.0, (1, .13, .005)), (.3, (1, .27, .015)), (.6, (1, .45, .06)), (.95, (1, .78, .35)))): e[i].position = q; e[i].color = (*c, 1)
    l.new(fl, r.inputs[0]); p = N.new('ShaderNodeVolumePrincipled'); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*col, 1); p.inputs['Anisotropy'].default_value = .25; l.new(mth('MULTIPLY', at('density'), dens), p.inputs['Density']); l.new(mth('MULTIPLY', mth('POWER', fl, 2.2), fire), p.inputs['Emission Strength']); l.new(r.outputs[0], p.inputs['Emission Color'])
    u = N.new('ShaderNodeOutputMaterial'); l.new(p.outputs[0], u.inputs['Volume']); v.materials.append(m); return o
def lattice(pts, pad, h):
    lo = np.min(pts, 0) - pad; hi = np.max(pts, 0) + pad; n = np.ceil((hi - lo) / h).astype(int); return lo, n, np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * h for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
def flame_at(P, a, d, L, r, seed=0):
    """Exhaust jet from a along d: white core with shock diamonds, ragged orange skirt. 0..1"""
    q = P - np.array(a); t = q @ np.array(d); rad = np.linalg.norm(q - t[:, None] * np.array(d), axis=1); u = np.clip(t / L, 0, 1); w = r * (.75 + 1.1 * np.sqrt(u)) * (1 - u**3 * .55); n = fbm(P * .7 + seed, 1.1 / r * .35, 4, .55, 5)
    k = smooth(1.15, .1, rad / w + .5 * n * u) * (1 - u)**.8 * smooth(-.12, .03, t / r) * (t < L); return np.clip(k * (.82 + .18 * np.cos(t / r * 2.6)), 0, 1)
def launch(c, tail, d, k=1., dens=2.2, fire=60, light_w=2500, puff=1., h=.055, solid=0.):
    """One missile clear of its tube. c: matrix of the well, tail: where its nozzle is now, d: where it points, k: scale of the root."""
    c = c.copy(); d = Vector(d).normalized(); T = Vector(tail); a = c @ Vector((.0, .33, .25)); n = c.to_3x3() @ Vector((0, 0, 1)); q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    o = [lathe([(0, 0), (.085, 0), (.1, .04), (.14, .12), (.14, 1.62), (.125, 1.8), (.08, 2.0), (.03, 2.1), (0, 2.12)], mat=M['white'], seg=28), lathe([(.142, 1.56), (.142, 1.64)], mat=M['coraltip'], seg=28), lathe([(.142, .5), (.142, .56)], mat=M['gun'], seg=28), lathe([(.127, 1.8), (.082, 2.0), (.032, 2.1), (0, 2.125)], mat=M['coraltip'], seg=28), lathe([(.075, .02), (.1, -.1), (.09, -.1), (0, -.01)], mat=M['burnt'], seg=24)]
    for i in range(4): R4 = Matrix.Rotation(i * math.pi / 2 + .4, 4, 'Z'); o += put([plate([(.12, .1), (.36, -.06), (.36, .16), (.12, .52)], .025, mat=M['green2'], bevel=.004), plate([(.12, 1.2), (.24, 1.18), (.24, 1.26), (.12, 1.42)], .02, mat=M['green2'], bevel=.004)], R4)
    put(o, Matrix.Translation(T) @ q)
    b = [a, a + n * 2.1, T - d * 2.4, T - d * .3]; ts = np.linspace(0, 1, 40)[:, None]; C = sum(w * np.array(p) for w, p in zip(((1-ts)**3, 3*(1-ts)**2*ts, 3*(1-ts)*ts**2, ts**3), b))
    lo, N, P = lattice(np.vstack([C, [np.array(a) - 1.2]]), 1.45, h); D = np.full(len(P), 9.); U = np.zeros(len(P))
    for i in range(39): ab = C[i+1] - C[i]; t = np.clip((P - C[i]) @ ab / (ab @ ab), 0, 1); e = np.linalg.norm(P - C[i] - t[:, None] * ab, axis=1); s = e < D; D = np.where(s, e, D); U = np.where(s, (i + t) / 39, U)
    r = puff * np.interp(U, [0, .15, .4, .75, 1], [.8, .62, .5, .3, .13]); near = D < r * 2.6; Q = P[near]; bil = 1 - np.abs(fbm(Q, 1.15, 5, .55, 3)) * 2.2; fine = fbm(Q, 3.2, 4, .6, 8); S = np.zeros(len(P)); S[near] = smooth(.12, -.25, D[near] / r[near] - .62 - .62 * (bil - .55) - .28 * fine) * np.interp(U[near], [0, .3, .8, 1], [.75, .6, .85, .7])
    # blast thrown back out of the well, rolling over the shell
    w = P - np.array(a); al = w @ np.array(n); rad = np.linalg.norm(w - al[:, None] * np.array(n), axis=1); near = (rad < 2.2) & (np.abs(al) < 1.4); Q = P[near]; e = np.hypot(rad[near] / 1.25, (al[near] - .05) / .55); S[near] = np.maximum(S[near], .6 * puff * smooth(.15, -.35, e - .72 - .75 * fbm(Q, .9, 5, .58, 12)))
    F = flame_at(P, T - d * .08, -d, 2.3, .17); S = S * (1 - smooth(.02, .22, F)) + solid * F; G = np.maximum(F, .34 * smooth(.9, .1, np.linalg.norm(w, axis=1) / .75))
    v = volume('launch', lo, h, {'density': S.reshape(N), 'flame': G.reshape(N)}, dens / k, fire / k, (.93, .94, .95) if solid else (.78, .79, .8)); o.append(v)
    W = lambda p: ROOT.matrix_world @ Vector(p)
    for p, e, z in ((T - d * .9, 1., .25), (T - d * 2.6, .55, .4), (a + n * .9 + Vector((-.5, -.3, 0)), .45, .3)): light('POINT', W(p), light_w * e * k * k, (1, .38, .08), z * k).visible_camera = False
    for x in o:
        if k != 1.: x.parent = ROOT
    bpy.context.view_layer.update(); return o
def burners(k, L=11.5, fire=5., light_w=1500):
    """Main engines lit, seen past the tail."""
    o = []
    for s in (1, -1):
        a = np.array([s * 2.15, 6.9, 7.45]); d = np.array([s * .1, 1, -.12]); d /= np.linalg.norm(d); lo, N, P = lattice(np.array([a, a + d * L]), 1.7, .11); F = flame_at(P, a, d, L, .52, s); v = volume(f'burner{s}', lo, .11, {'density': F.reshape(N), 'flame': F.reshape(N)}, 3. / k, fire / k); v.parent = ROOT; o.append(v)
        for t, e in ((.8, 1.), (3.2, .6)): light('POINT', ROOT.matrix_world @ Vector(a + d * t), light_w * e * k * k, (1, .4, .1), .5 * k).visible_camera = False
    return o

# ------------------------------------------------------------------ pictures
def studio():
    sky('studio_small_09', .28, seen=(.018, .021, .024)); bpy.ops.mesh.primitive_plane_add(size=300); m = Mat('floor', (.03, .034, .038), .42); bpy.context.object.data.materials.append(m.mat)
    g = m.node('NewGeometry'); L = m.node('VectorMath', operation='LENGTH'); m.l.new(g.outputs['Position'], L.inputs[0]); f = m.ramp(m.math('MULTIPLY', L.outputs['Value'], .02), [(.2, 0.), (.62, 1.)]); e = m.node('Emission'); e.inputs[0].default_value = (.018, .021, .024, 1); q = m.node('MixShader'); m.l.new(f, q.inputs[0]); m.l.new(m.b.outputs[0], q.inputs[1]); m.l.new(e.outputs[0], q.inputs[2]); m.l.new(q.outputs[0], next(x for x in m.n if x.type == 'OUTPUT_MATERIAL').inputs[0])
    return bpy.context.object
def shot(which):
    dr = DRAFT; w, h, n = (400, 450, 20) if dr else (800, 900, 72); fl = studio(); d = {'front': (0, -1), 'side': (-1, -.3), 'back': (.35, .94)}[which]; c = Vector((0, 0 if which != 'side' else -1.0, 6.9)); v = Vector((d[0], d[1], 0)).normalized(); r = Vector((-v.y, v.x, 0))
    light('AREA', c + v * 14 - r * 14 + Vector((0, 0, 13)), 6500, (1, .95, .88), 7, c); light('AREA', c + v * 22 + Vector((0, 0, .5)), 1500, (.8, .88, 1), 8, c); light('AREA', c + v * 12 + r * 18 + Vector((0, 0, 3)), 2300, (.7, .85, 1), 9, c); light('AREA', c - v * 14 + r * 11 + Vector((0, 0, 14)), 5500, (.75, .88, 1), 5, c); light('AREA', c - v * 14 - r * 13 + Vector((0, 0, 8)), 6000, (.85, .92, 1), 5, c)
    camera(c + v * 62 + Vector((0, 0, 7)), c, 17.2 if which != 'side' else 27.5); render(f'{OUT}/{which}{"_draft" if dr else ""}.png', w, h, n); clear_cameras_lights(); bpy.data.objects.remove(fl)
HT, HD_ = (-4.64, -2.18, 13.5), (-.423, -.349, .836); CT, CD = (-5.37, -1.46, 12.65), (-.903, .006, .429)     # where the missile is in each picture
def do_contrast():
    k = 4.5 / 11.6
    def inn():
        fam = {ROOT, *ROOT.children_recursive}; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in fam]
        light('AREA', (-15, -5, 5), 420, (1, .93, .82), 5, (-5, 0, 2.6)); ROOT.location = three(-5.2, .17, .15); ROOT.scale = (k,) * 3; ROOT.rotation_euler = (0, .02, -math.pi / 2 + .5)
        for m in bpy.data.materials:                                              # wear, dirt and bumps are measured in metres
            for q in (m.node_tree.nodes if m.node_tree else ()):
                for t, i in (('BEVEL', 'Radius'), ('AMBIENT_OCCLUSION', 'Distance'), ('BUMP', 'Distance')):
                    if q.type == t: q.inputs[i].default_value *= k
        bpy.context.view_layer.update(); launch(CELLS[-1, 1], CT, CD, k, fire=60, light_w=1300, dens=8., puff=1.5, solid=1.); burners(k, fire=16., light_w=1500); c = bpy.data.collections.new('machine'); [c.objects.link(o) for o in ROOT.children_recursive]                # firelight stays off the sand, or its shadows grey the whole beach
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'POINT': o.light_linking.receiver_collection = c
        bpy.context.scene.cycles.volume_bounces = 2; bpy.context.scene.cycles.transparent_max_bounces = 24
    a = (600, 450, 20) if DRAFT else (1200, 900, 64); contrast('mecha', f'{OUT}/contrast{"_draft" if DRAFT else ""}.png', inn, *a); shimmer(f'{OUT}/contrast{"_draft" if DRAFT else ""}')
def shimmer(f):
    """Puts the cut-outs together again with heat haze and an orange glow on the beach behind the engines."""
    bg, re, fg = [Image.open(f'{f}_{q}.png').convert('RGBA') for q in ('bg', 'real', 'fg')]; W, H = bg.size; k = W / 1200; a = np.asarray(bg, np.float32)[..., :3] / 255; y, x = np.mgrid[:H, :W].astype(np.float32); X, Y = x / k, y / k
    from scipy.ndimage import map_coordinates
    P = np.c_[X.ravel() / 34, Y.ravel() / 13, np.zeros(W * H)]; n1, n2 = fbm(P, 1., 3, .5, 3).reshape(H, W), fbm(P, 1., 3, .5, 9).reshape(H, W); m = np.exp(-((X - 262) / 82)**2 - ((Y - 392) / 58)**2)       # plume leaves the tail towards the left
    a = np.stack([map_coordinates(a[..., c], [y + 13 * k * m * n2, x + 9 * k * m * n1], order=1, mode='nearest') for c in range(3)], -1); g = np.exp(-(((X - 270) / 70)**2 + ((Y - 420) / 22)**2)) * .4 + .1 * np.exp(-(((X - 300) / 110)**2 + ((Y - 416) / 60)**2)); g = (g * (1 + .35 * n1))[..., None]; a = a * (1 - .55 * g) + g * np.array([1., .5, .17])
    q = np.asarray(re, np.float32) / 255; al = q[..., 3:]; soft = smooth(.3, .5, gaussian_filter(((al[..., 0] > .02) & (al[..., 0] < .98)).astype(np.float32), 4 * k))[..., None] * (Y < 480)[..., None]; pm = np.dstack([q[..., :3] * al, al]); pm = pm * (1 - soft) + soft * gaussian_filter(pm, (2.2 * k, 2.2 * k, 0)); q = np.dstack([pm[..., :3] / np.maximum(pm[..., 3:], 1e-4), pm[..., 3:]])      # the denoiser skips alpha: smooth it in smoke and fire only
    re = Image.fromarray((np.dstack([ember(q[..., :3], ((455, 128, 55, .0), (300, 416, 90, .0), (262, 420, 75, .0)), k), q[..., 3:]]).clip(0, 1) * 255).astype(np.uint8))
    im = Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(re); c = np.asarray(im.convert('RGB'), np.float32) / 255
    t = (345 - X) / 130; s_ = Y - (398 + 26 * np.clip(t, 0, 1)); w_ = 17 * np.clip(1 - t, .02, 1)**.7 * (1 + .25 * n1); core = np.exp(-(s_ / w_)**2) * smooth(1., .45, t) * (t > 0); fire_ = gaussian_filter(((q[..., 0] - q[..., 2] > .42) & (X < 352) & (Y > 368) & (Y < 455)).astype(np.float32), 1.2 * k)      # white-hot middle, only where the flame itself shows
    c = c + (np.array([1., .94, .70]) - c) * (.9 * core * fire_)[..., None]; im = Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(fg); im.convert('RGB').save(f'{f}.png')
def haze(name, col): return glowing(col, 1., name)
def card(loc, w, h, cam, col=(.5, .6, .7), a=.5, scale=1.2, seed=0., rise=.5):
    """Sheet of mist or steam facing the camera."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc); o = bpy.context.object; o.scale = (w, h, 1); o.rotation_euler = (Vector(cam) - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); m = bpy.data.materials.new('mist'); m.use_nodes = True; N, l = m.node_tree.nodes, m.node_tree.links; N.clear()
    c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed, seed * 1.7, seed); mp.inputs['Scale'].default_value = (scale * w / h, scale, 1); l.new(c.outputs['UV'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 7; n.inputs['Distortion'].default_value = .9; l.new(mp.outputs[0], n.inputs[0])
    g = N.new('ShaderNodeVectorMath'); g.operation = 'SUBTRACT'; g.inputs[1].default_value = (.5, .5, 0); l.new(c.outputs['UV'], g.inputs[0]); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; l.new(g.outputs[0], ln.inputs[0]); r1 = N.new('ShaderNodeMapRange'); r1.interpolation_type = 'SMOOTHSTEP'; r1.inputs[1].default_value = .5; r1.inputs[2].default_value = .08; l.new(ln.outputs['Value'], r1.inputs[0]); r2 = N.new('ShaderNodeMapRange'); r2.interpolation_type = 'SMOOTHSTEP'; r2.inputs[1].default_value = .36; r2.inputs[2].default_value = .72; l.new(n.outputs[0], r2.inputs[0])
    x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; l.new(r1.outputs[0], x.inputs[0]); l.new(r2.outputs[0], x.inputs[1]); y = N.new('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = a; l.new(x.outputs[0], y.inputs[0]); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); t = N.new('ShaderNodeBsdfTransparent'); q = N.new('ShaderNodeMixShader'); l.new(y.outputs[0], q.inputs[0]); l.new(t.outputs[0], q.inputs[1]); l.new(e.outputs[0], q.inputs[2]); u = N.new('ShaderNodeOutputMaterial'); l.new(q.outputs[0], u.inputs[0]); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = False; return o
def beam(a, b, r0, r1, col, s):
    """Searchlight shaft: brightest at the lamp and through its middle."""
    a, b = Vector(a), Vector(b); o = rod(a, b, r0, r1, seg=64); m = bpy.data.materials.new('beam'); m.use_nodes = True; N, l = m.node_tree.nodes, m.node_tree.links; N.clear(); L = (b - a).length; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free()
    c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Object'], sp.inputs[0]); f = N.new('ShaderNodeMapRange'); f.inputs[1].default_value = L / 2; f.inputs[2].default_value = -L / 2; l.new(sp.outputs[2], f.inputs[0]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.5; l.new(f.outputs[0], p.inputs[0]); w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; k = N.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; k.inputs[0].default_value = 1; l.new(w.outputs['Facing'], k.inputs[1]); k2 = N.new('ShaderNodeMath'); k2.operation = 'POWER'; k2.inputs[1].default_value = 2.6; l.new(k.outputs[0], k2.inputs[0]); x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; l.new(p.outputs[0], x.inputs[0]); l.new(k2.outputs[0], x.inputs[1]); y = N.new('ShaderNodeMath'); y.operation = 'MULTIPLY'; y.inputs[1].default_value = s; l.new(x.outputs[0], y.inputs[0])
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); l.new(y.outputs[0], e.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); q = N.new('ShaderNodeAddShader'); l.new(e.outputs[0], q.inputs[0]); l.new(t.outputs[0], q.inputs[1]); u = N.new('ShaderNodeOutputMaterial'); l.new(q.outputs[0], u.inputs[0]); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = False; return o
def ranger(loc, yaw):
    """The ranger from behind, 1.95 m to the hat: weight on one leg, a fist on the hip, the other closed round a broom stood on its butt."""
    def cloth(n, c, r): m = Mat(n, c, r); v = m.coord(1); m.bump(m.math('ADD', m.noise(9, 7, .65, vec=v), m.math('MULTIPLY', m.noise(160, 2, .5, vec=v), .1)), .35, .012); g = m.noise(3, 6, .6, vec=v); m.link(m.mix(g, tuple(x * .55 for x in c), tuple(x * 1.3 for x in c)), 'Base Color'); return m.mat
    coat, trous, hat, lea = cloth('coat', (.03, .031, .022), .5), cloth('trous', (.017, .021, .017), .7), cloth('hat', (.05, .036, .02), .75), cloth('leather', (.012, .009, .007), .32); skin = Mat('skin', (.2, .11, .075), .5).mat
    bx = Vector((-.56, -.12, 0)); tx = Vector((-.47, -.05, 1.86)); ax = (tx - bx).normalized(); G = bx + ax * 1.29                                  # the grip lies on the shaft
    def folds(P, d, u, c, w, n, a, sd): v = P * 1.; return d - a * np.exp(-((u - c) / w)**2) * np.sin(u * n + 13 * noise(P, 4.2, sd)) * (.5 + 1.2 * np.abs(noise(P, 6., sd + 1))) - .8 * a * ridged(P * np.array([1, 1, .7]), 6., 3, .5, sd)
    def jacket(P):
        x, y, z = P.T; b = union([ell(P, (.0, .01, 1.3), (.205, .14, .25)), cap(P, (-.16, .02, 1.455), (.16, .015, 1.47), .082), cap(P, (-.09, .025, 1.5), (.09, .02, 1.51), .06), ell(P, (.005, .0, 1.08), (.165, .125, .14))], .09)
        t = np.arctan2(y, x); q = np.clip((1.06 - z) / .3, 0, 1); rr = .158 + .058 * q + .022 * q * np.sin(t * 6 + 1.3 + 2 * z) + .012 * q * np.sin(t * 11 + .5); sk = smax((np.hypot((x - .01 - .03 * q) / 1.12, (y - .012 * q) / .9) - rr) * .85, np.abs(z - .9) - .16 - .02 * np.sin(t * 3 + 1), .012); sk = smax(sk, -(np.abs(x - .015 - .12 * (z - 1.0)) - .012 * q - .001 + (y < 0) * 9), .01)
        b = smin(b, sk, .05); b = b + .02 * np.exp(-((z - 1.06) / .035)**2) - .007 * ridged(P * np.array([1, 1, .45]), 4.5, 3, .5, 4) - .006 * np.exp(-((z - 1.15) / .09)**2) * np.sin(z * 70 + 4 * noise(P, 5., 2))
        rs, ru = limb(P, [(-.2, .02, 1.45), (-.31, .08, 1.31), (-.37, .12, 1.15), G - ax * .06 + Vector((.05, .11, .0)), G - ax * .035 + Vector((.022, .06, 0))], [.088, .078, .07, .056, .047], 20); ls, lu = limb(P, [(.2, .02, 1.45), (.34, .09, 1.32), (.445, .11, 1.18), (.34, .04, 1.09), (.245, -.03, 1.05)], [.088, .08, .076, .062, .05], 20)
        rs = folds(P, rs, ru, .5, .2, 62, .009, 21); ls = folds(P, ls, lu, .52, .2, 62, .009, 31); return smin(smin(b, rs, .035), ls, .035)
    HL, HR = [(-.075, .0, .92), (-.095, -.005, .5), (-.1, .03, .1)], [(.085, .0, .92), (.215, -.1, .54), (.23, .03, .13)]
    def pants(P):
        r, u = limb(P, HL, [.105, .09, .07, .052, .045], 16); l, v = limb(P, HR, [.105, .09, .072, .052, .045], 16); return smin(folds(P, r, u, .62, .3, 46, .006, 5), folds(P, l, v, .52, .2, 50, .008, 6), .03)
    def boots(P):
        o = []
        for (kx, ky, kz), (ax_, ay, az), yaw_, up in ((HL[1], HL[2], -.25, 0.), (HR[1], HR[2], .75, .035)):
            f = np.array([math.sin(yaw_), -math.cos(yaw_), 0]); A = np.array([ax_, ay, 0]); K = np.array([kx, ky, kz]); top = A + (K - A) * .62 + np.array([0, 0, .06]); s_, u = limb(P, [A + (0, 0, .1), (A + top) / 2 + (0, 0, .03), top], [.056, .07, .076], 10); s_ = s_ - .006 * np.sin(u * 26 + 3 * noise(P, 6., 3)) * smooth(.75, .1, u); s_ = np.maximum(s_, P[:, 2] - top[2] + .02)
            ft = smin(cap(P, A + f * -.05 + (0, 0, .058), A + f * .1 + (0, 0, .052), .054, .05), ell(P, A + f * .15 + (0, 0, .045), (.058, .07, .045)), .04); so = smax(cap(P * np.array([1, 1, .35]), (A + f * -.055) * 1., (A + f * .17) * 1., .06), np.abs(P[:, 2] - .014) - .016, .006); o.append(np.minimum(smax(smin(s_, ft, .05), .012 - P[:, 2], .01), so))
        return np.minimum(*o)
    def hands(P):
        z = np.array(ax); q = P - np.array(G); t = q @ z; e1 = np.array(Vector((.25, 1, 0)).cross(ax).normalized()); e2 = np.cross(z, e1); a, b = q @ e1, q @ e2; an = np.arctan2(b, a); rad = np.hypot(a, b); fi = []                # four fingers wrapped round the shaft, thumb over them
        for i in range(4): h = .036 - .024 * i; fi.append(np.hypot(rad - .029, t - h) - .0135)
        g = union([*fi, cap(P, G + Vector((.012, .05, -.03)), G + Vector((.018, .035, .03)), .03, .032), cap(P, G + Vector((.03, .02, .045)), G + Vector((-.015, -.028, .055)), .014)], .008); w = cap(P, G + Vector((.014, .075, -.035)), G + Vector((.014, .045, -.01)), .029)
        l = union([cap(P, (.25, -.03, 1.055), (.195, -.06, 1.04), .03), cap(P, (.195, -.05, 1.05), (.15, -.115, 1.03), .016), cap(P, (.2, -.07, 1.03), (.155, -.125, 1.005), .015), cap(P, (.21, -.0, 1.06), (.17, .075, 1.055), .015)], .015); return np.minimum(smin(g, w, .02), l)
    K = 90 if DRAFT else 190
    o = [sculpt(jacket, (-.64, -.4, .66), (.62, .4, 1.62), int(K * 1.5), 'jacket', coat), sculpt(pants, (-.32, -.32, .08), (.42, .26, 1.02), K, 'pants', trous), sculpt(boots, (-.32, -.42, -.01), (.5, .24, .5), K, 'boots', lea), sculpt(hands, (-.6, -.3, .95), (.34, .22, 1.4), K, 'hands', skin)]
    belt = lathe([(.172, 1.035), (.18, 1.038), (.18, 1.085), (.172, 1.088)], mat=lea, seg=48); belt.matrix_world = Matrix.Translation((.004, .003, 0)) @ Matrix.Rotation(.05, 4, 'Y') @ Matrix.Diagonal((1.06, .88, 1, 1)); o.append(belt)
    o += [block((.075, .05, .1), (-.12, .13, 1.0), (.05, 0, .5), lea, .012), block((.07, .045, .13), (.105, .135, .985), (.05, 0, -.45), lea, .012), rod((.105, .15, 1.05), (.108, .152, 1.19), .008, .006, M['rubber'], seg=8), block((.03, .008, .036), (0, -.148, 1.06), mat=M['steel'], bevel=.003)]              # pouch, radio, buckle
    head = Matrix.Translation((-.005, .015, 1.6)) @ Matrix.Rotation(-.3, 4, 'Z') @ Matrix.Rotation(-.2, 4, 'X')                                                                    # looking up at the thing
    hp = lambda P: np.minimum(smin(ell(P, (0, .005, .1), (.076, .094, .11)), cap(P, (0, .02, -.1), (0, .01, .06), .056), .04), np.minimum(ell(P, (.078, .01, .09), (.012, .022, .034)), ell(P, (-.078, .01, .09), (.012, .022, .034))))
    hr = lambda P: smax(ell(P, (0, .016, .115), (.082, .092, .1)) - .003 * ridged(P * np.array([1, 1, .3]), 40, 2), .055 - P[:, 2] - (P[:, 1] - .03) * .5, .01); r_ = np.hypot
    def hf(P):                                                                      # campaign hat: wide flat brim curling at the edge, tall crown pinched in four
        x, y, z = P.T; r = r_(x, y / 1.08); t = np.arctan2(y, x); br = smax(np.abs(z - .148 - .028 * np.clip((r - .13) / .09, 0, 2)**2 * (.5 + .5 * np.cos(2 * t)) + .008 * np.sin(t * 2 + 1)) - .0045, r - .212, .004); h = np.clip((z - .15) / .15, 0, 1.2); R_ = .094 - .03 * h**2 - .017 * h * (.5 + .5 * np.cos(4 * t)); cr = smax(r - R_, z - .305 + 1.6 * np.maximum(0, .05 - r) * .25, .025); return smin(br, smax(cr, .145 - z, .004), .008)
    o += put([sculpt(hp, (-.13, -.13, -.16), (.13, .13, .23), K // 2, 'head', skin), sculpt(hr, (-.12, -.12, .0), (.12, .13, .23), K // 2, 'hair', lea), sculpt(hf, (-.24, -.25, .1), (.24, .25, .34), int(K * 1.2), 'hat', hat), lathe([(.097, .155), (.1, .157), (.098, .18), (.094, .182)], mat=lea, seg=40)], head)
    kf = lambda P: union([np.hypot(np.hypot(P[:, 0], (P[:, 1] - .02) / .95) - .066, (P[:, 2] - 1.545) + .12 * (P[:, 1] - .02)) - .02, smax(np.abs(P[:, 1] - .118 - .36 * (1.55 - P[:, 2])) - .012, np.maximum(np.abs(P[:, 0]) * .75 + (1.55 - P[:, 2]) * .66 - .068, P[:, 2] - 1.535), .008)], .02) - .004 * ridged(P, 14, 2); o.append(sculpt(kf, (-.16, -.12, 1.36), (.16, .22, 1.62), K // 2, 'kerchief', M['cloth']))
    wood = Mat('wood', (.1, .06, .03), .5).mat; straw = Mat('straw', (.17, .11, .045), .8).mat; rr = random.Random(5); o += [rod(bx, tx, .0135, mat=wood, seg=14), lathe([(.016, -.09), (.03, -.07), (.036, .0), (.03, .02)], mat=lea, seg=16)]; put([o[-1]], Matrix.Translation(tx) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()); side = Vector((1, .15, 0)).normalized()
    for i in range(150): a, b = rr.uniform(-1, 1), rr.uniform(-1, 1); p = tx + side * a * .032 + side.cross(ax) * b * .018; e = tx + ax * (.3 + rr.uniform(-.035, .02)) + side * (a * .15 + rr.uniform(-.02, .02)) + side.cross(ax) * b * .035; o.append(rod(p, e, .0055, .003, straw, seg=5))
    for z, w in ((.07, .062), (.13, .088)): o.append(cable([tx + ax * z + side * math.cos(t) * w + side.cross(ax) * math.sin(t) * .034 for t in np.linspace(0, 2 * math.pi, 13)], .004, M['cloth'], 30))
    return join(o, loc, (0, 0, yaw), 1, 'ranger')
def harbour():
    """Slipway, gantry crane, masts and sheds, each one paler with distance."""
    g = Mat('quay', (.05, .055, .06), .4); v = g.coord(.22); g.n.active = None; c = g.tex('concrete_floor_worn_001', 'diff', vec=v); w = g.ramp(g.noise(.16, 7, .6, .6), [(.44, 0.), (.53, 1.)]); g.link(g.mix(w, g.mix(1., c, (.16, .18, .2), 'MULTIPLY'), (.008, .011, .014)), 'Base Color'); rr = g.tex('concrete_floor_worn_001', 'rough', vec=v); g.link(g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1., w), g.math('MULTIPLY', rr, .55)), .035), 'Roughness'); hh = g.tex('concrete_floor_worn_001', 'disp', vec=v)
    # smaller puddles over the big ones, then tyre marks: pairs of rubber arcs, broken where the tread skipped
    geo = g.node('NewGeometry').outputs['Position']; w2 = g.ramp(g.noise(.52, 6, .62, .9, vec=g.coord(1.)), [(.57, 0.), (.63, 1.)]); w = g.math('MAXIMUM', w, w2); skip = g.ramp(g.noise(1.6, 7, .7), [(.36, 0.), (.62, 1.)]); marks = None
    for cx, cy, rad in ((-31.5, -22, 21.), (-31.5, -22, 22.75), (4., -41, 23.6), (4., -41, 25.4), (-26, -2, 16.2), (-26, -2, 18.)):
        dv = g.node('VectorMath', operation='DISTANCE'); g.l.new(geo, dv.inputs[0]); dv.inputs[1].default_value = (cx, cy, 0); b_ = g.ramp(g.math('ABSOLUTE', g.math('SUBTRACT', dv.outputs['Value'], rad)), [(.11, 1.), (.2, 0.)]); marks = b_ if marks is None else g.math('MAXIMUM', marks, b_)
    marks = g.math('MULTIPLY', marks, g.math('MULTIPLY', skip, .85)); stain = g.ramp(g.noise(.33, 8, .68, .7), [(.35, .35), (.68, 1.)]); g.link(g.mix(marks, g.mix(w, g.mix(1., g.mix(1., c, (.16, .18, .2), 'MULTIPLY'), stain, 'MULTIPLY'), (.008, .011, .014)), (.004, .004, .005)), 'Base Color'); g.link(g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1., w), g.math('MULTIPLY', rr, .55)), .035), 'Roughness'); g.link(g.math('MULTIPLY', g.math('SUBTRACT', 1., marks), g.math('ADD', .2, g.math('MULTIPLY', w, .3))), 'Specular IOR Level')
    rip = g.math('MULTIPLY', g.noise(5.5, 3, .5), .16); g.bump(g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1., w), hh), rip), .5, .05)
    bpy.ops.mesh.primitive_plane_add(size=1); q = bpy.context.object; q.scale = (160, 90, 1); q.location = (0, -10, 0); bpy.ops.object.transform_apply(location=False, scale=True); q.data.materials.append(g.mat); q.name = 'quay'
    for y in range(-30, 30, 6): block((160, .06, .012), (0, y, .0), mat=M['rubber'], bevel=0)
    for x in (-9.5, 9.5): block((.14, 80, .03), (x, -5, .01), mat=M['rust'], bevel=.01); block((.14, 80, .03), (x + .5, -5, .01), mat=M['rust'], bevel=.01)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 335, -1.5)); bpy.context.object.data.materials.append(water(waves=.5))
    far, mid, near = haze('far', (.032, .046, .06)), haze('mid', (.017, .025, .034)), Mat('near', (.02, .024, .028), .5).mat; bulb = glowing((.75, .9, 1.), 60, 'bulb'); sod = glowing((1., .55, .2), 30, 'sod'); rd = glowing((1., .08, .04), 40, 'rd')
    global tower
    def tower(x, y, h, m, w=2.):
        for i in range(4): sx, sy = (-1, 1, 1, -1)[i], (-1, -1, 1, 1)[i]; rod((x + sx * w / 2, y + sy * w / 2, 0), (x + sx * w * .3, y + sy * w * .3, h), .12, mat=m, seg=6)
        n = int(h / 2.2)
        for k in range(n):
            a, b = 1 - .4 * k / n, 1 - .4 * (k + 1) / n
            for i in range(4): sx, sy, tx, ty = (-1, 1, 1, -1)[i], (-1, -1, 1, 1)[i], (-1, 1, 1, -1)[(i+1) % 4], (-1, -1, 1, 1)[(i+1) % 4]; rod((x + sx * w / 2 * a, y + sy * w / 2 * a, h * k / n), (x + tx * w / 2 * b, y + ty * w / 2 * b, h * (k + 1) / n), .055, mat=m, seg=5)
    tower(1.5, 27, 27, near); tower(20.5, 30, 30, near)
    # gantry crane
    for x in (-34, -20): tower(x, 62, 26, mid, 2.6)
    block((46, 2.4, 2.4), (-18, 62, 27), mat=mid); block((3, 3, 4), (-4, 62, 24.5), mat=mid); rod((-4, 62, 23), (-4, 62, 12), .1, mat=mid); rod((-20, 62, 37), (4, 62, 28), .15, mat=mid); rod((-20, 62, 37), (-38, 62, 28), .15, mat=mid); rod((-20, 62, 26), (-20, 62, 37), .4, mat=mid)
    for x, h, w in ((22, 9, 16), (40, 14, 14)): block((w, 14, h), (x, 66, h / 2), mat=mid); hull([(x - w/2, 59, h), (x + w/2, 59, h), (x - w/2, 73, h), (x + w/2, 73, h), (x, 59, h + 3), (x, 73, h + 3)], mid)
    # a moored ship far behind
    block((90, 10, 9), (20, 130, 3.5), mat=far); block((16, 8, 14), (38, 130, 14), mat=far); block((10, 8, 6), (38, 130, 23), mat=far); rod((38, 130, 26), (38, 130, 38), .5, mat=far); block((3, 3, 14), (4, 130, 12), mat=far)
    for x, y, z, m in ((-20, 61, 37.4, rd), (38, 124, 38.6, rd), (-41, 60, 28.6, rd), (18, 58.8, 6, sod), (26, 58.8, 6, sod), (34, 124, 12, sod), (42, 124, 16, sod), (28, 124, 6, sod), (10, 124, 6, sod), (-7, 61, 28.5, bulb), (-28, 61, 25, bulb)): ball(.22 if y < 100 else .35, m, (x, y, z), seg=12)
    return bulb
def hero():
    dr = DRAFT; w, h, n = (480, 600, 28) if dr else (1200, 1500, 64); s = bpy.context.scene; s.cycles.transparent_max_bounces = 24; cam = Vector((-13.5, -26.5, 2.5)); tgt = Vector((-.6, -2.6, 6.75))
    sky('overcast_soil_puresky', .035, tint=(.55, .8, 1.), seen=(.012, .018, .025)); bulb = harbour(); man = ranger((-6.4, -13.0, 0), math.pi - .3)
    def only(l, objs, state): c = bpy.data.collections.new('link'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection = c; [setattr(x.light_linking, 'link_state', state) for x in c.collection_objects]; return l
    quay = [bpy.data.objects['quay']]
    A1, A2 = Vector((1.5, 26, 27.6)), Vector((20.5, 29, 30.6))
    for a, t, e in ((A1, (-3, -3, 10.5), 420000), (A2, (1, -4, 10.5), 600000)): light('SPOT', a, e, (.72, .88, 1), .5, t, 38); d = (Vector(t) - a).normalized(); lathe([(0, .0), (.75, .0), (.8, .5), (.5, .9), (0, 1)], a - d * .2, d.to_track_quat('-Z', 'Y').to_euler(), M['gun']); lathe([(0, 0), (.7, 0)], a - d * .12, d.to_track_quat('Z', 'Y').to_euler(), bulb); beam(a, a + d * 40, .7, 3.8, (.62, .8, 1.), 5.5)
    F = Vector((9.5, 20, 2.6)); only(light('SPOT', F, 90000, (.75, .9, 1), .6, (-6, -12, 3), 70), quay, 'EXCLUDE'); only(light('SPOT', F, 26000, (.75, .9, 1), .6, (-6, -12, 3), 70), quay, 'INCLUDE'); [lathe([(0, 0), (.42, 0)], F + Vector((x, 0, z)), (Vector((-13.5, -26, 0)) - F).to_track_quat('Z', 'Y').to_euler(), bulb, 20) for x in (-.6, .6) for z in (0, .95)]; tower(9.5, 21, 3.6, M['gun'], 1.6)
    for m in bpy.data.materials:                                                   # everything out here is running with water
        if m.name.split('.')[0] in ('green', 'green2', 'cast', 'pale', 'white'): b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .12
    folk = list(man.children_recursive); only(light('AREA', (-19, -9, 17), 11000, (.72, .87, 1), 6, (0, -4, 8)), folk + quay, 'EXCLUDE'); only(light('AREA', (-19, -9, 17), 5500, (.72, .87, 1), 6, (0, -4, 8)), quay, 'INCLUDE'); only(light('AREA', (13, -13, 3), 2400, (1, .56, .25), 3, (1, -3, 6)), folk, 'EXCLUDE'); only(light('AREA', (-9, -19, 1.), 500, (.7, .85, 1), 5, (0, -2, 6)), folk, 'EXCLUDE'); light('POINT', HEADM @ Vector((0, -2.6, -.5)), 60, (1, .3, .12), .2); [only(light('AREA', p, e, (.65, .84, 1), .5, (-6.4, -13, 1.2)), folk, 'INCLUDE') for p, e in (((-3.2, -11.2, 3.4), 520), ((-8.6, -10.2, 3.4), 420))]
    launch(CELLS[-1, 1], HT, HD_, fire=75, light_w=620, dens=6., puff=1.75)
    card((0, 40, 9), 130, 34, cam, (.05, .075, .1), .75, 1., 2.); card((4, 18, 5), 60, 18, cam, (.1, .14, .18), .6, 1.1, 5.); card((5, 11, 4), 28, 11, cam, (.3, .4, .48), .6, 1.2, 8.); card((-6, 5, 2.2), 18, 6, cam, (.17, .22, .27), .55, 1.2, 11.); card((7, -2, 1.6), 13, 5, cam, (.17, .2, .23), .5, 1.2, 14.); card((-3, -8, .7), 16, 2.6, cam, (.12, .15, .18), .4, 1., 17.)
    # sea fog coming over the quay in low banks
    card((-9, 4, 2.6), 26, 7, cam, (.2, .26, .31), .6, .8, 31.); card((9, 3, 3.), 22, 8, cam, (.19, .24, .29), .6, .8, 37.); card((-13, -5, 1.), 12, 3., cam, (.17, .22, .26), .5, .7, 41.); card((3, -9, .8), 13, 2.4, cam, (.15, .19, .23), .5, .7, 43.); card((-14, 14, 15), 34, 13, cam, (.09, .125, .16), .55, .8, 47.); card((16, 14, 16), 34, 14, cam, (.06, .085, .11), .6, .8, 53.)
    card(HEADM @ Vector((.2, -5.6, -2.6)), 5.5, 3.0, cam, (.42, .4, .4), .34, 1.4, 21.); card(HEADM @ Vector((-1.6, -.4, 1.7)), 4, 3, cam, (.35, .43, .5), .4, 1.4, 25.)
    camera(cam, tgt, 42, (tgt - cam).length - 3, 5.6); p = f'{TMP}/hero_raw{"_draft" if dr else ""}.png'; render(p, w, h, n); bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as wc
    L = [(wc(s, s.camera, Vector(q)), z) for q, z in ((A1 - (A1 - Vector((-3, -3, 10.5))).normalized() * .12, 1.), (A2, .85), *[(F + Vector((x, 0, z)), .2) for x in (-.6, .6) for z in (0, .95)])]; grade(p, f'{OUT}/hero{"_draft" if dr else ""}.png', [(q.x, 1 - q.y, z) for q, z in L], ((338, 300, 62, .5), (356, 370, 60, .28), (395, 450, 90, .16)))
def ember(a, spots, k):
    """Keeps fire orange where the film curve turns it pink, and lets it glow. spots: x, y, radius, strength in 1200-wide pixels."""
    H, W = a.shape[:2]; y, x = np.mgrid[:H, :W] / k; hot = smooth(.45, .9, a[..., 0]) * smooth(.02, .12, a[..., 0] - a[..., 2])
    for u, v, r, z in spots: d = np.hypot(x - u, y - v); m = (np.exp(-(d / r)**2) * hot)[..., None]; a = a * (1 - m) + m * a * np.array([1.06, .88, .56]); a = 1 - (1 - a) * (1 - z * np.exp(-(d / r / .8)**1.4)[..., None] * np.array([1., .42, .1]))
    return a
def grade(src, out, lamps=(), fires=()):
    """Bloom, wind-blown spray, cold grade, vignette and grain."""
    im = Image.open(src).convert('RGB'); W, H = im.size; k = W / 1200; a = ember(np.asarray(im, np.float32) / 255, fires, k); b = np.zeros_like(a); br = np.clip(a - .62, 0, 1) * 2
    for r, g in ((5, .3), (18, .3), (70, .55)): b += g * np.stack([np.asarray(Image.fromarray((br[..., c].clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * k)), np.float32) / 255 for c in range(3)], -1)
    yy, xx = np.mgrid[:H, :W]
    for u, v, z in lamps:                                                             # glare round each lamp, with a soft anamorphic streak
        dx, dy = (xx - u * W) / k, (yy - v * H) / k; d = np.hypot(dx, dy); t = np.arctan2(dy, dx); G = z * (.95 * np.exp(-(d / 34)**1.3) + .34 * np.exp(-d / 95) * (1 + .25 * np.cos(t * 8 + 1)) + .06 * np.exp(-d / 260) + .3 * np.exp(-np.abs(dy) / 2.6 - np.abs(dx) / 150)); b += G[..., None] * np.array([.78, .92, 1.])
    a = 1 - (1 - a) * (1 - b.clip(0, 1)); rng = np.random.default_rng(4); lum = np.asarray(Image.fromarray((a.mean(-1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40 * k)), np.float32) / 255
    for cnt, ln, wd, op, bl, lo in ((240, 5, 1.2, .5, .7, .0), (90, 13, 2.2, .4, 1.5, .25), (16, 20, 6, .22, 4., .5)):              # sparse spray off the sea, driven sideways, thicker low down
        L = Image.new('L', (W, H)); D = ImageDraw.Draw(L)
        for x, y, q in zip(rng.uniform(-50, W, cnt), H * (lo + (1 - lo) * rng.uniform(0, 1, cnt)**.7), rng.uniform(.3, 1, cnt)): D.line((x, y, x + ln * k * q, y + ln * k * q * .22), int(255 * q), max(1, round(wd * k * q)))
        L = np.asarray(L.filter(ImageFilter.GaussianBlur(bl * k)), np.float32) / 255 * op; a = 1 - (1 - a) * (1 - L[..., None] * np.array([.8, .92, 1]) * (.1 + 1.1 * lum[..., None]))
    g = a.mean(-1, keepdims=True); a = g + (a - g) * .88; a = a * (1 - .0 * g) + np.array([-.004, .002, .01]) * (1 - g); y, x = np.mgrid[:H, :W]; v = np.hypot((x / W - .5) * 1.1, (y / H - .48)) ; a *= (1 - .75 * np.clip(v - .28, 0, 1))[..., None]
    gr = rng.normal(0, 1, (H, W)).astype(np.float32); gr = gaussian_filter(gr, .55) * 1.6; a = a + gr[..., None] * .027 * (1 - .5 * g); Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(out); print('graded', out)
if __name__ == '__main__':
    reset(); build(); todo = [a for a in sys.argv[1:] if not a.startswith('-')]
    for a in [x for x in todo if x in ('front', 'side', 'back')]: shot(a)
    if 'hero' in todo: hero()
    if 'contrast' in todo: do_contrast()
    if 'debug' in todo:
        for o in ROOT.children_recursive:
            if o.type in ('MESH', 'CURVE'):
                c = [o.matrix_world @ Vector(q) for q in o.bound_box]; z = max(q.z for q in c); x = max(abs(q.x) for q in c)
                if z < 1.6 and x < 2: print('LOW', o.name, [round(t, 2) for t in c[0]], [round(t, 2) for t in c[6]], [m.name for m in o.data.materials])
