"""The eldritch sea turtle god: a drowned island that woke up. python3 turtle_eldritch.py hero front side back contrast [--draft] [--cache]
Model units: the shell is about 11 wide and the sea is at z = 0. --cache reuses the last built model from /tmp."""
import sys, zlib
from kit import *
OUT, CACHE = '/work/out/turtle_eldritch', '/tmp/te_build.blend'
norm = lambda v: np.array(v, float) / (np.linalg.norm(v) + 1e-12)
def rot(v, axis, a): axis = norm(axis); return v * math.cos(a) + np.cross(axis, v) * math.sin(a) + axis * (axis @ v) * (1 - math.cos(a))

# ------------------------------------------------------------------ tubes and tentacles
@njit(parallel=True, fastmath=True, cache=True)
def _tube(P, C, R):
    o = np.empty(len(P))
    for i in prange(len(P)):
        m = 1e9
        for j in range(len(C) - 1):
            ax, ay, az = C[j]; bx, by, bz = C[j+1, 0]-ax, C[j+1, 1]-ay, C[j+1, 2]-az; px, py, pz = P[i, 0]-ax, P[i, 1]-ay, P[i, 2]-az
            t = (px*bx + py*by + pz*bz) / (bx*bx + by*by + bz*bz + 1e-12); t = min(1., max(0., t)); d = math.sqrt((px-t*bx)**2 + (py-t*by)**2 + (pz-t*bz)**2) - (R[j] + (R[j+1]-R[j]) * t)
            if d < m: m = d
        o[i] = m
    return o
def tube(P, C, R): return _tube(np.asarray(P, float), np.asarray(C, float), np.broadcast_to(np.asarray(R, float), len(C)).copy())
class Tent:
    """A tentacle: heading turns about axis, slowly at the root and ever tighter at the tip. bend = turning (rad) spread along it, curl = extra turning wound into the tip."""
    def __init__(s, p, d, L, r, axis, bend=.6, curl=5., tip=.02, wob=.35, sag=0., seed=0, n=230, pw=3.2):
        d = norm(d); axis = np.array(axis, float); axis = norm(axis - d * (axis @ d)); g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 6); C = [np.array(p, float)]; T = []; h = L / n
        for i in range(n):
            u = i / n; T.append(d); k = (bend + curl * (pw + 1) * u ** pw + wob * 5 * math.sin(7 * u + ph[0]) * (1 - u)) / n; d = rot(d, axis, k); side = np.cross(axis, d); d = norm(d + axis * wob * 1.6 / n * math.sin(9 * u + ph[1]) + np.array([0, 0, -1]) * sag / n * (1 - u)); axis = norm(axis - d * (axis @ d)); C.append(C[-1] + d * h)
        T.append(d); s.C, s.T = np.array(C), np.array(T); u = np.linspace(0, 1, n + 1); s.u = u; s.R = tip + (r - tip) * (1 - u) ** .82 * (1 + .1 * np.sin(5 * u + ph[2])); s.A = axis; s.L = L; s.sgn = 1. if curl + bend >= 0 else -1.; s.seed = seed
        B = np.zeros_like(s.C); a = axis
        for i in range(n, -1, -1): a = norm(a - s.T[i] * (a @ s.T[i])); B[i] = a
        s.B = B; s.N = np.cross(B, s.T) * s.sgn  # N points to the inside of the curl: the sucker side
def tent_mesh(ts, name, mat, around=36, suck=True, gap=.0):
    """One mesh for many tentacles, with suckers. Attributes: belly (pale side), suck (sucker rim), tipu."""
    V, F, A, off = [], [], [[], [], []], 0
    prof = np.array([(.02, .05), (.3, .04), (.5, .13), (.68, .42), (.84, .55), (1.0, .47), (1.08, .2), (1.0, -.1), (.85, -.35)]); q = 16; pa = np.linspace(0, 2 * np.pi, q, endpoint=False)
    for t in ts:
        n = len(t.C); a = np.linspace(0, 2 * np.pi, around, endpoint=False); ca, sa = np.cos(a), np.sin(a); s = t.u * t.L
        dirs = t.N[:, None] * ca[None, :, None] + t.B[:, None] * sa[None, :, None]; belly = smooth(.35, .9, np.broadcast_to(ca, (n, around))); P = t.C[:, None] + dirs * t.R[:, None, None]; Q = (P + t.seed * 3.7).reshape(-1, 3)
        rr = np.repeat(t.R, around).reshape(n, around); lum = fbm(Q / np.repeat(np.maximum(t.R, .08), around)[:, None], .8, 3).reshape(n, around); wr = np.sin(s[:, None] / np.maximum(t.R, .05)[:, None] * 9 + 4 * lum + 1.5 * sa); warts = noise(Q / np.repeat(np.maximum(t.R, .08), around)[:, None], 5.5).reshape(n, around)
        disp = rr * (.13 * lum + .02 * wr * (1 - belly) + .10 * np.maximum(warts - .15, 0) * (1 - belly) - .16 * belly * np.maximum(ca, 0) ** 2); P = P + dirs * disp[..., None]
        V.append(P.reshape(-1, 3)); i = np.arange(n - 1)[:, None] * around + np.arange(around)[None]; j = np.arange(n - 1)[:, None] * around + (np.arange(around)[None] + 1) % around; F.append(np.stack([i, j, j + around, i + around], -1).reshape(-1, 4) + off); off += n * around
        A[0].append(belly.ravel()); A[1].append(np.zeros(n * around)); A[2].append(np.repeat(t.u, around))
        if not suck: continue
        pos, row, g = gap * t.L + .02, 0, np.random.default_rng(t.seed + 5)
        while pos < t.L * .985:
            u = pos / t.L; r = np.interp(u, t.u, t.R); sr = r * .33 * g.uniform(.82, 1.12) * float(smooth(gap - .01, gap + .12, u) * .7 + .3)
            if r < .012: break
            k = min(int(u * (n - 1)), n - 2); f = u * (n - 1) - k; c, T, N, B = (x[k] * (1 - f) + x[k+1] * f for x in (t.C, t.T, t.N, t.B)); ang = (.44 if row % 2 else -.44) + g.uniform(-.05, .05); o = norm(N * math.cos(ang) + B * math.sin(ang)); e1, e2 = norm(T), norm(np.cross(o, T)); base = c + o * r * (.9 - .02)
            rg = base + sr * (prof[:, None, 0, None] * (np.cos(pa)[None, :, None] * e1 + np.sin(pa)[None, :, None] * e2) + prof[:, None, 1, None] * o); m = len(prof); V.append(rg.reshape(-1, 3))
            i = np.arange(m - 1)[:, None] * q + np.arange(q)[None]; j = np.arange(m - 1)[:, None] * q + (np.arange(q)[None] + 1) % q; F.append(np.stack([i, i + q, j + q, j], -1).reshape(-1, 4) + off); off += m * q
            A[0].append(np.ones(m * q)); A[1].append(np.repeat(np.array([0, 0, .25, .8, 1, 1, .8, .5, .3]), q)); A[2].append(np.full(m * q, u)); pos += sr * 1.12; row += 1
    return mesh(np.concatenate(V), np.concatenate(F), name, mat, dict(belly=np.concatenate(A[0]), suck=np.concatenate(A[1]), tipu=np.concatenate(A[2])))
def mesh(V, F, name, mat, attrs=None, smooth_=True):
    k = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(F), smooth_))
    for a, v in (attrs or {}).items(): me.attributes.new(a, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); mat and me.materials.append(mat); print(name, len(F), 'faces'); return o

# ------------------------------------------------------------------ shell, a drowned island
SC, SPITCH, KS = np.array([0, 4.5, 4.7]), math.radians(14), 1.2
SR = np.array(Euler((SPITCH, math.radians(-3), 0)).to_matrix())  # nose down, a slight list
def to_shell(P): return (P - SC) @ SR / KS
def from_shell(q): return np.asarray(q, float) * KS @ SR.T + SC
W = lambda y: 5.5 * (1 - .20 * smooth(0, 7.5, y) * 1.6 - .05 * smooth(-7, -2, -y))
def unroll(q):
    """Shell-plane position with the steep rim unrolled: equal steps are equal arcs over the dome."""
    x = q[:, 0] / (W(q[:, 1]) / 5.5) / 5.45; y = q[:, 1] / 6.6; r = np.hypot(x, y) + 1e-6; k = np.arctan2(r, np.maximum((q[:, 2] + .4) / 4.9, .02)) / (np.pi / 2) / r; return x * k * 5.45, y * k * 6.6
SEEDS = np.array([(0, -5.0), (0, -2.7), (.15, -.1), (-.1, 2.5), (0, 4.9)] + [(s * x, y) for s in (1, -1) for x, y in ((2.9, -3.7), (3.35, -1.2), (3.1, 1.6), (2.4, 4.1))], float)
def scutes(q):
    """(distance to the seam, distance to scute centre, id) on the shell seen from above, with warped seams."""
    ux, uy = unroll(q); x = ux + .22 * noise(q, .9, 3) + .06 * noise(q, 3.5, 5); y = uy + .22 * noise(q, .9, 4) + .06 * noise(q, 3.5, 6); d = np.stack([np.hypot((x - a) * 1.0, y - b) for a, b in SEEDS]); o = np.argsort(d, 0); d1 = np.take_along_axis(d, o[:1], 0)[0]; d2 = np.take_along_axis(d, o[1:2], 0)[0]; return d2 - d1, d1, o[0]
