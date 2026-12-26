"""Demon family B, "cyber oni": horned mask machines in the mecha's colours. python3 demonb.py [demonb_melee ...] hero turn game [--draft]
Every limb is its own part, built round its joint at the origin; RIGS says where the joints are and POSES how the big picture stands. The game gets one mesh per part (moves/demonb.js puts them together, with the same joints)."""
import sys
from gear import *
from kit import _obj
from kit import limb, ell, sph, smin, smax, union, mirror, spline
S, C, PI = math.sin, math.cos, math.pi; DRAFT = '--draft' in sys.argv; M = {}
def mats():
    M.clear(); M.update(ol=mat('olive', '#5f7040', 'paint', chip=.85, grime=.6, edge=.012), dol=mat('olive2', '#3f4d30', 'paint', chip=.8, grime=.5), tan=mat('tan', '#c39a5c', 'paint', chip=.8, grime=.45), dk=mat('frame', '#20262b', 'paint', chip=.4, grime=.4), gun=mat('gun', '#5d676c', 'steel', rough=.36), stl=mat('edge', '#dfe8ea', 'steel', rough=.4, grime=.2, game='#d3dee2'), hz=mat('hazard', '#ffb81c', 'paint', chip=.4, grime=.35), rub=mat('rubber', '#23272a', 'rubber'), hole=mat('hole', '#0b0e11', 'rubber'), blk=mat('black lacquer', '#0d0a0c', 'plastic', rough=.18, game='#1b1417'),
        red=mat('lacquer', '#c4160f', 'paint', chip=.22, grime=.3, rough=.22, game='#d3281c'), dred=mat('lacquer2', '#6d0d10', 'paint', chip=.25, grime=.3, rough=.25, game='#8a1719'), gold=mat('gold', '#e0a640', 'brass', game='#e9b04a'), ivory=mat('ivory', '#efe2c0', 'bone', game='#f6ead0'), cy=mat('cyan', '#00b4ff', 'glow', strength=1.5, game='#35ecff'), mg=mat('magenta', '#ff0a80', 'glow', strength=1.5, game='#ff35a8'), hot=mat('hot', '#ffe4f6', 'glow', strength=5, game='#fff2fb'))
    for k in ('red', 'dred'): b = next(n for n in M[k].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .06
V = Vector
# ------------------------------------------------------------------ small shapes
def sec(w, d, c, x=0, y=0): return [(x + a, y + b) for a, b in ((-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c))]
def octo(z0, z1, a, b, c, m, bevel=.008, p=(0, 0), q=(0, 0), rot=(0, 0, 0), loc=(0, 0, 0)):
    """Chamfered box between two heights: half sizes a below and b above, centred on p and q."""
    k = b[0] / a[0]; return hull([(x, y, z0) for x, y in sec(*a, c, *p)] + [(x, y, z1) for x, y in sec(*b, c * k, *q)], M[m], bevel, loc, rot)
def slab(pts, n, th, m, bevel=.006):
    """Flat plate with corners pts (3D), thickened along n."""
    n = V(n).normalized() * th; return hull([V(p) for p in pts] + [V(p) + n for p in pts], M[m], bevel)
def horn(pts, r, m, seg=18, n=22, flat=1.):
    """Curved, tapering tube; r: radii along it."""
    p = [V(x) for x in spline(pts, n)]; R = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(r)), r); bm = bmesh.new(); L = []; up = V((0, 1, 0))
    for i in range(n + 1):
        t = (p[min(n, i + 1)] - p[max(0, i - 1)]).normalized(); a = (up - t * up.dot(t)).normalized(); b = t.cross(a); L.append([bm.verts.new(p[i] + (a * C(g) * flat + b * S(g)) * R[i]) for g in np.arange(seg) * 2 * PI / seg])
    for i in range(n): [bm.faces.new((L[i][j], L[i][(j + 1) % seg], L[i + 1][(j + 1) % seg], L[i + 1][j])) for j in range(seg)]
    bm.faces.new(L[0]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return _obj(bm, 'horn', M[m], 0, 3, 50)
def disc(p, n, r, th, m, seg=24, bevel=.004): p, n = V(p), V(n).normalized(); return rod(p, p + n * th, r, mat=M[m], seg=seg, bevel=bevel)
def nozzle(p, d, r, L, m='gun', glow='cy', seg=22):
    """Exhaust bell that opens along d, lit inside."""
    q = V(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); a = lathe([(r * .55, 0), (r * .6, L * .3), (r * .85, L * .5), (r, L), (r * .88, L), (r * .7, L * .55), (0, L * .5)], mat=M[m], seg=seg); b = lathe([(0, L * .56), (r * .7, L * .6), (0, L * .75)], mat=M[glow], seg=seg)
    for o in (a, b): o.matrix_world = Matrix.Translation(V(p)) @ q
def both(objs): return objs + flip(objs)

# ------------------------------------------------------------------ the mask. Its own space: about 1 wide, face toward -y, z -.6 to .55; k is metres per unit
JAW = (0, .05, -.29)
def face(P, up):
    Q = mirror(P); d = ell(Q, (0, .12, 0), (.5, .5, .58)); d = smin(d, ell(Q, (0, .04, .3), (.4, .36, .25)), .08)
    if up:
        d = smin(d, ell(Q, (.31, -.29, -.09), (.16, .15, .1), (0, -.35, 0)), .05); d = smin(d, limb(Q, [(0, -.43, .1), (.15, -.47, .165), (.35, -.36, .33), (.53, -.08, .5)], [.07, .088, .08, .03], 14)[0], .035)
        d = smin(d, union([ell(Q, (0, -.42, -.05), (.075, .15, .15)), sph(Q, (.085, -.44, -.1), .07)], .04), .04); d = smax(d, -sph(Q, (.075, -.515, -.115), .032), .02)
        d = smin(d, limb(Q, [(0, -.46, -.2), (.16, -.42, -.18), (.32, -.29, -.24), (.41, -.1, -.33)], [.05, .062, .055, .03], 12)[0], .035)
        for z in (.33, .4): d = smax(d, -limb(Q, [(0, -.34, z - .035), (.12, -.33, z), (.24, -.27, z + .06)], [.012, .012, .002], 8)[0], .015)
        d = smax(d, -ell(Q, (.215, -.47, .055), (.165, .18, .078), (0, -.42, 0)), .02)
        return smax(smax(d, -(P[:, 2] + .27), .015), P[:, 1] - .12, .02)
    d = smin(d, ell(Q, (0, -.1, -.42), (.35, .3, .19)), .06); d = smin(d, limb(Q, [(0, -.41, -.41), (.16, -.38, -.4), (.31, -.25, -.33), (.42, -.06, -.29)], [.045, .055, .05, .035], 12)[0], .035); d = smin(d, ell(Q, (0, -.33, -.54), (.12, .12, .1)), .06)
    return smax(smax(smax(d, P[:, 2] + .3, .015), P[:, 1] - .12, .02), -ell(Q, (0, -.05, -.27), (.3, .33, .12)), .02)
def into(objs, k, sx, sz, loc=(0, 0, 0), rot=(0, 0, 0)):
    T = Matrix.Translation(V(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((k * sx, k, k * sz, 1))
    for o in objs: o.matrix_world = T @ o.matrix_world
def paint(o, where, m):
    """A second colour on the sculpted mask, where(P) < 0."""
    me = o.data; n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); me.materials.append(M[m]); i = np.zeros(n, np.int32); i[where(c.reshape(-1, 3)) < 0] = len(me.materials) - 1; j = np.empty(n, np.int32); me.polygons.foreach_get('material_index', j); me.polygons.foreach_set('material_index', np.where(i, i, j).astype(np.int32)); return o
def new(f):
    """What f() adds to the scene."""
    a = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in a]
def tooth(x, y, z, h, w, m='ivory'): return hull([(x - w, y - w * .6, z), (x + w, y - w * .6, z), (x + w, y + w * .6, z), (x - w, y + w * .6, z), (x - w * .25, y - .1 * w, z + h), (x + w * .25, y - .1 * w, z + h)], M[m], .004)
def fang(x, y, z, h, w, out=.03, m='ivory'): return horn([(x, y, z), (x + out * .8, y - .035, z + h * .45), (x + out * .6, y - .02, z + h)], [w, w * .8, .004], m, 10, 8)
def upper(eye, brow, fangs=.15, gem=True):
    o = sculpt(lambda P: face(P, True), (-.62, -.62, -.36), (.62, .16, .62), 90 if DRAFT else 230, 'mask', M['red']); paint(o, lambda P: np.minimum(ell(mirror(P), (.225, -.42, .062), (.185, .3, .098), (0, -.42, 0)), limb(mirror(P), [(0, -.46, -.235), (.16, -.42, -.215), (.32, -.29, -.275), (.41, -.1, -.365)], [.06, .062, .055, .045], 12)[0]), 'blk')
    for s in (-1, 1):
        # eyes: a lit almond with a white-hot slit
        e = hull([(-.125, 0, -.012), (-.05, -.012, -.05), (.07, -.01, -.048), (.135, .02, .012), (.06, -.01, .04), (-.05, -.012, .03), (0, .05, 0)], M[eye], .004); place(e, (s * .22, -.365, .06), (0, -s * .42, 0), (s * 1.12, 1.2, 1.4)); q = hull([(-.05, -.02, 0), (0, -.024, -.017), (.055, -.018, 0), (0, -.024, .015), (0, .02, 0)], M['hot'], 0); place(q, (s * .205, -.37, .052), (0, -s * .42, 0), (s * 1.1, 1.2, 1.3))
        horn([(s * a, b - .066, c + .028) for a, b, c in ((.05, -.44, .13), (.16, -.46, .18), (.35, -.36, .335), (.53, -.09, .51))], [.024, .046, .04, .01], brow, 8, 14)
        for x, h in ((.045, .075), (.125, .07)): tooth(s * x, -.44 + x * .2, -.225, -h * 1.3, .04)
        fang(s * .215, -.385, -.225, -fangs, .042)
        slab([(s * .4, -.13, -.02), (s * .47, .03, .03), (s * .45, .05, -.17), (s * .4, -.1, -.13)], (s, -.2, 0), .03, 'dk'); bolts([(s * .455, -.03, -.08)], (s, -.2, 0), .022, M['gold'])
    slab([(-.33, -.02, -.31), (.33, -.02, -.31), (.33, -.02, -.1), (-.33, -.02, -.1)], (0, 1, 0), .1, 'hole')
    if gem: hull([(0, -.36, .52), (.05, -.38, .42), (0, -.42, .29), (-.05, -.38, .42), (0, -.3, .42)], M[eye], .004); 
def lower(glow, tusk=.2, tw=.05):
    o = sculpt(lambda P: face(P, False), (-.55, -.58, -.72), (.55, .16, -.2), 80 if DRAFT else 180, 'jaw', M['red']); paint(o, lambda P: limb(mirror(P), [(0, -.39, -.36), (.16, -.36, -.35), (.31, -.23, -.29), (.42, -.04, -.25)], [.085, .085, .075, .06], 12)[0], 'blk')
    for s in (-1, 1): [tooth(s * x, -.395 + x * .25, -.385, .09, .038) for x in (.045, .12)]; fang(s * .2, -.36, -.4, tusk, tw, .06); disc((s * .37, .0, -.27), (s, 0, 0), .07, .06, 'gun', 16)
    slab([(-.25, -.13, -.36), (.25, -.13, -.36), (.25, .05, -.36), (-.25, .05, -.36)], (0, 0, 1), .05, 'hole'); [block((.022, .02, .2), (x, -.14, -.27), mat=M[glow], bevel=.004) for x in (-.15, -.05, .05, .15)]
def mask(k, sx, sz, eye='mg', brow='gold', glow=None, open=.2, fangs=.15, tusk=.2, tw=.05, loc=(0, 0, 0), rot=(0, 0, 0)):
    a = new(lambda: upper(eye, brow, fangs)); b = new(lambda: lower(glow or eye, tusk, tw))
    H = Matrix.Translation(V(JAW)) @ Matrix.Rotation(open, 4, 'X') @ Matrix.Translation(-V(JAW))
    for o in b: o.matrix_world = H @ o.matrix_world
    into(a + b, k, sx, sz, loc, rot)

# ------------------------------------------------------------------ 1. the bruiser: fists on pistons
def m_torso():
    octo(-.04, .2, (.17, .14), (.2, .16), .05, 'dk'); octo(.16, .5, (.27, .2), (.4, .23), .08, 'dk', q=(0, -.0))
    for i in range(3): octo(-.02 + i * .068, .038 + i * .068, (.185 + .012 * i, .165 + .012 * i), (.2 + .012 * i, .18 + .012 * i), .06, ('dred', 'ol', 'dred')[i], .008)
    for s in (-1, 1):
        hull([(s * .04, -.27, .2), (s * .27, -.24, .17), (s * .43, -.18, .33), (s * .45, -.15, .51), (s * .12, -.27, .52), (s * .04, -.29, .44), (s * .1, -.1, .22), (s * .4, -.05, .34), (s * .4, -.05, .5), (s * .1, -.1, .5)], M['ol'], .012)
        slab([(s * .2, -.26, .245), (s * .32, -.225, .245), (s * .35, -.215, .3), (s * .2, -.27, .3)], (0, -1, 0), .012, 'tan', .004); slab([(s * .06, -.285, .2), (s * .26, -.255, .175), (s * .27, -.25, .195), (s * .06, -.285, .22)], (0, -1, 0), .014, 'mg', .003)
        # yoke over the shoulders
        hull([(s * .1, -.24, .53), (s * .4, -.18, .53), (s * .47, .0, .5), (s * .4, .2, .5), (s * .1, .24, .55), (s * .14, -.1, .6), (s * .34, -.08, .585), (s * .34, .12, .575), (s * .14, .15, .615)], M['ol'], .012); disc((s * .4, 0, .4), (s, 0, 0), .11, .06, 'gun', 20, .008); bolts([(s * .2, -.05, .597), (s * .3, -.05, .59), (s * .3, .08, .582)], (0, 0, 1), .014, M['gold'])
        # exhaust stacks, leaning out
        a, d = V((s * .2, .32, .42)), V((s * .28, .3, 1)).normalized(); rod(a - d * .16, a + d * .16, .062, mat=M['dk'], bevel=.006, seg=20); nozzle(a + d * .14, d, .088, .17, 'gun', 'mg'); rod(a + d * .06, a + d * .1, .072, mat=M['hz'], bevel=.004, seg=20)
        cable([(s * .3, -.12, .18), (s * .33, -.13, .06), (s * .22, -.1, -.05), (s * .14, -.05, -.06)], .02, M['rub'], 12); cable([(s * .28, .08, .2), (s * .34, .1, .08), (s * .2, .12, -.05)], .018, M['hz'], 12)
        rod((s * .13, -.12, -.04), (s * .2, -.16, .2), .022, mat=M['stl'], seg=12)
    hull([(-.045, -.29, .17), (.045, -.29, .17), (.06, -.3, .3), (-.06, -.3, .3), (0, -.2, .2)], M['mg'], .006)
    # engine on the back
    octo(.1, .5, (.21, .1), (.24, .11), .05, 'tan', .012, (0, .27), (0, .26)); disc((0, .36, .3), (0, 1, 0), .125, .03, 'dk', 28); disc((0, .385, .3), (0, 1, 0), .1, .012, 'hole', 28); [block((.026, .012, .17), (0, .402, .3), (0, i * PI / 3 + .2, 0), M['gun'], .003) for i in range(3)]; disc((0, .4, .3), (0, 1, 0), .032, .018, 'mg', 14)
    [block((.3 - .03 * i, .02, .018), (0, .375, .145 - i * .03), mat=M['hole'], bevel=.003) for i in range(2)]; octo(.5, .56, (.12, .1), (.08, .06), .03, 'dk', .008, (0, .1), (0, .08))
def m_hips():
    octo(-.12, .05, (.17, .12), (.19, .14), .05, 'dk'); rod((-.27, 0, -.04), (.27, 0, -.04), .075, mat=M['gun'], bevel=.008, seg=20)
    slab([(-.11, -.15, .05), (.11, -.15, .05), (.14, -.19, -.1), (.0, -.21, -.19), (-.14, -.19, -.1)], (0, -1, .12), .028, 'ol', .008); slab([(-.07, -.18, .02), (.07, -.18, .02), (.085, -.21, -.08), (0, -.225, -.135), (-.085, -.21, -.08)], (0, -1, .12), .016, 'red', .005)
    slab([(-.13, -.195, -.112), (0, -.215, -.205), (0, -.215, -.185), (-.13, -.195, -.095)], (0, -1, .12), .034, 'mg', .003); slab([(.13, -.195, -.112), (0, -.215, -.205), (0, -.215, -.185), (.13, -.195, -.095)], (0, -1, .12), .034, 'mg', .003)
    slab([(-.13, .14, .05), (.13, .14, .05), (.17, .2, -.14), (-.17, .2, -.14)], (0, 1, .2), .028, 'dol', .008)
    for s in (-1, 1): slab([(s * .2, -.12, .05), (s * .2, .12, .05), (s * .3, .15, -.13), (s * .3, -.15, -.13)], (s, 0, .3), .028, 'ol', .008); slab([(s * .295, -.15, -.13), (s * .295, .15, -.13), (s * .306, .152, -.155), (s * .306, -.152, -.155)], (s, 0, .3), .032, 'gold', .003)
def m_head():
    octo(-.1, .22, (.17, .14), (.2, .16), .06, 'dk', .01, (0, .12), (0, .14)); rod((0, .08, -.12), (0, .16, -.02), .11, mat=M['rub'], seg=20)
    mask(.56, 1.18, .95, 'mg', 'gold', open=.17, fangs=.1, tusk=.27, tw=.062, loc=(0, .02, .06), rot=(.1, 0, 0))
    for s in (-1, 1):
        a = [(s * .2, -.02, .3), (s * .4, -.02, .33), (s * .53, -.06, .47), (s * .5, -.12, .66)]; horn(a, [.088, .08, .056, .006], 'ivory', 18, 20); horn(a[:1] + [(s * .29, -.018, .305)], [.105, .1], 'gun', 18, 3)
        q = spline(a, 20); horn([q[8], q[9]], [.079, .076], 'mg', 16, 2); horn([q[11], q[11] * .5 + q[12] * .5], [.069, .067], 'mg', 16, 2)
        disc((s * .2, .13, .07), (s, .1, 0), .085, .05, 'ol', 6, .008); cable([(s * .2, .22, .12), (s * .28, .3, .0), (s * .22, .3, -.14), (s * .12, .2, -.16)], .02, M['rub' if s < 0 else 'hz'], 12)
    octo(.2, .3, (.15, .13), (.09, .08), .05, 'ol', .01, (0, .12), (0, .12)); 
def m_uparm():
    ball(.115, M['gun'], seg=24); rod((0, 0, 0), (0, 0, -.36), .07, mat=M['dk'], seg=18); rod((0, 0, -.14), (0, 0, -.26), .095, mat=M['rub'], bevel=.015, seg=18); rod((.03, -.1, -.08), (.0, -.09, -.33), .024, mat=M['stl'], seg=10); cable([(-.04, .09, .02), (-.06, .13, -.12), (-.03, .1, -.3)], .02, M['hz'], 10)
    # four lames, flaring out like the shoulder of a suit of armour
    for i in range(3):
        z, x, w = .06 - i * .115, .135 + i * .035, .2 + i * .012; hull([(x - .02, -w, z + .07), (x - .02, w, z + .07), (x + .02, -w * .8, z + .085), (x + .02, w * .8, z + .085), (x + .045, -w, z - .06), (x + .045, w, z - .06), (x + .085, -w * .8, z - .06), (x + .085, w * .8, z - .06)], M['ol'], .009); slab([(x + .046, -w * .98, z - .058), (x + .046, w * .98, z - .058), (x + .082, w * .8, z - .058), (x + .082, -w * .8, z - .058)], (.1, 0, -1), .018, ('gold', 'gold', 'mg')[i], .003)
    hull([(-.06, -.15, .13), (-.06, .15, .13), (.13, -.2, .12), (.13, .2, .12), (.17, -.13, .13), (.17, .13, .13), (.0, -.1, .19), (.0, .1, .19), (.09, -.12, .19), (.09, .12, .19)], M['red'], .012); horn([(.05, 0, .17), (.09, 0, .24), (.16, 0, .29)], [.05, .036, .004], 'stl', 12, 8)
def m_forearm():
    rod((-.12, 0, 0), (.12, 0, 0), .1, mat=M['gun'], bevel=.01, seg=22); [disc((s * .12, 0, 0), (s, 0, 0), .06, .02, 'hz', 6) for s in (-1, 1)]
    octo(-.35, -.03, (.165, .175), (.11, .12), .055, 'ol', .012); octo(-.27, -.12, (.176, .1), (.15, .085), .03, 'tan', .008); octo(-.4, -.33, (.18, .19), (.185, .195), .06, 'dk', .008); octo(-.42, -.39, (.165, .175), (.17, .18), .055, 'hz', .005)
    for s in (-1, 1): rod((s * .1, .165, -.02), (s * .1, .195, -.33), .034, mat=M['gun'], bevel=.005, seg=14); slab([(s * .183, -.02, -.25), (s * .183, .02, -.25), (s * .162, .02, -.13), (s * .162, -.02, -.13)], (s, 0, .15), .014, 'mg', .003); [slab([(s * .186, y - .012, -.25), (s * .186, y + .012, -.25), (s * .166, y + .012, -.14), (s * .166, y - .012, -.14)], (s, 0, .15), .008, 'hole', .002) for y in (-.06, .06)]
    slab([(-.07, -.185, -.32), (.07, -.185, -.32), (.055, -.14, -.08), (0, -.125, -.04), (-.055, -.14, -.08)], (0, -1, .15), .024, 'red', .007); nozzle((0, .13, -.06), (0, .75, 1), .078, .17, 'gun', 'mg')
    cable([(-.06, .1, .03), (-.13, .19, -.1), (-.1, .22, -.25), (-.05, .19, -.34)], .018, M['rub'], 12)
def m_fist():
    rod((0, 0, .32), (0, 0, -.1), .085, mat=M['stl'], bevel=.004, seg=20); [rod((a, b, .28), (a, b, -.1), .026, mat=M['gun'], seg=10) for a, b in ((-.09, -.09), (.09, -.09), (-.09, .09), (.09, .09))]
    octo(-.2, -.03, (.165, .19), (.14, .16), .05, 'dk', .012); slab([(.16, -.14, -.19), (.16, .14, -.19), (.145, .12, -.05), (.145, -.12, -.05)], (1, 0, .1), .03, 'ol', .01); slab([(.185, -.1, -.165), (.185, .1, -.165), (.18, .1, -.145), (.18, -.1, -.145)], (1, 0, .1), .016, 'mg', .003)
    for i in range(4): y = -.147 + i * .098; block((.2, .088, .13), (.03, y, -.25), mat=M['gun'], bevel=.016); block((.1, .086, .14), (-.115, y, -.21), (0, .12, 0), M['dk'], .016); octo(-.355, -.31, (.05, .032), (.07, .04), .012, 'stl', .006, (.03, y), (.03, y))
    block((.09, .1, .17), (-.08, -.215, -.17), (.25, .5, 0), M['gun'], .018)
def m_thigh():
    ball(.09, M['gun'], seg=20); rod((0, 0, 0), (0, 0, -.26), .055, mat=M['dk'], seg=14); hull([(-.09, -.1, -.02), (.1, -.1, -.02), (.12, .08, -.02), (-.08, .08, -.02), (-.08, -.14, -.2), (.1, -.14, -.2), (.1, .08, -.2), (-.07, .08, -.2)], M['ol'], .012); block((.09, .02, .1), (.01, -.128, -.11), (-.2, 0, 0), M['tan'], .005); rod((.0, .1, -.03), (.0, .09, -.24), .024, mat=M['stl'], seg=10)
def m_shin():
    rod((-.1, 0, 0), (.1, 0, 0), .078, mat=M['gun'], bevel=.008, seg=18); hull([(-.09, -.1, .02), (.09, -.1, .02), (.09, .06, 0), (-.09, .06, 0), (-.13, -.12, -.2), (.13, -.12, -.2), (.13, .12, -.2), (-.13, .12, -.2)], M['ol'], .012); hull([(-.07, -.1, .07), (.07, -.1, .07), (.075, -.14, .0), (-.075, -.14, .0), (0, -.13, -.075), (0, -.06, 0)], M['red'], .008); slab([(-.085, -.127, -.17), (.085, -.127, -.17), (.085, -.124, -.145), (-.085, -.124, -.145)], (0, -1, .1), .012, 'mg', .003); rod((0, 0, -.18), (0, 0, -.26), .07, mat=M['rub'], seg=14)
def m_foot():
    hull([(-.13, -.13, .03), (.13, -.13, .03), (.12, .14, .03), (-.12, .14, .03), (-.15, -.2, -.07), (.15, -.2, -.07), (.15, .17, -.07), (-.15, .17, -.07)], M['dk'], .012)
    for s in (-1, 1): hull([(s * .02, -.17, .02), (s * .14, -.16, .02), (s * .02, -.17, -.07), (s * .16, -.17, -.07), (s * .03, -.31, -.02), (s * .13, -.3, -.02), (s * .03, -.33, -.07), (s * .13, -.32, -.07)], M['stl'], .012)
    slab([(-.13, -.125, .032), (.13, -.125, .032), (.1, .02, .075), (-.1, .02, .075)], (0, -.3, 1), .02, 'ol', .006)

# ------------------------------------------------------------------ 2. the archer
def r_torso():
    for i in range(4): disc((0, .02, -.02 + i * .042), (0, 0, 1), .056, .026, 'gun' if i % 2 else 'dk', 16)
    for s in (-1, 1): cable([(s * .07, -.02, -.03), (s * .1, -.03, .05), (s * .09, -.03, .14)], .014, M['hz' if s > 0 else 'rub'], 8)
    hull([(-.09, -.09, .11), (.09, -.09, .11), (.08, .09, .12), (-.08, .09, .12), (-.17, -.1, .3), (.17, -.1, .3), (.17, .1, .32), (-.17, .1, .32), (-.13, -.06, .4), (.13, -.06, .4), (.12, .09, .4), (-.12, .09, .4)], M['dk'], .012)
    for s in (-1, 1): hull([(s * .015, -.13, .14), (s * .085, -.1, .13), (s * .185, -.08, .29), (s * .16, -.07, .4), (s * .04, -.12, .4), (s * .015, -.155, .28), (s * .05, -.05, .2), (s * .14, -.04, .38)], M['ol'], .009); slab([(s * .09, -.135, .24), (s * .15, -.105, .27), (s * .16, -.1, .295), (s * .09, -.14, .265)], (0, -1, .1), .012, 'cy', .003); disc((s * .16, 0, .35), (s, 0, 0), .06, .045, 'gun', 18, .006); hull([(s * .06, -.06, .4), (s * .17, -.06, .39), (s * .2, .06, .385), (s * .06, .1, .41), (s * .09, 0, .445), (s * .15, .02, .43)], M['tan'], .008)
    hull([(0, -.17, .12), (.035, -.155, .2), (.03, -.165, .33), (0, -.18, .36), (-.03, -.165, .33), (-.035, -.155, .2), (0, -.08, .25)], M['red'], .006); rod((0, .01, .38), (0, -.01, .47), .045, mat=M['rub'], seg=16)
    # quiver of charged bolts across the back
    q = Matrix.Translation(V((-.04, .16, .24))) @ Matrix.Rotation(-.5, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X')
    def quiver():
        octo(-.17, .15, (.075, .05), (.09, .062), .025, 'dol', .008); octo(.13, .17, (.098, .07), (.098, .07), .028, 'gold', .005); octo(-.19, -.15, (.082, .058), (.082, .058), .025, 'gun', .005); slab([(-.02, .06, -.1), (.02, .06, -.1), (.02, .066, .09), (-.02, .066, .09)], (0, 1, 0), .01, 'mg', .003); [(rod((x, y, .15), (x * 1.15, y * 1.15, .31), .013, mat=M['mg'], seg=8), hull([(x * 1.15 + a, y * 1.15 + b, z) for a, b, z in ((-.024, 0, .27), (.024, 0, .27), (0, .008, .27), (0, -.008, .27), (.024, 0, .33), (-.024, 0, .33), (0, 0, .3))], M['ivory'], 0)) for x, y in ((-.05, .012), (0, -.022), (.05, .014))]
    for o in new(quiver): o.matrix_world = q @ o.matrix_world
    cable([(.1, .1, .16), (.17, .17, .22), (.12, .2, .33), (.05, .1, .39)], .014, M['rub'], 12)
def r_hips():
    octo(-.07, .02, (.075, .07), (.09, .08), .03, 'dk'); rod((-.13, 0, -.03), (.13, 0, -.03), .045, mat=M['gun'], bevel=.005, seg=16); slab([(-.05, -.09, .02), (.05, -.09, .02), (.065, -.11, -.1), (0, -.125, -.21), (-.065, -.11, -.1)], (0, -1, .1), .02, 'ol', .006); slab([(-.022, -.115, -.01), (.022, -.115, -.01), (.026, -.13, -.09), (0, -.14, -.14), (-.026, -.13, -.09)], (0, -1, .1), .012, 'red', .004)
    slab([(-.07, .08, .02), (.07, .08, .02), (.1, .15, -.17), (0, .16, -.21), (-.1, .15, -.17)], (0, 1, .3), .018, 'dol', .006)
    for s in (-1, 1): slab([(s * .1, -.08, .02), (s * .1, .08, .02), (s * .2, .11, -.17), (s * .2, -.09, -.15)], (s, 0, .4), .02, 'ol', .006); slab([(s * .198, -.09, -.15), (s * .198, .11, -.17), (s * .207, .112, -.186), (s * .207, -.092, -.166)], (s, 0, .4), .024, 'cy', .002)
def r_head():
    octo(-.03, .2, (.07, .08), (.085, .1), .03, 'dk', .008, (0, .05), (0, .06)); mask(.33, .92, 1.16, 'cy', 'gold', open=.1, fangs=.19, tusk=.1, tw=.035, loc=(0, .0, .1), rot=(.06, 0, 0))
    for s in (-1, 1):
        a = [(s * .08, -.01, .22), (s * .115, -.03, .32), (s * .12, .01, .43), (s * .085, .08, .54)]; horn(a, [.036, .032, .022, .003], 'ivory', 14, 18); q = spline(a, 20); horn([a[0], q[3]], [.045, .042], 'gun', 14, 3); horn([q[6], q[7]], [.035, .034], 'cy', 12, 2); horn([q[8], q[8] * .5 + q[9] * .5], [.032, .031], 'cy', 12, 2)
        hull([(s * .1, .0, .16), (s * .11, .09, .2), (s * .1, .1, .05), (s * .1, .0, .04), (s * .135, .03, .12), (s * .135, .08, .13), (s * .22, .13, .19)], M['ol'], .006)
    octo(.18, .27, (.075, .1), (.04, .05), .03, 'ol', .008, (0, .05), (0, .06)); rod((0, .12, .2), (0, .2, .245), .035, .045, mat=M['gold'], bevel=.004, seg=14)
def r_tail():
    # topknot of cables, light at the ends; hangs from the back of the head
    for i, (x, l, m) in enumerate(((-.034, .42, 'rub'), (.0, .5, 'dk'), (.034, .44, 'rub'), (-.018, .37, 'hz'), (.018, .46, 'dred'))):
        y = .02 * (i > 2); cable([(x * .4, .0, 0), (x * .9, .07 + y, .015), (x * 1.5, .13 + y, -l * .4), (x * 2.2, .13 + y, -l * .75), (x * 2.5, .17 + y, -l)], .0155, M[m], 14); horn([(x * 2.5, .17 + y, -l), (x * 2.55, .18 + y, -l - .05)], [.021, .008], 'cy', 8, 2)
def r_uparm(): ball(.055, M['gun'], seg=16); rod((0, 0, 0), (0, 0, -.25), .032, mat=M['dk'], seg=12); octo(-.2, -.06, (.036, .042), (.045, .05), .015, 'dol', .006, (.008, 0), (.008, 0)); rod((-.035, .035, -.03), (-.025, .03, -.23), .012, mat=M['stl'], seg=8)
def r_sode():
    for i in range(3): z, x, w = .05 - i * .075, .055 + i * .024, .1 + i * .012; hull([(x - .01, -w, z + .045), (x - .01, w, z + .045), (x + .02, -w * .75, z + .055), (x + .02, w * .75, z + .055), (x + .026, -w, z - .04), (x + .026, w, z - .04), (x + .052, -w * .75, z - .04), (x + .052, w * .75, z - .04)], M['ol' if i else 'red'], .006); slab([(x + .026, -w, z - .039), (x + .026, w, z - .039), (x + .05, w * .78, z - .039), (x + .05, -w * .78, z - .039)], (.1, 0, -1), .012, ('gold', 'gold', 'cy')[i], .002)
def r_forearm():
    rod((-.045, 0, 0), (.045, 0, 0), .04, mat=M['gun'], bevel=.005, seg=14); octo(-.21, -.03, (.042, .046), (.05, .056), .018, 'ol', .007); slab([(-.026, -.052, -.18), (.026, -.052, -.18), (.03, -.06, -.05), (-.03, -.06, -.05)], (0, -1, 0), .012, 'tan', .004); slab([(.045, -.012, -.19), (.045, .012, -.19), (.052, .012, -.06), (.052, -.012, -.06)], (1, 0, 0), .01, 'cy', .002); octo(-.235, -.2, (.036, .04), (.046, .05), .015, 'gun', .004)
def r_hand():
    octo(-.05, .01, (.022, .035), (.024, .032), .01, 'dk', .006); [block((.05, .017, .024), (-.012, -.027 + i * .02, -.062), (0, .5, 0), M['gun'], .005) for i in range(4)]; [block((.02, .016, .045), (-.042, -.027 + i * .02, -.052), (0, -.2, 0), M['dk'], .005) for i in range(4)]; block((.05, .018, .022), (-.02, -.045, -.025), (0, .4, .3), M['gun'], .005)
def r_thigh(): ball(.055, M['gun'], seg=16); rod((0, 0, 0), (0, 0, -.34), .032, mat=M['dk'], seg=12); hull([(-.045, -.055, -.02), (.055, -.055, -.02), (.06, .05, -.03), (-.045, .05, -.03), (-.03, -.06, -.27), (.035, -.06, -.27), (.035, .03, -.24), (-.03, .03, -.24), (.075, -.02, -.1)], M['ol'], .008); slab([(-.02, -.062, -.24), (.02, -.062, -.24), (.026, -.06, -.1), (-.026, -.06, -.1)], (0, -1, 0), .012, 'tan', .003); rod((0, .06, -.05), (0, .045, -.32), .014, mat=M['stl'], seg=8)
def r_shin(): rod((-.05, 0, 0), (.05, 0, 0), .044, mat=M['gun'], bevel=.005, seg=14); hull([(-.03, -.055, .05), (.03, -.055, .05), (.035, -.075, 0), (-.035, -.075, 0), (0, -.06, -.07), (0, -.02, 0)], M['red'], .006); hull([(-.04, -.05, -.02), (.04, -.05, -.02), (.04, .05, -.03), (-.04, .05, -.03), (-.026, -.035, -.29), (.026, -.035, -.29), (.026, .03, -.29), (-.026, .03, -.29)], M['dol'], .008); rod((0, .06, -.03), (0, .045, -.3), .015, mat=M['stl'], seg=8); slab([(-.011, -.042, -.26), (.011, -.042, -.26), (.011, -.054, -.09), (-.011, -.054, -.09)], (0, -1, 0), .01, 'cy', .002); rod((0, 0, -.27), (0, 0, -.34), .028, mat=M['dk'], seg=12)
def r_foot():
    # stands on its toes: heel joint in the air at the origin, 0.2 above the sand
    rod((-.045, 0, 0), (.045, 0, 0), .038, mat=M['gun'], bevel=.004, seg=14); hull([(-.03, -.04, .02), (.03, -.04, .02), (.03, .035, 0), (-.03, .035, 0), (-.045, -.13, -.15), (.045, -.13, -.15), (.04, -.06, -.17), (-.04, -.06, -.17)], M['ol'], .008); hull([(-.055, -.05, -.15), (.055, -.05, -.15), (.055, -.14, -.145), (-.055, -.14, -.145), (-.06, -.04, -.2), (.06, -.04, -.2), (.06, -.16, -.2), (-.06, -.16, -.2)], M['dk'], .006)
    for s in (-1, 1): hull([(s * .008, -.13, -.15), (s * .058, -.13, -.15), (s * .008, -.13, -.2), (s * .066, -.13, -.2), (s * .025, -.27, -.19), (s * .055, -.265, -.19), (s * .025, -.28, -.2), (s * .055, -.275, -.2)], M['stl'], .006)
    hull([(-.02, .02, -.02), (.02, .02, -.02), (-.02, .0, -.07), (.02, .0, -.07), (0, .12, -.06)], M['stl'], .004)
BOW = [(0, -.02, .1), (0, -.1, .24), (0, -.05, .43), (0, .11, .62)]
def r_bow():
    rod((0, 0, -.07), (0, 0, .07), .021, mat=M['rub'], seg=12)
    for s in (-1, 1):
        hull([(a, b, s * c) for a in (-.018, .018) for b, c in ((-.02, .065), (.022, .065), (-.055, .12), (.0, .13), (-.11, .25), (-.055, .23))], M['ol'], .007); hull([(a, b, s * c) for a in (-.026, .026) for b, c in ((-.045, .11), (-.018, .115), (-.085, .19), (-.055, .195))], M['tan'], .005); bolts([(.026, -.05, s * .15), (-.026, -.05, s * .15)][0:1], (1, 0, 0), .012, M['gun'])
        L = [(0, -.085, s * .22), (0, -.1, s * .33), (0, -.045, s * .47), (0, .09, s * .62)]; horn(L, [.03, .032, .028, .02], 'dk', 8, 14, 1.); horn([(x, y - .031, z) for x, y, z in L], [.011, .014, .014, .008], 'mg', 8, 14); disc((-.022, .1, s * .615), (1, 0, 0), .05, .044, 'gold', 20, .004); disc((-.027, .1, s * .615), (1, 0, 0), .026, .054, 'dk', 12, .002); horn([(0, .1, s * .64), (0, .08, s * .7), (0, .03, s * .75)], [.022, .015, .002], 'red', 10, 6)
    hull([(a, b, c) for a in (.018, .03) for b, c in ((-.07, -.05), (-.01, -.05), (-.07, .05), (-.01, .05))], M['cy'], .003); rod((.0, -.075, -.045), (0, -.2, -.045), .012, mat=M['gun'], seg=10); ball(.024, M['mg'], (0, -.205, -.045), seg=12)
def r_bolt(): # along -y, nock at the origin
    rod((0, 0, 0), (0, -.5, 0), .013, mat=M['hot'], seg=8); hull([(0, -.7, 0), (.05, -.49, 0), (-.05, -.49, 0), (0, -.49, .035), (0, -.49, -.035), (0, -.44, 0)], M['mg'], 0); [slab([(0, -.0, 0), (0, -.14, 0), (S(a) * .055, -.05, C(a) * .055), (S(a) * .055, .03, C(a) * .055)], (C(a), 0, -S(a)), .008, 'mg', 0) for a in (0, 2.09, 4.19)]

# ------------------------------------------------------------------ 3. the flying mask
def f_body():
    a = new(lambda: upper('cy', 'gold', .17)); into(a, .56, 1.0, .98)
    octo(-.13, .2, (.17, .1), (.2, .12), .05, 'dk', .01, (0, .15), (0, .15)); hull([(-.2, .06, .27), (.2, .06, .27), (.16, .3, .24), (-.16, .3, .24), (-.1, .1, .33), (.1, .1, .33), (0, .42, .2), (-.18, .28, .06), (.18, .28, .06)], M['ol'], .012); hull([(-.16, .1, -.08), (.16, .1, -.08), (.14, .32, .06), (-.14, .32, .06), (0, .36, 0), (.1, .22, -.12), (-.1, .22, -.12)], M['dol'], .012); nozzle((0, .3, .07), (0, 1, .0), .085, .16, 'gun', 'mg')
    hull([(-.015, .02, .3), (.015, .02, .3), (-.012, .34, .24), (.012, .34, .24), (-.01, .4, .4), (.01, .4, .4), (-.01, .3, .42), (.01, .3, .42)], M['red'], .005); hull([(-.012, .395, .24), (.012, .395, .24), (.012, .42, .4), (-.012, .42, .4), (0, .435, .4), (0, .41, .24)], M['cy'], .002)
    for s in (-1, 1):
        h = [(s * .15, -.02, .24), (s * .27, -.06, .33), (s * .33, .04, .45), (s * .3, .2, .56)]; horn(h, [.062, .056, .038, .004], 'ivory', 16, 18); q = spline(h, 20); horn([h[0], q[3]], [.075, .072], 'gun', 16, 3); horn([q[6], q[7]], [.06, .058], 'cy', 14, 2); horn([q[9], q[9] * .5 + q[10] * .5], [.053, .052], 'cy', 14, 2)
        rod((s * .15, .14, .03), (s * .3, .14, .03), .07, mat=M['gun'], bevel=.006, seg=18); cable([(s * .12, .25, -.05), (s * .22, .24, -.12), (s * .24, .1, -.12), (s * .2, .04, -.07)], .016, M['hz' if s > 0 else 'rub'], 12)
def f_jaw(): # hinge at the origin
    b = new(lambda: lower('cy', .18, .045)); into(b, .56, 1.0, .98, tuple(-a * k for a, k in zip(JAW, (.56, .56, .549))))
def f_wing(): # her left one; hinge at the origin, points out along +x
    # engine pod at the root, blowing backwards
    rod((.12, -.13, 0), (.12, .15, 0), .1, mat=M['ol'], bevel=.02, seg=24); disc((.12, -.13, 0), (0, -1, 0), .105, .035, 'red', 24, .01); disc((.12, -.166, 0), (0, -1, 0), .08, .004, 'hole', 20, 0); [block((.15, .012, .022), (.12, -.171, 0), (0, i * PI / 3, 0), M['gun'], .002) for i in range(3)]; ball(.028, M['cy'], (.12, -.172, 0), seg=12); disc((.12, .1, 0), (0, 1, 0), .107, .03, 'hz', 24, .004); nozzle((.12, .1, 0), (0, 1, 0), .098, .17, 'gun', 'mg'); rod((-.05, 0, 0), (.05, 0, 0), .05, mat=M['gun'], seg=14)
    # three blades opening like a fan
    for i, (a, L, w, m) in enumerate(((.18, .62, .105, 'ol'), (-.28, .53, .095, 'tan'), (-.74, .4, .085, 'ol'))):
        def blade(): z = .03 - i * .024; hull([(0, -w, z), (0, w, z), (L * .55, -w * 1.05, z), (L * .6, w * .85, z), (L, w * .2, z), (0, 0, z + .03), (L * .5, 0, z + .024)], M[m], .005); slab([(.06, w * .98, z), (L * .6, w * .85, z), (L, w * .2, z), (L * 1.02, w * .42, z), (L * .61, w * 1.13, z), (.06, w * 1.24, z)], (0, 0, 1), .014, 'cy', .002); slab([(L * .24, -w * .7, z + .012), (L * .3, -w * .7, z + .012), (L * .37, w * .5, z + .012), (L * .31, w * .5, z + .012)], (0, 0, 1), .017, 'red' if i != 1 else 'dk', .002)
        T = Matrix.Translation(V((.17, .0 + i * .035, .0))) @ Matrix.Rotation(-a + .0, 4, 'Z')
        for o in new(blade): o.matrix_world = T @ o.matrix_world
    ball(.055, M['gun'], (.18, 0, .06), (1, 1, .5), 14)
def f_tail(): # one link of the cable tails; hangs down from the origin
    cable([(0, 0, .01), (.004, .01, -.08), (0, 0, -.17)], .02, M['rub'], 6); lathe([(.02, -.012), (.03, -.012), (.03, .012), (.02, .012)], (0, 0, -.06), mat=M['gold'], seg=12); lathe([(.02, -.01), (.029, -.01), (.029, .01), (.02, .01)], (0, 0, -.12), mat=M['cy'], seg=12)
def f_claw(): ball(.032, M['gun'], seg=12); hull([(-.03, 0, -.02), (.03, 0, -.02), (0, -.02, -.02), (0, .02, -.02), (.045, 0, -.07), (-.045, 0, -.07), (0, 0, -.2)], M['stl'], .004); hull([(-.014, -.02, -.03), (.014, -.02, -.03), (0, -.018, -.1), (0, .0, -.04)], M['cy'], .002)

# ------------------------------------------------------------------ joints: part, parent, place in the parent, builder, triangles, mirrored?
def limbs(n, up, at, f, t): return [(n + 'L', up.replace('*', 'L'), at, f, t, 0), (n + 'R', up.replace('*', 'R'), (-at[0], at[1], at[2]), f, t, 1)]
RIGS = {
    'demonb_melee': [('hips', '', (0, 0, .62), m_hips, 330, 0), ('torso', 'hips', (0, 0, .06), m_torso, 920, 0), ('head', 'torso', (0, -.27, .47), m_head, 1250, 0), *limbs('uparm', 'torso', (.5, 0, .4), m_uparm, 270), *limbs('forearm', 'uparm*', (0, 0, -.36), m_forearm, 330), *limbs('fist', 'forearm*', (0, 0, -.38), m_fist, 270), *limbs('thigh', 'hips', (.2, 0, -.04), m_thigh, 120), *limbs('shin', 'thigh*', (0, 0, -.26), m_shin, 140), *limbs('foot', 'shin*', (0, 0, -.26), m_foot, 90)],
    'demonb_ranged': [('hips', '', (0, 0, .76), r_hips, 230, 0), ('torso', 'hips', (0, 0, .03), r_torso, 760, 0), ('head', 'torso', (0, -.03, .46), r_head, 1150, 0), ('tail', 'head', (0, .19, .24), r_tail, 260, 0), *limbs('uparm', 'torso', (.235, 0, .35), r_uparm, 100), ('sode', 'uparmL', (0, 0, 0), r_sode, 170, 0), *limbs('forearm', 'uparm*', (0, 0, -.25), r_forearm, 130), *limbs('hand', 'forearm*', (0, 0, -.235), r_hand, 90), *limbs('thigh', 'hips', (.12, 0, -.03), r_thigh, 120), *limbs('shin', 'thigh*', (0, 0, -.34), r_shin, 150), *limbs('foot', 'shin*', (0, 0, -.34), r_foot, 120), ('bow', '', (0, 0, 0), r_bow, 640, 0)],
    'demonb_flying': [('body', '', (0, 0, 0), f_body, 1700, 0), ('jaw', 'body', tuple(a * k for a, k in zip(JAW, (.56, .56, .549))), f_jaw, 520, 0), *limbs('wing', 'body', (.25, .14, .03), f_wing, 620), *[(f'tail{i}{j}', 'body' if j == 0 else f'tail{i}{j - 1}', ((i - 1) * .1, .2, -.1) if j == 0 else (0, 0, -.17), f_tail if j < 2 else f_claw, 90 if j < 2 else 40, 0) for i in range(3) for j in range(3)]],
}
# ------------------------------------------------------------------ poses. Angles are the browser's (x, y, z; order YXZ), so the two match
def turn(r): return (Matrix.Rotation(r[1], 4, 'Z') @ Matrix.Rotation(r[0], 4, 'X') @ Matrix.Rotation(-r[2], 4, 'Y'))
def aim(d, pole):
    """Rotation that points a hanging limb along d with its front toward pole."""
    z = -V(d).normalized(); y = -(V(pole) - z * V(pole).dot(z)).normalized(); x = y.cross(z); return Matrix((x, y, z)).transposed().to_4x4()
def reach(W, at, root, l1, l2, target, pole):
    a = W @ V(at); t = V(target); d = t - a; n = min(max(d.length, abs(l1 - l2) + .01), (l1 + l2) * .999); d.normalize(); p = V(pole); p = (p - d * p.dot(d)).normalized(); c = (l1 * l1 + n * n - l2 * l2) / (2 * l1 * n); k = d * c + p * math.sqrt(max(0, 1 - c * c)); knee = a + k * l1; return a, knee, a + d * n
def assemble(id, P):
    mats(); W = {}; T = Matrix.Translation(V(P.get('pos', (0, 0, 0)))); ik = P.get('ik', {}); R = {r[0]: r for r in RIGS[id]}; aimed = {}
    for n, up, at, f, tr, mir in RIGS[id]:
        if n in P.get('free', {}): p, r = P['free'][n]; w = T @ Matrix.Translation(V(p)) @ turn(r)
        elif n in aimed: w = aimed[n]
        elif n in ik: # n is the upper bone: (target, pole, turn of the end part)
            lo, end = ik[n][3:]; l1, l2 = -R[lo][2][2], -R[end][2][2]; a, k, e = reach(W[up], at, T, l1, l2, T @ V(ik[n][0]), ik[n][1]); w = Matrix.Translation(a) @ aim(k - a, V(ik[n][1]) if 'arm' not in n else -V(ik[n][1])); aimed[lo] = Matrix.Translation(k) @ aim(e - k, V(ik[n][1]) if 'arm' not in n else -V(ik[n][1])); aimed[end] = Matrix.Translation(e) @ (turn(ik[n][2]) if ik[n][2] is not None else aim(e - k, -V(ik[n][1])))
        else: w = (W[up] if up else T) @ Matrix.Translation(V(at) + V(P.get('move', {}).get(n, (0, 0, 0)))) @ turn(P.get(n, (0, 0, 0)))
        W[n] = w
        for o in new(f): o.matrix_world = w @ (Matrix.Scale(-1, 4, (1, 0, 0)) if mir else Matrix()) @ o.matrix_world
    return W
def legs(L, R, turnL=0, turnR=0, pole=(0, -1, 0)): return {'thighL': (L, (pole[0] + .25, *pole[1:]), (0, turnL, 0), 'shinL', 'footL'), 'thighR': (R, (pole[0] - .25, *pole[1:]), (0, turnR, 0), 'shinR', 'footR')}
def melee():
    assemble('demonb_melee', dict(hips=(.06, .12, 0), torso=(.12, .18, .0), head=(-.3, -.3, .05), move={'hips': (0, .0, -.04), 'fistR': (0, 0, -.2)}, uparmL=(.3, -.2, .42), forearmL=(-1.0, 0, 0), uparmR=(-1.15, .15, -.34), forearmR=(-.4, 0, 0), ik=legs((.27, -.16, .07), (-.27, .16, .07), .35, -.45)))
def ranged():
    W = assemble('demonb_ranged', dict(hips=(0, -.55, 0), torso=(-.04, -.55, 0), head=(-.02, .98, 0), tail=(-.25, .3, 0), ik={**legs((.27, -.12, .2), (-.24, .2, .2), .2, -.7), 'uparmL': ((.1, -.50, 1.13), (.7, .1, -.7), None, 'forearmL', 'handL'), 'uparmR': ((-.085, .0, 1.155), (-.8, .5, .1), None, 'forearmR', 'handR')}, move={'hips': (0, .02, -.03)}, free={'bow': ((.1, -.57, 1.14), (0, 0, .16))}))
    B = W['bow']; n = V((-.04, -.03, 1.16)); tip = [B @ V((0, .13, s * .6)) for s in (-1, 1)]; [rod(t, n, .008, mat=M['mg'], seg=8) for t in tip]; d = (B @ V((0, -.1, 0)) - n)
    for o in new(r_bolt): o.matrix_world = Matrix.Translation(n) @ (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ o.matrix_world
def flying():
    P = dict(body=(.0, .1, -.3), jaw=(.3, 0, 0), wingL=(.5, .1, .3), wingR=(.5, -.1, -.3), pos=(0, 0, .75))
    for i in range(3): P[f'tail{i}0'] = (.02 + .1 * (i == 1), 0, (i - 1) * .28); P[f'tail{i}1'] = (-.2, 0, (i - 1) * -.2); P[f'tail{i}2'] = (-.25, 0, (i - 1) * -.2)
    assemble('demonb_flying', P)
SIZE = {'demonb_melee': 1.12, 'demonb_ranged': .93, 'demonb_flying': .8} # from the drawing above to metres in the game
BUILD = {'demonb_melee': (melee, (-.42, -1, .16)), 'demonb_ranged': (ranged, (.62, -1, .14)), 'demonb_flying': (flying, (-.45, -1, .22))}
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; views = [x for x in a if x in ('hero', 'turn', 'game')] or ['hero', 'turn', 'game']; ids = [x for x in a if x in BUILD] or list(BUILD); only = [x for x in a if x not in views and x not in ids]
    for id in ids:
        f, h = BUILD[id]
        if set(views) & {'hero', 'turn'}: shoot(id, f, [v for v in views if v != 'game'], hero=h, roll=0, draft=DRAFT)
        if 'game' in views:
            n = 0; done = set(); extra = [('bolt', '', 0, r_bolt, 90, 0)] if id == 'demonb_ranged' else []
            for p, _, _, g, tr, mir in RIGS[id] + extra:
                name = {'tail': 'tail', 'claw': 'claw'}.get(g.__name__[2:], g.__name__[2:]); n += tr
                if name in done or only and name not in only: continue
                done.add(name); shoot(f'{id}_{name}', lambda: (mats(), [setattr(o, 'matrix_world', Matrix.Scale(SIZE.get(id, 1), 4) @ o.matrix_world) for o in new(g)]), ['game'], budget=tr)
            print(id, 'about', n, 'triangles')
