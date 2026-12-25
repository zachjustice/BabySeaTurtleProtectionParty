"""Rocket launchers. a: worn army bazooka with a beach-umbrella rocket, b: a shark, c: six tubes in the mecha's colours. Each also has its projectile, <id>_shot.
They ride on her right shoulder: the hands hold bars at y = 0, the launcher itself sits further to her right (-y)."""
from airhorn import *
gloss = lambda n, c, **k: mat(n, c, 'plastic', **{'rough': .22, **k})

def parasol(x, y, z, s=1., tail=.75):
    """The striped rocket: a folded beach umbrella with fins. z: where the cloth ends at the back; it reaches 0.55 s further."""
    red, wht, wood, teal, brass = mat('awning red', '#e2352b', 'cloth'), mat('awning white', '#fff3dc', 'cloth'), mat('pole', '#b5793f', 'wood'), mat('teal', '#12939a', 'paint', chip=.3, grime=.2), mat('brass', '#e3aa45', 'brass', game='#f2b93e')
    n = 10; prof = [(.15, 0), (.19, .05), (.2, .14), (.17, .28), (.105, .42), (.04, .52)]; per = 4
    for i in range(n): # cloth panels, sagging between the ribs
        bm = bmesh.new(); L = []
        for r, h in prof: L.append([bm.verts.new((x + s * r * k * C(a), y + s * r * k * S(a), z + s * h)) for j in range(per + 1) for a, k in ((2 * PI * (i + j / per) / n, 1 - .07 * S(PI * j / per)),)])
        for A, B in zip(L, L[1:]): [bm.faces.new((A[j], A[j + 1], B[j + 1], B[j])) for j in range(per)]
        me = kit._obj(bm, 'panel', wht if i % 2 else red, smooth_angle=60); face(me, 1, x, y)
        a = 2 * PI * (i + .5) / n; r = .15 * s * .93; hull([(x + r * C(a + d) * q, y + r * S(a + d) * q, z + s * h) for d, q, h in ((-PI / n * .98, 1.06, .004), (PI / n * .98, 1.06, .004), (-PI / n * .98, 1.0, .0), (PI / n * .98, 1.0, .0), (0, 1.02, -.055), (0, 1.06, -.055))], red if i % 2 else wht, 0)
    lathe([(0, z + .01), (.15 * s, z + .01)], (x, y, 0), mat=mat('under', '#8c1f1a', 'cloth'), seg=20); lathe([(0, z + .5 * s), (.05 * s, z + .5 * s), (.052 * s, z + .53 * s), (.03 * s, z + .55 * s), (.022 * s, z + .585 * s), (0, z + .59 * s)], (x, y, 0), mat=brass, seg=18); ball(.032 * s, wood, (x, y, z + .615 * s), seg=14)
    if tail: tube(.06 * s, z - tail * s, z + .02, teal, x, y, 20); ring(.06 * s, z - .1 * s, .03, .01, brass, x, y, 20)
    return red, wht, wood, teal, brass
def fins(x, y, z, r, L, H, m, n=4, ph=PI / 4, t=.014):
    for i in range(n): a = ph + 2 * PI * i / n; o = plate([(r * .7, 0), (r + H, -L * .35), (r + H, L * .3), (r * .7, L)], t, mat=m, bevel=.003); place(o, (x, y, z), (0, 0, a))

