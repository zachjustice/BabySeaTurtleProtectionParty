"""The sea turtle god, hyper-realistic horror version: a colossal leatherback that should not exist, hauling out of the surf.
python3 turtle_horror.py hero front side back contrast [--draft]"""
import sys, zlib
from kit import *
from kit import _stretch
OUT = '/work/out/turtle_horror'; CACHE = OUT + '/cache'; DRAFT = '--draft' in sys.argv; RES = .55 if DRAFT else .8
rng = np.random.default_rng(7)

# ------------------------------------------------------------------ helpers
@njit(parallel=True, fastmath=True, cache=True)
def _tube(P, C, A, B, W):
    n = C.shape[0] - 1; N = P.shape[0]; D = np.empty(N); U = np.empty(N); V = np.empty(N)
    for i in prange(N):
        best = 1e9; bu = 0.; bv = 0.
        for k in range(n):
            ax, ay, az = C[k]; bx, by, bz = C[k+1]; ex, ey, ez = bx-ax, by-ay, bz-az; L = ex*ex + ey*ey + ez*ez; qx, qy, qz = P[i,0]-ax, P[i,1]-ay, P[i,2]-az
            t = min(1., max(0., (qx*ex + qy*ey + qz*ez) / L)); a = A[k] + (A[k+1]-A[k])*t; b = B[k] + (B[k+1]-B[k])*t; qx -= ex*t; qy -= ey*t; qz -= ez*t
            wx, wy, wz = W[k,0]+(W[k+1,0]-W[k,0])*t, W[k,1]+(W[k+1,1]-W[k,1])*t, W[k,2]+(W[k+1,2]-W[k,2])*t; u = qx*wx + qy*wy + qz*wz; r2 = max(0., qx*qx + qy*qy + qz*qz - u*u)
            k0 = math.sqrt(u*u/(a*a) + r2/(b*b)); k1 = math.sqrt(u*u/(a**4) + r2/(b**4)) + 1e-9; d = k0*(k0-1)/k1 if k0 > .3 else -.7*min(a, b)
            if d < best: best = d; bu = (k+t)/n; bv = u/a
        D[i] = best; U[i] = bu; V[i] = bv
    return D, U, V
def tube(P, pts, a, b=None, w=(1, 0, 0), n=28):
    """Tube of elliptical section: half size a along w, b across it (lists of values along the path; w may be a list of vectors). Returns distance, u along, v across -1..1."""
    c = spline(pts, n); t = np.linspace(0, 1, n + 1); f = lambda x: np.interp(t, np.linspace(0, 1, len(x)), x).astype(float); a = f(np.atleast_1d(a)); b = a if b is None else f(np.atleast_1d(b))
    w = np.atleast_2d(np.array(w, float)); w = np.stack([np.interp(t, np.linspace(0, 1, len(w)), w[:, i]) for i in range(3)], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; w = w - (w * T).sum(1)[:, None] * T; w /= np.linalg.norm(w, axis=1)[:, None]
    return _tube(np.asarray(P, np.float64), c, a, b, w)
def rotx(P, a): c, s = math.cos(a), math.sin(a); return np.c_[P[:, 0], P[:, 1]*c - P[:, 2]*s, P[:, 1]*s + P[:, 2]*c]
def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)
def mesh(name, v, f, mat, attrs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist() if len(v) < 1 else [tuple(x) for x in v], [], [tuple(x) for x in f]); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    for k, a in (attrs or {}).items(): A = me.attributes.new(k, 'FLOAT', 'POINT'); A.data.foreach_set('value', np.asarray(a, np.float32))
    return o
def carve(name, f, lo, hi, res, mat, attrs, dep):
    """sculpt() with a disc cache keyed on this file's modelling source."""
    os.makedirs(CACHE, exist_ok=True); p = f'{CACHE}/{name}_{int(res*RES)}_{zlib.crc32(dep.encode()):08x}.blend'
    if os.path.exists(p):
        with bpy.data.libraries.load(p) as (a, b): b.objects = [name]
        o = b.objects[0]; bpy.context.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(mat); return o
    for q in os.listdir(CACHE):
        if q.startswith(f'{name}_{int(res*RES)}_'): os.remove(f'{CACHE}/{q}')
    o = sculpt(f, lo, hi, int(res * RES), name, None, attrs); o.name = name; drop_islands(o); bpy.data.libraries.write(p, {o}); o.data.materials.append(mat); return o