IDH = np.random.default_rng(4).uniform(-.16, .22, 13)
def shell_base(q): t = W(q[:, 1]) / 5.5; Q = q.copy(); Q[:, 0] /= t; return smax(ell(Q, (0, 0, -.4), (5.45, 6.6, 4.9)) , -ell(Q, (0, 0, -6.6), (9.5, 11, 6.5)), .25) * .85
def shell_f(P):
    q = to_shell(P); d = shell_base(q); t = W(q[:, 1]) / 5.5; near = d < 1.6
    if not near.any(): return d
    Q = q[near]; e = d[near]; tt = t[near]; an = np.arctan2(Q[:, 1] / 6.6, Q[:, 0] / tt / 5.45); rho = np.hypot(Q[:, 0] / tt / 5.45, Q[:, 1] / 6.6); top = smooth(-.3, .5, Q[:, 2])
    # marginal scutes: overlapping blades round the rim, longer at the back
    k = an / (2 * np.pi) * 26; fr = k - np.floor(k); saw = np.where(np.abs(fr - .5) < .5, fr, 0); jag = noise(np.floor(k)[:, None] * np.array([[1.7, 3.1, 0]]), 1., 9); ring = np.abs(np.hypot((rho - .985) * 5.6, (Q[:, 2] + .12) * 1.5)) - (.30 + .16 * saw + .14 * jag + .16 * smooth(2, 6.5, Q[:, 1])); e = smin(e, ring * .7, .28)
    seam, dc, i = scutes(Q); inner = smooth(1.0, .9, rho)
    dome = smooth(2.2, 0, dc); e = e - top * inner * (.16 * dome + .34 * smooth(.45, 2.6, seam) * (1 + .3 * (i < 5)) + IDH[i] * smooth(0, .25, seam) * .8 + .09 * smooth(.75, .45, seam) - .84 * (1 - smooth(.05, .50, seam)))
    e = e - top * inner * .085 * np.sin(np.sqrt(seam + .05) * 24 + 1.6 * noise(Q, 1.3, 12)) * smooth(.25, .6, seam)                  # growth rings, now terraces
    crag = ridged(Q, .75, 5, .52, 20); e = e - top * (.10 * np.maximum(crag - .30, -.35) * (.35 + .65 * smooth(.95, .3, rho)))
    c1, c2, _ = cells(Q, 1.5, 7); e = e + top * .05 * (1 - smooth(0, .07, c2 - c1)) * smooth(-.1, .4, noise(Q, .6, 31))    # cracks
    b1, b2, bid = cells(Q, 5.5, 8); e = e - .055 * smooth(.42, .15, b1) * smooth(.05, .3, noise(Q, .8, 41) + .35 * smooth(.8, 1., rho))    # barnacles and coral heads
    e = e - .022 * fbm(Q, 3.2, 3, .5, 50); d[near] = e * .8; return d * KS
def on_shell(x, y):
    """Point on the shell surface above shell-plane position (x, y), and its normal."""
    z = np.linspace(7.5, -1, 500); P = from_shell(np.c_[np.full(500, x), np.full(500, y), z]); f = shell_f(P); i = int(np.argmax(f < 0)); p = P[i]; h = .25; g = np.array([shell_base(to_shell(np.array([p + h * a])))[0] - shell_base(to_shell(np.array([p - h * a])))[0] for a in np.eye(3)]); return p, norm(g)

# ------------------------------------------------------------------ head
HS, HC = 1.78, np.array([.10, -7.25, 4.62])
HR = np.array(Euler((math.radians(6), math.radians(5), math.radians(34))).to_matrix())
def to_head(P): return (P - HC) @ HR / HS
def from_head(q): return np.asarray(q, float) * HS @ HR.T + HC
hd = lambda v: HR @ np.array(v, float)
def head_base(Q, side):
    M = mirror(Q); d = union([ell(M, (0, .15, .15), (1.2, 1.75, 1.02)), ell(M, (.66, .15, -.38), (.76, 1.2, .82)), ell(M, (0, -1.25, .22), (.86, 1.12, .66)), ell(M, (0, -1.85, .16), (.56, .50, .44)), tube(M, [(.24, -1.75, .56), (.74, -1.22, .88), (1.24, -.50, .92), (1.26, .5, .64)], [.15, .27, .33, .17])], .30)
    jaw = union([tube(M, [(.95, .3, -.75), (.72, -.45, -1.45), (.3, -1.05, -1.90)], [.5, .42, .34]), ell(M, (0, -.2, -1.2), (.7, 1.0, .5))], .3); d = smin(d, jaw, .35)
    return smax(d, -ell(M, (0, -1.35, -.78), (.64, 1.6, .62)), .15)
EYES = []  # (centre, forward, up, r) in head space
def eyes_layout():
    g = np.random.default_rng(11); big = [((1.02, -.86, .30), (.80, -.62, .04), .35), ((-1.02, -.86, .30), (-.80, -.62, .04), .385)]
    small = [((.92, -1.42, -.02), .10), ((1.26, -.26, -.06), .17), ((1.27, .16, .30), .18), ((1.00, -.45, 1.12), .09), ((.88, .02, .92), .15), ((1.3, .35, -.12), .13), ((.55, -.82, .92), .10), ((1.26, -.15, -.36), .11), ((1.1, .55, .62), .12), ((.42, -.35, 1.12), .085)]
    out = [(np.array(p), norm(f), r) for p, f, r in big]
    for p, r in small:
        for s in (1, -1):
            if g.random() < .12: continue
            q = np.array(p, float) + g.normal(0, .06, 3); q[0] *= s; out.append((q, None, r * g.uniform(.8, 1.35)))
    for a, b in ((.1, .98), (-.22, .7)): out.append((np.array((a, -.5 + b * .1, 1.05)), None, .11 if a > 0 else .16))
    res = []
    for p, f, r in out:
        c = p.copy()
        for _ in range(12):
            h = .03; gr = np.array([head_base((c + h * a)[None], 1)[0] - head_base((c - h * a)[None], 1)[0] for a in np.eye(3)]); gr = norm(gr); c = c - gr * head_base(c[None], 1)[0]
        fw = norm(gr * .75 + np.array([0, -.62, 0])) if f is None else f; res.append((c - gr * r * .35, fw, norm(np.array([.15 * g.normal(), 0, 1.]) if f is None else np.array([-.24 * np.sign(p[0]), -.32, 1.])), r))  # the great eyes scowl
    return res
def head_f(P):
    Q = to_head(P); d = head_base(Q, 1); near = d < .7
    if not near.any(): return d * HS * .85
    q = Q[near]; e = d[near]; sc = head_scale(q); e = e - .045 * sc - .05 * fbm(q, 1.8, 4, .5, 60)
    e = e + .03 * (1 - smooth(0, .3, np.abs(noise(q * np.array([1, 1, 2.4]), 2.6, 66)))) * smooth(.4, -.4, q[:, 2])
    for x in (-.17, .17): e = smax(e, -ell(q, (x, -2.28, .30), (.07, .16, .05), (0, 0, x * 2)), .08)    # nostrils
    for t in ROOTS: C = to_head(t.C[:36]); e = smin(e, tube(q, C[::5], t.R[:36:5] / HS * np.linspace(1.12, .7, 8)), .22)
    for c, f, up, r in EYES:
        m = np.linalg.norm(q - c, axis=1) < 3.2 * r
        if not m.any(): continue
        v = q[m] - c; x = norm(np.cross(up, f)); y = np.cross(f, x); X, Y, Z = v @ x, v @ y, v @ f; rr = np.linalg.norm(v, axis=1); fold = .035 * r * np.sin((rr / r - 1) * 26 + 2 * noise(q[m], 3 / r / 3, 71)) * smooth(2.4, 1.3, rr / r); k = smin(e[m], rr - 1.27 * r, .55 * r) - fold
        ap = np.sqrt((X / (1.02 * r)) ** 2 + ((Y + .12 * r * (X / r) ** 2 + (.24 if r > .3 else .16) * r) / ((.43 if r > .3 else .46) * r)) ** 2 + ((Z - 1.2 * r) / (1.15 * r)) ** 2) * .62 * r - .62 * r; e[m] = smax(k, -ap, .10 * r)
    d[near] = e; return d * HS * .85
def head_scale(q): a, b, _ = cells(q * np.array([1, .8, 1]), 2.6, 80); s, t, _ = cells(q, 6.5, 81); k = smooth(.25, .75, q[:, 2] + .15 * noise(q, 2, 82)); return k * smooth(.02, .16, b - a) + (1 - k) * .7 * smooth(.02, .22, t - s)
def horn_crack(q): a, b, _ = cells((q + .10 * np.c_[noise(q, 3, 121), noise(q, 3, 122), noise(q, 3, 123)]) * (1, 1, .42), 2.3, 120); return (b - a) + .22 * smooth(.05, .35, noise(q, 1.7, 124) + .12)    # splits running down the horn, some healed
def beak_f(P):
    Q = to_head(P); M = mirror(Q); W2 = M.copy(); W2[:, 0] *= 1 + .55 * smooth(-1.7, -2.6, Q[:, 1])
    up = union([tube(W2, spline([(0, -1.05, .02), (0, -1.72, .02), (0, -2.22, -.20), (0, -2.44, -.62), (0, -2.34, -1.10)], 20), np.interp(np.linspace(0, 1, 21), [0, .3, .6, .82, 1], [.66, .56, .42, .27, .05])), tube(M, spline([(.0, -2.45, -.35), (.36, -2.1, -.30), (.62, -1.45, -.22), (.86, -.75, -.30), (.98, -.2, -.42)], 16), np.linspace(.17, .13, 17))], .22); up = smax(up, -ell(M, (0, -1.35, -.62), (.52, 1.25, .46)), .06)
    lo = union([tube(M, spline([(0, -2.02, -1.52), (.22, -1.80, -1.74), (.55, -1.20, -1.70), (.78, -.5, -1.40)], 14), np.linspace(.10, .20, 15)), tube(M, [(0, -.9, -2.0), (0, -1.55, -1.95), (0, -1.98, -1.62)], [.42, .32, .11])], .2); lo = smax(lo, -ell(M, (0, -1.25, -1.36), (.48, 1.0, .42)), .06)
    d = np.minimum(up, lo); n = d < .3
    if n.any(): q = Q[n]; g = noise(q * np.array([5, 1.2, 1.6]), 2.2, 90); chip = np.maximum(ridged(q, 2.4, 3, .5, 91) - .45, 0); d[n] += .010 * (1 - smooth(0, .045, horn_crack(q))) - .007 * g - .008 * fbm(q, 1.6, 3, .5, 97) + .02 * chip * smooth(-.05, -.4, q[:, 2]) + .012 * (1 - smooth(0, .05, np.abs(noise(q, 2.6, 95)))) + .0035 * np.sin(q[:, 1] * 30 + 2 * g)
    return d * HS * .85

# ------------------------------------------------------------------ neck, flippers, belly
FL, ROOTS = [], []
def flipper(arm, lead, trail, axis, L, r, seed, n=7, bends=None, curls=None):
    a = np.array(arm, float); c = spline(a, 24); T = []; g = np.random.default_rng(seed)
    for i in range(n):
        u = i / (n - 1); p = c[int(round(23 - 14 * u))]; d = norm(norm(lead) * (1 - u) + norm(trail) * u); T.append(Tent(p, d, L * (1 - .50 * u) * g.uniform(.88, 1.12), r * (1 - .38 * u), axis, (bends or [.5] * n)[i], (curls or [5] * n)[i], wob=.22, seed=seed + i, pw=4.2))
    return dict(c=c, T=T, r=r)