def bazooka(load=True):
    od, od2, wht, wood, dark, stl, tape, rubr = mat('drab', '#4a5a38', 'paint', chip=.75, grime=.6), mat('drab dark', '#303b29', 'paint', chip=.6, grime=.5), mat('stencil', '#e9e0c4', 'paint', chip=.6, grime=.3), mat('grip', '#9a5a2c', 'wood'), mat('rubber', '#22241f', 'rubber'), mat('steel', '#aeb6b6', 'steel', rough=.32), mat('tape', '#c9a86a', 'cloth'), mat('red paint', '#c8372a', 'paint', chip=.5)
    X, Y = -.21, -.08; P = [(.09, -.62), (.095, .72)]
    # tube: open at both ends, dented rings, flared back
    shell([(.17, -.72), (.165, -.68), (.12, -.6), (.1, -.54), (.098, -.5)][::-1] and [(.098, -.5), (.1, -.54), (.12, -.6), (.165, -.68), (.17, -.72)], .014, od2, X, Y, seg=36, inner=dark); [rod((X + .1 * C(a), Y + .1 * S(a), -.55), (X + .152 * C(a), Y + .152 * S(a), -.69), .007, mat=stl, seg=8) for a in np.arange(6) * PI / 3]
    shell([(.098, -.52), (.098, .66), (.112, .68), (.118, .72), (.112, .74)], .014, od, X, Y, seg=36, deep=.4, inner=dark)
    [ring(.098, z, w, .011, m, X, Y) for z, w, m in ((-.42, .04, od2), (-.1, .03, od2), (.14, .035, od2), (.58, .035, od2))]; ring(.098, .5, .06, .004, rubr, X, Y); ring(.098, .455, .015, .004, wht, X, Y); ring(.098, -.3, .11, .008, tape, X, Y); [ring(.1, -.345 + i * .022, .018, .009, tape, X, Y) for i in range(5)]
    for s in (-1, 1): plate(star(.062), .006, (X, Y + s * .1, .33), mat=wht, bevel=0); [block((.045, .006, .012), (X, Y + s * .099, .02 + i * .026), mat=wht, bevel=0) for i in range(3)]
    round_bolts(.112, .58, 8, .009, stl, X, Y)
    # the rocket waits in the muzzle
    if load: parasol(X, Y, .71, 1.05, .5)
    else: mat('awning red', '#e2352b', 'cloth')
    # shoulder rest, grips, trigger box, wire sight, battery box
    block((.05, .13, .2), (X + .115, Y, -.22), mat=dark, bevel=.02); 
    for z, m in ((0, wood), (.31, wood)): bar(z - .1, z + .1, m, r=.032, n=5); [cable([(0, 0, z + d * .085), (-.005, 0, z + d * .125), (-.05, -.02, z + d * .13), (-.115, Y + .0, z + d * .1)], .017, od2, 10) for d in (-1, 1)]
    block((.07, .07, .11), (-.085, -.035, .0), mat=od2, bevel=.012); block((.05, .018, .022), (-.04, -.01, .055), (0, .5, 0), rubr, .005); block((.13, .09, .17), (X + .0, Y - .135, -.02), mat=od, bevel=.012); [block((.1, .012, .014), (X, Y - .183, -.07 + i * .035), mat=dark, bevel=.002) for i in range(4)]; cable([(X - .05, Y - .15, .06), (X - .09, Y - .13, .18), (X - .06, Y - .1, .3), (X - .0, Y - .105, .42)], .009, rubr, 14)
    b = X - .098; cable([(b, Y, .22), (b - .13, Y, .22)], .008, stl, 4); t = [(.045 + .006 * C(a), .006 * S(a)) for a in np.linspace(0, 2 * PI, 7)]; lathe(t, (b - .17, Y, .22), mat=stl, seg=20); [block(q, (b - .17, Y, .22), mat=stl, bevel=0) for q in ((.09, .005, .005), (.005, .09, .005))]; block((.06, .02, .03), (b - .03, Y, -.02), mat=stl, bevel=.004)
    # canvas sling
    cable([(X + .1, Y - .03, -.44), (X + .24, Y - .05, -.3), (X + .27, Y - .06, -.08), (X + .22, Y - .05, .2), (X + .1, Y - .03, .5)], .013, tape, 24)