def drop_islands(o):
    """Loose crumbs of a sculpt are folded away inside the body."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    me = o.data; n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); _, k = connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), (n, n)), False); bad = np.bincount(k)[k] < n * .02
    v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[bad] = (0, 4, 1.5); me.vertices.foreach_set('co', v.ravel()); me.update(); print('crumbs', bad.sum())
def src(*fs):
    import inspect; return ''.join(inspect.getsource(f) for f in fs) + repr((HP, HS, HR.tolist(), GAPE, EYE, SHC, SHR, FL, FR))

# ------------------------------------------------------------------ layout, metres
HP = (.15, -3.0, 3.45); HS = 1.36; HR = np.array(Euler((math.radians(-2), math.radians(6), math.radians(7))).to_matrix()); GAPE = math.radians(44)   # head place, size, turn
EYE = (.90, -1.24, .72)
SHC = (0, 4.4, 3.5); SHR = -.24    # carapace centre and tilt
FL = dict(p=[(1.8, .5, 2.4), (4.5, -.7, 3.0), (5.9, -2.3, 1.7), (6.2, -4.0, .5), (5.6, -6.0, .1)], a=[1.1, .85, .85, .95, .12], b=[1.0, .62, .36, .20, .05], w=[(0, .4, 1), (.3, .8, .7), (.7, .6, .5), (1, .2, .12), (1, .3, .02)])
FR = dict(p=[(-1.8, .4, 2.3), (-4.3, -1.4, 2.8), (-5.1, -3.5, 1.6), (-5.0, -5.3, .5), (-4.0, -7.2, .1)], a=[1.1, .85, .85, .92, .12], b=[1.0, .62, .36, .20, .05], w=[(0, .4, 1), (-.4, .8, .7), (-.8, .5, .5), (-1, -.1, .12), (-1, -.5, .02)])
HL, HRR = [(1.8, 7.4, 1.3), (3.6, 8.7, .9), (4.7, 10.2, .3), (4.8, 11.6, .08)], [(-1.8, 7.4, 1.3), (-3.4, 9.0, .9), (-4.0, 10.6, .3), (-3.8, 12.0, .08)]
def to_head(P): return (P - np.array(HP)) @ HR / HS
def from_head(Q): return (np.atleast_2d(Q) * HS) @ HR.T + np.array(HP)

# ------------------------------------------------------------------ head and neck
MAW = dict(p=[(0, -2.7, -.95), (0, -1.35, -.42), (0, -.3, -.26), (0, .7, -.32), (0, 1.7, -.75), (0, 2.5, -1.1)], a=[.74, .86, .86, .70, .46, .15], b=[.62, .62, .58, .50, .34, .15])
def maw(Q): a = tube(Q, MAW['p'], MAW['a'], MAW['b']); return smin(a[0], ell(rotx(Q, -GAPE), (0, -.75, .06), (.76, 1.15, .36)), .1), a[1]
SCARS = [[(.95, -1.9, 1.05), (.85, -1.45, 1.12), (.80, -1.1, .45), (.98, -.7, .1)], [(.45, -1.9, 1.2), (.2, -1.2, 1.55), (.15, -.5, 1.6)], [(-.9, -1.0, 1.4), (-.75, -.5, 1.55), (-.95, .1, 1.35)], [(-.55, -2.1, .75), (-.75, -1.7, .4), (-.98, -1.1, .2)]]
def scar(Q): return np.minimum.reduce([tube(Q, s, .012, n=12)[0] for s in SCARS])
def eye_frame(sx): g = unit((sx * .62, -1, .02)); r = unit(np.cross(g, (0, 0, 1))); return g, r, np.cross(r, g)
def head_f(P, detail=True):
    Q = to_head(P); M = mirror(Q); w = fbm(Q, 1.3, 3, seed=3) * .05; M[:, 0] += w * .6; M[:, 2] += w * .5
    top = union([ell(M, (0, -.45, .66), (1.20, 1.35, .80)), ell(M, (0, -1.38, .50), (.86, .84, .54)), tube(M, [(0, -.7, 1.30), (0, -1.55, 1.02), (0, -2.08, .66), (0, -2.24, .30)], [.20, .16, .13, .10])[0], ell(M, (.95, -.05, .25), (.44, .8, .70)), tube(M, [(.30, -2.0, .80), (.60, -1.70, .90), (1.03, -1.24, 1.07), (1.22, -.6, .92)], [.10, .19, .24, .15])[0]], .22)
    L = rotx(M, -GAPE)    # undo the opening of the lower jaw
    low = union([tube(L, [(1.10, .15, -.10), (1.06, -.7, -.26), (.66, -1.65, -.28), (0, -2.16, -.20)], [.30, .30, .27, .25])[0], ell(L, (0, -.85, -.50), (.95, 1.2, .24))], .15)
    neck = tube(Q, [(0, .1, .25), (0, .9, .0), (-.05, 1.9, -.45), (-.1, 3.1, -1.0)], [1.12, 1.08, 1.2, 1.5], [.95, .95, 1.05, 1.2])[0]
    web = ell(M, (1.05, -.30, -.42), (.14, .66, .64), (.35, 0, 0)); pouch = ell(M, (0, .15, -.95), (.82, .95, .45), (.5, 0, 0))
    d = smin(union([top, low], .1), union([neck, web, pouch], .25), .3)
    # skin folds and scales, kept off the beak
    beak = smooth(-1.55, -1.95, Q[:, 1]) ; g, r, u = eye_frame(1); E = np.array(EYE); e = M - E; ey = np.c_[e @ r, e @ -g, e @ u]; er = np.sqrt((ey[:, 0] / 1.3)**2 + (ey[:, 2])**2 + (ey[:, 1] * .8)**2)
    nk = smooth(-.3, .7, Q[:, 1]); fold = np.sin(Q[:, 1] * 15 + 3.2 * fbm(Q * (1.4, .8, 1.4), 1.2, 3, seed=9) + Q[:, 2] * 2.5); d = d - nk * (.050 * (1 - np.abs(fold)) ** 1.0 * (1 + noise(Q, 1.5)) + .05 * fbm(Q, 2.2, 3))
    wf = smooth(.35, .1, np.abs(M[:, 0] - 1.07)) * smooth(-1.0, -.7, Q[:, 1]) * smooth(.3, 0, Q[:, 1]) * smooth(.3, -.05, Q[:, 2]); d = d - wf * .035 * np.sin(Q[:, 1] * 26 + Q[:, 2] * 9 + 3 * noise(Q, 2.))
    if detail:
        c1, c2, cid = cells(Q + .06 * np.c_[noise(Q, 3), noise(Q, 3, 1), noise(Q, 3, 2)], 4.2, 5); sc = smooth(0, .22, c2 - c1); crown = smooth(.75, 1.15, Q[:, 2]) * (1 - nk) * (1 - beak); side = (1 - smooth(.75, 1.15, Q[:, 2])) * (1 - nk) * (1 - beak)
        d = d - crown * (sc * .035 - .02 + .02 * cid); s1, s2, sid = cells(Q, 11., 6); d = d - (side + nk * .55) * (smooth(0, .3, s2 - s1) * .011 * (.4 + sid)); w1, _, wid = cells(Q, 6.5, 8); d = d - (nk + .5 * side) * np.where(wid > .74, smooth(.42, .05, w1), 0) * .05
        rg = 1 - np.abs(np.sin(er * 62 + 2.5 * noise(Q, 3.))); d = d - smooth(.62, .40, er) * smooth(.24, .34, er) * .022 * rg
        d = d - .012 * (1 - .7 * beak) * fbm(Q, 9, 3) - .016 * ridged(Q * (1, 3.2, 1), 2.4, 3, seed=4) * (1 - nk) - beak * .035 * (ridged(Q * (3.2, 3.2, .5), 2.2, 4, seed=12) - .5)
    d = smin(d, np.linalg.norm(e * (1, 1, 1), axis=1) - .385, .12); sd = scar(Q); d = d + .035 * smooth(.055, 0, sd) - .018 * smooth(.02, .06, sd) * smooth(.12, .07, sd)
    d = smax(d, -maw(Q)[0], .07)
    # cutting edges of the beak: two cusps with a notch above, one hook below
    jag = .035 * ridged(Q, 5.5, 2, seed=2); cus = union([tube(M, [(.22, -2.02, .55), (.31, -2.20, .24), (.34, -2.24, -.12)], [.26, .17, .02])[0], tube(M, [(.10, -2.10, .40), (.56, -1.90, .14), (.95, -1.25, .02), (1.09, -.5, -.08)], [.11, .11, .09, .06], [.16, .17, .15, .10])[0] - jag], .06)
    hk = union([tube(L, [(0, -2.08, -.28), (0, -2.24, .0), (0, -2.24, .34)], [.24, .17, .02])[0], tube(L, [(0, -2.18, -.04), (.60, -1.80, .02), (1.0, -.95, .02), (1.09, -.3, -.05)], [.10, .09, .08, .05], [.14, .13, .12, .06])[0] - jag], .06)
    d = smin(d, smin(cus, hk, .02), .07); chip = sph(Q, (-.74, -1.86, -.06), .14); d = smax(d, -chip, .04)
    for sx in (1, -1): d = smax(d, -ell(Q, (sx * .10, -2.13, .74), (.030, .10, .055), (0, sx * .5, 0)), .05)
    tg = tube(rotx(Q, -GAPE), [(0, .3, -.12), (0, -.4, -.20), (.03, -1.15, -.20), (.05, -1.55, -.14)], [.42, .50, .42, .12], [.16, .15, .13, .05])[0]; d = smin(d, tg - .035 * ridged(Q * (1, 2.2, 1), 3, 4) - .012 * noise(Q, 22) + .04 * np.exp(-(Q[:, 0] / .05)**2), .06)
    # eyelids: hollow for the ball, almond opening
    d = smax(d, -(np.linalg.norm(e, axis=1) - .303), .015); lid = np.where(Q[:, 0] < 0, .15, .155) * np.where(ey[:, 2] + .3 * ey[:, 0] > -.02, .52, .95); up = ey[:, 2] + .02 + .30 * ey[:, 0]; op = np.maximum(np.sqrt((ey[:, 0] / .29)**2 + (up / lid)**2) - 1, 0) * .15 + np.where(ey[:, 1] > .05, 1, 0) - np.where((np.sqrt((ey[:, 0] / .29)**2 + (up / lid)**2) < 1), .05, 0)
    d = smax(d, -op, .03); return d * HS * .82
def head_attrs():
    q = to_head
    def beak(P): Q = q(P); M = mirror(Q); L = rotx(M, -GAPE); a = tube(M, [(.15, -2.16, .30), (.62, -1.92, .12), (.96, -1.25, .02)], .12)[0]; b = tube(L, [(0, -2.15, .05), (.66, -1.80, .0), (1.0, -.95, .0)], .10)[0]; return np.maximum(smooth(.18, .0, np.minimum(a, b) + .06 * noise(Q, 6)), smooth(-1.75, -2.05, Q[:, 1] + .15 * noise(Q, 4)) * smooth(-.4, -.1, Q[:, 2]))
    return dict(inner=lambda P: smooth(.10, -.0, maw(q(P))[0]) * smooth(-2.0, -1.7, q(P)[:, 1]), depth=lambda P: smooth(-1.2, 1.2, q(P)[:, 1]), beak=beak, scar=lambda P: smooth(.07, .0, scar(q(P))), pale=lambda P: smooth(-.2, -1.1, q(P)[:, 2]), eyes=lambda P: (lambda M: np.maximum(smooth(.42, .27, np.linalg.norm(M - np.array(EYE), axis=1)), .8 * smooth(.16, .04, tube(M, [(1.08, -1.45, .5), (1.12, -1.42, .3), (1.13, -1.2, 0), (1.12, -1.0, -.4)], .02)[0])))(mirror(q(P))), rim=lambda P: smooth(.045, .0, np.linalg.norm(mirror(q(P)) - np.array(EYE), axis=1) - .303))

# ------------------------------------------------------------------ carapace: seven torn keels
def to_shell(P): return rotx(P - np.array(SHC), -SHR)
def from_shell(Q): return rotx(np.atleast_2d(Q), SHR) + np.array(SHC)
def shell_f(P):
    Q = to_shell(P); x, y, z = Q.T; yy = y / 6.2; taper = np.where(y > 0, 1 - .42 * smooth(0, 1, yy) , 1 - .10 * smooth(0, 1, -yy)); X = x / taper
    B = np.c_[X, y, z]; d = ell(B, (0, 0, -.4), (5.1, 6.2, 3.55)); ph = np.arctan2(X / 5.1, np.maximum(z + .4, 0) / 3.55 + 1e-6); wob = .05 * noise(Q, .5, 3) + .02 * noise(Q, 1.6, 4)
    k = (ph + wob) / .46; kid = np.clip(np.round(k), -3, 3); off = np.abs(k - kid); ridge = np.clip(1 - off / .5, 0, 1)**2.2; per = y * 1.05 + kid * .37 + .3 * noise(Q, .4, 8); saw = per - np.floor(per); hook = smooth(0, .72, saw) * smooth(1.0, .82, saw); big = np.where(np.abs(kid) == 0, 1.25, np.where(np.abs(kid) == 2, 1.0, .62)) * (1 + .7 * noise(np.c_[kid * 3.3, np.floor(per) * 1.7 + .5, kid * 0 + .3], 1.))
    ends = smooth(6.2, 4.6, np.abs(y)); amp = ridge * (.16 + .62 * hook * big) * (.35 + .65 * ends); erode = smooth(-.1, .5, fbm(Q, .55, 3, seed=21)); d = d - amp * (1 - .55 * erode)
    c1, c2, cid = cells(Q + .1 * np.c_[noise(Q, 1.5), noise(Q, 1.5, 1), noise(Q, 1.5, 2)], 1.9, 31); d = d - .05 * smooth(0, .12, c2 - c1) - .06 * (cid - .5); s1, s2, _ = cells(Q, 5.5, 32); d = d - .025 * smooth(0, .25, s2 - s1) - .07 * fbm(Q, 1.6, 5, seed=5) - .035 * ridged(Q * (1, .35, 1), 3, 4, seed=7)
    crk = np.minimum.reduce([tube(Q, s, .02, n=16)[0] for s in ([(-1.3, -4.9, 1.5), (-1.9, -2.9, 2.4), (-1.2, -1.5, 3.0), (-1.7, 0, 3.0), (-2.6, 1.3, 2.4)], [(1.8, -4.0, 1.9), (2.3, -2.2, 2.4), (3.2, -1.2, 1.9)])]); d = d + .22 * smooth(.16, 0, crk + .05 * noise(Q, 4))
    rim = z + 1.0 - .16 * np.sin(y * 3.1 + .6 * np.sign(x)) * smooth(2.8, 4.5, np.abs(x)) + .08 * fbm(Q, 1.8, 3) - 1.5 * np.exp(-(x / 2.6)**4) * smooth(-3.9, -5.2, y); d = smax(d, -rim, .14)
    d = smax(d, -(ell(B, (0, 0, -.75), (4.8, 5.9, 3.3))), .1); bite = np.minimum(sph(Q, (-5.2, -1.6, -.7), 1.1), sph(Q, (-5.2, -.2, -.8), .8)) + .12 * noise(Q, 3.5); d = smax(d, -bite, .06); return d * .72
def body_f(P):
    Q = P; d = union([ell(to_shell(P), (0, .1, -1.5), (4.0, 5.4, 2.3)), ell(P, (0, .1, 2.0), (2.8, 2.2, 2.0))], .5); u0 = np.zeros(len(P)); blade = np.zeros(len(P)); vv = np.zeros(len(P)); best = np.full(len(P), 9.)
    for F, k in ((FL, .7), (FR, .7), (dict(p=HL, a=[.8, .7, .75, .1], b=[.6, .32, .16, .05], w=[(0, .3, 1), (.7, -.4, .3), (1, -.5, .05)]), .5), (dict(p=HRR, a=[.8, .7, .75, .1], b=[.6, .32, .16, .05], w=[(0, .3, 1), (-.7, -.4, .3), (-1, -.4, .05)]), .5)):
        e, u, v = tube(P, F['p'], F['a'], F['b'], F['w'], 34); bl = smooth(.38, .62, u); e = e - bl * (.055 * np.clip(np.cos((v + .1 * noise(P, 1.)) * 9.5), 0, 1)**2 * smooth(1, .8, u)) + bl * .05 * np.clip(noise(P, 2.6, 4), 0, 1) * smooth(.75, 1, np.abs(v)); s = e < best; best = np.where(s, e, best); u0 = np.where(s, u, u0); blade = np.where(s, bl, blade); vv = np.where(s, v, vv); d = smin(d, e, k)
    tail = tube(P, [(0, 8.6, 1.3), (.1, 10.6, .7), (.4, 12.0, .25)], [.55, .3, .04])[0]; d = smin(d, tail, .4)
    arm = (1 - blade) * smooth(.4, 0, best); fold = 1 - np.abs(np.sin(u0 * 48 + 3.5 * fbm(P, .9, 3) + vv * 1.5)); d = d - arm * smooth(.08, .2, u0) * .07 * fold * (1 + noise(P, .9)) - .06 * fbm(P, 1.1, 4)
    c1, c2, cid = cells(P + .08 * np.c_[noise(P, 2), noise(P, 2, 1), noise(P, 2, 2)], 3.2, 41); edge = blade * smooth(.35, .8, np.abs(vv)); d = d - edge * .035 * smooth(0, .2, c2 - c1) * (.5 + cid); s1, s2, sid = cells(P, 7.5, 42); d = d - .018 * smooth(0, .3, s2 - s1) * (.3 + sid); w1, _, wid = cells(P, 3.6, 43); d = d - (1 - blade) * np.where(wid > .72, smooth(.4, .05, w1), 0) * .07; return d * .8
def shell_at(): return dict(low=lambda P: smooth(.3, -.7, to_shell(P)[:, 2]))
def body_at(): return dict(low=lambda P: smooth(1.6, .1, P[:, 2]), pale=lambda P: smooth(2.4, .8, P[:, 2]) * smooth(3.6, 2.6, np.abs(P[:, 0])))

# ------------------------------------------------------------------ materials
def wet(m, n, lo=.12, hi=.5, coat=.7): m.link(m.ramp(n, [(.35, lo), (.7, hi)]), 'Roughness'); m.p['Coat Weight'].default_value = coat; m.p['Coat Roughness'].default_value = .09
def spots(m, scale, lo, hi, vec=None):
    x = m.node('TexVoronoi'); x.inputs['Scale'].default_value = scale; x.inputs['Randomness'].default_value = 1; c = m.coord(); w = m.node('VectorMath', operation='ADD'); q = m.node('VectorMath', operation='SCALE'); q.inputs['Scale'].default_value = .5 / scale; k = m.node('TexNoise'); k.inputs['Scale'].default_value = scale * 1.7; m.l.new(k.outputs['Color'], q.inputs[0]); m.l.new(c, w.inputs[0]); m.l.new(q.outputs[0], w.inputs[1]); m.l.new(w.outputs[0], x.inputs['Vector']); return m.ramp(x.outputs['Distance'], [(lo, 1.), (hi, 0.)])
def skin_mat(head):
    m = Mat('skin', (.05, .055, .06), .35, Subsurface_Weight=.08, Subsurface_Radius=(.12, .05, .03), Subsurface_Scale=.3); big = m.noise(.55, 9, .62, .6); mid = m.noise(3.1, 10, .7, .3); fine = m.noise(22, 6, .7)
    c = m.mix(m.ramp(big, [(.36, 0.), (.64, 1.)]), (.012, .016, .021), (.062, .058, .050)); c = m.mix(m.ramp(mid, [(.45, 0.), (.75, .8)]), c, (.10, .11, .115))
    patch = m.ramp(m.noise(.9, 6, .6, .8), [(.38, 0.), (.54, 1.)]); sp = m.math('MULTIPLY', m.math('MAXIMUM', spots(m, 6.5, .10, .26), m.math('MULTIPLY', spots(m, 17, .12, .30), .8)), patch); c = m.mix(m.math('MULTIPLY', sp, .9), c, (.52, .47, .45))
    pink = m.math('MULTIPLY', m.ramp(m.noise(1.5, 7, .7, 1.), [(.56, 0.), (.70, 1.)]), .55); c = m.mix(pink, c, (.30, .17, .15)); c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', m.attr('pale'), m.ramp(mid, [(.4, .1), (.65, 1.)])), .42), c, (.24, .20, .18))
    c = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.40, 1.), (.52, 0.)]), .85), c, (.008, .009, .010)); c = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.53, 0.), (.66, 1.)]), .35), c, (.30, .29, .27))
    algae = m.math('MULTIPLY', m.ramp(m.noise(1.1, 9, .7), [(.52, 0.), (.66, 1.)]), .45); c = m.mix(algae, c, (.045, .055, .018)); rough = m.math('MULTIPLY', mid, 1.); h = m.math('ADD', m.math('MULTIPLY', fine, .5), m.math('MULTIPLY', m.noise(70, 3, .6), .25)); v = m.node('TexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 20; m.l.new(m.coord(), v.inputs['Vector']); h = m.math('ADD', h, m.ramp(v.outputs['Distance'], [(0., 0.), (.12, .7)])); wet(m, rough, .20, .58, .35)
    if head:
        c = m.mix(m.math('MULTIPLY', m.attr('scar'), .8), c, (.42, .27, .24)); bk = m.mix(m.ramp(m.noise(2.2, 10, .75, .6, vec=_stretch(m, .8)), [(.36, 0.), (.66, 1.)]), (.020, .019, .018), (.21, .165, .11)); bk = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.54, 0.), (.66, 1.)]), .45), bk, (.42, .36, .26)); bk = m.mix(m.ramp(m.curvature(), [(.40, .9), (.49, 0.)]), bk, (.012, .010, .008)); c = m.mix(m.attr('beak'), c, bk)
        c = m.mix(m.math('MULTIPLY', m.attr('eyes'), .75), c, (.16, .07, .065)); c = m.mix(m.attr('rim'), c, (.36, .11, .10))
        fl = m.mix(m.ramp(m.noise(3.5, 9, .7, 1.), [(.35, 0.), (.68, 1.)]), (.10, .035, .042), (.27, .125, .125)); fl = m.mix(m.ramp(m.attr('depth'), [(.10, 0.), (.62, 1.)]), fl, (.035, .009, .012)); c = m.mix(m.attr('inner'), c, fl)
        m.link(m.math('ADD', .08, m.math('MULTIPLY', m.math('MAXIMUM', m.attr('inner'), m.attr('eyes')), .25)), 'Subsurface Weight')
    m.link(c, 'Base Color'); m.bump(h, .32, .018); return m.mat
def shell_mat():
    m = Mat('shell', (.05, .05, .045), .5); big = m.noise(.7, 9, .65, .5); mid = m.noise(3.4, 10, .72); c = m.mix(m.ramp(big, [(.36, 0.), (.66, 1.)]), (.020, .022, .022), (.105, .088, .062)); t = m.tex('rock_boulder_dry', 'diff', .5); c = m.mix(.65, c, m.mix(1., t, (.30, .29, .26), 'MULTIPLY'))
    cv = m.curvature(); c = m.mix(m.math('MULTIPLY', m.ramp(cv, [(.51, 0.), (.62, 1.)]), .75), c, (.33, .29, .22)); c = m.mix(m.math('MULTIPLY', m.ramp(cv, [(.40, 1.), (.50, 0.)]), .9), c, (.008, .009, .008))
    alg = m.math('MULTIPLY', m.ramp(m.noise(.8, 10, .7, .4), [(.46, 0.), (.60, 1.)]), .8); c = m.mix(alg, c, (.040, .055, .016)); cr = m.math('MULTIPLY', m.ramp(m.noise(2.2, 10, .8), [(.58, 0.), (.66, 1.)]), .7); c = m.mix(cr, c, (.36, .33, .28)); m.link(c, 'Base Color'); wet(m, mid, .16, .65, .4)
    m.bump(m.math('ADD', m.tex('rock_boulder_dry', 'disp', .5), m.math('ADD', m.noise(18, 6, .7), m.math('MULTIPLY', cr, .4))), .6, .04); return m.mat
def barn_mat():
    m = Mat('barnacle', (.5, .47, .4), .6); t = m.attr('t'); n = m.noise(9, 8, .7); c = m.mix(m.ramp(n, [(.35, 0.), (.7, 1.)]), (.23, .20, .16), (.60, .56, .48)); c = m.mix(m.ramp(t, [(.0, .75), (.35, 0.)]), c, (.05, .05, .035)); c = m.mix(m.ramp(t, [(.80, 0.), (.88, 1.)]), c, (.012, .010, .009)); m.link(c, 'Base Color'); m.bump(n, .5, .015); m.p['Coat Weight'].default_value = .25; return m.mat
def pap_mat():
    m = Mat('papilla', (.6, .5, .4), .3, Subsurface_Weight=.25, Subsurface_Radius=(.1, .05, .03), Subsurface_Scale=.2); t = m.attr('t'); n = m.noise(7, 6, .7); c = m.mix(m.ramp(t, [(.0, 0.), (.32, 1.)]), (.42, .19, .16), m.mix(n, (.62, .47, .32), (.86, .78, .64))); c = m.mix(m.ramp(t, [(.8, 0.), (1., .6)]), c, (.16, .09, .05)); c = m.mix(m.ramp(m.attr('depth'), [(.40, 0.), (.95, .9)]), c, (.03, .010, .010)); m.link(c, 'Base Color'); m.p['Coat Weight'].default_value = .7; m.p['Coat Roughness'].default_value = .06; m.bump(n, .2, .01); return m.mat
SX = -.35     # contrast: the shoreline at her left hand
def eye_mat(blind, gain=1.):    # the blind one: soft wet cornea, clouded iris, red veins
    m = Mat('eye', (.6, .55, .5), .16, Coat_Weight=1., Coat_Roughness=.015, Subsurface_Weight=.12, Subsurface_Scale=.05); c = m.node('TexCoord'); s = m.node('SeparateXYZ'); m.l.new(c.outputs['Object'], s.inputs[0]); r = m.math('SQRT', m.math('ADD', m.math('POWER', s.outputs[0], 2.), m.math('POWER', s.outputs[2], 2.))); r = m.math('ADD', m.math('MULTIPLY', r, 3.3), m.math('MULTIPLY', m.math('SUBTRACT', m.noise(14, 3), .5), .03))   # 1 at the ball's edge
    vein = m.math('SUBTRACT', 1., m.math('ABSOLUTE', m.math('MULTIPLY', m.math('SUBTRACT', m.noise(9, 5, .65, 1.6), .5), 14.))); vein = m.math('MULTIPLY', m.ramp(vein, [(.45, 0.), (1., 1.)]), m.ramp(r, [(.42, 0.), (.85, .85)])); w = m.mix(m.ramp(r, [(.45, 0.), (.95, 1.)]), (.42, .37, .28), (.26, .11, .08)); w = m.mix(vein, w, (.32, .025, .02))
    a = m.node('Math', operation='ARCTAN2'); m.l.new(s.outputs[0], a.inputs[0]); m.l.new(s.outputs[2], a.inputs[1]); cv = m.node('CombineXYZ'); m.l.new(a.outputs[0], cv.inputs[0]); m.l.new(m.math('MULTIPLY', r, .6), cv.inputs[1]); st = m.noise(9, 4, .7, 0., vec=cv.outputs[0]); iris = m.mix(m.ramp(st, [(.35, 0.), (.66, 1.)]), (.055, .040, .018), (.36, .27, .11)); iris = m.mix(m.ramp(r, [(.17, 1.), (.26, 0.)]), iris, (.20, .10, .025))
    if blind: iris = m.mix(m.ramp(r, [(.10, .72), (.42, .50)]), iris, m.mix(m.ramp(m.noise(6, 6, .7), [(.35, 0.), (.65, 1.)]), (.24, .27, .28), (.46, .48, .46))); w = m.mix(.30, w, (.50, .46, .42)); m.p['Roughness'].default_value = .3; m.p['Coat Roughness'].default_value = .06
    if gain != 1: iris = m.mix(1., iris, (gain, gain * .93, gain * .7), 'MULTIPLY'); m.p['Coat Weight'].default_value = .12; m.p['Specular IOR Level'].default_value = .12      # no sky veil over the pupil in daylight
    e = m.mix(m.ramp(r, [(.38, 0.), (.44, 1.)]), iris, m.mix(m.ramp(r, [(.42, .85), (.52, 0.)]), w, (.05, .045, .04))); e = m.mix(m.ramp(r, [(.12, 1.), (.26, 0.)]), e, (.24, .27, .29) if blind else (.002, .002, .002)); 
    if blind: th = m.math('SUBTRACT', 1., m.math('ABSOLUTE', m.math('MULTIPLY', m.math('SUBTRACT', m.noise(5, 5, .6, 2.2), .5), 26.))); e = m.mix(m.math('MULTIPLY', m.ramp(th, [(.2, 0.), (.9, .9)]), m.ramp(r, [(.25, 0.), (.55, 1.)])), e, (.26, .018, .014))
    m.link(e, 'Base Color'); return m.mat
def slime_mat(): m = Mat('slime', (.85, .88, .86), .04, IOR=1.38, Transmission_Weight=.92); m.p['Coat Weight'].default_value = .6; return m.mat
def weed_mat():
    m = Mat('weed', (.05, .05, .015), .25, Coat_Weight=.6, Transmission_Weight=0.); n = m.noise(2.5, 6, .6); m.link(m.mix(m.ramp(n, [(.35, 0.), (.7, 1.)]), (.012, .016, .006), (.09, .075, .018)), 'Base Color'); m.bump(m.noise(14, 4), .4, .02); return m.mat
def rope_mat(): m = Mat('rope', (.2, .2, .15), .7); n = m.noise(4, 8, .7); m.link(m.mix(m.ramp(n, [(.35, 0.), (.65, 1.)]), (.035, .045, .025), (.23, .21, .15)), 'Base Color'); m.bump(m.noise(60, 3), .6, .01); return m.mat

# ------------------------------------------------------------------ small parts
def cones(name, base, dirs, L, R, bend, mat, extra=None, seg=8, rings=7):
    """Many curved spikes in one mesh. bend: direction each tip leans to."""
    V, F, T, X = [], [], [], []; th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for i in range(len(base)):
        d = unit(dirs[i]); b = bend[i] - (bend[i] @ d) * d; a = unit(np.cross(d, (.3, .2, .9))); c = np.cross(d, a); o = len(V) * 1; k = sum(len(v) for v in V); w = rng.uniform(.8, 1.15)
        for j in range(rings):
            t = j / (rings - 1); p = base[i] + d * L[i] * t + b * L[i] * .55 * t * t; r = R[i] * (1 - t)**.75 * (1 + .5 * max(0, .15 - t) / .15) + .0015; V.append(p + r * (np.cos(th)[:, None] * a * w + np.sin(th)[:, None] * c / w)); T += [t] * seg; X += [extra[i] if extra is not None else 0] * seg
            if j: F += [(k + (j-1)*seg + q, k + (j-1)*seg + (q+1) % seg, k + j*seg + (q+1) % seg, k + j*seg + q) for q in range(seg)]
    return mesh(name, np.concatenate(V), F, mat, dict(t=T, depth=X))
def papillae(mat):
    """The throat: hundreds of keratin spikes, all pointing down the gullet."""
    n = 60; C = spline(MAW['p'], n); base, dirs, L, R, bend, dep = [], [], [], [], [], []
    for row, s in enumerate(np.linspace(.17, .80, 30)):
        i = s * n; j = int(i); c = C[j] + (C[min(j+1, n)] - C[j]) * (i - j); T = unit(C[min(j+2, n)] - C[max(j-2, 0)]); up = unit(np.cross((1, 0, 0), T)) ; m = int(46 - 12 * s)
        for q in range(m):
            a = 2 * np.pi * (q + .5 * (row % 2) + rng.uniform(-.28, .28)) / m; r = np.array([np.sin(a), 0, 0]) + up * np.cos(a) * (-1 if up[2] < 0 else 1); r = unit(r); hz = r[2]
            if s < .30 and hz < .15: continue      # keep the front of the lower jaw and tongue tip bare
            if s < .24 and rng.random() < .4: continue
            t = np.linspace(.12, 1.05, 90); p = c + r * t[:, None]; d = head_f(from_head(p)); h = np.argmax(d < 0)
            if d[h] >= 0 or t[h] > .95: continue
            big = smooth(.12, .42, np.array(s)) * (1.0 - .35 * smooth(.55, .9, np.array(s))); l = (.15 + .44 * float(big)) * rng.uniform(.6, 1.2) * (1.15 if abs(hz) < .7 else .9); base.append(p[h] + r * .025); dirs.append(-r * .80 + T * .62 + rng.normal(0, .13, 3)); L.append(l); R.append(.026 + .078 * l + .012 * rng.random()); bend.append(T * .9 - np.array([0, 0, .15])); dep.append(float(smooth(.18, .85, np.array(s))))
    base, dirs, bend = from_head(np.array(base)), np.array(dirs) @ HR.T, np.array(bend) @ HR.T; print('papillae', len(base)); return cones('papillae', base, dirs, np.array(L) * HS, np.array(R) * HS, bend, mat, dep, 9, 8)
def surface_points(o, n, keep, seed=1):
    """Random points and normals on a mesh where keep(points, normals) allows it (value = likelihood)."""
    r = np.random.default_rng(seed); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); nr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3); i = r.choice(len(v), min(len(v), n * 150), False); w = np.clip(keep(v[i], nr[i]), 0, None); i = r.choice(i, min(n, int((w > 0).sum())), False, w / w.sum()); return v[i].astype(float), nr[i].astype(float)
def barnacles(name, P, N, S, mat):
    """Acorn barnacles: ridged volcano cones with a dark slot."""
    seg = 18; prof = [(1.12, -.1, 0), (1.0, .12, .15), (.82, .48, .45), (.60, .80, .7), (.50, .86, .78), (.42, .78, .84), (.30, .45, 1.)]; V, F, T = [], [], []; th = np.linspace(0, 2 * np.pi, seg, endpoint=False); k = 0
    for p, n, s in zip(P, N, S):
        n = unit(n + rng.normal(0, .16, 3)); a = unit(np.cross(n, (.31, .17, .93))); b = np.cross(n, a); rib = 1 + .13 * np.cos(th * 6 + rng.uniform(0, 6)) + rng.normal(0, .06, seg); hh = rng.uniform(.6, 1.15); ov = rng.uniform(.78, 1.2)
        for j, (r, z, t) in enumerate(prof): V.append(p + s * (r * (rib if j < 4 else 1 + (rib - 1) * .6))[..., None] * (np.cos(th)[:, None] * a * ov + np.sin(th)[:, None] * b) + n * s * z * hh * (1 + .12 * np.cos(th * 3 + s * 90))[:, None]); T += [t] * seg
        for j in range(len(prof) - 1): F += [(k + j*seg + q, k + j*seg + (q+1) % seg, k + (j+1)*seg + (q+1) % seg, k + (j+1)*seg + q) for q in range(seg)]
        F.append(tuple(k + (len(prof)-1)*seg + q for q in range(seg))); k += len(prof) * seg
    return mesh(name, np.concatenate(V), F, mat, dict(t=T))
def clumps(P, f, seed): return smooth(.15, .5, fbm(P, f, 3, seed=seed))
def ribbons(name, P, N, L, W, mat, drop=1., field=None):
    """Hanging weed: wavy straps that slide over the surface and hang down."""
    V, F, k = [], [], 0; nseg = 22
    for p, n, l, w in zip(P, N, L, W):
        side = unit(np.cross(n, (0, 0, 1)) + rng.normal(0, .3, 3)); q = p.copy(); v = unit(n * .5 + rng.normal(0, .3, 3)); ph = rng.uniform(0, 6); row = []
        for j in range(nseg + 1):
            t = j / nseg; ww = w * (.4 + .6 * math.sin(math.pi * min(1, t * 1.05 + .1))) ; tw = unit(side + .5 * n * math.sin(t * 9 + ph)); row += [q - tw * ww, q + n * .3 * ww * math.sin(t * 17 + ph), q + tw * ww]; v = unit(v + np.array([0, 0, -.55 * drop]) + rng.normal(0, .10, 3)); q = q + v * l / nseg; q[2] = max(q[2], .06)
            if field is not None:
                dd = field(q[None])[0]
                if dd < .05:
                    g = np.array([field((q + e)[None])[0] - dd for e in np.eye(3) * .04]); q = q + unit(g) * (.05 - dd); v = v - min(0, v @ unit(g)) * unit(g)
        V += row
        for j in range(nseg): a = k + j * 3; F += [(a, a+1, a+4, a+3), (a+1, a+2, a+5, a+4)]
        k += (nseg + 1) * 3
    return mesh(name, np.array(V), F, mat)
def rope(pts, r, mat, n=160, turns=60):
    c = spline(pts, n); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.cross(T, (.1, .2, .97)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(T, a); m = n * 5; t = np.linspace(0, 1, m); I = lambda x: np.stack([np.interp(t, np.linspace(0, 1, n + 1), x[:, i]) for i in range(3)], 1); C, A, B = I(c), I(a), I(b); out = []
    for k in range(3): ph = t * turns * 2 * np.pi + k * 2.094; s = C + r * .55 * (np.cos(ph)[:, None] * A + np.sin(ph)[:, None] * B); o = cable([s[0], s[-1]], r * .58, mat, 2, 'rope'); sp = o.data.splines[0]; o.data.splines.remove(sp); sp = o.data.splines.new('POLY'); sp.points.add(m - 1); sp.points.foreach_set('co', np.c_[s, np.ones(m)].ravel()); o.data.bevel_resolution = 2; out.append(o)
    return out
def strands(pairs, mat):
    """Threads of saliva and water, thin in the middle, with a bead."""
    out = []
    for a, b, sag, r in pairs:
        a, b = np.array(a, float), np.array(b, float); m = 26; t = np.linspace(0, 1, m); p = a + (b - a) * t[:, None]; p[:, 2] -= sag * 4 * t * (1 - t); c = cable([p[0], p[-1]], r, mat, 2, 'strand'); c.data.splines.remove(c.data.splines[0]); s = c.data.splines.new('POLY'); s.points.add(m - 1); s.points.foreach_set('co', np.c_[p, np.ones(m)].ravel()); rr = .35 + 1.5 * np.abs(t - .5)**1.5 * 2.2 + .55 * np.exp(-((t - rng.uniform(.4, .75)) / .035)**2); s.points.foreach_set('radius', rr.astype(np.float32)); out.append(c)
    return out

# ------------------------------------------------------------------ the whole animal
def build():
    skin_h, skin_b, sh, bn = skin_mat(True), skin_mat(False), shell_mat(), barn_mat(); O = []
    head = carve('head', head_f, (-2.5, -6.7, -.7), (2.7, 1.8, 6.0), 640, skin_h, head_attrs(), src(head_f, head_attrs, maw, scar, eye_frame) + repr((MAW, SCARS)))
    body = carve('body', body_f, (-7.0, -8.0, -.4), (7.6, 12.8, 5.4), 700, skin_b, body_at(), src(body_f, body_at)); shell = carve('shell', shell_f, (-6.1, -3.2, .2), (6.1, 12.0, 9.2), 680, sh, shell_at(), src(shell_f, shell_at)); O += [head, body, shell]
    O.append(papillae(pap_mat()))
    for sx in (1, -1):    # her left eye (+x) is the blind one
        o = ball(.30, eye_mat(sx > 0), seg=64); o.name = 'eye'; e = from_head(np.array(EYE) * (sx, 1, 1))[0]; g = unit(HR @ unit((sx * .36, -1, -.16))); o.matrix_world = Matrix.LocRotScale(Vector(e), Vector(-g).to_track_quat('Y', 'Z'), Vector((HS,) * 3)); O.append(o)
    # barnacles: on the shell in clumps, a few on brow, neck and flippers
    p, n = surface_points(shell, 1100, lambda P, N: clumps(P, .55, 71) * (N[:, 2] > -.2) + .015, 3); O.append(barnacles('barn1', p, n, np.random.default_rng(3).lognormal(-2.75, .5, len(p)).clip(.03, .17), bn))
    p, n = surface_points(head, 95, lambda P, N: (lambda Q: (clumps(Q, 1.3, 77) - .3) * (Q[:, 2] > .6) * (maw(Q)[0] > .2) * (np.linalg.norm(mirror(Q) - np.array(EYE), axis=1) > .5))(to_head(P)), 4); O.append(barnacles('barn2', p, n, np.random.default_rng(4).lognormal(-3.0, .45, len(p)).clip(.02, .13), bn))
    p, n = surface_points(body, 420, lambda P, N: clumps(P, .7, 79) * (N[:, 2] > 0) * (P[:, 1] < .5) * (P[:, 2] > .4), 5); O.append(barnacles('barn3', p, n, np.random.default_rng(5).lognormal(-3.0, .45, len(p)).clip(.02, .14), bn))
    # weed, rope and slime
    wm = weed_mat(); r = np.random.default_rng(6); p, n = surface_points(shell, 150, lambda P, N: clumps(P, .6, 91) * (N[:, 2] > -.1) + .3 * (to_shell(P)[:, 2] < -.2), 6); O.append(ribbons('weed1', p, n, r.uniform(.6, 2.4, len(p)), r.uniform(.02, .07, len(p)), wm, 1., lambda q: np.minimum(shell_f(q), body_f(q))))
    p, n = surface_points(head, 34, lambda P, N: (lambda Q: (Q[:, 1] > -.2) * (np.abs(Q[:, 0]) > .3) * (maw(Q)[0] > .2) * 1.)(to_head(P)) * (P[:, 1] < -.6), 8); O.append(ribbons('weed2', p, n, r.uniform(.5, 1.6, len(p)), r.uniform(.015, .04, len(p)), wm, 1.2, lambda q: head_f(q)))
    rm = rope_mat(); sm = slime_mat(); hp = lambda *q: from_head(np.array(q))[0]
    def wrap(f, c, ax, r0, a0, a1, m=26):    # rope lying on a surface: marches in from outside
        ax = unit(ax); u = unit(np.cross(ax, (0, 0, 1))); v = np.cross(u, ax); out = []
        for a in np.linspace(a0, a1, m):
            d = u * math.cos(a) + v * math.sin(a); t = np.linspace(r0, .2, 160); P = np.array(c) + d * t[:, None] + unit(ax) * .12 * math.sin(a * 2.3); h = np.argmax(f(P) < .05); out.append(P[h])
        return out
    a = wrap(head_f, from_head((0, .75, .05))[0], HR @ np.array([.1, 1, -.15]), 3.0, -3.6, 2.9); O += rope(a + [a[-1] + np.array([-.3, -.5, -.7]), a[-1] + np.array([-.25, -.7, -1.8]), a[-1] + np.array([-.2, -1.2, -2.9])], .055, rm, 200, 95)
    c = spline(FL['p'], 40)[13]; t = spline(FL['p'], 40)[15] - c; a = wrap(body_f, c, t, 2.0, 0, 11.5, 44); O += rope(a + [a[-1] + np.array([.1, -.3, -.6]), a[-1] + np.array([.4, -.9, -1.9])], .045, rm, 220, 100)
    LJ = lambda q: rotx(np.array([q], float), GAPE)[0]; S = []
    for x, y, zt, xb, yb, sag, w in [(.34, -2.23, -.14, .28, -2.08, .05, .017), (-.34, -2.23, -.14, -.40, -1.98, .10, .013), (.74, -1.75, .02, .72, -1.68, .12, .010), (-.84, -1.55, .0, -.80, -1.55, .06, .016), (.97, -1.2, -.03, .93, -1.2, .05, .013), (-.98, -1.15, -.02, -.95, -1.1, .10, .011), (1.03, -.85, -.05, 1.0, -.85, .03, .02), (-1.03, -.85, -.05, -1.0, -.85, .02, .02), (-.6, -1.9, .02, .1, -2.1, .16, .008), (.55, -1.95, 0, .85, -1.4, .1, .008)]: S.append((hp(x, y, zt + .05), hp(*LJ((xb, yb, .03))), sag, w))
    r = np.random.default_rng(12)    # drips from both jaws, flippers' edges and shell rim
    for _ in range(16): x = r.uniform(-.8, .8); y = -2.05 + .95 * abs(x)**1.7; a = hp(x, y, .02); S.append((a, a - np.array([0, 0, r.uniform(.15, .7)]), 0, r.uniform(.006, .013)))
    for _ in range(18): x = r.uniform(-.75, .75); a = hp(*LJ((x, -2.12 + .95 * abs(x)**1.7, -.42))); S.append((a + np.array([0, 0, .1]), a - np.array([0, 0, r.uniform(.25, 1.3)]), 0, r.uniform(.006, .015)))
    O += strands(S, sm)
    for sx in (1, -1):    # leatherbacks weep thick brine on land
        Q = [np.array([sx, -1.22, .46]), np.array([sx, -1.12, .28]), np.array([sx, -.95, .05]), np.array([sx, -.75, -.3]), np.array([sx, -.6, -.7])]; pts = []
        for q in Q:
            c = np.array([0, q[1] + .5, q[2]]); d = unit(q - c); t = np.linspace(2.3, .3, 200); P = c + d * t[:, None]; h = np.argmax(head_f(from_head(P)) < 0); pts += [from_head(P[h])[0]] if h else []
        c = cable(pts, .034, sm, 40, 'tear'); rr = .5 + .5 * np.abs(np.sin(np.linspace(0, 7, 41))) ; c.data.splines[0].points.foreach_set('radius', rr.astype(np.float32)); O.append(c)
    return join(O, name='turtle')

# ------------------------------------------------------------------ scenes
def studio(view):
    build(); sky('studio_small_09', .10, seen=(.012, .014, .017)); m = Mat('floor', (.035, .038, .042), .32); n = m.noise(.6, 8, .7); m.link(m.ramp(n, [(.3, .5), (.7, .75)]), 'Roughness'); bpy.ops.mesh.primitive_plane_add(size=1900); bpy.context.object.data.materials.append(m.mat); T = (0, 0, 3)
    cam = dict(front=((1.6, -30, 6.0), (.5, 0, 3.4), 35), side=((-37, -3, 5.0), (0, 2.1, 2.7), 37), back=((10, 36, 14), (.3, 2.5, 2.8), 30), face=((1.5, -20, 3.2), (.3, -3, 3.0), 23))[view]; camera(*cam[:2], cam[2]); c = Vector(cam[0]); f = (Vector(T) - c).normalized(); s = f.cross(Vector((0, 0, 1))).normalized(); t = Vector(T)
    light('AREA', t - f * 13 - s * 11 + Vector((0, 0, 12)), 9000, (1, .96, .90), 5, T); light('AREA', t + f * 11 + s * 9 + Vector((0, 0, 8)), 6500, (.62, .80, 1), 4, T); light('AREA', t + f * 10 - s * 12 + Vector((0, 0, 5)), 3200, (.8, .9, 1), 4, T); light('AREA', t - f * 16 + s * 6 + Vector((0, 0, -1)), 1800, (.8, .9, 1), 7, T)
    render(f'{OUT}/{view}.png', *((600, 675, 24) if DRAFT else (800, 900, 64)))

def grid(name, lo, hi, nx, ny, zf, mat, attrs=None):
    X, Y = np.meshgrid(np.linspace(lo[0], hi[0], nx), np.linspace(lo[1], hi[1], ny)); P = np.c_[X.ravel(), Y.ravel(), np.zeros(nx * ny)]; P[:, 2] = zf(P); I = np.arange(nx * ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mat)
    for k, f in (attrs or {}).items(): A = me.attributes.new(k, 'FLOAT', 'POINT'); A.data.foreach_set('value', np.asarray(f(P), np.float32))
    return o
def shore(P): x = P[:, 0] * 1.; return -5.9 + .9 * np.sin(x * .33 + .6) + .45 * np.sin(x * .9) + .5 * noise(np.c_[x, x * 0, x * 0], .7)     # where the water ends, by x
def sand_z(P): Q = P * (1, 1, 0); return .045 * np.clip(-P[:, 1] - 5.5, -8, 30) + .07 * fbm(Q, .35, 3) + .012 * fbm(Q, 2.5, 4) - .10 * smooth(1.6, .0, np.hypot(P[:, 0] - 5.7, (P[:, 1] + 5.4) * .7)) - .10 * smooth(1.6, 0, np.hypot(P[:, 0] + 4.3, (P[:, 1] + 6.6) * .7))
def sea_z(P): Q = P * (1, 1, 0); y = P[:, 1]; s = y - shore(P); br = y - 9 - 1.6 * np.sin(P[:, 0] * .16) - 1.2 * noise(Q, .12); lip = np.where(br > 0, np.exp(-(br / 3.8)**2), np.exp(-(br / 1.0)**2)); return .06 + .16 * smooth(0, 9, s) * fbm(Q, .35, 4) + .10 * smooth(0, 3, s) * ridged(Q, .9, 4) - .05 + .02 * smooth(0, .4, s) + lip * (1.3 + .8 * noise(Q, .2, 5)) + 1.2 * smooth(16, 60, y) * noise(Q * (.5, 1, 1), .13, 4)
def touch(P):    # foam where the animal meets the water
    q = P.copy(); q[:, 2] = .12; return np.minimum(body_f(q), 9)
def foam_a(P): s = P[:, 1] - shore(P); y = P[:, 1]; Q = P * (1, 1, 0); br = y - 9 - 1.6 * np.sin(P[:, 0] * .16) - 1.2 * noise(Q, .12); return np.clip(np.maximum.reduce([smooth(.75, .0, s) , .9 * smooth(1.7, .1, touch(P)), smooth(.9, -.2, np.abs(br + .9)) * 1.05, .55 * smooth(3.5, .8, s) * (1 + noise(Q, .8)), .42 * smooth(8, 0, np.abs(y - 3))]) + .0, 0, 1.1)
def sea_mat():
    m = Mat('sea', (.006, .014, .016), .05, 0., IOR=1.33); a = m.noise(1.1, 7, .6, .8); b = m.noise(4.5, 6, .65, .6); f = m.attr('foam'); v = m.node('TexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 3.2; w = m.node('VectorMath', operation='ADD'); k = m.node('TexNoise'); k.inputs['Scale'].default_value = 1.6; m.l.new(m.coord(), w.inputs[0]); m.l.new(k.outputs['Color'], w.inputs[1]); m.l.new(w.outputs[0], v.inputs['Vector']); v.inputs['Scale'].default_value = 6; lace = m.ramp(v.outputs['Distance'], [(.0, 1.), (.22, 0.)])
    n = m.math('ADD', m.math('MULTIPLY', lace, .22), m.math('MULTIPLY', m.noise(7, 9, .8), .78)); k = m.ramp(m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', f, 1.05), n), 1.), [(.0, 0.), (.22, 1.)]); m.link(m.mix(k, (.006, .013, .015), (.42, .46, .47)), 'Base Color'); m.link(m.math('ADD', m.math('MULTIPLY', k, .6), .05), 'Roughness'); m.bump(m.math('ADD', m.math('ADD', a, m.math('MULTIPLY', b, .35)), m.math('MULTIPLY', k, .12)), .55, .12); return m.mat
def sand_mat():
    m = Mat('sand', (.1, .08, .06), .5); n = m.noise(.5, 9, .65); g = m.noise(60, 3, .7); c = m.mix(m.ramp(n, [(.35, 0.), (.65, 1.)]), (.055, .045, .034), (.12, .098, .072)); c = m.mix(m.ramp(g, [(.62, 0.), (.75, .6)]), c, (.02, .018, .015)); m.link(c, 'Base Color'); w = m.attr('wet'); m.link(m.math('SUBTRACT', m.ramp(n, [(.36, .20), (.62, .6)]), m.math('MULTIPLY', w, .30)), 'Roughness'); m.link(w, 'Coat Weight'); m.p['Coat Roughness'].default_value = .07; m.bump(m.math('ADD', g, m.math('MULTIPLY', m.noise(9, 7, .7), 2.)), .35, .012); return m.mat
def card(loc, size, color, strength, scale=.12, seed=0, dens=1., lo=.42, hi=.8):
    """Drifting spray: a camera-facing plane that glows faintly through noise and fades at its edge."""
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (*size, 1); o.location = loc; cam = bpy.context.scene.camera; o.rotation_euler = (cam.location - Vector(loc)).to_track_quat('Z', 'Y').to_euler(); m = bpy.data.materials.new('mist'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeMapping'); g.inputs['Location'].default_value = (seed * 3.1, seed * 1.7, seed); g.inputs['Scale'].default_value = (size[0] * scale, size[1] * scale, 1); l.new(c.outputs['Object'], g.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Detail'].default_value = 7; t.inputs['Roughness'].default_value = .62; t.inputs['Distortion'].default_value = .0; l.new(g.outputs[0], t.inputs[0]); r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; l.new(t.outputs[0], r.inputs[0])
    L = n.new('ShaderNodeVectorMath'); L.operation = 'LENGTH'; l.new(c.outputs['Object'], L.inputs[0]); e = n.new('ShaderNodeMapRange'); e.interpolation_type = 'SMOOTHSTEP'; e.inputs[1].default_value = .5; e.inputs[2].default_value = .08; l.new(L.outputs['Value'], e.inputs[0]); u = n.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; l.new(r.outputs[0], u.inputs[0]); l.new(e.outputs[0], u.inputs[1]); q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; l.new(u.outputs[0], q.inputs[0]); q.inputs[1].default_value = dens; T = n.new('ShaderNodeBsdfTransparent'); E = n.new('ShaderNodeEmission'); E.inputs[0].default_value = (*color, 1); E.inputs[1].default_value = strength; X = n.new('ShaderNodeMixShader'); l.new(q.outputs[0], X.inputs[0]); l.new(T.outputs[0], X.inputs[1]); l.new(E.outputs[0], X.inputs[2]); O = n.new('ShaderNodeOutputMaterial'); l.new(X.outputs[0], O.inputs[0]); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def watcher(loc, h, yaw):
    """A person in a dirty oilskin, seen from behind, leaning into the wind with a torch held up. h: height. Returns the group and the torch's lens (world)."""
    coat = Mat('coat', (.25, .13, .02), .5, Coat_Weight=.08, Coat_Roughness=.25); z = coat.node('SeparateXYZ'); coat.l.new(coat.coord(), z.inputs[0]); n = coat.noise(6, 9, .7); st = coat.noise(5, 8, .7, vec=_stretch(coat, 2.2))
    c = coat.mix(coat.ramp(n, [(.36, 0.), (.66, 1.)]), (.085, .042, .010), (.22, .115, .022)); c = coat.mix(coat.ramp(st, [(.48, 0.), (.70, .75)]), c, (.050, .028, .012)); c = coat.mix(coat.ramp(coat.math('ADD', z.outputs[2], coat.math('MULTIPLY', n, .5)), [(.70, .85), (1.0, 0.)]), c, (.030, .020, .013)); c = coat.mix(coat.ramp(coat.curvature(), [(.40, .9), (.50, 0.)]), c, (.012, .007, .003)); coat.link(c, 'Base Color'); coat.link(coat.ramp(st, [(.35, .48), (.7, .75)]), 'Roughness'); coat.bump(coat.noise(26, 6, .7), .35, .008); boot = Mat('boot', (.012, .012, .014), .32).mat; glove = Mat('glove', (.030, .022, .016), .6).mat
    def f(P):
        P = P.copy(); low = smooth(1.15, .45, P[:, 2]); P[:, 0] += .085 * low**1.5; P[:, 1] -= .05 * low; P[:, 1] += .10 * smooth(.9, 1.75, P[:, 2]); an = np.arctan2(P[:, 1], P[:, 0]); x, y, z = P.T; q = P * (1, 1.25, 1)
        fold = np.abs(np.sin(an * 4.5 + 1.3 * noise(P * (1, 1, .35), 3.) + .8))**.7; sk = cap(q, (0, 0, .36), (0, 0, 1.18), .335, .165) + .055 * low * (1 - fold) - .012 * low * np.sin(an * 17 + 3 * z)
        sk = smax(sk, .47 - z + .030 * np.sin(an * 3 + 1.) + .02 * noise(P, 7.), .012); sk = smax(sk, -box(P, (.03 + .10 * 0, .35, .55), (.012, .22, .26), .005), .02)      # hem, vent up the back
        cape = smax(cap(q, (0, 0, 1.06), (0, 0, 1.47), .285, .085) + .020 * (1 - np.abs(np.sin(an * 3.5 + noise(P, 4.)))) * smooth(1.42, 1.15, z), 1.165 - z + .022 * np.sin(an * 4 + .6), .012)
        hood = union([ell(P, (0, .0, 1.625), (.112, .135, .145)), cap(P, (0, .06, 1.70), (0, .135, 1.755), .062, .016), cap(P * (1, 1.1, 1), (0, .015, 1.60), (0, .035, 1.43), .095, .185)], .05); hood = smax(hood, 1.425 - z + .012 * np.sin(an * 5), .012); hood = smax(hood, -ell(P, (0, -.15, 1.61), (.088, .13, .115)), .02) - .006 * np.sin(z * 60 + 5 * noise(P, 5.)) * smooth(1.62, 1.50, z)
        arm = union([cap(P, (.17, .0, 1.37), (.34, -.03, 1.20), .082, .070), cap(P, (.34, -.03, 1.20), (.44, -.26, 1.385), .064, .072)], .04); arm = smax(arm, (P - (.425, -.225, 1.36)) @ unit((.10, -.23, .185)), .008)
        ar2 = union([cap(P, (-.17, 0, 1.37), (-.315, .06, 1.13), .080, .072), cap(P, (-.315, .06, 1.13), (-.305, -.06, .90), .064, .070)], .04); ar2 = smax(ar2, .915 - z, .008); w = np.minimum(np.abs(np.sin(z * 24 + x * 22)), 1); d = smin(union([smin(sk, cape, .012), hood], .02), smin(arm, ar2, .01) + .014 * (1 - w)**2, .03); return (d - .010 * (ridged(P * (1, 1, .45), 5, 3) - .4)) * .8
    o = sculpt(f, (-.6, -.6, .3), (.65, .6, 1.85), 300, 'coat', coat.mat)
    def g(P): return union([smin(cap(P, (x, y, .13), (x * .85, y * .5, .60), .060, .078), smax(cap(P, (x, y + .02, .055), (x * 1.15, y - .16, .045), .062, .052), -P[:, 2], .01), .05) - .008 * np.maximum(0, np.sin(P[:, 2] * 45 + 6 * P[:, 0])) * smooth(.45, .3, P[:, 2]) for x, y in ((.15, .10), (-.17, -.14))], .01)
    b = sculpt(g, (-.4, -.45, -.02), (.4, .35, .7), 150, 'boots', boot); hands = sculpt(lambda P: np.minimum(union([ell(P, (.455, -.30, 1.42), (.045, .055, .05)), cap(P, (.44, -.255, 1.385), (.455, -.30, 1.42), .036, .04)], .02), ell(P, (-.30, -.075, .875), (.042, .055, .058))) + .006 * np.sin(P[:, 1] * 160), (-.45, -.45, .7), (.6, .0, 1.6), 200, 'hands', glove)
    t = [rod((.455, -.22, 1.455), (.455, -.40, 1.485), .020, .022, boot), rod((.455, -.40, 1.485), (.455, -.45, 1.493), .034, .040, boot)]; lens = Vector((.455, -.46, 1.495)); e = join([o, b, hands, *t], loc, (0, 0, yaw), h / 1.75); bpy.context.view_layer.update(); return e, e.matrix_world @ lens