def flip_d(P, f):
    c, T, r = f['c'], f['T'], f['r']; lo = np.minimum(c.min(0), np.min([t.C[:150].min(0) for t in T], 0)) - r * 1.6; hi = np.maximum(c.max(0), np.max([t.C[:150].max(0) for t in T], 0)) + r * 1.6; out = np.linalg.norm(np.maximum(np.maximum(lo - P, P - hi), 0), axis=1); m = out < .6; d = out + .6
    if not m.any(): return d
    Q = P[m]; e = tube(Q, c[::2], np.interp(np.linspace(0, 1, 13), [0, .35, .7, 1], np.array([2.3, 1.75, 1.35, .9]) * r)); k = 136
    for i, t in enumerate(T): e = smin(e, tube(Q, t.C[:k:8], t.R[:k:8] * np.linspace(1.10, .55, len(range(0, k, 8)))), .30 * r / .6)
    for t, s in zip(T[:-1], T[1:]):
        for j in range(0, 124, 7): e = smin(e, tube(Q, [t.C[j], (t.C[j] + s.C[j]) / 2 , s.C[j]], [.36 * r, (.34 - .0016 * j) * r, .36 * r]), .22)
    d[m] = e; return d
BODY = lambda P: union([tube(P, spline([(0, 1, 2.0), (0, -2.2, 2.5), (.05, -4.5, 3.4), (.12, -6.3, 4.0)], 14), np.interp(np.linspace(0, 1, 15), [0, .45, .75, 1], [2.4, 1.9, 1.55, 1.25])), ell(P, (0, 4.4, 3.0), (5.5, 7.0, 2.5), (-SPITCH*0+.2, 0, 0)), ell(P, (3.5, -1.0, 2.8), (2.0, 1.8, 1.5)), ell(P, (-3.5, -1.0, 2.9), (2.0, 1.8, 1.6))], .8)
def scale_attr(P): a, b, _ = cells(P + .12 * np.c_[noise(P, 1.2, 101), noise(P, 1.2, 102), noise(P, 1.2, 103)], 1.75, 100); c, e, _ = cells(P, 4.2, 104); k = smooth(-.25, .25, noise(P, .5, 105)); return k * smooth(.03, .2, b - a) + (1 - k) * smooth(.03, .25, e - c)
def body_f(P):
    d = BODY(P)
    for f in FL: d = smin(d, flip_d(P, f), .7)
    n = d < .5
    if n.any(): q = P[n]; neck = smooth(-2, -3.2, q[:, 1]) * smooth(3, 2, np.abs(q[:, 0])); fold = np.sin(q[:, 1] * 6.5 + 2.2 * noise(q, .8, 110)); d[n] += -.07 * scale_attr(q) * (1 - .5 * neck) - .10 * neck * fold - .13 * fbm(q, .9, 4, .5, 111) + .05 * (1 - smooth(0, .12, np.abs(noise(q, 1.5, 113))))
    return d * .85

# ------------------------------------------------------------------ ruins
def ruins(mat):
    g = np.random.default_rng(21); V, F, off = [], [], 0; k = 5; gr = np.linspace(-1, 1, k); base = []; faces = []
    for ax in range(3):
        for s in (-1, 1):
            u, v = np.meshgrid(gr, gr, indexing='ij'); p = np.zeros((k * k, 3)); p[:, ax] = s; p[:, (ax+1) % 3] = u.ravel(); p[:, (ax+2) % 3] = v.ravel(); o = len(base) * k * k; base.append(p); i = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)[None]).ravel() + o; q = np.stack([i, i + k, i + k + 1, i + 1], -1); faces.append(q if s > 0 else q[:, ::-1])
    base = np.concatenate(base); faces = np.concatenate(faces); ln = np.linalg.norm(base, axis=1, keepdims=True)
    def stone(M, o, c, size, rz=0., tp=1.):
        """A worn block in the frame (M rows = axes, o) at local c."""
        nonlocal off
        h = np.array(size) / 2; p = base * h; e = min(h) * .22; q = np.clip(p, -(h - e), h - e); d = p - q; p = q + d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * np.minimum(np.linalg.norm(d, axis=1, keepdims=True), e); p[:, :2] *= np.where(p[:, 2:] > 0, tp, 1); cs, sn = math.cos(rz), math.sin(rz); p = np.c_[p[:, 0] * cs - p[:, 1] * sn, p[:, 0] * sn + p[:, 1] * cs, p[:, 2]] + np.array(c); w = p @ M + o
        w = w + (np.stack([noise(w, 4.5, 200 + a) for a in range(3)], 1)) * .16 * min(size) ** .8 * .8; V.append(w); F.append(faces + off); off += len(w)
    def frame(p, up, tw): up = norm(up); x = norm(np.cross([0, 1, 0], up)); x = rot(x, up, tw); return np.array([x, np.cross(up, x), up])
    def tower(p, up, tw, w, h, lean=.0, courses=None, door=True, hollow=True):
        """A square tower laid course by course; it shrinks, twists as it climbs, and is bitten off at the top."""
        M = frame(p, up, tw); ch = w * .27; m = int(h / ch); bite = g.uniform(0, 6.28); cut_ = g.uniform(.12, .3)
        for i in range(m):
            t = i / m; s = w * (1 - .42 * t); tws = lean * t * 2; n = 4; a = s / n
            for sx in range(n):
                for sy in range(n):
                    if hollow and 0 < sx < n - 1 and 0 < sy < n - 1 and i < m - 1 and t > .2: continue
                    x, y = (sx + .5) * a - s / 2, (sy + .5) * a - s / 2; top = 1 - cut_ * (1 + math.cos(math.atan2(y, x) - bite)) - .08 * g.random()
                    if t > top or (door and sy == 0 and sx in (1, 2) and m * .1 < i < m * .42) or (sx in (0, 3) and sy == 2 and i % 5 == 3): continue
                    cs, sn = math.cos(tws), math.sin(tws); stone(M, p, (x * cs - y * sn + lean * w * t * t * 1.4, x * sn + y * cs, (i + .5) * ch - w * .35), (a * 1.0, a * 1.0, ch * .97), tws + g.normal(0, .02))
            if i % 6 == 5 and t < .8: stone(M, p, (lean * w * t * t * 1.4, 0, (i + 1) * ch - w * .35), (s * 1.14, s * 1.14, ch * .4), tws)
    def monolith(p, up, tw, w, h): M = frame(p, up, tw); stone(M, p, (0, 0, h * .42), (w, w * .55, h), 0, g.uniform(.45, .7)); stone(M, p, (0, 0, h * .05), (w * 1.7, w * 1.3, h * .14))
    def arch(p, up, tw, w, h):
        M = frame(p, up, tw); a = w * .24
        for s in (-1, 1):
            for i in range(6): stone(M, p, (s * (w / 2 + .1 * a * i * (s > 0)), 0, (i + .3) * h / 6 * .7), (a * 1.1, a * 1.3, h / 6 * .7), g.normal(0, .05))
        for i in range(8 if g.random() < .6 else 5): th = math.pi * (i + .5) / 8; M2 = M.copy(); o = np.array([math.cos(th) * w / 2, 0, math.sin(th) * w / 2 + h * .7]) @ M + p; rad = norm(o - (np.array([0, 0, h * .7]) @ M + p)); M2 = np.array([np.cross(M[1], rad), M[1], rad]); stone(M2, o, (0, 0, 0), (math.pi * w / 16, a * 1.3, a), 0)
    def stairs(p, up, tw, w, n, r):
        M = frame(p, up, tw)
        for i in range(n): stone(M, p, (0, i * r, i * r * .8), (w * (1 - .3 * i / n), r * 1.15, r * 1.4 + i * r * .1), .012 * i)
    U = np.array([0, 0, 1.]); mixn = lambda n, k, tilt: norm(np.array(n) * k + U * (1 - k) + np.array(tilt))
    # wrong angles: each cluster obeys its own gravity
    for x, y, w, h, tilt, tw in ((-.2, -.3, 1.25, 4.4, (-.34, -.10, 0), .5), (1.2, .3, .85, 2.7, (.42, .12, 0), 1.0), (-1.7, .6, .8, 2.2, (-.62, .10, 0), .2), (.4, -2.1, .5, 1.75, (.30, -.55, 0), .7), (2.8, -.6, .7, 1.6, (.75, -.10, 0), .3), (-2.8, -1.2, .7, 1.4, (-.35, -.6, 0), 1.2), (-.4, 2.9, 1.0, 2.9, (.35, .35, 0), .4), (1.8, 2.7, .55, 2.2, (.2, .7, 0), .9), (-2.4, 2.7, .55, 2.2, (-.7, .4, 0), .6)):
        p, n = on_shell(x, y); tower(p, mixn(n, .3, tilt), tw, w, h, g.uniform(-.35, .35), hollow=w > .54)
    for _ in range(34):
        x, y = g.uniform(-3.6, 3.6), g.uniform(-4.3, 4.5)
        if (x / 4.4) ** 2 + (y / 5.2) ** 2 > 1: continue
        p, n = on_shell(x, y); monolith(p, mixn(n, .7, g.normal(0, .28, 3) * (1, 1, 0)), g.uniform(0, 3), g.uniform(.12, .32), g.uniform(.5, 1.5))
    for x, y, w, h, tw in ((-1.4, -2.7, .9, 1.1, .3), (1.9, -2.5, .75, .95, -.5), (-3.2, .6, .8, 1.0, 1.3), (3.3, 1.2, .8, 1.0, 1.7), (.8, 4.0, .8, 1., .4)): p, n = on_shell(x, y); arch(p, mixn(n, .6, g.normal(0, .2, 3)), tw, w, h)
    for x, y, tw in ((-.9, -3.5, .2), (1.2, -3.4, -.35), (3.0, -1.9, 1.), (-3.1, -.6, -1.2)): p, n = on_shell(x, y); stairs(p, mixn(n, .55, (0, 0, 0)), tw, .8, 12, .11)
    for _ in range(420):
        x, y = g.uniform(-4.2, 4.2), g.uniform(-5, 5)
        if (x / 4.7) ** 2 + (y / 5.5) ** 2 > 1: continue
        p, n = on_shell(x, y); s = g.uniform(.07, .22); stone(frame(p, n + g.normal(0, .5, 3), g.uniform(0, 6)), p, (0, 0, s * .2), (s * g.uniform(1, 2.2), s, s * g.uniform(.6, 1.2)))
    return mesh(np.concatenate(V), np.concatenate(F), 'te_ruins', mat, smooth_=True)

