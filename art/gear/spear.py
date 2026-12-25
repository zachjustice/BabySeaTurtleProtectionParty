"""Umbrella spears, grip at the origin, point up (+z). a: closed beach umbrella (spear_a_shot: the same one, popped open), b: patio-pole harpoon trident, c: rail lance with folded solar vanes."""
from gear import *
from ball import decal, blob, turtle, star
PI = math.pi
def wrap(z0, z1, r, m, n=None, tilt=.14, seg=18):
    n = n or int((z1 - z0) / .02); [lathe([(r * .9, -.0125), (r * 1.22, 0), (r * .9, .0125)], (0, 0, z0 + (z1 - z0) * (i + .5) / n), (tilt * (-1) ** i, 0, 0), m, seg) for i in range(n)]
def ring(z, r, h, m, seg=28, b=.004): return lathe([(r - .012, -h / 2), (r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2), (r - .012, h / 2)], (0, 0, z), mat=m, seg=seg)
def surf(rows, mats, pick, name='surf', closed=True, thick=0, smooth=50):
    """Skin over rows of points (same count each). pick(row, column) -> material index."""
    bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for j in range(len(rows) - 1):
        for i in range(n if closed else n - 1): f = bm.faces.new((V[j][i], V[j][(i + 1) % n], V[j + 1][(i + 1) % n], V[j + 1][i])); f.material_index = pick(j, i)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = kit._obj(bm, name, None, smooth_angle=smooth); [o.data.materials.append(m) for m in mats]
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 0
    return o
def head(z, L, w, m, dk, t=.034):
    """Leaf-shaped point: a diamond section, broad below the middle."""
    P = kit.spline([(.022, 0, 0), (w * .75, 0, L * .12), (w, 0, L * .3), (w * .62, 0, L * .62), (.002, 0, L)], 16); rows = [[(x * a, b * t * min(1, x / w + .25) * .5, z + h) for a, b in ((1, 0), (.72, .55), (0, 1), (-.72, .55), (-1, 0), (-.72, -.55), (0, -1), (.72, -.55))] for x, _, h in P]; return surf(rows, [m, dk], lambda j, i: 0, 'point', smooth=20)