def lighthouse(loc, s):
    m = Mat('lh', (.25, .25, .25), .7).mat; lathe([(1.6, 0), (1.0, 11), (1.5, 11.1), (1.5, 11.5), (.8, 11.6), (.8, 13), (1.0, 13.1), (0, 14.2)], loc, mat=m); place(ball(1.1 * s, glowing((.8, .92, 1), 14)), Vector(loc) + Vector((0, 0, 12.3)))
def beam(a, b, r0, r1, color, k):
    o = rod(a, b, r0, r1, seg=64); m = bpy.data.materials.new('beam'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; i = n.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; l.new(w.outputs['Facing'], i.inputs[1]); p = n.new('ShaderNodeMath'); p.operation = 'POWER'; l.new(i.outputs[0], p.inputs[0]); p.inputs[1].default_value = 2.2; c = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Generated'], z.inputs[0]); q = n.new('ShaderNodeMapRange'); q.inputs[3].default_value = 1; q.inputs[4].default_value = .12; l.new(z.outputs[2], q.inputs[0]); u = n.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; l.new(p.outputs[0], u.inputs[0]); l.new(q.outputs[0], u.inputs[1]); v = n.new('ShaderNodeMath'); v.operation = 'MULTIPLY'; l.new(u.outputs[0], v.inputs[0]); v.inputs[1].default_value = k; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); l.new(v.outputs[0], e.inputs[1]); t = n.new('ShaderNodeBsdfTransparent'); A = n.new('ShaderNodeAddShader'); l.new(e.outputs[0], A.inputs[0]); l.new(t.outputs[0], A.inputs[1]); O = n.new('ShaderNodeOutputMaterial'); l.new(A.outputs[0], O.inputs[0]); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def rain(n, cam, tgt):
    """Short streaks between the camera and the animal."""
    r = np.random.default_rng(3); c, t = np.array(cam, float), np.array(tgt, float); V, F = [], []; fw = unit(t - c); s = unit(np.cross(fw, (0, 0, 1)))
    for i in range(n): d = r.uniform(9, 34); p = c + fw * d + s * r.normal(0, .32) * d + np.array([0, 0, 1]) * r.normal(0, .36) * d; l = r.uniform(.10, .24) * (0 if i == 545 else 1); w = .0011 * d**.5 + .0008; q = np.array([.035, 0, -1]) * l; V += [p - s * w, p + s * w, p + q + s * w, p + q - s * w]; F.append((4*i, 4*i+1, 4*i+2, 4*i+3))
    m = Mat('rain', (.8, .85, .9), .2); m.p['Alpha'].default_value = .16; m.glow((.65, .8, 1), .07); o = mesh('rain', np.array(V), F, m.mat); o.visible_shadow = False
def throat(a):
    """Print-room burn: the tongue and gullet sink into shadow so the ring of spikes reads first."""
    h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; X, Y = X / w, Y / h; red = smooth(.06, .22, a[..., 0] - a[..., 1]) ; box = np.exp(-(((X - .335) / .135)**2 + ((Y - .59) / .095)**2)**2); k = (box * (.35 + .5 * red))[..., None]; l = a.mean(-1, keepdims=True); return a * (1 - .62 * k) + (l * .45 - a * .38) * .35 * k
def eye_light(o, toward, dist, energy, size=.10, off=.4, K=None):
    """One small catchlight for one eye: a lamp only that eye sees, placed so that its mirror image falls at C + r * (view + .4 toward)."""
    C = np.array(o.matrix_world.translation); r = .30 * HS * o.matrix_world.to_scale()[0] / HS; K = np.array(K or bpy.context.scene.camera.location); v = unit(K - C); n = unit(v + off * np.array(toward)); P = C + r * n; v = unit(K - P); d = unit(2 * (n @ v) * n - v); l = light('AREA', P + d * dist, energy, (.92, .96, 1), size, P); l.data.shape = 'DISK'; l.visible_diffuse = False; c = bpy.data.collections.new('eyeonly'); c.objects.link(o); l.light_linking.receiver_collection = c; l.light_linking.blocker_collection = c; return l
def hero():
    build(); s = bpy.context.scene; cam, tgt = (6.6, -20, 1.2), (.75, -1.5, 3.75); camera(cam, tgt, 29); sky('moonless_golf', .25, tint=(.55, .75, 1), seen=(.004, .0065, .009))
    grid('sand', (-26, -26), (26, 4), 700, 420, sand_z, sand_mat(), dict(wet=lambda P: smooth(-8.6, -7.0, P[:, 1] + .5 * noise(P * (1, 1, 0), .8)) * .6 + smooth(1.05, .3, np.hypot((P[:, 0] - 4.1) * 1.2, (P[:, 1] + 11.3) * .7) + .35 * noise(P * (1, 1, 0), 1.7)))); g = grid('sea', (-60, -9), (60, 90), 1000, 860, lambda P: np.where(P[:, 1] < shore(P), sand_z(P) - .15, np.maximum(sea_z(P), sand_z(P) + .012 * smooth(0, .3, P[:, 1] - shore(P)))), sea_mat(), dict(foam=foam_a))
    lp0 = (-28.6, 57, 16)
    for i, (x, y, z, w, h, k, d) in enumerate([(-20, 95, 26, 170, 80, .10, .95), (-28, 75, 10, 110, 36, .16, .8), (4, 26, 6, 60, 17, .09, .7), (-6, 13.5, 3.2, 30, 9, .10, .55), (8, 1, 1.5, 20, 5, .10, .45), (-8, -1, 1.2, 14, 4, .10, .45), (0, -9, .5, 24, 2.6, .05, .35)]): card((x, y, z), (w, h), (.50, .70, .88), k, .045 if i < 3 else .3, i + 1, d)
    lp = (-28.6, 57, 16); lighthouse(lp, 1.); L = Vector(lp) + Vector((0, 0, 12.3)); beam(L, (24, 4, 15), .5, 5.0, (.62, .82, 1), .42); grid('head', (-75, 56), (-8, 100), 160, 100, lambda P: np.clip(17 - .55 * np.clip(P[:, 0] + 26, 0, 99) + 2.2 * fbm(P, .16, 5) - 14 * smooth(59, 56, P[:, 1]), -2, 30), Mat('cliff', (.012, .014, .016), .8).mat)
    light('SPOT', (-13, 15, 17), 45000, (.70, .86, 1), .5, (0, 2, 4), 60); light('SPOT', (17, 13, 13), 40000, (.55, .75, 1), .6, (1, 1, 4), 60)     # the beam coming through from behind
    fl = light('SPOT', (-6.5, -21, 9), 27000, (1, .98, .95), .22, (.3, -4, 4.7), 25); light('AREA', (6, -17, .6), 260, (.6, .8, 1), 4, (0, -4, 3))                      # the flash
    k = bpy.data.collections.new('lit'); [k.objects.link(o) for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.name.split('.')[0] not in ('sand', 'rain', 'Plane', 'coat', 'rod', 'ball', 'eye')]; k.objects.link(bpy.data.objects['eye.001']); fl.light_linking.receiver_collection = k
    wx0, wy0 = 3.95, -11.0; who, lens = watcher((wx0, wy0, float(sand_z(np.array([[wx0, wy0, 0]]))[0]) - .008), .66, 3.42); light('SPOT', lens, 850, (1, .78, .48), .02, from_head((0, -1.2, -.8))[0], 24); beam(lens, lens.lerp(Vector(from_head((0, -1.2, -.8))[0]), .8), .02, 1.1, (1, .74, .42), .035)
    def only(l, names): c = bpy.data.collections.new('only'); [c.objects.link(o) for o in bpy.data.objects if o.name.split('.')[0] in names]; l.light_linking.receiver_collection = c; return l
    only(light('SPOT', (8.0, -4.5, 3.6), 2000, (.60, .80, 1), .25, (wx0, wy0, .7), 20), ('coat', 'boots', 'hands')); only(light('SPOT', (-1.5, -5.0, 3.0), 1100, (.60, .80, 1), .25, (wx0, wy0, .7), 20), ('coat', 'boots', 'hands'))
    only(light('SPOT', (14, -5.5, 7.0), 7000, (.50, .72, 1), .4, (2.4, -1.8, 2.9), 26), ('body', 'barn3', 'rope'))      # low rim along shoulder and flipper
    no = bpy.data.collections.new('not_eye'); no.objects.link(bpy.data.objects['eye']); no.collection_objects[0].light_linking.link_state = 'EXCLUDE'
    for l in bpy.data.objects:
        if l.type == 'LIGHT' and not l.light_linking.receiver_collection: l.light_linking.receiver_collection = no
    eye_light(bpy.data.objects['eye'], (-.09, 0, .175), 5, 80, .6, 1.); f = only(light('AREA', (3.5, -13, 7.5), 170, (.80, .90, 1), 2.5, (1.67, -4.5, 4.35)), ('nothing',)); f.light_linking.receiver_collection.objects.link(bpy.data.objects['eye']); f.visible_glossy = False     # the blind eye gets a soft fill of its own
    e = bpy.data.objects['eye.001']; e.data.materials.clear(); e.data.materials.append(eye_mat(False, 1.7)); l_, q_, s_ = e.matrix_world.decompose(); g_ = unit(-np.array(q_ @ Vector((0, 1, 0)))); v_ = unit(np.array(cam) - np.array(l_)); e.matrix_world = Matrix.LocRotScale(l_, Vector(-unit(g_ * .92 + v_ * .08)).to_track_quat('Y', 'Z'), s_)      # the good eye glares at us
    eye_light(e, (-.05, 0, .16), 3, 60, .3, 1.); f = only(light('AREA', (-3.5, -14, 6.5), 110, (1, .93, .82), 2., tuple(l_)), ('nothing',)); f.light_linking.receiver_collection.objects.link(e); f.visible_glossy = False
    r = np.random.default_rng(5); wx = r.uniform(-6, 9, 90); wp = np.c_[wx, shore(np.c_[wx, wx*0, wx*0]) - 2.2 - r.exponential(.5, 90), wx * 0]; wp[:, 2] = sand_z(wp) + .05; ribbons('wrack', wp, np.c_[r.normal(0, 1, (90, 2)), np.full(90, .2)], r.uniform(.4, 1.3, 90), r.uniform(.015, .05, 90), bpy.data.materials['weed'], 1, lambda q: q[:, 2] - sand_z(q) + .035)
    rain(1300, cam, tgt); s.view_settings.exposure = .25
    if os.environ.get('CROP'): x0, x1, y0, y1 = map(float, os.environ['CROP'].split(',')); s.render.use_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, y0, y1      # only part of the picture, the rest stays black
    render(f'{OUT}/hero.png', *((480, 600, 24) if DRAFT else (1200, 1500, 64)))
    from bpy_extras.object_utils import world_to_camera_view as wc; from PIL import Image      # lens glow round the lamp, and a slight vignette
    q = wc(s, s.camera, L); a = np.asarray(Image.open(f'{OUT}/hero.png').convert('RGB')).astype(float) / 255; h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; d = np.hypot(X - q.x * w, Y - (1 - q.y) * h) / h; g = .75 * np.exp(-(d / .022)**1.2) + .20 * np.exp(-d / .07); a = 1 - (1 - a) * (1 - g[..., None] * np.array([.72, .90, 1.])); q = wc(s, s.camera, lens); d = np.hypot(X - q.x * w, Y - (1 - q.y) * h) / h; a = 1 - (1 - a) * (1 - (.85 * np.exp(-(d / .0035)**1.4) + .16 * np.exp(-d / .016))[..., None] * np.array([1., .80, .52])); a *= 1 - .45 * smooth(.45, .85, np.hypot((X / w - .5) * .9, Y / h - .5))[..., None]; a = throat(a); Image.fromarray((np.clip(a + np.random.default_rng(1).normal(0, .008, a.shape[:2])[..., None], 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/hero.png')
def sink(P):
    """Contrast pose, model space: both hands pressed down into sand and water, her left one drawn in from the picture's edge."""
    Q = P.copy(); x, y, z = P.T; l = smooth(3.6, 5.4, x) * smooth(-.6, -3.2, y); r = smooth(-3.4, -4.6, x) * smooth(-1.2, -4.0, y); Q[:, 2] -= .30 * l + .36 * r; Q[:, 0] -= .95 * smooth(2.6, 5.4, x) * smooth(.8, -3.2, y); return Q
def contrast_scene():
    from scipy.spatial import cKDTree
    g = build(); X, Z, S = 4.6, .15, .98; ground = lambda x: .27 - .035 * (x + 6)
    def verts(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
    def put():
        g.location = three(X, -.12, Z); g.rotation_euler = (0, 0, -math.pi / 2); g.scale = (S,) * 3
        for o in g.children:
            if o.type == 'MESH' and o.name in ('body', 'barn3'): o.data.vertices.foreach_set('co', sink(verts(o)).astype(np.float32).ravel()); o.data.update()
            if o.type == 'CURVE' and o.name.startswith('rope'):
                for sp in o.data.splines: c = np.empty(len(sp.points) * 4, np.float32); sp.points.foreach_get('co', c); c = c.reshape(-1, 4); c[:, :3] = sink(c[:, :3].astype(float)); sp.points.foreach_set('co', c.ravel())
        body = bpy.data.objects['body']; W = rotz(verts(body), -math.pi / 2) * S + np.array(three(X, -.12, Z)); up = W[:, 2] - ground(W[:, 0])
        bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(up < -.04)[0]], context='VERTS'); bm.to_mesh(body.data); bm.free()      # nothing of her shows below ground
        line = W[np.abs(up - .03) < .05]; tree = cKDTree(line[:, :2]); near = lambda P: tree.query(P[:, :2])[0]
        m = Mat('foam', (.80, .86, .86), .5); f = m.attr('foam'); n = m.noise(4.5, 10, .75); m.link(m.math('MULTIPLY', m.ramp(m.math('SUBTRACT', m.math('ADD', f, n), 1.), [(.0, 0.), (.18, 1.)]), .95), 'Alpha'); m.bump(n, .8, .08)
        dry = lambda P: smooth(SX + .9, SX + .3, P[:, 0]) * smooth(-2., -3., P[:, 1])      # where the ground is sand, at her left hand
        def belly(P): q = rotz(P - np.array(three(X, -.12, Z)), math.pi / 2) / S; q[:, 2] = .16; d = np.minimum(body_f(q), 9); return 1.15 * smooth(1.0, -.1, d + .35 * noise(P, 1.1)) * smooth(-.9, .3, P[:, 0]) * smooth(3.9, 3.2, np.abs(P[:, 1]))
        def fo(P): d = near(P); L = smooth(2., 3., P[:, 1]); return np.maximum(belly(P), (1.15 * smooth(1.0, -.1, d + .35 * noise(P, 1.1)) * (1 - L) + 1.05 * smooth(1.4, .5, d + .5 * noise(P, 1.3)) * L) * np.maximum(smooth(-.9, .3, P[:, 0]), smooth(2., 3., P[:, 1]) * smooth(-2.1, -1.5, P[:, 0])) * (1 - dry(P)))
        o = grid('foam', (-3, -8.5), (14, 8.5), 600, 600, lambda P: ground(P[:, 0]) + .03 + .16 * fo(P) * (1 + fbm(P, 1.6, 4)), m.mat, dict(foam=fo)); o.visible_shadow = o.visible_diffuse = False
        m = Mat('lip', (.45, .30, .15), .8); a, wet = m.attr('a'), m.attr('wet'); n = m.noise(5, 8, .7); c = m.mix(m.ramp(n, [(.35, 0.), (.65, 1.)]), (.34, .245, .150), (.47, .345, .215)); c = m.mix(wet, c, (.115, .080, .050)); m.p['Specular IOR Level'].default_value = .15; m.link(c, 'Base Color'); m.link(m.math('SUBTRACT', .85, m.math('MULTIPLY', wet, .15)), 'Roughness'); m.link(a, 'Alpha'); m.bump(m.math('ADD', n, m.noise(40, 4, .7)), .5, .03)
        lip = lambda P: np.exp(-((near(P) - .20 + .10 * noise(P, 1.3)) / .17)**2) * dry(P); rag = lambda P: near(P) + .28 * noise(P, 1.1) + .08 * noise(P, 5.)
        o = grid('lip', (SX - 3, -8.5), (SX + 1.5, -2.), 360, 520, lambda P: ground(P[:, 0]) + .012 + lip(P) * (.21 + .16 * fbm(P, 1.8, 4)), m.mat, dict(a=lambda P: smooth(.95, .72, rag(P)) * dry(P), wet=lambda P: smooth(.80, .35, rag(P)) * (1 - .55 * lip(P)))); o.visible_diffuse = False
        k = light('AREA', three(-14, 5, -9), 260, (1, .95, .88), 4, three(0, 3, 0)); light('AREA', three(12, 10, 8), 1700, (.75, .9, 1), 4, three(3, 4, 0))
        bpy.context.view_layer.update(); e = bpy.data.objects['eye.001']; no = bpy.data.collections.new('not_eye'); no.objects.link(e); no.collection_objects[0].light_linking.link_state = 'EXCLUDE'; k.light_linking.receiver_collection = no
        e.data.materials.clear(); e.data.materials.append(eye_mat(False, 1.65)); eye_light(e, (0, .13, .07), 1.6, 110, .34, 1., (-20.97, 0, 4.8))
    contrast('god', f'{OUT}/contrast.png', put, *((600, 450, 24) if DRAFT else (1200, 900, 72)))
    from PIL import Image      # film grade on the animal only, so it keeps its own contrast in the flat daylight
    a = np.asarray(Image.open(f'{OUT}/contrast_real.png').convert('RGBA')).astype(float) / 255; c = a[..., :3]; l = c.mean(-1, keepdims=True); c = l + (c - l) * 1.12; c = np.clip(c, 0, 1)**1.25; c = c * (1 + .25 * smooth(.15, .7, c)); a[..., :3] = np.clip(c, 0, 1)
    im = Image.open(f'{OUT}/contrast_bg.png').convert('RGBA'); im.alpha_composite(Image.fromarray((a * 255).astype(np.uint8))); im.alpha_composite(Image.open(f'{OUT}/contrast_fg.png').convert('RGBA')); im.convert('RGB').save(f'{OUT}/contrast.png')
def rotz(P, a): c, s = math.cos(a), math.sin(a); return np.c_[P[:, 0]*c - P[:, 1]*s, P[:, 0]*s + P[:, 1]*c, P[:, 2]]
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a.startswith('-'): continue
        reset(); {'hero': hero, 'contrast': contrast_scene}.get(a, lambda: studio(a))()