# ------------------------------------------------------------------ materials
def skin_mat(name='te_skin', attr='scale', tent=False):
    m = Mat(name, rough=.35, Subsurface_Weight=.12, Coat_Weight=.55, Coat_Roughness=.12, Specular_IOR_Level=.6); m.p['Subsurface Radius'].default_value = (.12, .16, .08); m.p['Subsurface Scale'].default_value = .5
    n1, n2, n3 = m.noise(.9, 8, .65, .8), m.noise(5, 9, .7, .4), m.noise(22, 6, .7); dark = m.mix(m.ramp(n1, [(.34, 0.), (.66, 1.)]), (.012, .022, .018), (.050, .072, .046)); dark = m.mix(m.ramp(n2, [(.52, 0.), (.72, .75)]), dark, (.13, .15, .085))
    if tent:
        pale = m.mix(m.ramp(n2, [(.3, 0.), (.7, 1.)]), (.17, .15, .10), (.36, .33, .22)); c = m.mix(m.math('MULTIPLY', m.attr('belly'), .85), dark, pale); c = m.mix(m.attr('suck'), c, (.50, .44, .31)); sp = m.ramp(m.noise(6.5, 2, .5, .6), [(.66, 0.), (.72, 1.)]); inv = m.math('SUBTRACT', 1., m.attr('belly')); g = m.math('MULTIPLY', sp, inv)
        m.link(m.mix(g, c, (.06, .15, .10)), 'Base Color'); m.p['Emission Color'].default_value = (.10, 1., .55, 1); m.link(m.math('MULTIPLY', g, .10), 'Emission Strength')
    else:
        s = m.attr(attr); c = m.mix(m.math('SUBTRACT', 1., s), dark, (.15, .165, .105)); ao = m.ramp(m.ao(.35), [(.3, .25), (.85, 1.)]); m.link(m.mix(1., c, ao, 'MULTIPLY'), 'Base Color')
    r = m.math('ADD', m.math('MULTIPLY', n2, .45), .12); m.link(r, 'Roughness'); v = m.node('TexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 13; m.l.new(m.coord(), v.inputs['Vector']); m.bump(m.math('ADD', m.math('ADD', m.math('MULTIPLY', n3, .5), n2), m.math('MULTIPLY', v.outputs[0], -.5)), .55, .035); return m.mat
def shell_mat():
    m = Mat('te_shell', rough=.6, Coat_Weight=.35, Coat_Roughness=.2, Specular_IOR_Level=.5); a, b = m.tex('lichen_rock', 'diff', .42), m.tex('mossy_rock', 'diff', .33); c = m.tex('coral_fort_wall_01', 'diff', .5); n = m.noise(.5, 9, .65, .6); q = m.mix(m.ramp(n, [(.42, 0.), (.58, 1.)]), a, b); q = m.mix(m.ramp(m.noise(1.1, 9, .7), [(.55, 0.), (.68, .8)]), q, c)
    q = m.mix(1., q, (.92, .86, .66), 'MULTIPLY'); horn = m.mix(m.attr('ring'), (.012, .015, .009), (.170, .165, .085)); horn = m.mix(m.math('MULTIPLY', m.attr('plate'), .5), horn, (.17, .150, .080)); q = m.mix(m.ramp(m.noise(.9, 7, .65), [(.36, 1.), (.72, .80)]), q, horn); s = m.attr('seam'); q = m.mix(m.math('MULTIPLY', s, .97), q, (.004, .009, .007)); q = m.mix(1., q, m.ramp(m.ao(.6), [(.25, .12), (.85, 1.)]), 'MULTIPLY')
    drip = m.ramp(m.noise(1.6, 8, .7, vec=_stretch(m, 1.)), [(.46, 1.), (.62, .30)]); q = m.mix(1., q, drip, 'MULTIPLY'); m.link(q, 'Base Color'); m.link(m.math('ADD', m.math('MULTIPLY', m.tex('mossy_rock', 'rough', .33), .6), .1), 'Roughness')
    gl = m.math('MULTIPLY', m.attr('crackglow'), m.ramp(m.noise(.8, 4, .6), [(.50, 0.), (.68, 1.)])); m.p['Emission Color'].default_value = (.12, 1., .45, 1); m.link(m.math('MULTIPLY', gl, .5), 'Emission Strength'); m.bump(m.math('ADD', m.tex('lichen_rock', 'disp', .42), m.math('MULTIPLY', m.noise(7, 9, .7), .5)), .45, .05); return m.mat
from kit import _stretch
def ruin_mat():
    m = Mat('te_ruin', rough=.6, Coat_Weight=.25, Coat_Roughness=.25); q = m.mix(m.ramp(m.noise(1.3, 8, .7), [(.42, 0.), (.6, 1.)]), m.tex('lichen_rock', 'diff', .7), m.tex('mossy_rock', 'diff', .8)); q = m.mix(1., q, (.60, .82, .70), 'MULTIPLY'); d = m.ramp(m.noise(2.5, 8, .7, vec=_stretch(m, 2.)), [(.45, 1.), (.65, .35)]); q = m.mix(1., q, d, 'MULTIPLY'); q = m.mix(1., q, m.ramp(m.ao(.3), [(.25, .1), (.85, 1.)]), 'MULTIPLY'); m.link(q, 'Base Color'); m.bump(m.math('ADD', m.tex('rock_wall_10', 'disp', .9), m.noise(14, 8, .7)), .7, .04); return m.mat
def horn_mat():
    m = Mat('te_horn', rough=.3, Coat_Weight=.5, Coat_Roughness=.15, Subsurface_Weight=.08); v = _stretch(m, 1.6); n = m.noise(2.2, 10, .7, .3, vec=v); c = m.ramp(n, [(.26, (.022, .017, .010)), (.42, (.105, .078, .040)), (.58, (.24, .185, .100)), (.75, (.40, .33, .20))]); al = m.ramp(m.noise(1.4, 8, .7), [(.56, 0.), (.76, .7)]); c = m.mix(al, c, (.030, .040, .020)); gr = m.math('MULTIPLY', m.attr('base'), m.ramp(m.noise(3.2, 9, .75), [(.30, 1.), (.62, .55)])); c = m.mix(gr, c, (.016, .034, .014)); c = m.mix(m.math('MULTIPLY', m.attr('crack'), .95), c, (.006, .005, .003)); c = m.mix(1., c, m.ramp(m.ao(.4), [(.3, .15), (.9, 1.)]), 'MULTIPLY'); m.link(c, 'Base Color'); m.link(m.math('ADD', m.math('MULTIPLY', n, .4), .12), 'Roughness'); m.bump(m.math('ADD', n, m.math('MULTIPLY', m.noise(16, 6, .7), .4)), .32, .03); return m.mat
def eye_mat(glow=.8):
    """Object space: pupil looks along +z, radius 1. A sick yellow-green lamp with a slot pupil, like an octopus."""
    m = Mat('te_eye', rough=.08, Coat_Weight=1., Coat_Roughness=.02); c = m.node('TexCoord'); s = m.node('SeparateXYZ'); m.l.new(c.outputs['Object'], s.inputs[0]); x, y = s.outputs[0], s.outputs[1]; r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', x, x), m.math('MULTIPLY', y, y)))
    sl = m.math('SQRT', m.math('ADD', m.math('POWER', m.math('MULTIPLY', x, 2.3), 2.), m.math('POWER', m.math('MULTIPLY', m.math('ADD', y, m.math('MULTIPLY', m.math('MULTIPLY', x, x), .5)), 7.), 2.))); pup = m.ramp(sl, [(.80, 0.), (.98, 1.)])
    at = m.node('Math', operation='ARCTAN2'); m.l.new(y, at.inputs[0]); m.l.new(x, at.inputs[1]); cv = m.node('CombineXYZ'); m.l.new(m.math('MULTIPLY', at.outputs[0], 5.), cv.inputs[0]); m.l.new(m.math('MULTIPLY', r, 2.), cv.inputs[1]); fib = m.noise(2.4, 5, .6, vec=cv.outputs[0])
    iris = m.ramp(r, [(.18, (.80, .80, .22)), (.40, (.42, .56, .12)), (.56, (.07, .16, .04)), (.66, (.008, .02, .012))]); iris = m.mix(1., iris, m.ramp(fib, [(.3, .25), (.7, 1.)]), 'MULTIPLY'); vein = m.ramp(m.noise(3.4, 9, .75, 1.6), [(.44, 0.), (.5, 1.), (.56, 0.)]); scl = m.mix(m.math('MULTIPLY', vein, .6), (.13, .125, .06), (.09, .02, .015)); k = m.ramp(r, [(.64, 0.), (.70, 1.)]); col = m.mix(k, iris, scl); col = m.mix(pup, (0., 0., 0.), col); m.link(col, 'Base Color')
    m.link(col, 'Emission Color'); m.link(m.mix(k, (glow,) * 3, (.05,) * 3), 'Emission Strength'); m.mat['glow'] = 1; return m.mat

# ------------------------------------------------------------------ build
def make_flippers():
    if FL: return
    # flippers: one lifted over the shell, one reaching into the sea. Each digit is a rope.
    FL.append(flipper([(-3.4, -.8, 2.9), (-5.5, -2.2, 4.3), (-6.9, -2.7, 6.8), (-7.3, -2.6, 9.0)], (.12, -.10, 1), (-1.0, .10, .05), (.15, -1, .10), 9.6, .60, 300, 9, [.55, .35, .2, .05, -.05, -.15, -.2, -.3, -.3], [5.5, 6.5, 5.5, -5, 6, -6, -5, -6, -5]))
    FL.append(flipper([(3.4, -.8, 2.8), (6.0, -2.6, 4.5), (8.0, -4.4, 4.1), (9.0, -5.7, 2.7)], (.25, -.72, -.62), (1., .35, -.22), (.25, .45, -1), 9.0, .58, 320, 9, [.4, .3, .2, .1, 0, -.1, -.2, -.3, -.3], [5, 6, -5, 6, -6, 5, -6, -5, 6]))
    FL.append(flipper([(-3.2, 8.6, 3.2), (-5.4, 10.6, 2.6), (-6.6, 11.8, 1.8)], (-.6, .8, -.1), (.3, 1, 0), (.1, .1, 1), 4.8, .5, 340, 6, None, [5, -5, 5, 6, -5, 5])); FL.append(flipper([(3.2, 8.6, 3.2), (5.4, 10.6, 2.6), (6.6, 11.8, 1.8)], (.6, .8, -.1), (-.3, 1, 0), (.1, .1, -1), 4.8, .5, 350, 6, None, [5, -5, 5, 6, -5, 5]))
def build(draft=False, only=None):
    """only: names of parts to make again on top of a loaded model, e.g. {'te_head', 'te_beak'}."""
    want = lambda n: only is None or n in only
    global EYES
    g = np.random.default_rng(3); EYES = eyes_layout(); q = .5 if draft else 1.; skin, ten = skin_mat(), skin_mat('te_tent', tent=True); sm = shell_mat(); horn = horn_mat()
    make_flippers()
    # the face: tentacles rooted behind the jaw hinge and under the chin, parting round the beak
    face = []
    def ft(p, d, L, r, ax, bend, curl, seed, sag=0., wob=.45): t = Tent(from_head(p), hd(d), L, r, hd(ax), bend, curl, sag=sag, seed=seed, wob=wob); face.append(t); ROOTS.append(t)
    for s in (1, -1):
        k = 400 if s > 0 else 500; f = 1. if s > 0 else -1.
        ft((s * 1.05, -.35, -.62), (s * .75, -.75, -.25), 6.6 if s > 0 else 5.6, .46, (0, .25, 1), f * -1.1, f * 7, k + 1, .5)            # the great whiskers, sweeping forward and round
        ft((s * 1.20, .20, -.50), (s * 1., -.35, .12), 6.2 if s < 0 else 5.0, .42, (0, 1, .1), f * -.9, f * -6.5, k + 2)               # lifting sideways
        ft((s * .95, -.55, -1.05), (s * .5, -.7, -.7), 5.8, .40, (.2, .3, 1), f * .7, f * 6, k + 3, .8)
        ft((s * .70, -.75, -1.38), (s * .32, -.55, -.9), 5.4 + s * .5, .38, (0, 1, .4), f * .5, f * -6, k + 4, .7)
        ft((s * .36, -1.02, -1.62), (s * .12, -.45, -1), 5.0 - s * .6, .34, (1, .3, .2), f * .5, f * 6, k + 5, .4)
        ft((s * 1.05, .25, -1.05), (s * .8, -.2, -.8), 6.2, .44, (.1, 1, .3), f * .6, f * 5.5, k + 6, .4); ft((s * .70, .1, -1.45), (s * .4, -.35, -1), 6.6, .42, (.3, 1, .1), f * -.5, f * 6, k + 7, .3); ft((s * .25, -.45, -1.70), (s * .1, -.5, -1), 5.6, .36, (1, .2, 0), .3, 6, k + 8, .2)
        ft((s * 1.10, .75, -.35), (s * 1., .1, -.4), 5.2, .40, (0, .7, .7), f * .7, f * 5, k + 9, .4)
        for j in range(9): a = g.uniform(.1, 1.9); x, y, z = s * (1.15 - .5 * max(0, a - .8)), g.uniform(-.75, .5), -.42 - a * .55; ft((x, y, z), (s * g.uniform(.3, 1), g.uniform(-.8, -.1), g.uniform(-1, .1)), g.uniform(1.8, 3.6), g.uniform(.13, .22), g.normal(0, 1, 3), g.uniform(-.6, .8), g.uniform(4, 8) * g.choice([-1, 1]), k + 20 + j, .3, .7)
    if want('te_face'): tent_mesh(face, 'te_face', ten, 40, gap=.10)
    if want('te_ropes'): tent_mesh([t for f in FL[:2] for t in f['T']], 'te_ropes', ten, 44, gap=.42); tent_mesh([t for f in FL[2:] for t in f['T']], 'te_ropes_back', ten, 44, gap=.42)
    # a skirt of tentacles under the shell rim, and a tail of three
    rim = []
    for a in list(np.linspace(-2.75, -.4, 15)) + [1.2, 1.57, 1.95, .1, 2.95, 3.4, -.2]:
        if -1.95 < a < -1.2: continue
        a += g.normal(0, .05); p = from_shell([5.0 * math.cos(a) * W(6 * math.sin(a)) / 5.5, 6.0 * math.sin(a), -.65]); o = np.array([math.cos(a), math.sin(a), 0]); big = a > 1; rim.append(Tent(p, o * (.7 if not big else 1.) + np.array([0, 0, -.7 if not big else -.1]), g.uniform(3.2, 5.4) + 3.4 * big, g.uniform(.24, .4) + .16 * big, np.cross(o, [0, 0, 1]) * (1) + g.normal(0, .3, 3), g.uniform(.2, .9), g.uniform(4, 7), sag=.3, seed=600 + len(rim)))
    side = lambda t: (np.abs(t.C[:, 0]) > 6.4).any() and t.C[0, 1] > -1  # these came out beside the flippers as loose strips
    if want('te_skirt'): tent_mesh([t for t in rim if not side(t)], 'te_skirt', ten, 32, gap=.05); tent_mesh([t for t in rim if side(t)], 'te_skirt_side', ten, 32, gap=.05)
    if want('te_body'): sculpt(body_f, (-15, -13, -3.0), (17.5, 17, 17.5), int(680 * q), 'te_body', skin, dict(scale=scale_attr), 10)
    if want('te_shell'): sculpt(shell_f, (-7.8, -4.9, -.6), (7.8, 14.6, 13.4), int(500 * q), 'te_shell', sm, dict(seam=lambda P: (1 - smooth(.12, .54, scutes(to_shell(P))[0])) * smooth(-.1, .5, to_shell(P)[:, 2]), ring=lambda P: .5 + .5 * np.sin(np.sqrt(scutes(to_shell(P))[0] + .05) * 24 + 1.6 * noise(to_shell(P), 1.3, 12)), plate=lambda P: smooth(.35, 2.4, scutes(to_shell(P))[0]), crackglow=lambda P: (1 - smooth(.0, .07, scutes(to_shell(P))[0])) * smooth(0, .6, to_shell(P)[:, 2])))
    lo, hi = HC - 4.6, HC + 4.6; 
    if want('te_head'): sculpt(head_f, lo, hi, int(500 * q), 'te_head', skin, dict(scale=lambda P: head_scale(to_head(P))))
    if want('te_beak'): sculpt(beak_f, HC - 5.2, HC + 3.2, int(480 * q), 'te_beak', horn, dict(base=lambda P: np.maximum(smooth(-2.12, -1.25, to_head(P)[:, 1] + .22 * noise(to_head(P), 2.6, 125)) * smooth(-1.05, -.45, to_head(P)[:, 2]), smooth(-1.45, -.9, to_head(P)[:, 1] + .3 * noise(to_head(P), 2.6, 126))), crack=lambda P: 1 - smooth(0, .07, horn_crack(to_head(P)))))
    if want('te_ruins'): ruins(ruin_mat())
    if only is not None and 'te_head' not in only: return
    em, em2 = eye_mat(), eye_mat(1.9)
    for i, (c, f, up, r) in enumerate(EYES): o = ball(1., em2 if r > .3 else em, seg=48); o.name = f'te_eye{i}'; w = hd(norm(f + g.normal(0, .06, 3))); z = Vector(w); x = Vector(np.cross(hd(up), w)).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); o.matrix_world = Matrix.Translation(from_head(c)) @ M @ Matrix.Scale(r * HS, 4)
    # leatherback throat: a tunnel of barbs with a cold light far down
    pm = Mat('te_gum', (.16, .07, .055), .25, Coat_Weight=.7, Subsurface_Weight=.2); pm.link(pm.mix(pm.ramp(pm.noise(4, 8, .7), [(.35, 0.), (.65, 1.)]), (.07, .018, .014), (.34, .17, .10)), 'Base Color'); barbs = []
    for j in range(2, 8):
        for i in range(11): a = 2 * math.pi * (i + .5 * (j % 2)) / 11 + g.normal(0, .07); y = -1.75 + j * .24; w = .50 - .025 * j; z0 = -.80; p = np.array([math.cos(a) * w, y, z0 + math.sin(a) * w * .95]); inw = np.array([-math.cos(a), .75, -math.sin(a)]); barbs.append(Tent(from_head(p + .19 * np.array([math.cos(a), 0, math.sin(a)])), hd(inw), g.uniform(.34, .58), .072, hd([math.sin(a), 0, math.cos(a)]), .5, 0, tip=.004, wob=.05, n=10, seed=j * 13 + i))
    tent_mesh(barbs, 'te_barbs', pm.mat, 10, False); o = ball(.55, glowing((1., .13, .04), .10, 'te_throat')); place(o, from_head((0, .42, -.85))); o.name = 'te_throatglow'
    bpy.context.view_layer.update(); print('model', len([o for o in bpy.data.objects if o.name.startswith('te_')]))