def shark(shot=False, load=True):
    blue, wht, mouth, tooth, eye, dark, yel, stl, scar = mat('hide', '#3d6f9c', 'bone', rough=.32, game='#3f76a8'), mat('belly', '#f3efe2', 'bone', rough=.35), gloss('mouth', '#c2273a'), gloss('tooth', '#fffbea'), gloss('eye', '#ffd23a'), gloss('dark', '#141c28'), mat('yellow', '#ffb81c', 'paint', chip=.4, grime=.3), mat('steel', '#b8c2c8', 'steel', rough=.28), mat('scar', '#28506f', 'bone')
    X, Y = (0, 0) if shot else (-.27, -.17)
    def f(P): # top is -x
        x, y, z = (P - np.array([X, Y, 0])).T; Q = np.c_[x, y, z]
        d = kit.limb(Q, [(.0, 0, -.72), (0, 0, -.5), (0, 0, -.2), (-.01, 0, .2), (-.02, 0, .5), (-.07, 0, .76), (-.085, 0, .93)], [.05, .085, .16, .205, .195, .14, .05], 18)[0]; d = kit.smin(d, kit.limb(Q, [(.09, 0, .3), (.15, 0, .5), (.165, 0, .72)], [.13, .115, .06], 8)[0], .06)
        return kit.smax(d, -kit.limb(Q, [(.045, 0, .34), (.055, 0, .6), (.075, 0, .95)], [.095, .115, .14], 8)[0], .025)
    o = sculpt(f, (X - .3, Y - .28, -.8), (X + .33, Y + .28, 1.0), fine(300, 72), 'shark', blue); me = o.data; [me.materials.append(m) for m in (wht, mouth)]; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); P = c.reshape(-1, 3); x, y, z = (P - np.array([X, Y, 0])).T
    inside = np.abs(kit.limb(np.c_[x, y, z], [(.045, 0, .34), (.055, 0, .6), (.075, 0, .95)], [.095, .115, .14], 8)[0]) < .02; me.polygons.foreach_set('material_index', np.where(inside & (z > .3), 2, np.where(x > .035 + .02 * np.sin(z * 16) - .1 * kit.smooth(.45, .9, z), 1, 0)).astype(np.int32))
    # teeth: two rows round the jaws
    for r, n, sx, z0 in ((.128, 11, -1, .83), (.118, 9, 1, .7)):
        for i in range(n):
            a = -1.15 + 2.3 * i / (n - 1); cx = .067 if sx < 0 else .06; e = z0 - .13 * abs(a) ** 1.5 - (.0 if sx < 0 else .0); rr = r * (.95 if sx < 0 else .92); b = Vector((X + cx + sx * rr * C(a), Y + rr * S(a), e)); rod(b - Vector((sx * -.008 * C(a), 0, 0)), b + Vector((-sx * .06 * C(a), -.035 * S(a), .012)), .021, .002, tooth, 0, 8)
    # fins
    dors = [(-.15, -.22), (-.4, -.2), (-.42, -.16), (-.33, -.02), (-.18, .16)]; plate([(X + a, b) for a, b in dors], .036, (0, Y, 0), mat=blue, bevel=.013)
    plate([(X + a, b) for a, b in [(.0, -.62), (-.04, -.72), (-.33, -.95), (-.35, -.91), (-.25, -.76), (-.06, -.58), (.08, -.6), (.2, -.74), (.23, -.86), (.2, -.88), (.07, -.76)]], .04, (0, Y, 0), mat=blue, bevel=.013)
    for s in (-1, 1): q = plate([(0, .14), (.03, -.02), (.3, -.16), (.31, -.12), (.2, .08)], .026, mat=blue, bevel=.009); place(q, (X + .07, Y + s * .15, .14), (0, 0, s * (PI / 2 - .55)))
    for s in (-1, 1):
        e = Vector((X - .055, Y + s * (.158), .6)); ball(.046, eye, e, (1, .6, 1), 16); ball(.023, dark, e + Vector((0, s * .021, .01)), (1.35, .6, .75), 12); block((.024, .034, .125), e + Vector((-.038, s * .01, .0)), (0, -.42, 0), scar, .007); [block((.14 - .015 * i, .014, .013), (X + .0, Y + s * (.196 - .002 * i), .3 - i * .042), (0, .18, 0), dark, .004) for i in range(4 if not shot else 2)]
    if shot: return
    # steel harness that makes it a launcher: two belts, exhaust, grips, sight
    for z, r in ((.16, .207), (-.17, .165)): lathe([(r - .02, -.028), (r + .012, -.026), (r + .012, .026), (r - .02, .028)], (X, Y, z), mat=yel, seg=36); round_bolts(r + .012, z + .02, 0, .01, stl, X, Y); [rod((X + (r + .008) * C(a), Y + (r + .008) * S(a), z), (X + (r + .022) * C(a), Y + (r + .022) * S(a), z), .013, mat=stl, seg=6) for a in np.arange(8) * PI / 4 + .3]
    for s in (-1, 1): q = rod((X + .02, Y + s * .1, -.34), (X + .02, Y + s * .135, -.62), .045, .04, mat=dark, seg=18); O = Vector((X + .02, Y + s * .135, -.62)); d = Vector((0, s * .035, -.28)).normalized(); w = lathe([(.036, -.01), (.042, .04), (.07, .1), (.075, .115), (.066, .115), (.034, .04), (0, .03)], mat=stl, seg=22); w.matrix_world = Matrix.Translation(O) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); ring(.045, 0, .02, .008, yel, X + .02, Y + s * .1).matrix_world = Matrix.Translation(Vector((0, s * .002, -.38)) ) @ Matrix.Translation(Vector((X + .02, Y + s * .1, 0)))
    for z in (0, .3): bar(z - .1, z + .1, dark, r=.032, n=5, cap=yel); cable([(0, 0, z - .1), (-.01, -.0, z - .14), (-.07, -.04, z - .15), (-.13, -.1, z - .15)], .019, stl, 8); cable([(0, 0, z + .1), (-.01, -.0, z + .135), (-.07, -.04, z + .14), (-.13, -.1, z + .14)], .019, stl, 8)
    block((.04, .022, .024), (-.045, -.01, .06), (0, .5, 0), yel, .005)
    if not load: return
    # the baby shark waits between the teeth
    small = lathe([(0, .02), (.055, .02), (.07, .1), (.07, .28), (.05, .37), (.02, .42), (0, .425)], (X + .06, Y, .46), mat=yel, seg=20); ring(.069, .66, .03, .004, dark, X + .06, Y, 20); ring(.069, .72, .03, .004, dark, X + .06, Y, 20); ball(.022, mouth, (X + .06, Y, .885), seg=10)