def beach(open=False):
    cor, crm, pole, stl, brs, teal, rope, wood = mat('coral', '#ff5238', 'cloth'), mat('cream', '#fff4dc', 'cloth'), mat('pole', '#f7f3e6', 'paint', chip=.2, grime=.25, rough=.3), mat('steel', '#dfe8ec', 'steel', rough=.24, grime=.2), mat('brass', '#e2a93c', 'brass'), mat('teal', '#128b96', 'plastic'), mat('rope', '#e9d3a0', 'cloth'), mat('wood', '#94552c', 'wood')
    rod((0, 0, -.52), (0, 0, .92), .021, mat=pole, seg=24)
    # crook handle of turned wood, brass collar
    cable([(0, 0, -.5), (0, 0, -.6), (.012, 0, -.68), (.07, 0, -.735), (.135, 0, -.7), (.15, 0, -.63)], .027, wood, 40); ball(.033, brs, (.15, 0, -.622), (1, 1, .8), 20); ring(-.5, .035, .05, brs); ring(-.462, .028, .02, teal)
    wrap(-.17, .17, .023, rope); [ring(z, .034, .022, teal) for z in (-.185, .185)]
    # spear point on a brass socket
    lathe([(.021, -.04), (.05, -.03), (.056, -.01), (.05, .012), (.036, .03), (.04, .05), (.03, .075), (.02, .1)], (0, 0, .93), mat=brs, seg=32); head(1.0, .34, .088, stl, stl, .06); [bolts([(s * .05, 0, .915)], (s, 0, 0), .009, stl) for s in (1, -1)]
    n = 8; N = n * 8; top = .915
    if not open:
        # folded cloth: deep pleats, wound round the pole and tied
        rows = []
        for j in range(30):
            u = j / 29; z = top - .012 - .66 * u; R = float(np.interp(u, [0, .06, .3, .62, .7, .78, 1], [.028, .046, .092, .098, .066, .1, .15])); a = float(np.interp(u, [0, .1, .6, .7, 1], [.0, .16, .2, .1, .34])); tw = .9 * u ** 1.3
            rows.append([(math.cos(f + tw) * R * (1 - a * (.5 + .5 * math.cos(f * n)) ** .8), math.sin(f + tw) * R * (1 - a * (.5 + .5 * math.cos(f * n)) ** .8), z - (.045 * abs(math.sin(f * n / 2)) if u > .97 else 0) - .02 * u * math.cos(f * 3)) for f in np.linspace(0, 2 * PI, N, endpoint=False)])
        surf(rows, [cor, crm], lambda j, i: (i // 8) % 2, 'cloth', thick=.006, smooth=80)
        for s in np.linspace(0, 2 * PI, n, endpoint=False): f = s + .9 + PI / n * 0; rod((math.cos(f) * .05, math.sin(f) * .05, .3), (math.cos(f) * .1, math.sin(f) * .1, .222), .006, mat=stl, seg=8); ball(.013, brs, (math.cos(f) * .103, math.sin(f) * .103, .218), seg=12)
        z = top - .012 - .66 * .7; lathe([(.07, -.018), (.079, -.014), (.079, .014), (.07, .018)], (0, 0, z), (.05, .04, 0), teal, 32); place(ball(.02, brs, seg=18), (0, -.081, z), (0, 0, 0), (1, .5, 1)); plate([(-.013, 0), (.013, 0), (.022, -.12), (0, -.1), (-.022, -.12)], .005, (.01, -.092, z), (-.32, .12, 0), teal, .001)
    else:
        R, H = .74, .3; rows = []
        for j in range(13):
            u = j / 12; rows.append([(lambda p: (math.cos(f) * R * u * p, math.sin(f) * R * u * p, top - H * u ** 1.9 * (1 + .0) + .035 * u * (p < 2) * (abs(math.sin(f * n / 2)) ** 1.5) - 0))(1 - .11 * u * abs(math.sin(f * n / 2))) for f in np.linspace(0, 2 * PI, N, endpoint=False)] if j else [(math.cos(f) * .026, math.sin(f) * .026, top) for f in np.linspace(0, 2 * PI, N, endpoint=False)])
        surf(rows, [cor, crm], lambda j, i: (i // 8) % 2, 'cloth', thick=.008, smooth=80); lathe([(.021, 0), (.05, 0), (.05, .05), (.021, .05)], (0, 0, .5), mat=teal, seg=24)
        for i in range(n):
            f = 2 * PI * i / n; c, s = math.cos(f), math.sin(f); cable([(c * R * u, s * R * u, top - H * u ** 1.9 - .014) for u in np.linspace(.04, 1.0, 7)], .008, stl, 14); rod((c * .045, s * .045, .53), (c * R * .55, s * R * .55, top - H * .55 ** 1.9 - .02), .007, mat=stl, seg=8); ball(.018, brs, (c * R * 1.005, s * R * 1.005, top - H - .012), seg=12)
def trident():
    pole, wht, stl, dk, org, red, wood, brs = mat('pole', '#1f7f78', 'paint', chip=.62, grime=.45, edge=.012), mat('white', '#fff3da', 'paint', chip=.3, grime=.3), mat('steel', '#d3dde0', 'steel', grime=.35), mat('iron', '#2b3135', 'paint', chip=.6), mat('rope', '#ff8a1f', 'cloth'), mat('red', '#e23c2a', 'paint', chip=.35, grime=.3), mat('wood', '#7c4a26', 'wood'), mat('brass', '#d9a03a', 'brass')
    rod((0, 0, -.6), (0, 0, .8), .025, mat=pole, seg=24); lathe([(.024, .02), (.034, .014), (.036, -.03), (.028, -.05), (0, -.052)], (0, 0, -.58), mat=dk, seg=24)
    for z in (.36, -.3): ring(z, .036, .05, dk); [bolts([(s * .034, 0, z)], (s, 0, 0), .009, stl) for s in (1, -1)]
    wrap(-.16, .2, .026, wht_ := mat('grip', '#f0dcae', 'cloth'))
    # crank box of the old patio umbrella
    block((.085, .075, .12), (0, 0, .47), mat=wht, bevel=.014); lathe([(0, 0), (.036, 0), (.036, .012), (.026, .02), (0, .02)], (.043, 0, .47), (0, PI / 2, 0), dk, 28); rod((.06, 0, .47), (.078, 0, .47), .012, mat=stl); hull([(.074, -.012, .46), (.09, -.012, .46), (.074, .012, .46), (.09, .012, .46), (.074, -.01, .39), (.09, -.01, .39), (.074, .01, .39), (.09, .01, .39)], stl, .003); rod((.082, 0, .397), (.135, 0, .397), .0135, .016, red, .004, 20); [bolts([(x, -.0375, .47 + y) for x in (-.028, .028) for y in (-.045, .045)], (0, -1, 0), .008, dk), bolts([(x, .0375, .47 + y) for x in (-.028, .028) for y in (-.045, .045)], (0, 1, 0), .008, dk)]
    # crown: the umbrella's hub, three ribs bent forward into tines
    lathe([(.024, -.06), (.052, -.05), (.06, -.02), (.06, .03), (.045, .05), (.024, .06)], (0, 0, .78), mat=brs, seg=32); block((.41, .046, .05), (0, 0, .8), mat=dk, bevel=.012)
    def tine(x, z0, z1, r): # barbed, faceted
        cable([(0, 0, .8), (x * .7, 0, .8), (x, 0, .85), (x, 0, z0 + .06)] if x else [(0, 0, .8), (0, 0, z0 + .06)], r, dk, 24); L = z1 - z0; w = .062 if x else .074; T = .026
        hull([(x, 0, z1), (x + w, 0, z0 + L * .22), (x - w, 0, z0 + L * .22), (x, T, z0 + L * .28), (x, -T, z0 + L * .28), (x + .012, 0, z0 + L * .16), (x - .012, 0, z0 + L * .16)], stl, .003)
        for s in (1, -1): hull([(x + s * w, 0, z0 + L * .24), (x + s * (w + .012), 0, z0), (x + s * .014, .012, z0 + L * .3), (x + s * .014, -.012, z0 + L * .3), (x + s * .014, 0, z0 + L * .14)], stl, .002)
    tine(0, 1.0, 1.28, .025); [tine(s * .19, .92, 1.17, .022) for s in (1, -1)]
    wrap(.62, .71, .027, org)
    [cable([(s * .06, -.03, .83), (s * .02, -.036, .78), (s * -.03, -.03, .84)], .009, org, 12) for s in (1, -1)]; [cable([(s * .06, .03, .83), (s * .02, .036, .78), (s * -.03, .03, .84)], .009, org, 12) for s in (1, -1)]
    # float and a hank of rope at the tail
    lathe([(.025, .085), (.05, .078), (.075, .045), (.0765, .02)], (0, 0, -.42), mat=red, seg=36); lathe([(.0765, .02), (.077, 0), (.0765, -.02)], (0, 0, -.42), mat=wht, seg=36); lathe([(.0765, -.02), (.075, -.045), (.05, -.078), (.025, -.085)], (0, 0, -.42), mat=red, seg=36)
    for i in range(4): cable([(.03 * math.cos(t) + .012 * i - .018, -.03 + .012 * math.sin(t * 2 + i), -.235 - .0 * i + .07 * math.sin(t) * (1 + .1 * i) - .05) for t in np.linspace(0, 2 * PI, 12)], .0085, org, 30)
    lathe([(.028, -.02), (.044, -.014), (.044, .014), (.028, .02)], (0, 0, -.222), mat=org, seg=20); c = [(.02 + .034 * math.cos(t), 0, -.655 + .034 * math.sin(t)) for t in np.linspace(0, 2 * PI, 14)]; cable([(x - .02, y, z) for x, y, z in c], .009, stl, 30); cable([(0, .005, -.688), (.02, -.01, -.73), (-.01, 0, -.77)], .0105, org, 14); ball(.021, org, (0, 0, -.695), seg=14)
def lance():
    ol, tan, dk, gun, stl, cy, hz, rub, pv = mat('olive', '#56683a', 'paint', chip=.55, grime=.45), mat('tan', '#c39a5c', 'paint', chip=.5, grime=.4), mat('frame', '#1f262b', 'paint', chip=.35, grime=.35), mat('gun', '#5d676c', 'steel', rough=.36), mat('edge', '#eef5f7', 'steel', rough=.4, grime=.15, game='#dbe6ea'), mat('cyan', '#0fd2ff', 'glow', strength=2.6, game='#4af0ff'), mat('hazard', '#ffb81c', 'paint', chip=.35, grime=.3), mat('rubber', '#2a2d30', 'rubber'), mat('solar', '#12306e', 'plastic', rough=.12)
    rod((0, 0, -.56), (0, 0, .62), .024, mat=dk, seg=20); [ring(-.2 + i * .036, .034, .03, rub, 16, .006) for i in range(12)]; [ring(z, .04, .024, hz, 8) for z in (-.235, .245)]
    # tail: battery and fins
    lathe([(.024, .1), (.05, .085), (.056, .06), (.056, -.05), (.045, -.075), (.02, -.08)], (0, 0, -.5), mat=ol, seg=10); ring(-.5, .0595, .03, cy, 10); ring(-.455, .06, .014, dk, 10); ring(-.545, .06, .014, dk, 10); lathe([(.03, 0), (.044, -.05), (.036, -.055), (.02, -.02), (0, -.02)], (0, 0, -.575), mat=gun, seg=16); lathe([(0, 0), (.021, 0)], (0, 0, -.597), mat=cy, seg=14)
    for k in range(3): o = plate([(.05, .06), (.13, -.06), (.13, -.12), (.05, -.06)], .012, (0, 0, -.5), (0, 0, k * 2 * PI / 3 - PI / 2), ol, .003)
    # collar that carries the vanes
    lathe([(.024, -.04), (.06, -.03), (.07, -.01), (.07, .04), (.055, .06), (.024, .065)], (0, 0, .33), mat=dk, seg=12); lathe([(.024, -.05), (.05, -.045), (.065, -.02), (.065, .03), (.05, .055), (.024, .06)], (0, 0, .68), mat=ol, seg=12); ring(.685, .068, .016, cy, 12)
    # four folded solar vanes, like a half-shut umbrella: hinged at the front, spread at the back
    for k in range(4):
        a = k * PI / 2 + PI / 4; parts = [plate([(-.055, 0), (.055, 0), (.085, -.3), (.062, -.4), (-.062, -.4), (-.085, -.3)], .016, mat=dk, bevel=.003), plate([(-.046, -.02), (.046, -.02), (.073, -.296), (.055, -.382), (-.055, -.382), (-.073, -.296)], .0215, mat=pv, bevel=.001)]
        parts += [block((.0035, .0245, .35), (x, 0, -.2), (0, x * -4.4 * .06, 0), stl, 0) for x in (-.027, 0, .027)] + [block((w, .0245, .0035), (0, 0, z), mat=stl, bevel=0) for z, w in ((-.09, .108), (-.16, .122), (-.23, .135), (-.3, .144))] + [hull([(s * .058, y, .0) for y in (-.012, .012)] + [(s * .067, y, 0) for y in (-.012, .012)] + [(s * .087, y, -.3) for y in (-.012, .012)] + [(s * .097, y, -.3) for y in (-.012, .012)], cy, 0) for s in (1, -1)] + [rod((-.05, 0, .004), (.05, 0, .004), .0135, mat=gun, seg=14)]
        M = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((0, -.066, .685)) @ Matrix.Rotation(-.3, 4, 'X')
        for p in parts: p.matrix_world = M @ p.matrix_world
        d = Vector((math.sin(a), -math.cos(a), 0)); kit.piston(d * .06 + Vector((0, 0, .35)), d * .125 + Vector((0, 0, .44)), .011, gun, stl)
    # rails with a glowing gap
    for s in (1, -1):
        plate([(s * .03, .7), (s * .08, .73), (s * .098, .82), (s * .085, 1.02), (s * .03, 1.2), (s * .022, 1.16), (s * .032, .98), (s * .03, .8)][::s], .05, mat=stl, bevel=.006); plate([(s * .05, .74), (s * .088, .76), (s * .09, .84), (s * .076, .97), (s * .052, .99), (s * .045, .86)][::s], .066, mat=ol, bevel=.006); [block((.022, .069, .011), (s * .067, 0, .8 + i * .03), (0, s * .4, 0), hz if i % 2 else dk, .001) for i in range(4)]; bolts([(s * .066, -.033, .95), (s * .066, -.033, .775)], (0, -1, 0), .008, stl); bolts([(s * .066, .033, .95), (s * .066, .033, .775)], (0, 1, 0), .008, stl)
    lathe([(0, .7), (.017, .72), (.017, 1.0), (.0, 1.13)], mat=cy, seg=10); [ring(z, .034, .02, dk, 10) for z in (.78, .86, .94)]
D = {'spear_a': (lambda: beach(), {'roll': -34, 'hero': (-.5, -1, .2)}), 'spear_b': (trident, {'roll': -34, 'hero': (-.4, -1, .2)}), 'spear_c': (lance, {'roll': -34, 'hero': (-.45, -1, .2)})}
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != 'spear_a_shot']; only = 'spear_a_shot' in sys.argv and not a; views = [x for x in a if x in ('hero', 'turn', 'game')]; ids = [x for x in a if x in D]
    if not only: sys.argv[1:] = a; main(D)
    if only or ((not ids or 'spear_a' in ids) and (not views or 'game' in views)): shoot('spear_a_shot', lambda: beach(True), ['game'])