def model(): return [o for o in bpy.data.objects if o.name.startswith('te_')]
def get(draft, cache):
    c = CACHE.replace('.blend', '_d.blend') if draft else CACHE
    redo = next((set('te_' + p for p in x[7:].split(',')) for x in sys.argv if x.startswith('--redo=')), None)
    if (cache or redo) and os.path.exists(c):
        bpy.ops.wm.open_mainfile(filepath=c)
        if not redo: return
        kill = tuple(redo) + (('te_eye', 'te_barbs', 'te_throat') if 'te_head' in redo else ())
        for o in [o for o in bpy.data.objects if o.name.startswith(kill)]: bpy.data.objects.remove(o)
        bpy.data.orphans_purge(); sys.argv = [x for x in sys.argv if not x.startswith('--redo=')]; build(draft, redo)
    else: reset(); build(draft)
    bpy.ops.wm.save_as_mainfile(filepath=c, compress=False)

def studio(view, draft):
    clear_cameras_lights(); t = (.9, 1.5, 6.9); cam = {'front': (0, -58, 9), 'side': (60, -10, 10), 'back': (18, 58, 18)}[view]; sky('studio_small_09', .26, seen=(.022, .027, .030)); c = np.array(cam); d = norm(np.array(t) - c); s = np.cross(d, [0, 0, 1]); sc = 34
    light('AREA', c + s * -18 + np.array([0, 0, 17]), 36000, (1, .96, .9), 9, t); light('AREA', c + s * 20 + np.array([0, 0, 2]), 16000, (.6, .85, 1), 14, t); light('AREA', np.array(t) - (c - t) * .55 + s * 12 + np.array([0, 0, 13]), 26000, (.55, 1, .8), 8, t); light('AREA', np.array(t) - (c - t) * .55 - s * 14 + np.array([0, 0, 8]), 12000, (.7, .85, 1), 8, t)
    camera(cam, (.9, 1.5, 6.9) if view != 'side' else (0, 2, 6.9), dict(front=30, side=38, back=35)[view]); k = .5 if draft else 1; render(f'{OUT}/{view}.png', int(800 * k), int(900 * k), 24 if draft else 72)