def missiles(load=True):
    m = mecha(); ol, tan, dk, gun, hz, cy, rub, rust = (m[k] for k in ('ol', 'tan', 'dk', 'gun', 'hz', 'cy', 'rub', 'rust')); hole, red, wht = mat('hole', '#0c1013', 'rubber'), mat('warhead', '#d8432a', 'paint', chip=.4), mat('mark', '#efe7d0', 'paint', chip=.4)
    X, Y = -.27, -.19; W, H = .19, .29  # half width in y, height in x
    # pod: chamfered box with six tubes, open front frame
    sec = lambda w, h, c: [(-h, -w + c), (-h, w - c), (-h + c, w), (h - c, w), (h, w - c), (h, -w + c), (h - c, -w), (-h + c, -w)]
    def pod(z0, z1, w, h, c, mt, b=.008, w2=None): w2 = w2 or w; return hull([(X + a, Y + q, z0) for a, q in sec(w, h, c)] + [(X + a * w2 / w, Y + q * w2 / w, z1) for a, q in sec(w, h, c)], mt, b)
    pod(-.3, .42, .165, .125, .04, dk); T = [(X + a, Y + b) for a in (-.065, .065) for b in (-.112, 0, .112)]
    pod(.4, .47, .195, .15, .045, tan, .01)
    for i, (x, y) in enumerate(T):
        shell([(.054, .4), (.054, .52), (.058, .535)], .008, gun, x, y, seg=22, deep=.42, inner=hole)
        if not load: continue
        lathe([(0, .44), (.034, .44), (.036, .49), (.03, .53), (.014, .575), (0, .585)], (x, y, 0), mat=red, seg=16); ring(.0355, .475, .016, .003, wht, x, y, 16)
    # armour plates over the pod
    for s in (-1, 1): plate([(X - .11, -.24), (X - .11, .3), (X - .06, .37), (X + .07, .37), (X + .11, .3), (X + .11, -.1), (X + .05, -.24)], .025, (0, Y + s * .172, 0), mat=ol, bevel=.007); plate([(X - .07, .06), (X - .07, .28), (X - .02, .32), (X + .06, .32), (X + .06, .06)], .012, (0, Y + s * .19, 0), mat=tan, bevel=.004); [block((.1, .01, .02), (X, Y + s * .198, .1 + i * .042), (0, .35, 0), hole, .002) for i in range(4)]; plate([(X + a, b - .1) for a, b in star(.045)], .006, (0, Y + s * .187, 0), mat=wht, bevel=0); bolts([(X + a, Y + s * .184, b) for a, b in ((-.09, -.21), (-.09, .3), (.09, .0), (.085, .3), (.05, -.2))], (0, s, 0), .011, gun)
    [block((.016, .016, .4), (X + dx, Y + s * .176, .04), mat=cy, bevel=.004) for s in (-1, 1) for dx in (-.122, .122)]
    block((.03, .27, .5), (X - .135, Y, .05), mat=ol, bevel=.01); block((.012, .16, .34), (X - .155, Y, .05), mat=tan, bevel=.004)
    for i in range(6): block((.006, .07, .02), (X - .163, Y - .035, -.09 + i * .05), (.7, 0, 0), hz if i % 2 else hole, 0)
    # rear: vents that glow, twin exhausts, pistons
    pod(-.36, -.3, .15, .11, .04, gun, .006); pod(-.47, -.36, .12, .09, .035, ol, .008, .15)
    for i in range(4): block((.016, .2, .03), (X - .075 + i * .05, Y, -.475), (0, .3, 0), cy if i in (1, 2) else hole, .003)
    for s in (-1, 1):
        for dx in (-.075, .075): shell([(.03, -.44), (.036, -.5), (.056, -.58), (.06, -.6)], .008, rust, X + dx, Y + s * .15, seg=20, inner=hole); shell and rod((X + dx, Y + s * .15, -.3), (X + dx, Y + s * .15, -.45), .032, mat=dk, seg=16, bevel=.004); ring(.032, -.36, .02, .008, hz, X + dx, Y + s * .15, 16)
        rod((X, Y + s * .19, -.1), (X, Y + s * .19, -.28), .014, mat=gun, seg=10)
    # sight on her side of the pod, in front of the eye; antenna
    e = Vector((X - .13, Y + .17, .16)); block((.05, .11, .06), e + Vector((.02, -.03, 0)), mat=dk, bevel=.008); shell([(.036, .06), (.036, .18), (.052, .22), (.054, .26)], .008, gun, e.x - .03, e.y + .03, seg=22, deep=.2, inner=dk); lathe([(0, .235), (.044, .235)], (e.x - .03, e.y + .03, 0), mat=cy, seg=22); tube(.034, .02, .07, rub, e.x - .03, e.y + .03, 18); rod((X - .14, Y - .12, -.2), (X - .33, Y - .13, -.24), .006, mat=gun, seg=6); ball(.014, cy, (X - .335, Y - .13, -.241), seg=10)
    # grips, shoulder pad, cable
    for z in (0, .29): bar(z - .1, z + .1, rub, r=.032, n=5, cap=hz); [block((.13, .04, .035), (-.06, -.015, z + d * .125), (.25, 0, 0), gun, .007) for d in (-1, 1)]
    block((.045, .05, .33), (-.13, -.04, .13), mat=dk, bevel=.01); block((.035, .02, .024), (-.04, -.005, .065), (0, .5, 0), hz, .005); block((.05, .2, .17), (X + .15, Y + .02, -.2), mat=rub, bevel=.02)
    cable([(-.12, -.03, -.04), (-.02, -.06, -.13), (-.03, -.12, -.24), (-.16, -.16, -.33)], .013, hz, 16); cable([(X + .1, Y - .1, .36), (X + .19, Y - .11, .24), (X + .18, Y - .1, .02), (X + .11, Y - .08, -.12)], .014, rub, 18)