# ------------------------------------------------------------------ sea, waterfalls, small human things
def ocean_tile(n=1024, L=34., wind=(.75, .65), V=5.2, amp=1., chop=1.15, seed=2):
    """Storm sea from a Phillips spectrum: (height, dx, dy, foam) on a tile that repeats every L units."""
    g = np.random.default_rng(seed); k = np.fft.fftfreq(n, L / n) * 2 * np.pi; kx, ky = np.meshgrid(k, k, indexing='ij'); K = np.hypot(kx, ky); K[0, 0] = 1; w = norm(wind); ph = np.exp(-1 / (K * V * V / 9.81) ** 2) / K ** 4 * (.12 + np.abs((kx * w[0] + ky * w[1]) / K) ** 2) * np.exp(-(K * .022) ** 2); ph[0, 0] = 0
    h = (g.normal(size=(n, n)) + 1j * g.normal(size=(n, n))) * np.sqrt(ph); H = np.fft.ifft2(h).real; sc = amp / H.std(); f = lambda q: np.fft.ifft2(q).real * sc; H = H * sc; dx, dy = f(-1j * kx / K * h) * chop, f(-1j * ky / K * h) * chop; d = L / n; J = (1 + np.gradient(dx, d, axis=0)) * (1 + np.gradient(dy, d, axis=1)) - np.gradient(dx, d, axis=1) * np.gradient(dy, d, axis=0); return H, dx, dy, J, L
def sample(a, x, y, L):
    from scipy.ndimage import map_coordinates
    n = a.shape[0]; return map_coordinates(a, [(x / L * n).ravel() % n, (y / L * n).ravel() % n], order=1, mode='grid-wrap').reshape(x.shape)
def contact_points(objs, z=0., tol=.22):
    P = []
    for o in objs:
        if o.type != 'MESH' or 'eye' in o.name: continue
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); P.append(v[np.abs(v[:, 2] - z) < tol])
    return np.concatenate(P)
def sea_mat(feather=None):
    m = Mat('sea', (.006, .020, .017), .07, IOR=1.33, Specular_IOR_Level=.5); f = m.attr('foam'); n = m.noise(3.2, 10, .72, .8); n2 = m.noise(.7, 7, .65, 1.); k = m.ramp(m.math('ADD', f, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.5)), [(.42, 0.), (.75, 1.)]); up = m.attr('crest'); c = m.mix(up, (.005, .017, .014), (.026, .070, .056)); c = m.mix(k, c, (.52, .60, .55)); m.link(c, 'Base Color'); m.link(m.math('ADD', m.math('MULTIPLY', k, .55), .07), 'Roughness'); m.bump(m.math('ADD', m.math('ADD', m.noise(5, 6, .6, .6), m.math('MULTIPLY', m.noise(19, 4, .6), .3)), m.math('MULTIPLY', k, .3)), .55, .035)
    if feather:  # in the cartoon: clear out to the game's teal, then a broken line of real foam
        a = m.attr('fade'); w = m.math('ADD', a, m.math('MULTIPLY', m.math('SUBTRACT', m.noise(.55, 6, .6, .5), .5), .5)); t = m.ramp(w, [(.12, 1.), (.62, 0.)]); body = m.ramp(w, [(.10, 0.), (.58, 1.)])
        band = m.ramp(w, [(.05, 0.), (.17, 1.), (.30, 1.), (.50, 0.)]); lace = m.ramp(m.noise(1.5, 9, .72, 1.4), [(.50, 0.), (.60, 1.)]); fo = m.math('MULTIPLY', band, lace)
        c = m.mix(m.math('MULTIPLY', t, .85), c, (.035, .19, .20)); m.link(m.mix(fo, c, (.72, .80, .76)), 'Base Color'); m.link(m.math('MAXIMUM', m.math('ADD', m.math('MULTIPLY', k, .55), .07), m.math('MAXIMUM', m.math('MULTIPLY', t, .4), m.math('MULTIPLY', fo, .7))), 'Roughness'); m.link(m.math('MAXIMUM', body, m.math('MULTIPLY', fo, .92)), 'Alpha')
    return m.mat
def sea(xs, ys, amp, contact, fade=None, seed=2):
    from scipy.spatial import cKDTree
    H, dx, dy, J, L = ocean_tile(amp=amp, seed=seed); X, Y = np.meshgrid(xs, ys, indexing='ij'); h = sample(H, X, Y, L); far = smooth(400, 60, np.hypot(X, Y)); px, py, pz = X + sample(dx, X, Y, L), Y + sample(dy, X, Y, L), h * far; P = np.stack([px, py, pz], -1).reshape(-1, 3); foam = smooth(.62, .1, sample(J, X, Y, L)).ravel() * .62; d = cKDTree(contact).query(P * (1, 1, 0) + (0, 0, 0), distance_upper_bound=4, workers=4)[0]; d = np.minimum(d, 4); foam = np.maximum(foam, .92 * np.exp(-(d / .75) ** 1.3)); foam = np.maximum(foam, .42 * np.exp(-(d / 2.2) ** 2)); P[:, 2] += .16 * np.exp(-(d / .35) ** 2)
    n, k = X.shape; i = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]).ravel(); at = dict(foam=foam, crest=smooth(.2 * amp, 2.6 * amp, P[:, 2]))
    if fade is not None: at['fade'] = fade(P)
    o = mesh(P, np.stack([i, i + k, i + k + 1, i + 1], -1), 'scene_sea', sea_mat(fade is not None), at); return o
def falls(seed=8, dens=1.):
    """Sea water still pouring off the shell rim and the lifted flipper: ribbons, broken into spray on the way down."""
    g = np.random.default_rng(seed); V, F, U, D, off = [], [], [], [], 0
    def strip(p, w, L, out, dirw):
        nonlocal off
        n, m = 26, 7; t = np.linspace(0, 1, n); q = np.linspace(-1, 1, m); wv = noise(np.c_[t * 3, np.full(n, w * 9), np.full(n, p[0])], 1., 5) * .25; P = p + out[None, None] * (np.sqrt(t)[:, None, None] * .55 + .10 * wv[:, None, None]) + dirw[None, None] * (q[None, :, None] * w * (1 + .9 * t[:, None, None])) + np.array([0, 0, -1.])[None, None] * (t ** 1.25 * L)[:, None, None] + out[None, None] * (.12 * (1 - q ** 2))[None, :, None]; V.append(P.reshape(-1, 3)); i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel() + off; F.append(np.stack([i, i + 1, i + m + 1, i + m], -1)); off += n * m; U.append(np.tile(1 - q ** 2, n)); D.append(np.repeat(t, m))
    for _ in range(int(62 * dens)):
        a = g.uniform(-2.9, -.2)
        if abs(a + 1.57) < .36: continue
        x, y = math.cos(a), math.sin(a); p = from_shell([5.72 * x * W(6.6 * y) / 5.5, 6.9 * y, -.35]); o = norm(SR @ np.array([x, y, 0]) * (1, 1, 0)); strip(p, g.uniform(.05, .34), p[2] + .1, o * g.uniform(.6, 1.3), np.cross(o, [0, 0, 1.]))
    make_flippers()
    for f in FL[:1]:
        for t in f['T']:
            for k in range(20, 150, 14): p = t.C[k] - np.array([0, .1, t.R[k] * .8]); strip(p, g.uniform(.03, .10), p[2] * g.uniform(.45, 1), np.array([.1, -.4, 0]), np.array([1., 0, 0]))
    m = Mat('falls', (.62, .74, .68), .45); v = m.node('Mapping'); c = m.node('TexCoord'); v.inputs['Scale'].default_value = (7, 7, .55); m.l.new(c.outputs['Object'], v.inputs[0]); n = m.noise(1., 9, .75, .3, vec=v.outputs[0]); a = m.math('MULTIPLY', m.math('MULTIPLY', m.ramp(n, [(.45, 0.), (.66, 1.)]), m.attr('edge')), m.math('SUBTRACT', .85, m.math('MULTIPLY', m.attr('down'), .5))); m.link(a, 'Alpha'); return mesh(np.concatenate(V), np.concatenate(F), 'scene_falls', m.mat, dict(edge=np.concatenate(U), down=np.concatenate(D)))
def lighthouse(loc, s, mats):
    """On its own rock, about one unit tall at s = 1."""
    from kit import block as box_
    white, dark, lamp, rock = mats; r = sculpt(lambda P: ell(P, (0, 0, -.12), (.75, .5, .36)) - .16 * ridged(P, 1.8, 5, .55, 3) - .02 * noise(P, 14, 5), (-1.2, -1., -.5), (1.2, 1., .6), 150, 'scene_rock', rock); parts = [r, rod((0, 0, .2), (0, 0, 1.0), .105, .066, white), rod((0, 0, .46), (0, 0, .60), .0945, .0895, dark), rod((0, 0, .98), (0, 0, 1.01), .10, .10, dark), rod((0, 0, 1.01), (0, 0, 1.10), .045, .045, lamp), rod((0, 0, 1.10), (0, 0, 1.17), .072, .004, dark), box_((.22, .15, .11), (.22, .02, .25), (0, 0, .2), white, .004), hull([(.10, -.06, .30), (.10, .1, .30), (.34, -.06, .32), (.34, .1, .32), (.12, .02, .37), (.32, .02, .38)], dark, .002)]
    parts += [rod((.052 * math.cos(a), .052 * math.sin(a), 1.0), (.052 * math.cos(a), .052 * math.sin(a), 1.11), .004, mat=dark, seg=6) for a in np.linspace(0, 6.28, 8, endpoint=False)]; [p.__setattr__('name', 'scene_lh') for p in parts]; return join(parts, loc, (0, 0, .4), s, 'scene_lighthouse')
def ship(loc, s, yaw, roll, mats):
    """A coastal steamer, one unit long at s = 1."""
    from kit import block as box_
    hullm, white, dark, lamp = mats; parts = [hull([(-.5, -.05, .10), (-.5, .05, .10), (-.42, -.03, -.05), (-.42, .03, -.05), (.33, -.075, .09), (.33, .075, .09), (.3, -.04, -.06), (.3, .04, -.06), (.54, 0, .17), (.42, 0, -.05), (0, -.08, .08), (0, .08, .08)], hullm, .004), box_((.34, .11, .10), (-.14, 0, .14), mat=white, bevel=.004), box_((.13, .10, .09), (-.03, 0, .235), mat=white, bevel=.004), rod((-.17, 0, .17), (-.20, 0, .38), .032, mat=dark), rod((.22, 0, .08), (.21, 0, .36), .005, mat=dark, seg=6), rod((-.36, 0, .08), (-.37, 0, .30), .005, mat=dark, seg=6)] + [ball(.013, lamp, (x, y, z), seg=8) for x in (-.2, -.13, -.06, .0) for y in (-.057, .057) for z in (.155,)] + [ball(.014, lamp, (.21, 0, .36), seg=8)]
    return join(parts, loc, (roll, -.10, yaw), s, 'scene_ship')

# ------------------------------------------------------------------ depth picture and finishing
@njit(fastmath=True, cache=True)
def _raster(S, T, D):
    h, w = D.shape
    for t in range(len(T)):
        a, b, c = S[T[t, 0]], S[T[t, 1]], S[T[t, 2]]
        if a[2] < .05 or b[2] < .05 or c[2] < .05: continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(w - 1, int(max(a[0], b[0], c[0])) + 1); y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(h - 1, int(max(a[1], b[1], c[1])) + 1); ar = (b[0]-a[0]) * (c[1]-a[1]) - (c[0]-a[0]) * (b[1]-a[1])
        if abs(ar) < 1e-9: continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                X, Y = x + .5, y + .5; u = ((b[0]-X) * (c[1]-Y) - (c[0]-X) * (b[1]-Y)) / ar; v = ((c[0]-X) * (a[1]-Y) - (a[0]-X) * (c[1]-Y)) / ar; q = 1 - u - v
                if u < -.02 or v < -.02 or q < -.02: continue
                z = 1 / (u / a[2] + v / b[2] + q / c[2])
                if z < D[y, x]: D[y, x] = z
def depth_map(w, h):
    """Distance along the view for every pixel, from the meshes themselves (0 = sky). Own rasteriser: no second render, little memory."""
    bpy.context.view_layer.update(); cam = bpy.context.scene.camera; V = np.array(cam.matrix_world.inverted()); f = h / 2 / math.tan(cam.data.angle_y / 2 if cam.data.sensor_fit != 'VERTICAL' else cam.data.angle / 2); D = np.full((h, w), 1e9, np.float32)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith('scene_falls') or o.hide_render: continue
        me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', v); M = V @ np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; z = -v[:, 2]; zz = np.maximum(z, .01); S = np.c_[v[:, 0] / zz * f + w / 2, h / 2 - v[:, 1] / zz * f, z]; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); _raster(S, T.reshape(-1, 3), D)
    return np.where(D > 1e8, 0, D)
def picnoise(w, h, f, seed, sx=1., oct=6, z=0.): y, x = np.mgrid[0:h, 0:w] / h; return fbm(np.c_[x.ravel() * sx, y.ravel(), np.full(w * h, z)], f, oct, .55, seed).reshape(h, w)
def project(p):
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return v.x, 1 - v.y, v.z
def blur(a, s): from scipy.ndimage import gaussian_filter; return gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2))
def scene_mats(): return dict(white=painted('lh', (.62, .60, .54), .2, .7), dark=painted('lhd', (.10, .03, .025), .3, .6), lamp=glowing((1, .62, .25), 40, 'lamp'), hullm=painted('sh', (.03, .032, .035), .5, .6), win=glowing((1, .62, .25), 14, 'win'))
CAM, LAMP = (-.6, -47, 2.0), (-3.75, -26.5, 1.62)
def hide_strays():
    """The rear flippers' ropes and the side skirt show from our angle only as pale strips with no visible root."""
    for n in ('te_ropes_back', 'te_skirt_side'): bpy.data.objects.remove(bpy.data.objects[n])
    bm = bmesh.new(); me = bpy.data.objects['te_body'].data; bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 8.4 and abs(v.co.x) > 4.2], context='VERTS'); bm.to_mesh(me); bm.free()  # and the webs those ropes grew from
def hero_setup():
    clear_cameras_lights(); hide_strays(); m = scene_mats(); rock = Mat('srock', rough=.3, Coat_Weight=.4); rock.link(rock.mix(1., rock.tex('rock_face', 'diff', 1.4), (.35, .40, .36), 'MULTIPLY'), 'Base Color'); rock.bump(rock.noise(9, 9, .7), .8, .03)
    cam = CAM; camera(cam, (.5, 0, 8.7), 34.5)
    ys = np.r_[np.linspace(-46.5, 16, 1250), np.geomspace(16.2, 900, 160)]; xs = np.linspace(-1, 1, 760); xs = np.sign(xs) * (np.abs(xs) * 17 + np.abs(xs) ** 5 * 90); sea(xs, ys, .21, contact_points(model())); falls()
    lighthouse((-3.75, -26.5, .12), 1.42, (m['white'], m['dark'], m['lamp'], rock.mat)); ship((3.5, -28.5, .22), 1.05, 2.7, .20, (m['hullm'], m['white'], m['dark'], m['win']))
    sky('kloofendal_overcast_puresky', .16, rot=2.2, tint=(.62, 1., .84)); dry = bpy.data.collections.new('dry'); [dry.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and o.name != 'scene_sea']; flesh = bpy.data.collections.new('flesh'); [flesh.objects.link(o) for o in dry.objects if o.name != 'te_shell']  # the front fill would flatten the scutes
    for q in ((12, 34, 30), 42000, (.70, 1., .80), 16, (0, 2, 7)), ((-34, 14, 20), 20000, (.55, .95, .85), 14, (0, 0, 7)), ((20, -36, 26), 13000, (.66, .9, .84), 14, (0, -2, 6)): light('AREA', *q).light_linking.receiver_collection = dry if q[0][1] > 0 else flesh
    crust = bpy.data.collections.new('crust'); [crust.objects.link(o) for o in bpy.data.objects if o.name == 'te_shell']
    light('AREA', (-19, -21, 23), 12000, (.74, 1., .86), 4, (0, 0, 7)).light_linking.receiver_collection = crust  # rakes across the scutes
    q = light('AREA', (2, -18, 42), 26000, (.74, 1., .90), 40, (0, -14, 0)); wet = bpy.data.collections.new('wet'); wet.objects.link(bpy.data.objects['scene_sea']); q.light_linking.receiver_collection = wet; q.visible_glossy = False; q = light('AREA', (6, 60, 26), 5500, (.70, 1., .80), 24, (0, -10, 0)); q.light_linking.receiver_collection = wet
    lamp = light('SPOT', LAMP, 15000, (1, .80, .58), .12, tuple(from_head((-.1, -1.7, -.4))), 15); lit_ = bpy.data.collections.new('lamplit'); [lit_.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('te_barbs', 'te_throatglow')]; lamp.light_linking.receiver_collection = lit_  # the barbs stay in the throat's own red light; light('POINT', tuple(from_head((0, -.45, -.95))), 9, (1., .24, .12), .3); return cam
def hero(draft):
    from PIL import Image
    k = .5 if draft else 1; w, h = int(1200 * k), int(1500 * k); hero_setup(); raw = f'{OUT}/work/hero_raw.png'; render(raw, w, h, 24 if draft else 60); herodepth(w, h)