def umbrella_shot(): parasol(0, 0, .0, 1.05, .45); teal = mat('fin', '#12939a', 'paint'); fins(0, 0, -.44, .05, .16, .11, teal); lathe([(.045, -.5), (.06, -.55), (.03, -.52)], mat=mat('nozzle', '#2a2d2e', 'rubber'), seg=14)
def missile_shot(): red, ol, dk, hz = mat('warhead', '#d8432a', 'paint'), mat('olive', '#5a6a3c', 'paint'), mat('frame', '#22282c', 'paint'), mat('hazard', '#ffb81c', 'paint'); lathe([(0, -.2), (.04, -.2), (.045, -.18), (.045, .06)], mat=ol, seg=12); lathe([(.045, .06), (.045, .1)], mat=hz, seg=12); lathe([(.045, .1), (.036, .17), (.014, .23), (0, .24)], mat=red, seg=12); fins(0, 0, -.2, .04, .1, .06, dk, t=.01)
if __name__ == '__main__':
    go({'rocket_a': (bazooka, SIDE_ON), 'rocket_b': (shark, {**SIDE_ON, 'hero': (-.35, -1, .5)}), 'rocket_c': (missiles, SIDE_ON)}, {'rocket_a_empty': (lambda: bazooka(False), ['game'], 2400), 'rocket_b_empty': (lambda: shark(False, False), ['game'], 2500), 'rocket_c_empty': (lambda: missiles(False), ['game'], 2300), 'rocket_a_shot': umbrella_shot, 'rocket_b_shot': (lambda: shark(True), ['game'], 900), 'rocket_c_shot': missile_shot})