def herodepth(w, h):
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; D = depth_map(w, h); np.savez(f'{OUT}/work/hero_d.npz', D=D, lamp=project(LAMP), beak=project(from_head((0, -2, 0))), sun=project((3, 30, 19)), cam=np.array(CAM)); hero_finish(w, h)
def hero_finish(w, h):
    """Weather: fog by distance and height, the pale break in the cloud, lamp beam, rain, glow, grade."""
    from PIL import Image
    a = np.asarray(Image.open(f'{OUT}/work/hero_raw.png').convert('RGB')).astype(np.float32) / 255; a = a ** 2.2; z = np.load(f'{OUT}/work/hero_d.npz'); D = z['D']; k = h / 1500; y, x = np.mgrid[0:h, 0:w]; yy, xx = y / h, x / w; sky_ = D < .5; D = np.where(sky_, 2000, D)
    n1, n2 = picnoise(w, h, 2.2, 1, .6), picnoise(w, h, 5.5, 7, .55); sx, sy = .56, .26; r = np.hypot((xx - sx) * .8, (yy - sy) * 1.0); lit = np.exp(-(r / .30) ** 2); hor = np.exp(-((yy - .745) / .10) ** 2)
    # cloud deck seen from below, torn open behind the shell
    v = np.maximum(.76 - yy, .03); P = np.c_[((xx - .5) * .8 / v).ravel(), (1 / v).ravel() * .55, np.zeros(w * h)]; wr = np.c_[fbm(P, .8, 4, .5, 31), fbm(P, .8, 4, .5, 32), np.zeros(w * h)]; cl = fbm(P + .55 * wr, .9, 7, .56, 33).reshape(h, w); cl2 = ridged(P + .8 * wr, .6, 5, .5, 35).reshape(h, w); dens = smooth(-.55, .55, cl + .35 * (cl2 - .4)); sk = (.012 + .05 * (1 - dens) + lit * (.10 + .62 * (1 - dens) ** 1.5) + .10 * hor)[..., None] * np.array([.70, 1.0, .82]); raw_ = a.mean(2); raw_ = raw_ / max(raw_[sky_].mean(), 1e-4); sk = sk * np.clip(.35 + .65 * raw_ ** 2.2, .2, 2.2)[..., None]; from scipy.ndimage import minimum_filter; L_ = a.mean(2); mn = minimum_filter(np.where(blur(sky_.astype(np.float32), 1.5 * k) > .97, L_, 1.), (1, int(110 * k))); ok = (mn < 1).astype(np.float32); fall = np.where(sky_, np.maximum(L_ - blur(mn * ok, 6 * k) / np.maximum(blur(ok, 6 * k), 1e-3), 0), 0) * smooth(.02, .2, blur(ok, 6 * k)) * (xx < .30) * smooth(.80, .70, yy) * smooth(.545, .56, yy); sk = sk + (3.2 * fall)[..., None] * np.array([.50, 1., .84]); sa = blur(sky_.astype(np.float32), .9 * k)[..., None];  # the thin falls have no depth, so they are lifted off the plate and laid over the new sky
    a = a * (1 - sa) + sk * sa
    fogc = (.020 + .30 * lit + .085 * hor)[..., None] * np.array([.66, 1.0, .84]); low = smooth(.42, .80, yy); f = 1 - np.exp(-np.maximum(D - 36, 0) * (.011 + .026 * low) * np.clip(1 + 1.6 * n1, .15, 3)); f = np.where(sky_, .55 * low, f); f = np.clip(f + .30 * hor * smooth(30, 48, D) * np.clip(.6 + 1.8 * n2, 0, 1.6), 0, .90); f = blur(f, 1.1 * k)[..., None]; a = a * (1 - f) + fogc * f
    bank = smooth(43, 52, D) * np.exp(-((yy - .50 - .05 * n2) / .07) ** 2) * np.clip(.15 + 2.2 * picnoise(w, h, 3., 17, .4), 0, .7); bank = np.where(sky_, bank * .6, bank * .7)[..., None]; a = a * (1 - bank) + bank * (.05 + .22 * lit[..., None]) * np.array([.7, 1, .86]); lx, ly, _ = z['lamp']; bx, by, _ = z['beak']; asp = w / h; dx, dy = (bx - lx) * asp, by - ly; ln = math.hypot(dx, dy); ux, uy = dx / ln, dy / ln; px, py = (xx - lx) * asp, yy - ly; t = px * ux + py * uy; q = np.abs(-px * uy + py * ux); wid = .004 + .105 * np.maximum(t, 0); beam = np.where(t > 0, np.exp(-(q / wid) ** 2 * 1.6) * np.exp(-t * 1.9) * .008 / wid, 0) * smooth(0, .02, t) * smooth(ln * .95, ln * .5, t) * np.clip(1 + 1.2 * n2, .3, 2); beam2 = np.where(t < 0, np.exp(-(q / (.004 + .10 * -t)) ** 2 * 1.6) * np.exp(t * 7) * .004 / (.004 + .10 * -t), 0); a += (.34 * beam + .20 * beam2)[..., None] * np.array([1, .66, .34]) * smooth(18, 24, D)[..., None] ; a += (.35 * np.exp(-(np.hypot((xx - lx) * asp, yy - ly) / .012) ** 1.2))[..., None] * np.array([1, .7, .4])
    b = np.maximum(a - .45, 0); a = a + .22 * blur(b, 8 * k) + .18 * blur(b, 30 * k) + .10 * blur(a, 60 * k)
    g = np.random.default_rng(1); from scipy.ndimage import map_coordinates, gaussian_filter1d
    for seed, thr, ln_, amp, sh in ((1, .9986, 26, .75, .16), (2, .9968, 11, .5, .20)): rn = (g.random((h, w)) > thr).astype(np.float32); rn = gaussian_filter1d(rn, ln_ * k, axis=0) * ln_ * k * 1.2; rn = map_coordinates(rn, [y, (x + y * sh) % (w - 1)], order=1); a += (amp * rn * (.03 + .4 * np.minimum(a.mean(2), .4)))[..., None] * np.array([.8, 1, .92])
    vg = 1 - .55 * smooth(.35, .85, np.hypot((xx - .5) * .95, yy - .48)); a = a * vg[..., None]; a = a * 1.25; a = np.clip(a, 0, 4); a = a * (1 + a / 6) / (1 + a); a = np.clip(a, 0, 1) ** (1 / 2.2); lum = a.mean(2, keepdims=True); a = a + .05 * (a - lum); a = np.clip((a - .5) * 1.24 + .47, 0, 1); a += g.normal(0, .012, (h, w, 1)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/hero.png'); print('finished hero')

def ring(C):
    """Its own water reaches only a few metres past whatever touches the sea: 1 under it, 0 at the edge."""
    from scipy.spatial import cKDTree
    T = cKDTree(C[::20] * (1, 1, 0))
    def f(P): d = T.query(P * (1, 1, 0), workers=4)[0]; e = lambda x, y, a, b: (np.hypot((P[:, 0] - x) / a, (P[:, 1] - y) / b) - 1) * min(a, b); return 1 - np.clip((np.minimum(np.minimum(d, e(0, 2.5, 6, 7)), e(-8.4, -2.8, 1.5, 1.2)) - .5) / 4.7, 0, 1)
    return f
def versus(draft):
    """In the cartoon game: it surfaces off the beach and brings its own weather and its own water."""
    from PIL import Image
    k = .5 if draft else 1; w, h = int(1200 * k), int(900 * k); X0, S = 13.4, .70
    hide_strays()
    for o in model():  # nothing may show under the clear edge of its water
        if o.name.startswith(('te_face', 'te_ropes', 'te_skirt', 'te_body')): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.30], context='VERTS'); bm.to_mesh(o.data); bm.free()
    def put():
        C = contact_points(model()); fade = ring(C); sea(np.linspace(-26, 30, 1100), np.linspace(-23, 14, 760), .20, C, fade); falls(); bpy.ops.mesh.primitive_plane_add(size=90, location=(0, 0, -1.1)); bpy.context.object.name = 'scene_hold'; bpy.context.object.is_holdout = True
        g = join([o for o in bpy.data.objects if o.name.startswith(('te_', 'scene_')) and o.type == 'MESH'], three(X0, -.02, -.3), (0, 0, -math.pi / 2), S, 'whole'); bpy.context.view_layer.update()
        sky('kloofendal_overcast_puresky', .24, tint=(.85, 1., .95)); light('SUN', three(-27, 40, 24), 2.3, (1, .93, .8), .02); light('AREA', three(34, 24, -14), 26000, (.62, 1., .80), 14, three(14, 5, 0)); light('AREA', three(-14, 15, 14), 2600, (.75, .95, .9), 10, three(10, 3, 0)); light('POINT', tuple(g.matrix_world @ Vector(from_head((0, -.45, -.95)))), 1.6, (1., .24, .12), .25)
    contrast('god', f'{OUT}/work/contrast.png', put, w, h, 24 if draft else 60, False, False); versus_finish(w, h)
def versus_finish(w, h):
    from PIL import Image
    L = lambda n: np.asarray(Image.open(f'{OUT}/work/contrast_{n}.png').convert('RGBA')).astype(np.float32) / 255; bg, re, fg = L('bg'), L('real'), L('fg'); k = h / 900; y, x = np.mgrid[0:h, 0:w]; yy, xx = y / h, x / w; A = re[..., 3:]; c = bg[..., :3]; n = picnoise(w, h, 3.2, 41, .7); n2 = picnoise(w, h, 7., 47, .6)
    # its own storm: a real cloud bank that has torn a hole in the cartoon sky
    P = np.c_[(xx * 4 / 3).ravel(), yy.ravel(), np.zeros(w * h)]; wr = np.c_[fbm(P, 2., 5, .55, 51), fbm(P, 2., 5, .55, 52), np.zeros(w * h)]; Q = P * (1, 1.25, 1) + .05 * wr; puff = lambda R: sum(.52 ** i * np.abs(noise(R, 2.6 * 2.05 ** i, 60 + i)) for i in range(7)).reshape(h, w) * 1.5 - .55; cl = blur(puff(Q), 1.2 * k); li = blur(puff(Q + np.array([-.012, -.022, 0])), 1.2 * k); relief = np.clip((cl - li) * 2.4, -1, 1); r_ = np.hypot((xx - .50) / .47, (yy - .22) / .46); mask = smooth(.04, .42, 1.0 - r_ + .75 * cl + .35 * fbm(P, 1.6, 4, .5, 77).reshape(h, w)) * smooth(.62, .44, yy)
    lum = np.clip(.21 + .15 * relief + .16 * cl + .16 * np.exp(-(np.hypot((xx - .55) * 1.3, yy - .3) / .2) ** 2), .02, .8)[..., None] * np.array([.74, 1., .90]); c = c * (1 - .96 * mask[..., None]) + lum * .96 * mask[..., None]
    sh = np.clip(blur(A[..., 0], 40 * k) * 1.2 * (yy > .45), 0, 1)[..., None] * .55; c = c * (1 - sh * np.array([1, .85, .85]))
    a = re[..., :3]; a = np.clip((a - .02) * 1.08, 0, 1); veil = (np.exp(-((yy - .665 - .02 * n) / .045) ** 2) * np.clip(.25 + 1.3 * n2, 0, .62))[..., None] * A; a = a * (1 - veil) + np.array([.50, .62, .57]) * veil; c = c * (1 - A) + a * A
    b = np.maximum(a * A - .62, 0) * (yy < .72)[..., None]; c = c + .5 * blur(b, 7 * k) + .4 * blur(b, 22 * k); F = fg[..., 3:]; c = c * (1 - F) + fg[..., :3] * F; Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/contrast.png'); print('finished contrast')

if __name__ == '__main__':
    a = sys.argv[1:]; dr = '--draft' in a
    for v in [x for x in a if not x.startswith('--')]:
        if v == 'build': get(dr, False); continue
        if v == 'finish': from PIL import Image; hero_finish(*Image.open(f'{OUT}/work/hero_raw.png').size); continue
        if v == 'finish2': from PIL import Image; versus_finish(*Image.open(f'{OUT}/work/contrast_real.png').size); continue
        get(dr and '--hq' not in a, '--cache' in a or v != a[0])
        if v in ('front', 'side', 'back'): studio(v, dr)
        elif v == 'hero': hero(dr)
        elif v == 'herodepth': hero_setup(); herodepth(*((600, 750) if dr else (1200, 1500)))
        elif v == 'contrast': versus(dr)
