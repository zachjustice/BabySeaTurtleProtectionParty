"""Prototype: the Tide-Regent, a drowned turtle demigod (dark-fantasy boss). python3 turtle_boss.py hero front side back contrast [--draft]
Boss space: metres, feet at z 0, about 10 m to the top of the shell, faces -y. Great arm and anchor are on -x (viewer's left)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
DRAFT = '--draft' in sys.argv; OUT = '/work/out/turtle_boss'; Q = .5 if DRAFT else 1.; rng = np.random.default_rng(7)
R_ = lambda full: int(full * (.5 if DRAFT else .78))   # 1 looks no better at these picture sizes and needs 5 GB

# ------------------------------------------------------------------ small sculpting helpers
def loc(P, c, rot): return (P - np.array(c, float)) @ np.array(Euler(rot).to_matrix())
def unloc(p, c, rot): return np.array(c, float) + np.array(Euler(rot).to_matrix()) @ np.array(p, float)
def poly2(x, z, pts):
    """Signed distance to a 2D polygon."""
    pts = np.array(pts, float); d = np.full(len(x), 1e9); s = np.ones(len(x)); n = len(pts)
    for i in range(n):
        ax, az = pts[i]; bx, bz = pts[i-1]; ex, ez = bx - ax, bz - az; wx, wz = x - ax, z - az; t = np.clip((wx*ex + wz*ez) / (ex*ex + ez*ez), 0, 1); d = np.minimum(d, (wx - ex*t)**2 + (wz - ez*t)**2)
        c1 = z >= az; c2 = z < bz; c3 = ex * wz > ez * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def extr(d2, y, h, r=.03): q = np.stack([d2 + r, np.abs(y) - h + r], 1); return np.minimum(q.max(1), 0) + np.linalg.norm(np.maximum(q, 0), axis=1) - r
def saw(u): return u - np.floor(u)
def scales(P, f, depth, seed=0): a, b, i = cells(P, f, seed); e = smooth(0, .32, b - a); return depth * (e * (1 - .35 * a) + .25 * (i - .5)), e

# ------------------------------------------------------------------ pose
HEAD, HROT, HS = (.25, -3.0, 6.0), (.16, .07, .2), 1.34
SHELL, SROT = (0, 1.05, 6.05), (.6, 0, 0)
GRIP, WROT = (-4.35, -2.35, 4.7), (.05, -.13, .12)
ARM_G = [(-2.0, -.1, 6.5), (-3.3, .0, 5.9), (-4.35, -.15, 4.85), (-4.5, -1.1, 4.55), (-4.25, -1.95, 4.65)]; ARM_GR = [.95, .95, .82, .85, .78, .55]
ARM_S = [(1.9, -.2, 6.4), (2.75, -.1, 5.6), (3.15, -.2, 4.55), (3.2, -1.0, 3.75), (3.05, -1.75, 3.2)]; ARM_SR = [.72, .62, .46, .48, .4, .3]
LEG_L = [(-1.05, .2, 3.4), (-1.55, -.35, 2.5), (-1.75, -.55, 1.75), (-1.75, -.2, .9), (-1.8, -.15, .35)]
LEG_R = [(1.05, .3, 3.4), (1.45, .25, 2.6), (1.6, .15, 1.8), (1.7, .75, .95), (1.75, .85, .35)]; LEG_RR = [1.0, .92, .74, .72, .62, .66]

# ------------------------------------------------------------------ distance functions
def up(P): return np.array(HEAD) + (P - np.array(HEAD)) / HS   # the head is modelled small and enlarged
EYE, GAZE = np.array([.58, -.55, .13]), np.array([.5, -.866, 0.])
def beak_uv(q): return np.arctan2(q[:, 0], -(q[:, 1] + .3)), q[:, 2]      # round the beak, down the beak: the way horn grows
def lids(q, m):
    """Heavy lids: a thick skin over the eyeball with a slanted slit left open. The blind side droops."""
    e = m - EYE; g = e @ GAZE; s = e @ np.array([.866, .5, 0]); u = e[:, 2]; el = np.arctan2(u, np.maximum(g, .01)); t = np.clip(s / .17, -1.3, 1.3); hi = np.where(q[:, 0] > 0, .31, .22) + .22 * t - .5 * t * t; lo = -.62 + .1 * t + .5 * t * t
    return smax(np.linalg.norm(e, axis=1) - .222, -np.maximum(el - hi, lo - el) * .19, .02)
def beak_mask(q): return smooth(-.6, -.85, q[:, 1]) * (1 - smooth(.2, .33, q[:, 2]) * smooth(.22, .36, np.abs(q[:, 0])))
CRACKS = [(-.32, .5, -.12, .05), (-.2, .1, -.42, .03), (.34, .12, -.5, .042), (.75, .0, -.42, .028), (-.95, .12, -.4, .04), (1.15, .2, -.2, .024), (.12, -.55, -.95, .035), (.55, .42, .18, .03), (-.6, -.1, -.45, .024)]   # (angle, from height, to height, width)
def beak_crack(q):
    """Splits that run with the grain, widest at the open end, wandering, with a branch here and there."""
    a, z = beak_uv(q); o = np.zeros(len(q)); w = .1 * noise(q, 2.6, 44) + .045 * noise(q, 9., 45) + .025 * noise(q, 22., 46)
    for i, (a0, z0, z1, wd) in enumerate(CRACKS):
        t = np.clip((z0 - z) / (z0 - z1), 0, 1); wt_ = 1.35 * wd * (t if z1 < -.4 else 1 - t)**.7 * ((z < z0) & (z > z1)); g = np.abs(a - a0 - w * (1 + .3 * i % 1.) - .1 * t * (-1)**i); o = np.maximum(o, 1 - smooth(.45, 1., g / np.maximum(wt_, 1e-4)))
    return o
CHIPS = [(.1, -1.24, -.62, .06), (-.13, -1.1, -.5, .09), (.27, -1.03, -.44, .06), (.47, -.72, -.46, .085), (-.4, -.86, -.42, .1), (-.55, -.62, -.47, .06), (.62, -.42, -.54, .055), (.02, -1.2, -1.02, .06), (-.09, -1.3, -.72, .05)]
def head_f(P, fine=True):   # v7
    P = up(P); q = loc(P, HEAD, HROT); m = mirror(q)
    d = union([ell(m, (0, .42, .12), (.86, .95, .6)), ell(m, (0, -.3, .0), (.56, .62, .48)), ell(m, (.56, .32, -.22), (.38, .6, .4))], .22)
    d = smin(d, cap(m, (0, -.5, .16), (0, -1.12, -.08), .38, .17), .16); d = smin(d, limb(m, [(0, -.95, .12), (0, -1.24, -.1), (0, -1.32, -.45), (0, -1.22, -.98)], [.27, .27, .2, .015], 12)[0], .12)  # short face, great hooked beak
    d = smin(d, cap(m, (0, -.55, .5), (0, -1.2, .06), .07, .06), .12)                              # ridge down the beak
    d = smin(d, limb(m, [(.06, -1.16, -.34), (.3, -.94, -.27), (.52, -.55, -.38), (.72, -.05, -.42)], [.16, .17, .16, .14], 10)[0], .14)   # cutting edge, arched like a frown
    d = smax(d, -limb(m, [(0, -.98, -.62), (.3, -.9, -.52), (.55, -.5, -.6), (.8, .0, -.58)], [.09, .085, .06, .03], 10)[0], .04); d = smax(d, -ell(m, (0, -.55, -.52), (.4, .42, .1)), .05)
    d = smax(d, -sph(m, (.6, -.56, .14), .22), .06); d = smin(d, limb(m, [(.16, -.9, .22), (.46, -.74, .34), (.8, -.42, .4), (.95, -.02, .42)], [.1, .14, .17, .14], 10)[0], .08); d = smin(d, limb(m, [(.36, -.86, .02), (.6, -.72, -.08), (.84, -.4, .02)], [.05, .075, .06], 8)[0], .05); d = smax(d, -ell(m, (.1, -1.27, .06), (.035, .08, .05)), .03)
    jaw = union([limb(m, [(0, -.8, -.86), (.26, -.7, -.82), (.48, -.4, -.82), (.6, .05, -.74)], [.14, .14, .16, .2], 10)[0], ell(m, (0, -.5, -.82), (.45, .6, .16))], .12)
    d = smin(d, jaw, .05); d = smax(d, -(cap(q, (-.3, -1.1, .5), (-.95, -.1, -.4), .05, .03)), .05); d = smax(d, -cap(q, (-.12, -.95, .62), (-.6, -.0, .4), .035, .02), .04)
    nk, u = limb(P, [unloc((0, .5, -.15), HEAD, HROT), (.1, -1.35, 6.2), (0, -.3, 6.4), (0, .7, 6.3)], [.68, .8, .95, 1.15]); lat = np.arctan2(P[:, 0], P[:, 2] - 6.2)
    nk = nk - .055 * np.sin(u * 62 + 1.6 * np.sin(lat * 2.) + 3 * noise(P, 1.3, 3)) * smooth(.04, .2, u); d = smin(d, nk, .22)
    d = smin(d, limb(P, [unloc((0, -.2, -.72), HEAD, HROT), (.12, -1.9, 5.25), (0, -.8, 5.4)], [.1, .22, .5])[0], .3)   # dewlap
    if fine:
        beak = beak_mask(q); s1, _ = scales(q * [1, .8, 1], 3.1, .075, 5); s2, _ = scales(P, 7.5, .03, 2); top = smooth(.05, .3, q[:, 2]) * smooth(1.2, .8, q[:, 1]); er = np.linalg.norm(m - EYE, axis=1); near = smooth(.5, .26, er); brow = smooth(-.3, -.5, q[:, 1]) * (1 - beak)
        a, z = beak_uv(q); st = ridged(np.c_[a * 5.5 + .25 * noise(q, 2.5, 33), z * .45, z * 0], 1., 3, .6); ring = saw((z + .3 * np.abs(a) + .2 * noise(q, 1.6, 35) + .05 * noise(q, 7, 36)) * 4.3) * smooth(-.2, .25, noise(q, 2.7, 37))
        d = d - (1 - beak) * (1 - .75 * near) * (top * s1 + (1 - top) * s2) - .02 * fbm(P, 3., 4) * (1 - .6 * beak) - brow * (.024 * ridged(q * [1.2, 1.2, 2.2], 4.4, 4) + .6 * scales(P, 10., .022, 8)[0] + .02 * ridged(q, 1.7, 3)) - near * (1 - beak) * .009 * np.sin(er * 80 + 3 * noise(q, 3.))
        for x_, y_, z_, r_ in CHIPS: d = smax(d, -(sph(q, (x_, y_, z_), r_) + .05 * noise(q, 9., 3)), .012)
        d = d - beak * (.032 * st - .013 * ring - .04 * beak_crack(q)); d = smin(d, lids(q, m), .03)
    return d * HS
def head_scale(P): P = up(P); q = loc(P, HEAD, HROT); top = smooth(.05, .3, q[:, 2]) * smooth(1.2, .8, q[:, 1]); return top * scales(q * [1, .8, 1], 3.1, 1, 5)[1] + (1 - top) * scales(P, 7.5, 1, 2)[1]
def head_beak(P): P = up(P); q = loc(P, HEAD, HROT); return smooth(-.6, -.82, q[:, 1] + .12 * noise(P, 4.)) * beak_mask(q + .05 * np.c_[noise(P, 5., 1), noise(P, 5., 2) * 0, noise(P, 5., 3)])**.3 * smooth(1.6, 1.4, np.linalg.norm(q, axis=1) * .8) * (1 - .7 * smooth(-.6, -.72, q[:, 2]) * smooth(-1.12, -1.0, q[:, 1]))
def h_q(P): return loc(up(P), HEAD, HROT)
def head_ba(P): return beak_uv(h_q(P))[0]
def head_bz(P): return h_q(P)[:, 2]
def head_ck(P): q = h_q(P); return beak_crack(q) * beak_mask(q)
def head_wt(P): q = h_q(P); return smooth(.232, .2, np.linalg.norm(mirror(q) - EYE, axis=1))   # wet rims of the lids
def finger(P, pts, r, claw=.55):
    d = limb(P, pts[:-1], [r, r * 1.05, r * .85], 10)[0]
    for p in pts[1:-1]: d = smin(d, sph(P, p, r * 1.12), .06)
    return d
def arc(r, a0, a1, z, n=5, dz=0): return [(r * math.cos(a), r * math.sin(a), z + dz * i / n) for i, a in enumerate(np.linspace(a0, a1, n))]
GF = [arc(.47, .5, -3.0, z, 5, .1) for z in (-.62, -.22, .18, .58)]; GT = [(.35, .5, .35), (-.2, .62, .5), (-.55, .3, .55), (-.55, -.1, .5)]
HC = np.array([(2.95, -2.15, 2.9)]); SF = [[(2.6, -2.15, 2.95), (2.25, -2.75, 2.75), (2.2, -3.0, 2.25), (2.28, -2.95, 1.75)], [(2.85, -2.3, 2.85), (2.75, -3.05, 2.55), (2.75, -3.3, 2.0), (2.8, -3.2, 1.45)], [(3.15, -2.3, 2.85), (3.3, -3.0, 2.5), (3.4, -3.2, 1.95), (3.4, -3.05, 1.4)], [(3.4, -2.1, 2.9), (3.75, -2.6, 2.6), (3.95, -2.75, 2.1), (3.95, -2.65, 1.6)]]
def limbs_raw(P):
    a, ua = limb(P, ARM_G, ARM_GR); b, ub = limb(P, ARM_S, ARM_SR); c, uc = limb(P, LEG_L, LEG_RR); e, ue = limb(P, LEG_R, LEG_RR)
    a = smin(a, ell(P, (-4.0, .1, 5.35), (.75, .8, .8)), .3); b = smin(b, ell(P, (2.6, -.1, 5.7), (.55, .6, .7)), .25)
    return a, ua, b, ub, c, uc, e, ue
def skin_f(P):
    a, ua, b, ub, c, uc, e, ue = limbs_raw(P); w = loc(P, GRIP, WROT)
    a = smin(a, ell(w, (.15, .5, 0), (.55, .38, .78)), .3)
    for f in GF: a = smin(a, finger(w, f, .2), .07)
    a = smin(a, finger(w, GT, .22), .1); b = smin(b, ell(P, HC[0], (.5, .42, .3), (.5, 0, 0)), .2)
    for f in SF: b = smin(b, finger(P, f, .14), .08)
    fin = extr(poly2(P[:, 1], P[:, 2], [(.0, 5.0), (.75, 4.5), (1.25, 3.4), (1.35, 2.5), (.9, 2.9), (.7, 2.45), (.25, 2.95), (-.2, 2.7), (-.7, 3.1), (-1.4, 3.3), (-.9, 3.9)]), P[:, 0] - 3.2 - .12 * np.sin(P[:, 1] * 5), .09, .07); b = smin(b, fin + .02 * np.cos(P[:, 1] * 17 + P[:, 2] * 5), .18)
    for (d0, pts) in (('c', LEG_L), ('e', LEG_R)):
        x, y, z = pts[-1]; ft = ell(P, (x, y - .35, .22), (.82, 1.05, .36))
        for k, dx in enumerate((-.55, -.2, .2, .55)): ft = smin(ft, cap(P, (x + dx * .8, y - .8, .28), (x + dx * 1.25, y - 1.35, .13), .25, .16), .1)
        if d0 == 'c': c = smin(c, ft, .3)
        else: e = smin(e, ft, .3)
    t = ell(P, (0, 0, 4.4), (1.8, 1.2, 2.1)); tail = limb(P, [(0, 1.2, 3.2), (.2, 2.4, 1.7), (.7, 3.6, .55), (1.6, 4.4, .35)], [.7, .5, .3, .06])[0]; d = union([a, b, c, e, t, tail], .28)
    return d - skin_det(P)[0]   # v4
def near_hands(f):
    """The hands are a small part of the body: only work out f there."""
    def g(P): k = (np.linalg.norm(P - np.array(GRIP), axis=1) < 1.9) | (np.linalg.norm(P - np.array([3.1, -2.7, 2.4]), axis=1) < 2.); o = np.zeros(len(P)); o[k] = f(P[k]) if k.any() else 0; return o
    return g
@near_hands
def hand_mask(P):
    w = loc(P, GRIP, WROT); a = np.minimum.reduce([limb(w, f[:-1], [.2], 8)[0] for f in GF + [GT]] + [ell(w, (.15, .5, 0), (.5, .35, .75))]); b = np.minimum.reduce([limb(P, f[:-1], [.14], 8)[0] for f in SF] + [ell(P, HC[0], (.5, .42, .3), (.5, 0, 0))]); return smooth(.3, .06, np.minimum(a, b))
@near_hands
def creases(P):
    """Folds across the joints of every finger."""
    w = loc(P, GRIP, WROT); o = np.zeros(len(P))
    for Q, F, r in ((w, GF + [GT], .2), (P, SF, .14)):
        for fi, f in enumerate(F):
            f = np.array(f)
            for k in range(1, len(f) - 1):
                t = f[k+1] - f[k-1]; t /= np.linalg.norm(t); e = Q - f[k]; s = e @ t + .06 * noise(Q, 3.5, 5 + fi * 3 + k) + .02 * noise(Q, 11., 5); v = .35 + .65 * abs(math.sin(fi * 2.3 + k * 4.1 + r * 9)); v *= .5 if r > .15 else 1; n = np.exp(-(np.linalg.norm(e, axis=1) / (r * 1.75))**6); o = np.maximum(o, v * n * smooth(-.35, .15, noise(Q, 4.5, fi + k)) * sum(a * np.exp(-((s - c * r) / .024)**2) for c, a in ((-.55 - .2 * v, .5), (0, 1.), (.4 + .3 * v, .45))))
    return o
def skin_det(P):
    """Hide: scutes, scales and grit in a 3:1 range of sizes, calm on the hands, folded at the joints. Returns (height, 1 on a scale and 0 between, hand)."""
    h = hand_mask(P); W = P + .09 * np.stack([noise(P, 1.9, k) for k in (61, 62, 63)], 1); n = noise(P, .85, 9) + .35 * noise(P, 2.3, 10); a = smooth(.06, .16, n - .22 * h); c = smooth(-.08, -.18, n + .06 * h); b = 1 - a - c
    sz = [scales(W * [1, 1, .8], 2.5, .05, 1), scales(W * [1, 1, .85], 4.6, .03, 4), scales(W, 8., .014, 6)]; e = a * sz[0][1] + b * sz[1][1] + c * sz[2][1]; cr = creases(P)
    return (a * sz[0][0] + b * sz[1][0] + c * sz[2][0]) * (1 - .55 * h) * (1 - .5 * cr) + .05 * fbm(P, 1.1, 4) + .012 * ridged(P, 3.1, 3) - .03 * cr - .016 * np.sin(P[:, 2] * 16 + 4 * noise(P, 1.2)) * c * (1 - h), np.minimum(e, 1 - .85 * cr), h
def skin_scale(P): return skin_det(P)[1]   # v4
def skin_hand(P): return hand_mask(P)

SEEDS = [(0, z, 1.) for z in (-2.9, -1.6, -.1, 1.45, 2.8)] + [(s * x, z, .85) for s in (-1, 1) for x, z in ((1.45, -2.2), (1.75, -.85), (1.75, .7), (1.4, 2.15))] + [(3.05 * math.sin(a), 3.75 * math.cos(a), .55) for a in np.linspace(0, 2 * math.pi, 27)[:-1]]
@njit(parallel=True, cache=True)
def _seeds(x, z, S):
    o = np.empty((len(x), 4), np.float32)
    for i in prange(len(x)):
        a = b = 1e9; k = 0
        for j in range(len(S)):
            d = math.sqrt((x[i] - S[j, 0])**2 + (z[i] - S[j, 1])**2) - S[j, 2] * .45
            if d < a: b = a; a = d; k = j
            elif d < b: b = d
        o[i, 0] = a; o[i, 1] = b; o[i, 2] = k
    return o
def shell_seam(P):
    n = noise(P, .55, 21) + .16 * noise(P, 2.1, 22) + .04 * noise(P, 7, 23); return (1 - smooth(.018, .046, np.abs(n))) * smooth(-.15, .05, noise(P, .33, 40) + .1)
MERL = [(a, h, w) for a, h, w in ((-1.62, .55, .34), (-1.27, .8, .4), (-.9, 1.0, .42), (-.47, .95, .42), (-.02, 1.25, .46), (.45, 1.1, .42), (.88, .5, .42), (1.26, .9, .4), (1.62, .55, .34))]
def shell_parts(P):
    q = loc(P, SHELL, SROT); r = _seeds(q[:, 0].astype(np.float64), q[:, 2].astype(np.float64), np.array(SEEDS)); return q, r[:, 0], r[:, 1], r[:, 2]
def shell_f(P):
    q, a, b, k = shell_parts(P); rr = np.sqrt((q[:, 0] / 3.05)**2 + (q[:, 2] / 3.7)**2); out = ell(q, (0, -.1, 0), (3.15, 2.45, 3.8)); e = smooth(0, .22, b - a); pk = np.clip(1 - (a + .45) / 1.05, 0, 1)
    big = (k < 13); ring = .011 * np.sin((b - a) * 34 + 2 * noise(P, 1.2)) * big; disp = e * .17 + np.where(big, .85 * pk**1.9, .2 * pk) + ring + .025 * ridged(P, 2.2, 4) + .05 * fbm(P, .9, 4) + .05 * shell_seam(P)
    d = out - disp * smooth(-.5, .1, q[:, 1]); d = smax(d, -(ell(q, (0, -.35, 0), (2.76, 2.1, 3.4))), .12); d = smax(d, -(q[:, 1] + .32 + .1 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 13)), .12)
    for i, (an, h, w) in enumerate(MERL):   # battlements grown out of the marginal scutes
        c = np.array([3.0 * math.sin(an), .05, 3.65 * math.cos(an)]); dr = np.array([math.sin(an), 0, math.cos(an) * 1.0]); m = loc(P, unloc(c, SHELL, SROT), SROT) @ np.array(Euler((-.12, an, 0)).to_matrix()); t = np.clip(m[:, 2] / h, 0, 1); brk = .12 * noise(P, 2.2, i) + .05 * noise(P, 7., i)
        bx = np.abs(m) - np.stack([w * (1 - .3 * t), .3 * (1 - .4 * t), np.full(len(P), h)], 1); bd = np.linalg.norm(np.maximum(bx + .08, 0), axis=1) + np.minimum((bx + .08).max(1), 0) - .08; bd = smax(bd, m[:, 2] + .5 * m[:, 0] * (1 if i % 2 else -1) - h + .12 + brk, .05); bd = np.maximum(bd, -m[:, 2] - .6); d = smin(d, bd - .012 * np.sin(m[:, 2] * 22) - .015 * ridged(P, 3., 3), .16)
    return d
def shell_groove(P): q, a, b, k = shell_parts(P); return smooth(0, .2, b - a)

def cuirass_raw(P): return smin(ell(P, (0, -.2, 5.15), (1.95, 1.45, 1.85)), ell(P, (0, -.35, 5.75), (2.05, 1.25, 1.0)), .4)
def rag(P, f=2.2, amp=.12): return amp * noise(P, f, 77) + amp * .5 * noise(P, f * 2.7, 78)
def shellplate(d, off, th): return np.maximum(d - off, off - th - d)
def armour_f(P):
    x, y, z = P.T; ax = np.abs(x); o = []; n = rag(P)
    # breastplate: a plastron. Scute seams, a keel, fluting, and a wound
    d = cuirass_raw(P); mid = np.exp(-(ax / .16)**2); cross = np.min([np.abs(z - c - .22 * ax**1.4 * s) for c, s in ((4.35, 1), (5.05, .6), (5.75, -.6))], 0); sm = smooth(.015, .06, cross) * smooth(.01, .05, ax); flute = .035 * np.abs(np.sin(np.arctan2(x, z - 3.0) * 26)) * smooth(.35, .55, ax)
    off = .1 + .09 * sm + .1 * mid * smooth(.03, .1, ax) + flute; c = shellplate(d, off, .16); c = np.maximum(c, np.maximum(np.maximum(3.95 + .35 * np.exp(-(ax / .5)**2) * -1 - z, z - 6.35 + .3 * np.exp(-(ax / .9)**2) * 1.6), y - .5) + n * .5); hole = sph(P * [1, .6, 1], (.95, -.95, 5.45), .42) + .3 * noise(P, 3.1, 5) + .1 * noise(P, 8, 6); c = smax(c, -hole, .03); o.append(c)
    # fauld lames
    f = ell(P, (0, 0, 3.2), (1.85, 1.45, 1.9)); u = (4.15 - z) / .36; st = .1 + .16 * saw(u) + .06 * np.floor(u).clip(0, 5) ; f = np.maximum(shellplate(f, st + .02 * np.abs(np.sin(np.arctan2(x, -y) * 16)), .13), np.maximum(z - 4.15, 2.6 + .5 * np.exp(-(ax / .45)**2) + .0 * ax - z) + n); o.append(f * .8)
    # great pauldron: a scallop, ribbed from the neck outward, with lames below
    q = loc(P, (-2.5, -.35, 6.55), (0, -.55, 0)); pd = ell(q, (0, 0, 0), (1.5, 1.4, 1.05)); an = np.arctan2(q[:, 1], -(q[:, 0] - 1.2)); rib = np.abs(np.sin(an * 11)); rd = np.hypot(q[:, 0] - 1.2, q[:, 1]); p = np.maximum(shellplate(pd, .12 + .13 * rib * smooth(.3, 1.2, rd) + .025 * np.sin(rd * 24), .2), -q[:, 2] - .08 - .12 * rib + n); o.append(p)
    a, ua, b, ub, cL, uc, e, ue = limbs_raw(P)
    lam = lambda d, u, n0, th, base, stp: shellplate(d, base + stp * saw(u * n0), th)
    o.append(np.maximum(lam(a, ua, 13, .11, .12, .13), np.maximum(.2 - ua, ua - .47) * 5 + n)); fa = smooth(.62, .7, ua) * .1; ridge = np.abs(np.sin(ua * 40)); o.append(np.maximum(shellplate(a, .13 + fa * .3 + .05 * ridge, .15), np.maximum(.56 - ua, ua - .9) * 4 + n))
    ek = unloc((0, 0, 0), (-4.7, .45, 4.75), (0, 0, 0)); o.append(smin(ell(P, ek, (.62, .5, .62)), cap(P, ek, ek + [-.6, .75, .35], .24, .03), .2))
    for t, s in ((.66, -1), (.76, -1), (.86, -1)): k = int(t * 24); c0 = spline(ARM_G, 24)[k]; o.append(cap(P, c0 + [-.6, 0, .3], c0 + [-1.15, .1, .72], .2, .02))
    # small pauldron, broken
    q2 = loc(P, (2.2, -.3, 6.5), (0, .5, 0)); an2 = np.arctan2(q2[:, 1], q2[:, 0] + 1); p2 = np.maximum(shellplate(ell(q2, (0, 0, 0), (1.05, 1.1, .8)), .1 + .07 * np.abs(np.sin(an2 * 13)), .15), -q2[:, 2] - .05 + n * 2.6); o.append(p2); o.append(np.maximum(lam(b, ub, 12, .09, .08, .1), np.maximum(.22 - ub, ub - .4) * 5 + n * 1.5)); o.append(np.maximum(shellplate(b, .09 + .03 * np.abs(np.sin(ub * 60)), .1), np.maximum(.6 - ub, ub - .82) * 4 + n))
    # greaves, pointed knees
    for d, u, pts in ((cL, uc, LEG_L), (e, ue, LEG_R)):
        g = np.arctan2(x - pts[3][0], -(y - pts[3][1])); o.append(np.maximum(shellplate(d, .1 + .06 * np.exp(-(g / .12)**2) + .03 * np.abs(np.sin(u * 45)), .13), np.maximum(.56 - u, u - .93) * 3.5 + n)); kx, ky, kz = pts[2]; k = np.maximum(ell(P, (kx, ky - .35, kz + .1), (.78, .68, .8)), ky - .3 - y * -1 * -1 - .0 - .55 * 0); kk = smin(ell(P, (kx, ky - .45, kz + .1), (.68, .55, .72)), cap(P, (kx, ky - .8, kz + .2), (kx, ky - 1.35, kz + .75), .24, .02), .25); o.append(kk)
        o.append(np.maximum(lam(d, u, 14, .11, .1, .11), np.maximum(.2 - u, u - .45) * 5 + n))
    return union(o, .025) - .03 * noise(P, 1.4, 31) - .012 * fbm(P, 5., 3) - .03 * np.minimum(0, noise(P, 3.3, 51) + .35)
def crown_f(P):
    P = up(P); q = loc(P, HEAD, HROT); c = loc(q, (0, .3, .5), (-.16, .05, 0)); r = np.hypot(c[:, 0] / .82, c[:, 1] / .92); an = np.arctan2(c[:, 0], -c[:, 1]); band = np.maximum(np.maximum(np.abs(r - 1) * .8 - .07, np.abs(c[:, 2] - .02 * np.sin(an * 8)) - .17), -1) - .04 * smooth(.09, .14, np.abs(c[:, 2])); o = [band]
    for a0, h, w, bk in ((0, 1.25, .19, 0), (.52, .9, .16, 0), (1.05, 1.15, .17, 0), (1.62, .95, .15, 0), (2.3, 1.1, .15, 0), (3.1, 1.2, .16, 0), (-.52, 1.4, .16, 0), (-1.08, .42, .17, 1), (-1.65, .3, .16, 1), (-2.4, .8, .15, 0)):
        b0 = np.array([.82 * math.sin(a0), -.92 * math.cos(a0), .08]); out = np.array([math.sin(a0) * .32, -math.cos(a0) * .2, 1.]); t = loc(c, b0, (0, 0, a0 if True else 0)); s = np.clip(c[:, 2] / h, 0, 1); ctr = b0 + np.stack([out[0] * s * h * (1 - .25 * s), out[1] * s * h * (1 - .25 * s), s * h], 1); e = c - ctr; tx, ty = math.cos(a0), math.sin(a0); la = e[:, 0] * tx + e[:, 1] * ty; ra = e[:, 0] * -ty + e[:, 1] * tx; ww = w * (.75 + .5 * np.sin(np.clip(s, 0, 1) * 3.1) ** 2 * (s > .45)) * (1 - s**3) + .012; dd = np.abs(la) + np.abs(ra) * 1.7 - ww; dd = np.maximum(dd * .7, np.maximum(-c[:, 2], c[:, 2] - h + (.15 * noise(P, 6.) + .5 * la if bk else 0))); o.append(dd)
    return (union(o, .05) - .015 * fbm(P, 6, 3)) * HS
FL = [(1.35, 4.95), (1.95, 4.55), (2.45, 3.75), (2.75, 2.6), (2.1, 3.15), (1.25, 3.35), (1.62, 3.8), (1.55, 4.2)]
def weapon_f(P):
    q = loc(P, GRIP, WROT); x, y, z = q.T; ax = np.abs(x); m = np.stack([ax, y, z], 1); o = [cap(q, (0, 0, -5.0), (0, 0, 1.5), .22, .22) - .02 * np.sin(z * 26 + np.arctan2(y, x)) * (np.abs(z) < 1.2)]
    notch = .13 * np.maximum(0, noise(q * [0, 0, 1], 1.9, 3) + .1) + .09 * np.maximum(0, noise(q, 5, 4)); wd = .4 + .2 * smooth(1.4, 4.8, z); bl = np.maximum((ax + np.abs(y) * 2.0 - wd - .22 + notch) * .45, np.maximum(1.15 + .4 * ax - z, z - 5.2)); bl = smax(bl, ax - wd + notch, .05); bl = smax(bl, -(np.maximum(np.abs(ax) - .09, np.maximum(np.abs(np.abs(y) - .33) - .1, np.maximum(1.7 - z, z - 4.6)))), .03); o.append(bl)
    o.append(limb(m, [(0, 0, 5.15), (.75, 0, 5.1), (1.5, 0, 4.65), (2.0, 0, 3.85), (2.25, 0, 3.3)], [.46, .4, .33, .26, .16], 16)[0] + .1 * np.abs(y)); fl = extr(poly2(ax, z, FL) + .08 * noise(q, 3., 8) + .04 * noise(q, 9, 9), y, .17 - .0 * ax, .1); fl = np.maximum(fl, (np.abs(y) * 1.4 + poly2(ax, z, FL) + .02) * .55); o.append(fl); o.append(np.maximum((ax * 1.6 + np.abs(y) * 1.6 - .62 * (1 - smooth(5.1, 6.6, z)) - .0) * .5, np.maximum(4.9 - z, z - 6.6)))
    o.append(smin(cap(m, (0, 0, -3.6), (1.25, 0, -3.45), .19, .13), sph(m, (1.32, 0, -3.44), .25), .08)); o.append(box(q, (0, 0, -3.6), (.34, .3, .3), .06)); o.append(np.hypot(np.hypot(x, z + 5.35) - .5, y) - .11); o.append(box(q, (0, 0, 1.2), (.5, .3, .2), .08))
    return union(o, .06) - .04 * fbm(P, 2.3, 5) - .02 * ridged(P, 5, 3)

# ------------------------------------------------------------------ materials
WATER, LIFT = .95, 1.
def tide(m, off=0.):
    """1 on everything the water has just left: half a metre above the surface, with a ragged top."""
    z = m.node('SeparateXYZ'); m.link(m.coord(), z.inputs[0]); h = m.math('ADD', z.outputs[2], m.math('MULTIPLY', m.noise(3.5, 6, .7), .7)); return m.ramp(m.math('MULTIPLY', m.math('ADD', h, off), .25), [((WATER + .85) / 4, 1.), ((WATER + 1.3) / 4, 0.)])
def eye_mat():
    """Local -y is the gaze. Slit pupil, fibres, dark rim, wet dark white; the light sits near the pupil."""
    m = Mat('eye', (.5, .12, .01), .3, Coat_Weight=1., Coat_Roughness=.03); s = m.node('SeparateXYZ'); m.link(m.coord(1 / .17), s.inputs[0]); x, z = s.outputs[0], s.outputs[2]; r = m.math('SQRT', m.math('ADD', m.math('MULTIPLY', x, x), m.math('MULTIPLY', z, z))); c = m.node('CombineXYZ'); rr = m.math('MAXIMUM', r, .05)
    m.link(m.math('MULTIPLY', m.math('DIVIDE', x, rr), 7.), c.inputs[0]); m.link(m.math('MULTIPLY', m.math('DIVIDE', z, rr), 7.), c.inputs[1]); m.link(m.math('MULTIPLY', r, 2.), c.inputs[2]); fb = m.ramp(m.noise(1.6, 5, .7, .4, vec=c.outputs[0]), [(.36, 0.), (.62, 1.)])
    iris = m.mix(fb, (.16, .02, .003), (.72, .23, .025)); iris = m.mix(m.ramp(r, [(.2, .55), (.42, 0.)]), iris, (.85, .5, .1)); rim = m.ramp(r, [(.5, 0.), (.68, 1.)]); col = m.mix(rim, iris, (.018, .006, .003)); col = m.mix(m.ramp(r, [(.7, 0.), (.76, 1.)]), col, m.mix(m.ramp(m.noise(9, 7, .75, 1.5), [(.45, 0.), (.6, 1.)]), (.12, .07, .035), (.16, .012, .006)))
    zz = m.math('MULTIPLY', z, 1.75); wd = m.math('MULTIPLY', m.math('MAXIMUM', m.math('SUBTRACT', 1., m.math('MULTIPLY', zz, zz)), 0.), .125); pu = m.ramp(m.math('ADD', m.math('SUBTRACT', m.math('ABSOLUTE', x), wd), .5), [(.49, 1.), (.525, 0.)]); pu = m.math('MULTIPLY', pu, m.ramp(r, [(.56, 1.), (.6, 0.)])); col = m.mix(pu, col, (.002, .001, .001)); m.link(col, 'Base Color')
    m.p['Emission Color'].default_value = (1, .2, .01, 1); gl = m.ramp(r, [(.1, 1.), (.34, .42), (.62, 0.)]); m.link(m.math('MULTIPLY', m.math('MULTIPLY', gl, m.math('ADD', m.math('MULTIPLY', fb, .75), .25)), m.math('MULTIPLY', m.math('SUBTRACT', 1., pu), 1.25)), 'Emission Strength'); return m.mat
def materials():
    M = {}
    def skin(name, scale, beak=False):
        m = Mat(name, rough=.45, Subsurface_Weight=.06, Subsurface_Scale=.05); sc = m.attr('sc'); n1 = m.noise(.8, 8, .62); n2 = m.noise(7, 8, .7); base = m.mix(m.ramp(n1, [(.32, 0.), (.68, 1.)]), (.03, .04, .03), (.115, .105, .065)); base = m.mix(m.ramp(n2, [(.45, 0.), (.72, .55)]), base, (.19, .18, .125)); col = m.mix(sc, (.018, .016, .012), base); col = m.mix(m.ramp(m.noise(2.1, 9, .7), [(.6, 0.), (.7, .75)]), col, (.045, .07, .03))
        grit = m.noise(38, 6, .7); h = m.math('ADD', n2, m.math('MULTIPLY', grit, .5)); wet = m.ramp(m.noise(1.7, 7, .65), [(.44, 0.), (.6, 1.)]); ro = m.math('SUBTRACT', m.ramp(m.noise(6, 8, .7), [(.3, .3), (.75, .66)]), m.math('MULTIPLY', wet, .2)); amp = 1.
        col = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.5, 0.), (.56, 1.)]), .45), col, (.27, .25, .17))                    # rubbed scale tops
        if not beak: h = m.math('MULTIPLY', h, m.math('SUBTRACT', 1., m.math('MULTIPLY', m.attr('hd'), .5)))
        if beak:   # old horn: fibres run down it, cracks, algae where it meets the skin, wet along the ridge
            bk, ba, bz = m.attr('bk'), m.attr('ba'), m.attr('bz'); wob = m.math('MULTIPLY', m.noise(1.6, 4), .25)
            def fib(f, g, det=6): c = m.node('CombineXYZ'); m.link(m.math('MULTIPLY', m.math('ADD', ba, wob), f), c.inputs[0]); m.link(m.math('MULTIPLY', bz, g), c.inputs[1]); return m.noise(1., det, .65, vec=c.outputs[0])
            f1, f2 = fib(8, .8), fib(34, 1.8, 4); f = m.math('ADD', m.math('MULTIPLY', f1, .6), m.math('MULTIPLY', f2, .4)); horn = m.mix(m.ramp(f, [(.36, 0.), (.6, 1.)]), (.055, .036, .02), (.36, .27, .145)); horn = m.mix(m.ramp(m.noise(2.4, 9, .7), [(.45, 0.), (.7, .7)]), horn, (.1, .06, .03)); horn = m.mix(m.ramp(bz, [(.0, .8), (.25, 0.)]) if False else m.ramp(m.math('MULTIPLY', bz, -1.), [(.45, 0.), (1., .75)]), horn, (.06, .04, .026))
            horn = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.51, 0.), (.58, 1.)]), .7), horn, (.55, .46, .3)); base_ = m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', 1., bk), .5), m.math('MULTIPLY', m.noise(5, 9, .75), .6)); horn = m.mix(m.ramp(base_, [(.3, 0.), (.47, .9)]), horn, (.035, .055, .018)); ck = m.attr('ck'); horn = m.mix(m.math('MULTIPLY', ck, .95), horn, (.008, .006, .004)); col = m.mix(bk, col, horn)
            rid = m.ramp(m.math('ABSOLUTE', ba), [(.1, 1.), (.42, 0.)]); hr = m.math('MAXIMUM', .22, m.math('SUBTRACT', m.ramp(f, [(.35, .72), (.65, .42)]), m.math('MULTIPLY', rid, .24))); ro = m.mix(bk, ro, hr); h = m.mix(bk, h, m.math('SUBTRACT', m.math('ADD', m.math('MULTIPLY', f, 1.5), m.math('MULTIPLY', grit, .15)), ck))
            wt = m.attr('wt'); col = m.mix(m.math('MULTIPLY', wt, .9), col, (.1, .022, .014)); ro = m.mix(wt, ro, (.1, .1, .1))
        col = m.mix(m.ramp(m.ao(.35), [(.3, .85), (.85, 0.)]), col, (.012, .011, .009)); m.link(col, 'Base Color'); m.link(ro, 'Roughness'); m.link(m.math('MULTIPLY', wet, .35), 'Coat Weight'); m.p['Coat Roughness'].default_value = .18; m.bump(h, .5, .03); return m.mat
    M['skin'] = skin('skin', 1); M['head'] = skin('headskin', 1, True)
    m = Mat('shell', rough=.4); g = m.attr('gr'); n = m.noise(1.1, 9, .65); c = m.mix(m.ramp(n, [(.3, 0.), (.7, 1.)]), (.022, .028, .026), (.105, .08, .048)); c = m.mix(m.ramp(m.noise(5, 10, .75, .6), [(.48, 0.), (.7, .7)]), c, (.19, .155, .1)); c = m.mix(g, (.012, .012, .01), c); c = m.mix(m.ramp(m.noise(1.7, 10, .72), [(.52, 0.), (.64, .85)]), c, (.045, .075, .03)); c = m.mix(m.ramp(m.ao(.5), [(.25, .8), (.8, 0.)]), c, (.01, .01, .009)); s = m.attr('seam'); c = m.mix(s, c, m.mix(m.ramp(m.noise(4, 6, .7), [(.45, 0.), (.6, 1.)]), (.6, .34, .08), (.07, .24, .19)))
    m.link(c, 'Base Color'); m.link(m.math('MULTIPLY', s, .9), 'Metallic'); m.link(m.ramp(m.noise(4, 8, .7), [(.3, .25), (.75, .7)]), 'Roughness'); m.bump(m.math('ADD', m.noise(9, 10, .75), m.math('MULTIPLY', m.noise(45, 5, .7), .4)), .6, .04); m.p['Emission Color'].default_value = (1, .42, .08, 1); m.link(m.math('MULTIPLY', m.math('MULTIPLY', s, m.ramp(m.noise(.9, 3), [(.5, 0.), (.62, 1.)])), 1.6), 'Emission Strength'); M['shell'] = m.mat
    def gold(name, green, bright=1.):   # old gilt bronze: bright only on rubbed ridges, verdigris in the hollows and in runs
        m = Mat(name); pt = m.ramp(m.curvature(), [(.5, 0.), (.56, 1.)]); n = m.noise(2.2, 10, .7); st = m.noise(2.2, 9, .7, vec=_stretch(m, .8)); c = m.mix(m.ramp(n, [(.35, 0.), (.65, 1.)]), (.075, .05, .026), tuple(v * bright for v in (.4, .25, .085))); c = m.mix(m.math('MULTIPLY', pt, m.ramp(n, [(.3, .4), (.6, 1.)])), c, (.86, .6, .25)); ao = m.ramp(m.ao(.3), [(.45, 1.), (.95, 0.)]); v = m.math('ADD', m.math('MULTIPLY', ao, .55), m.math('MULTIPLY', m.ramp(m.math('ADD', m.math('MULTIPLY', st, .55), m.math('MULTIPLY', m.noise(6, 10, .75), .45)), [(.48, 0.), (.6, 1.)]), green)); v = m.math('MINIMUM', m.math('MULTIPLY', v, m.math('SUBTRACT', 1., m.math('MULTIPLY', pt, .7))), 1.)
        vc = m.mix(m.ramp(m.noise(14, 6, .7), [(.4, 0.), (.65, 1.)]), (.035, .13, .105), (.16, .34, .27)); c = m.mix(v, c, vc); c = m.mix(m.ramp(m.ao(.12), [(.3, .9), (.7, 0.)]), c, (.012, .011, .008)); w = tide(m); c = m.mix(m.math('MULTIPLY', w, .86), c, (.012, .017, .014)); m.link(c, 'Base Color'); m.link(m.math('SUBTRACT', 1., m.math('MULTIPLY', v, .85)), 'Metallic'); m.link(m.mix(w, m.math('ADD', m.math('MULTIPLY', v, .4), m.ramp(m.noise(8, 9, .7), [(.3, .22), (.75, .55)])), (.14, .14, .14)), 'Roughness'); m.bump(m.math('ADD', m.noise(12, 10, .75), m.math('MULTIPLY', m.noise(3, 5), .6)), .35, .03); return m.mat
    M['gold'] = gold('gold', .75); M['crown'] = gold('crowngold', .5, 1.4)
    for key in ('iron', 'links'):      # the chains are placed copies, so the tide line cannot be read from them
        m = Mat(key); n = m.noise(3, 10, .72); pt = m.ramp(m.curvature(), [(.51, 0.), (.57, 1.)]); c = m.mix(m.ramp(n, [(.38, 0.), (.62, 1.)]), (.035, .03, .028), (.12, .05, .024)); c = m.mix(m.ramp(m.noise(1.3, 9, .7), [(.55, 0.), (.7, .8)]), c, (.05, .07, .045)); c = m.mix(m.math('MULTIPLY', pt, .8), c, (.42, .38, .33)); c = m.mix(m.ramp(m.ao(.3), [(.4, .85), (.9, 0.)]), c, (.012, .01, .008)); w = tide(m, LIFT if key == 'iron' else 99); c = m.mix(m.math('MULTIPLY', w, .75), c, (.012, .012, .01)); m.link(c, 'Base Color'); m.link(m.ramp(n, [(.4, .9), (.62, .25)]), 'Metallic'); m.link(m.mix(w, m.ramp(n, [(.35, .32), (.65, .8)]), (.15, .15, .15)), 'Roughness'); m.bump(m.math('ADD', m.noise(9, 10, .8), m.math('MULTIPLY', m.noise(40, 5, .7), .4)), .7, .05); M[key] = m.mat
    def cloth(name, a, b, trans=.15):
        m = Mat(name, rough=.85, Sheen_Weight=.25); c = m.mix(m.ramp(m.noise(1.6, 9, .7), [(.35, 0.), (.7, 1.)]), a, b); c = m.mix(m.ramp(m.attr('low'), [(.35, 0.), (1., .9)]), c, (.03, .034, .026)); m.link(c, 'Base Color'); w = m.node('TexWave'); w.inputs['Scale'].default_value = 14; w.inputs['Distortion'].default_value = 3; m.l.new(m.coord(), w.inputs[0]); m.bump(m.math('ADD', w.outputs['Fac'], m.noise(6, 8, .7)), .3, .02); m.p['Transmission Weight'].default_value = 0; return m.mat
    M['cloth'] = cloth('cloth', (.11, .013, .012), (.2, .05, .035)); M['net'] = Mat('net', (.13, .11, .07), .9).mat
    m = Mat('kelp', (.05, .05, .015), .42, Subsurface_Weight=.2, Subsurface_Scale=.05, Coat_Weight=.12); m.link(m.mix(m.noise(3, 5), (.018, .025, .008), (.13, .1, .025)), 'Base Color'); M['kelp'] = m.mat
    m = Mat('barn', rough=.75); m.link(m.mix(m.ramp(m.noise(6, 6), [(.4, 0.), (.6, 1.)]), (.09, .085, .07), (.3, .27, .22)), 'Base Color'); M['barn'] = m.mat
    m = Mat('claw', (.2, .165, .115), .3); u = m.attr('u'); n = m.noise(5, 9, .7); st = m.noise(26, 6, .7, vec=_stretch(m, .4)); c = m.mix(m.ramp(m.math('ADD', u, m.math('MULTIPLY', m.math('SUBTRACT', n, .5), .7)), [(.12, 0.), (.62, 1.)]), (.028, .02, .014), (.33, .27, .17)); c = m.mix(m.ramp(st, [(.45, 0.), (.62, .55)]), c, (.07, .048, .03)); c = m.mix(m.math('MULTIPLY', m.ramp(m.curvature(), [(.52, 0.), (.6, 1.)]), .5), c, (.5, .45, .34)); m.link(c, 'Base Color'); m.link(m.ramp(n, [(.35, .2), (.7, .6)]), 'Roughness'); m.bump(m.math('ADD', st, n), .35, .015); M['claw'] = m.mat; M['eye'] = eye_mat(); M['blind'] = Mat('blind', (.42, .44, .4), .12, Coat_Weight=1).mat; M['pupil'] = Mat('pupil', (.003, .002, .002), .05).mat; M['ember'] = glowing((1, .42, .09), 9)
    m = Mat('wound', (.02, .01, .005), .6); m.p['Emission Color'].default_value = (1, .36, .05, 1); m.link(m.math('MULTIPLY', m.ramp(m.noise(3.5, 8, .7, 1.), [(.5, 0.), (.62, 1.)]), 5.), 'Emission Strength'); M['wound'] = m.mat
    return M
from kit import _stretch

# ------------------------------------------------------------------ hanging things
def grid(fn, nu, nv, mat, name='sheet', keep=None, thick=0.):
    """fn(u, v) -> (N,3). keep(P, u, v) -> bool per vertex."""
    u, v = [a.ravel() for a in np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij')]; P = fn(u, v); I = np.arange(nu * nv).reshape(nu, nv); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    if keep is not None: k = keep(P, u, v); F = F[k[F].all(1)]
    if keep is not None:   # no scraps floating free of the cloth
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; lab = cc(coo_matrix((np.ones(len(F) * 3), (np.repeat(F[:, 0], 3), F[:, 1:].ravel())), (nu * nv, nu * nv)), False)[1][F[:, 0]]; F = F[np.isin(lab, np.unique(lab[v[F[:, 0]] < .03]))]
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); A = me.attributes.new('low', 'FLOAT', 'POINT'); A.data.foreach_set('value', v.astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick
    return o
def drape(top, length, mat, seed=0, flare=(0, 0, 0), folds=9, amp=.16, tear=.35, nu=150, nv=190, wind=(0, 0, 0), thick=.03):
    """Torn cloth hanging from the polyline top."""
    T = spline(top, nu - 1); tan = np.gradient(T, axis=0); nrm = np.cross(tan, [0, 0, 1.]); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; ph = seed * 1.7
    def fn(u, v):
        i = np.round(u * (nu - 1)).astype(int); L = length * (1 + .22 * noise(np.c_[u * 5, v * 0, v * 0 + seed], 1, seed)); s = np.sin(u * folds * 6.28 + ph + 1.3 * np.sin(v * 2 + ph) + 2 * noise(np.c_[u * 4, v * 1.5, v * 0 + seed], 1.)); f = amp * (.25 + v) * s + .3 * v * noise(np.c_[u * 3, v * 3, v * 0 + 5 + seed], 1.)
        return T[i] + nrm[i] * f[:, None] + np.outer(v * L, [0, 0, -1.]) + np.outer(v**1.6, flare) + np.outer(v**2, wind) + .035 * np.stack([noise(np.c_[u * 9, v * 9, v * 0 + k + seed], 1.) for k in range(3)], 1)
    def keep(P, u, v): e = noise(np.c_[u * 10, v * 2.2, v * 0 + seed], 1., 5) + .45 * noise(np.c_[u * 34, v * 9, v * 0 + seed], 1., 6); return (v < .72 + .55 * e + (.25 - tear) * .5) & ((noise(np.c_[u * 9, v * 7, v * 0 + seed], 1., 8) + .3 * noise(np.c_[u * 30, v * 24, v * 0], 1., 9)) < .62 - tear * v)
    return grid(fn, nu, nv, mat, 'cloth', keep, thick)
def net(top, length, mat, seed=0, nu=22, nv=16, flare=(0, 0, 0)):
    T = spline(top, nu - 1); bm = bmesh.new(); V = {}
    for i in range(nu):
        for j in range(nv):
            if (i + j) % 2: continue
            v = j / (nv - 1); n = noise(np.array([[i * .35, j * .3, seed + k * 7.] for k in range(3)]), 1.); p = T[i] + np.array(flare) * v**1.5 + [0, 0, -length * v * (1 + .2 * math.sin(i * 1.1 + seed))] + n * .35 * (.2 + v); V[i, j] = bm.verts.new(p)
    r = np.random.default_rng(seed); c = bpy.data.curves.new('net', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .011; c.bevel_resolution = 1; pts = {k: np.array(b.co) for k, b in V.items()}; bm.free(); weed = []
    def cord(q, rad): s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.points.foreach_set('co', np.c_[q, np.ones(len(q))].ravel()); s.points.foreach_set('radius', np.full(len(q), rad)); s.use_smooth = True
    for (i, j), a in pts.items():
        t = np.linspace(0, 1, 9)
        for di in (-1, 1):
            b = pts.get((i + di, j + 1)); L = 0 if b is None else np.linalg.norm(b - a)
            if b is None: continue
            if r.random() > .06 + .3 * (j / nv)**2: sag = 4 * t * (1 - t); q = a + np.outer(t, b - a) + np.outer(sag * L * r.uniform(.12, .42), [0, 0, -1.]) + np.outer(sag * L, r.normal(0, .12, 3)); cord(q, r.uniform(.8, 1.2))
            elif r.random() < .6: q = a + np.outer(t * L * r.uniform(.5, 1.3), [0, 0, -1.]) + np.outer(t * t * L, r.normal(0, .3, 3)) + np.outer(np.sin(t * 5) * .04, [1, .4, 0]); cord(q, .8)          # a cut end, hanging
        if r.random() < .16: weed += [kelp(a + r.normal(0, .05, 3), r.uniform(.25, .95), bpy.data.materials['kelp'], r.uniform(.03, .075), int(r.integers(999)), tuple(r.normal(0, .12, 3) * [1, 1, 0])) for _ in range(int(r.integers(2, 6)))]
    for i in range(0, nu - 1): cord(T[i:i+2] + 0., 2.6)     # head rope
    o = bpy.data.objects.new('net', c); bpy.context.collection.objects.link(o); c.materials.append(mat); return [o] + weed
def kelp(p, L, mat, w=.13, seed=0, lean=(0, 0, 0)):
    r = np.random.default_rng(seed); a = r.uniform(0, 6.28); ax = np.array([math.cos(a), math.sin(a), 0]); ay = np.array([-ax[1], ax[0], 0])
    def fn(u, v):
        s = u * 2 - 1; W = w * np.clip(v * 8 + .25, 0, 1) * (1 - v**4) * (1 + .25 * np.sin(v * 23 + seed)); return np.array(p) + np.outer(-v * L, [0, 0, 1]) + np.outer(v**1.5, lean) + np.outer(s * W, ax) + np.outer(s * s * .4 * w * np.sin(v * 30 + s * 2 + seed) + .22 * L * .3 * np.sin(v * 3.5 + seed) * v, ay) + np.outer(.12 * np.sin(v * 5 + seed * 2) * v, ax)
    return grid(fn, 7, 60, mat, 'kelp')
def chain(pts, mat, r=.13, name='chain'):
    q = spline(pts, 400); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(s[-1] / (r * 2.05)); me = None; o = []
    for i in range(n):
        t = np.array([np.interp((i + .5) / n * s[-1], s, q[:, k]) for k in range(3)]); t2 = np.array([np.interp(min(s[-1], (i + .6) / n * s[-1] + .01), s, q[:, k]) for k in range(3)]); dr = Vector(t2 - t)
        if me is None:
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * .27, major_segments=20, minor_segments=8); b = bpy.context.object; b.name = name; me = b.data; me.transform(Matrix.Diagonal((1.45, .85, 1, 1))); me.materials.append(mat); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        else: b = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(b)
        b.matrix_world = Matrix.Translation(t) @ dr.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.pi / 2 * (i % 2) + .2, 4, 'X'); o.append(b)
    return o
def barnacles(o, n, mat, where, smin_=.05, smax_=.16, seed=0):
    r = np.random.default_rng(seed); me = o.data; N = len(me.vertices); V = np.empty(N * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W = np.empty(N * 3, np.float32); me.vertices.foreach_get('normal', W); W = W.reshape(-1, 3); w = np.maximum(where(V, W), 0); w = w * smooth(.12, .3, noise(V, 1.1, 60 + seed)); w /= w.sum(); out = []
    bar = [lathe([(1, -.2), (.93, .1), (.7, .55), (.45, .8), (.36, .78), (.3, .5), (.02, .42)], mat=mat, seg=11, name='barn')]; bpy.data.objects.remove(bar[0], do_unlink=False) if False else None; base = bar[0].data
    for k, i in enumerate(r.choice(N, n, p=w)): b = bar[0] if k == 0 else bpy.data.objects.new('barn', base); k and bpy.context.collection.objects.link(b); s = r.uniform(smin_, smax_) ** 1.0; b.matrix_world = Matrix.LocRotScale(Vector(V[i]), Vector(W[i]).to_track_quat('Z', 'Y'), Vector((s, s * r.uniform(.8, 1.1), s * r.uniform(.6, 1.2)))) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'); out.append(b)
    return out
def claws(mat):
    o = []
    def chip(d, P, pts, r):   # broken points: each one snapped at its own height and angle
        u = limb(P, pts, [r], 14)[1]; sd = int(abs(pts[0][0] * 97 + pts[0][2] * 31)) % 5; cutat = (.8, .93, .87, .96, .9)[sd]; L = np.linalg.norm(np.array(pts[-1]) - pts[0]); return smax(d, (u - cutat) * L + .05 * noise(P, 9., sd), .01)
    def cl(a, d, L, r): a, d = np.array(a), np.array(d) / np.linalg.norm(d); pts = [a - d * .05, a + d * L * .5, a + d * L * .85 + [0, .02, -.18 * L], a + d * L + [0, .1 * L, -.42 * L]]; q = spline(pts, 14); lo, hi = q.min(0) - r * 1.4, q.max(0) + r * 1.4; o.append(sculpt(lambda P: chip(limb(P, pts, [r, r * .8, r * .45, .008], 14)[0] - .006 * noise(P, 14) - .06 * r * ridged(P * [2.2, 2.2, .35], 5, 2), P, pts, r), lo, hi, 60, 'claw', mat, {'u': lambda P: limb(P, pts, [r, r * .8, r * .45, .008], 14)[1]}))
    for f in GF: a, b = unloc(f[-2], GRIP, WROT), unloc(f[-1], GRIP, WROT); cl(a, b - a, .55, .17)
    a, b = [unloc(p, GRIP, WROT) for p in GT[-2:]]; cl(a, b - a, .6, .19)
    for f in SF: cl(f[-2], np.array(f[-1]) - f[-2], .85, .13)
    for x, y, z in (LEG_L[-1], LEG_R[-1]):
        for dx in (-.55, -.2, .2, .55): cl((x + dx * 1.2, y - 1.3, .2), (dx * .4, -1, .1), .5, .16)
    return o

# ------------------------------------------------------------------ the boss
_sculpt = sculpt; LIFT = 1.0
def sculpt(f, lo, hi, res, name, mat, attrs=None):
    """Same as kit.sculpt but keeps finished meshes on disk, because the big ones take a while."""
    import hashlib, inspect; src = ''.join(inspect.getsource(g) for g in [f, limbs_raw, finger, arc, scales, shell_parts, cuirass_raw, shell_seam, rag, poly2, *(attrs or {}).values()]) + repr((HEAD, HROT, HS, SHELL, SROT, GRIP, WROT, ARM_G, ARM_GR, ARM_S, ARM_SR, LEG_L, LEG_R, LEG_RR, GF, GT, SF, SEEDS, MERL, FL, lo, hi, res))
    if name in ('claw', 'wound'): return _sculpt(f, lo, hi, res, name, mat, attrs)
    p = f'{OUT}/cache/{name}_{hashlib.md5(src.encode()).hexdigest()[:10]}.blend'; os.makedirs(f'{OUT}/cache', exist_ok=True)
    if os.path.exists(p):
        with bpy.data.libraries.load(p) as (a, b): b.meshes = a.meshes[:1]
        me = b.meshes[0]; o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.clear(); me.materials.append(mat); return o
    o = _sculpt(f, lo, hi, res, name, None, attrs); bpy.data.libraries.write(p, {o.data}); o.data.materials.append(mat); return o

def eyes(M):
    e = [ball(.17, M['eye']), ball(.165, M['blind'], (-.58, -.55, .13))]; e[0].matrix_world = Matrix.LocRotScale(Vector(EYE), Euler((0, 0, math.atan2(GAZE[0], -GAZE[1]))), None)
    for o in e: o.matrix_world = Matrix.LocRotScale(Vector(HEAD), Euler(HROT), Vector((HS,) * 3)) @ o.matrix_world
    return e
HEAD_AT = {'sc': head_scale, 'bk': head_beak, 'ba': head_ba, 'bz': head_bz, 'ck': head_ck, 'wt': head_wt}
def build():
    M = materials(); B = []
    B.append(sculpt(head_f, (-1.9, -5.7, 3.8), (2.2, 1.6, 8.2), R_(560), 'head', M['head'], HEAD_AT))
    B.append(sculpt(skin_f, (-5.8, -3.8, -.2), (4.5, 4.8, 7.8), R_(620), 'skin', M['skin'], {'sc': skin_scale, 'hd': skin_hand}))
    sh = sculpt(shell_f, (-4.6, -3.6, .6), (4.6, 5.0, 11.4), R_(560), 'shell', M['shell'], {'gr': shell_groove, 'seam': shell_seam}); B.append(sh)
    ar = sculpt(armour_f, (-6.4, -2.7, .2), (4.3, 2.6, 8.2), R_(700), 'armour', M['gold']); B.append(ar); B.append(sculpt(crown_f, (-2.0, -5.2, 5.7), (2.7, .2, 9.2), R_(340), 'crown', M['crown']))
    we = sculpt(weapon_f, (-9.0, -4.2, -1.6), (-.4, -1.0, 12), R_(620), 'weapon', M['iron']); B.append(we); B += claws(M['claw'])
    e = eyes(M)
    B += e; B.append(sculpt(lambda P: ell(P, (.9, -.95, 5.4), (.62, .4, .62)) - .1 * fbm(P, 3, 3), (.1, -1.6, 4.6), (1.7, -.3, 6.2), 90, 'wound', M['wound']))
    # cloth: cape from both shoulders and over the shell, loin cloth, sash
    c = M['cloth']; B += [drape([(-3.7, .1, 6.6), (-3.3, .8, 6.0), (-2.8, 1.5, 5.0), (-1.9, 2.5, 4.2)], 4.8, c, 1, (-.7, 1.0, 0), 5, .2, .4), drape([(1.7, 2.6, 4.2), (2.4, 1.9, 4.7), (2.9, 1.0, 5.3), (3.0, .2, 6.0)], 4.6, c, 2, (1.1, .9, 0), 5, .2, .5), drape([(-.75, -1.62, 3.75), (0, -1.78, 3.65), (.75, -1.62, 3.75)], 3.1, c, 3, (0, -.35, 0), 4, .1, .3, 110, 150), drape([(-2.1, -.7, 3.4), (-2.25, .1, 3.4), (-1.9, 1.1, 3.4)], 2.6, c, 4, (-.4, .2, 0), 4, .13, .4), drape([(1.9, 1.1, 3.4), (2.2, .2, 3.4), (2.1, -.7, 3.4)], 2.5, c, 5, (.4, .2, 0), 4, .13, .45)]
    B += [*net([(-4.0, -.9, 6.5), (-3.3, -1.75, 6.75), (-2.3, -1.9, 6.8), (-1.5, -1.6, 6.4)], 2.7, M['net'], 1, 24, 18, (-.1, -.1, 0)), *net([(3.2, -.5, 6.0), (3.35, .2, 5.6), (3.2, 1.0, 5.0), (2.7, 1.9, 4.3)], 2.6, M['net'], 3, 22, 16, (.4, .3, 0))]
    r = np.random.default_rng(3); sp = lambda an: unloc((2.95 * math.sin(an), -.3, 3.6 * math.cos(an)), SHELL, SROT)
    for i in range(34): an = r.uniform(-2.3, 2.3); an = an if abs(an) > .45 else an + .8 * np.sign(an); B.append(kelp(sp(an), r.uniform(.7, 2.6), M['kelp'], r.uniform(.06, .15), i, (r.uniform(-.2, .2), -.15, 0)))
    for i in range(12): s = r.choice([-1, 1]); t = r.uniform(.6, 2.2); B.append(kelp(unloc((s * t, r.uniform(-.2, .2), 5.0 - .35 * t * t / 2.2), GRIP, WROT), r.uniform(1., 2.8), M['kelp'], r.uniform(.07, .14), 50 + i))
    for i in range(14): t = r.uniform(-1.7, 1.7); B.append(kelp((t, -1.75 + .12 * t * t, 3.4), r.uniform(1., 2.4), M['kelp'], r.uniform(.05, .11), 80 + i))
    ring = unloc((0, 0, -5.8), GRIP, WROT); B += chain([ring + [.0, 0, .0], ring + [.6, -.3, -.15], ring + [1.4, -.1, .02], ring + [2.4, .5, -.02]], M['links'], .15); B += chain([(-1.9, -1.35, 6.2), (-.9, -2.0, 5.25), (.4, -2.1, 4.75), (1.75, -1.35, 4.6)], M['links'], .11); B += chain([(1.5, -1.45, 3.9), (.6, -1.95, 3.35), (-.5, -2.0, 3.3), (-1.6, -1.45, 3.9)], M['links'], .085)
    B += barnacles(sh, 420, M['barn'], lambda V, N: smooth(8.5, 4, V[:, 2]) + .25, .03, .11, 1); wb = barnacles(we, 170, M['barn'], lambda V, N: (np.abs(V[:, 2] - 4.6) > 1.) * 1., .03, .1, 2)
    for b in wb: b.matrix_world = Matrix.Translation((0, 0, LIFT)) @ b.matrix_world; b.name = 'wbarn'
    B += barnacles(ar, 200, M['barn'], lambda V, N: smooth(6.5, 1, V[:, 2]) + .1, .03, .09, 3); B += barnacles(B[1], 120, M['barn'], lambda V, N: smooth(4, 1, V[:, 2]) + .05, .03, .08, 4)
    # longer legs: everything below the hips is stretched, everything above rides up
    lift = lambda z, x=0.: LIFT * np.maximum(smooth(.4, 3.2, z), smooth(2.35, 2.65, x) * smooth(.9, 1.3, z))   # the thin arm hangs low: it rides up whole
    for o in B:
        name = o.name.split('.')[0]; dz = None
        if o.type == 'CURVE' or o is we or o in e: dz = LIFT
        elif name in ('barn', 'chain'): z = o.matrix_world.translation.z; dz = LIFT if name == 'chain' and z < 1 else float(lift(z, o.matrix_world.translation.x))
        elif name == 'claw': z = o.data.vertices[0].co.z; dz = LIFT if z > 1 else 0
        if dz is not None: o.matrix_world = Matrix.Translation((0, 0, dz)) @ o.matrix_world; continue
        V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); V[:, 2] += lift(V[:, 2], V[:, 0] if o is B[1] else 0.); o.data.vertices.foreach_set('co', V.ravel()); o.data.update()
    B += wb; return join(B, name='boss')

# ------------------------------------------------------------------ scenes
def size(w, h): return (w, h) if not DRAFT else (w // 2, h // 2)
def studio(view):
    clear_cameras_lights(); sky('studio_small_09', .35, seen=(.012, .014, .017)); T = (-2.1, 0, 5.75); C = {'front': (-2.1, -36, 5.9), 'side': (30, -8, 6.0), 'back': (7, 32, 6.5), 'head': (-1.3, -34, 5.9)}[view]; v = Vector(C) - Vector(T); v.z = 0; v.normalize(); s = Vector((-v.y, v.x, 0)); T = Vector(T); e = .6 if view == 'back' else 1; T.x += 1. if view == 'back' else 0
    light('AREA', T + v * 14 - s * 12 + Vector((0, 0, 9)), 5200 * e, (1, .93, .82), 6, T); light('AREA', T - v * 13 + s * 9 + Vector((0, 0, 8)), 7000, (.62, .78, 1), 5, T); light('AREA', T - v * 12 - s * 11 + Vector((0, 0, 3)), 3500, (1, .7, .4), 4, T); light('AREA', T + v * 16 + s * 9 + Vector((0, 0, -2)), 1200 * e, (.7, .85, 1), 8, T); camera(C, T + Vector((0, 0, .1)), 24.) if view != 'head' else camera((-3.5, -13, 5.2), (.1, -2, 7.0), 24); w, h = size(800, 900); render(f'{OUT}/{view}.png', w, h, 20 if DRAFT else 80)

STONE = None
def stone(name='stone'):
    m = Mat(name, rough=.8); v = m.coord(.22); d = m.tex('coral_fort_wall_01', 'diff', vec=v); c = m.mix(.75, d, (.1, .105, .1), 'MULTIPLY'); c = m.mix(m.ramp(m.noise(.35, 8, .7, vec=_stretch(m, .3)), [(.42, 0.), (.65, .8)]), c, (.03, .035, .028)); m.link(c, 'Base Color'); m.link(m.ramp(m.noise(.6, 6), [(.35, .35), (.7, .85)]), 'Roughness'); m.bump(m.tex('coral_fort_wall_01', 'disp', vec=v), .8, .12); return m.mat
def ogive(x, z, w, spring, k=1.): r = w * (1 + k); return np.where(z < spring, np.abs(x) - w, np.hypot(np.abs(x) + r - w, z - spring) - r)   # pointed-arch opening
def bay_f(seed):
    def f(P):
        x, y, z = P.T; w = np.maximum(np.maximum(np.abs(y) - .9, z - 24 - 5 * noise(P * [.12, 0, .12], 1, seed)), np.abs(x) - 5.01); o = ogive(x, z, 3.6, 11); w = np.maximum(w, -o); w = np.maximum(w, np.minimum(-(np.abs(o - .42) - .12), 9) * 0 + np.where(np.abs(y) > .72, -(o - .45), -9)); up = ogive(np.abs(x) - 1.7, z - 18.3, .95, 2.4); w = np.maximum(w, -np.maximum(up, 18.3 - z))
        pil = np.minimum.reduce([np.hypot(np.abs(x) - 5 + a, y + b) - r for a, b, r in ((0, 0, 1.15), (0, -1.15, .32), (.95, -.75, .28), (0, 1.15, .32), (.95, .75, .28), (1.2, 0, .26))]); cap_ = np.maximum(np.hypot(np.abs(x) - 5, y) - 1.5 - .25 * np.clip(z - 10.6, 0, 1), np.abs(z - 11) - .4); pil = np.minimum(np.maximum(pil, z - 11.2 - 0), cap_); sh = np.maximum(np.hypot(np.abs(x) - 5, y + 1.05) - .3, z - 23); s = np.maximum(np.maximum(np.abs(y + .1) - 1.15, np.abs(z - 17.2) - .25), np.abs(x) - 5)
        d = np.minimum.reduce([w, pil, sh, s]); d = smax(d, -(6.5 * noise(P * [.1, .1, .1], 1, seed + 5) + z * -.22 + 6.2 - 0) if seed % 2 else d, .3); return d - .06 * fbm(P, .8, 4)
    return f
def end_f(P):
    x, y, z = P.T; q = z - 25.; r = np.hypot(x, q); a = np.arctan2(x, q); w = np.abs(y) - .8; pet = 1e9; op = []
    for n, r1, r2, off, bar in ((24, 6.9, 8.75, 0, .13), (12, 3.5, 6.6, .5, .17), (6, 1.35, 3.2, 0, .15)):   # three rings of petals between stone mullions
        k = 2 * np.pi / n; b = np.abs((a / k + off) - np.round(a / k + off)) * k; wo = .5 * k * r2 / (1 + .5 * k); rc = r2 - wo; op.append(np.where(r > rc, np.hypot(b * r, r - rc) - wo + bar, np.maximum(b * r - .5 * k * r + bar, r1 - r)))
    op.append(r - .8); o = np.minimum.reduce(op); brk = np.maximum(r - 8.6, (-x * .8 - q * .6 - .5 + 3.2 * noise(P, .28, 3) + .8 * noise(P, 1., 4))*-1 + 3.0); o = np.minimum(o, brk); lan = ogive(np.abs(np.abs(x) - 3.4) - 0 if False else x - 5.2 * np.round(np.clip(x / 5.2, -1, 1)), z, 1.7, 9.5); o = np.minimum(o, lan); ring = np.abs(r - 9.1) - .35; w = np.minimum(w, np.maximum(ring, np.abs(y) - 1.4)); w = np.maximum(w, -o)
    top = np.maximum(np.abs(x) * .3 + z - 41, z - 41 - 9 * noise(P, .16, 9) - 2 * noise(P, .6, 9)); return np.maximum(np.maximum(w, top), np.abs(x) - 17) - .06 * fbm(P, .7, 3)
def knight():
    st = steel('ksteel', (.3, .3, .32), .3); cl = Mat('kcloak', (.02, .022, .028), .9).mat
    def f(P):
        a = np.arctan2(P[:, 0], P[:, 1]); d = union([cap(P, (0, 0, .15), (0, 0, 1.25), .36, .2), ell(P, (0, 0, 1.36), (.29, .2, .16)), ell(P, (0, -.02, 1.62), (.14, .16, .18)), cap(P, (.22, 0, 1.35), (.4, .1, 1.0), .09), cap(P, (-.22, 0, 1.35), (-.3, .02, .95), .09), cap(P, (.02, -.35, .3), (.0, -.1, 1.2), .16, .16)], .1); return d - .035 * np.sin(a * 9 + P[:, 2] * 2) * smooth(1.2, .3, P[:, 2]) - .02 * fbm(P, 4, 3)
    b = _sculpt(f, (-.8, -.8, -.2), (.8, .8, 2.), 130, 'knight', cl); return join([b, rod((.42, .14, 1.0), (.62, .75, .02), .035, .012, st), rod((.33, .1, .92), (.53, .08, .98), .02, mat=st), rod((.42, .14, 1.0), (.38, .02, 1.22), .02, mat=st)], name='knight')
def hero(boss):
    clear_cameras_lights(); cam = Vector((8.6, -16.9, 1.75)); aim = Vector((-.55, -.3, 6.35)); view = Vector((aim.x - cam.x, aim.y - cam.y, 0)).normalized(); yaw = math.atan2(-view.x, view.y); side_ = Vector((view.y, -view.x, 0)); S = stone(); w, h = size(1200, 1500); objs = []
    at = lambda f, r, z=0.: cam * 1 + view * f + side_ * r + Vector((0, 0, z - cam.z))
    e = sculpt(end_f, (-17.5, -2, -1), (17.5, 2, 47), R_(620), 'end', S); place(e, at(66, -.6, -6.5), (0, 0, yaw), 1.5); bays = [sculpt(bay_f(k), (-6.8, -1.9, -1), (6.8, 1.9, 29.5), R_(300), f'bay{k}', S) for k in (0, 1)]
    for sd in (-1, 1):
        for i in range(5):
            b = bays[(i + (sd > 0)) % 2].copy(); bpy.context.collection.objects.link(b); place(b, at(17 + i * 10, sd * 11.5 - .8), (0, 0, yaw + sd * math.pi / 2))
    for b in bays: b.hide_render = True
    r = np.random.default_rng(12)      # fallen masonry
    rk = _sculpt(lambda P: box(P, (0, 0, 0), (1, .8, .7), .1) + .14 * fbm(P, 1.1, 5), (-1.5, -1.4, -1.3), (1.5, 1.4, 1.3), 90, 'rock', S)
    for f, d, z, sc in [(9, 5.3, .7, .9), (12, 6.6, 1.0, 1.4), (8, -5.0, .6, .8), (13, -8.2, 1., 1.7), (24, 7.5, 1.2, 2.2), (27, -9, 1., 2.4)] + [(r.uniform(7, 40), r.choice([-1, 1]) * r.uniform(4, 10), .75, r.uniform(.25, .8)) for _ in range(26)]: b = rk.copy(); bpy.context.collection.objects.link(b); place(b, at(f, d, z), tuple(r.uniform(-.6, 3, 3)), sc)
    # water: calm, with rings round everything that stands in it
    kn = knight(); kp = at(10.6, -1.55, WATER - .08); kn.location = kp; kn.scale = (.72,) * 3; kn.rotation_euler = (0, 0, yaw + math.pi - .25); n = 700; bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=60, location=(0, 0, 0)); g = bpy.context.object; V = np.empty((n + 1)**2 * 3, np.float32); g.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); zz = .05 * fbm(V, .35, 4) + .012 * fbm(V, 1.7, 3)
    for cx, cy, A, L in ((-1.8, -.6, .05, 5), (1.8, .5, .05, 5), (-3.8, -2.6, .035, 3), (.9, 3.9, .04, 3), (kp.x, kp.y, .018, 1.3)): d = np.hypot(V[:, 0] - cx, V[:, 1] - cy); zz += A * np.sin(d * (5 if A > .02 else 14)) * np.exp(-d / L) * smooth(.2, 1, d)
    V[:, 2] = zz; g.data.vertices.foreach_set('co', V.ravel()); g.data.polygons.foreach_set('use_smooth', np.ones(len(g.data.polygons), bool)); g.location.z = WATER; wm = water('tide', (.012, .02, .02), .07, 1.4); g.data.materials.append(wm); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, WATER - .12)); bpy.context.object.data.materials.append(wm)
    for i in range(230): f = r.uniform(5, 26); b = ball(r.uniform(.008, .022) * (f / 12), None, seg=8) if i == 0 else base.copy(); base = b if i == 0 else base; i and bpy.context.collection.objects.link(b); i == 0 and b.data.materials.append(bpy.data.materials['glow']); p = at(f, r.normal(0, .23) * f, 1 + abs(r.normal(0, .42)) * f); b.matrix_world = Matrix.LocRotScale(p, None, Vector((1, 1, r.uniform(1, 2.6))) * float(r.uniform(.5, 1.5)))
    # light: a low sun through the broken rose, cold sky from the open roof, a weak warm kick on the face
    sky('belfast_sunset_puresky', .22, 2.2, (.75, .9, 1.), seen=None); T = Vector((0, 0, 6)); back = [light('AREA', at(38, -9, 19), 26000, (1, .7, .38), 5, T), light('AREA', at(36, 10, 15), 20000, (1, .72, .42), 4, T), light('AREA', at(3, 5, 8.5), 750, (1, .82, .62), 2, (.2, -3.4, 6.9)), light('AREA', at(-2, -13, 13), 3200, (.55, .72, 1.), 8, T), light('AREA', at(5, 9, 6), 700, (1, .74, .46), 3, (.6, -3, 7)), light('POINT', (.8, -1.75, 6.5), 45, (1, .36, .06), .3)]
    only = bpy.data.collections.new('lit'); [only.objects.link(o) for o in list(boss.children) + list(kn.children)]
    for o in back: o.light_linking.receiver_collection = only      # these shape the figures; the stone and water keep to the sky and the window
    light('AREA', at(48, 0, 24), 9000, (1, .66, .34), 12, at(15, 0, 0)); bpy.ops.mesh.primitive_circle_add(radius=13, fill_type='NGON', location=at(69, -.6, 31), rotation=(math.pi / 2, 0, yaw)); q = bpy.context.object; q.data.materials.append(glowing((1, .6, .25), 5, 'sunset')); q.visible_camera = False
    c = camera(cam, aim, 42); p = f'{OUT}/_hero_raw.png'; render(p, w, h, 24 if DRAFT else 90, True); bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as wc; sun = wc(bpy.context.scene, c, at(66, -.6, 31)); post(p, f'{OUT}/hero.png', (sun.x * w, (1 - sun.y) * h))
def waterline():
    """Outline, in boss space, of whatever breaks the surface."""
    o = []
    for b in bpy.data.objects:
        if b.type == 'MESH' and b.name.split('.')[0] in ('armour', 'weapon', 'skin'): V = np.empty(len(b.data.vertices) * 3, np.float32); b.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3) + np.array(b.matrix_world.translation); o.append(V[np.abs(V[:, 2] - WATER) < .035][:, :2])
    return np.concatenate(o)
def foam():
    """Broken water round whatever stands in the sea: a churned collar that hugs the real outline, lace drifting off it, low splashes."""
    from scipy.spatial import cKDTree
    C = waterline(); tree = cKDTree(C); m = Mat('foam', (.66, .76, .76), .55, Subsurface_Weight=.2, Subsurface_Scale=.05); a = m.attr('ring'); n = m.noise(1.1, 8, .7, .8); v = m.node('TexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = 3.6; vec = m.node('VectorMath', operation='ADD'); q = m.node('TexNoise'); q.inputs['Scale'].default_value = 1.6; q.inputs['Detail'].default_value = 5; m.link(m.coord(), q.inputs['Vector']); m.link(m.coord(), vec.inputs[0]); m.link(q.outputs['Color'], vec.inputs[1]); m.link(vec.outputs[0], v.inputs['Vector'])
    lace = m.ramp(v.outputs[0], [(.0, 1.), (.16, 0.)]); body = m.math('ADD', m.math('MULTIPLY', a, 1.), m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', n, .5), 1.7), m.math('MULTIPLY', lace, .3))); al = m.ramp(body, [(.52, 0.), (.74, .95)]); m.link(m.math('MULTIPLY', al, m.ramp(a, [(.02, 0.), (.12, 1.)])), 'Alpha'); m.bump(m.math('ADD', body, m.noise(9, 7, .75)), .8, .12)
    x, y = [k.ravel() for k in np.meshgrid(np.linspace(0, 1, 420), np.linspace(0, 1, 380), indexing='ij')]; o = grid(lambda u, v: np.stack([-8 + 14.5 * u, -6 + 12 * v, 0 * u], 1), 420, 380, m.mat, 'foam'); V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); d = tree.query(V[:, :2])[0]; F = np.c_[V[:, :2], d * 0]; w = d + .3 * noise(F, 1.3, 71) + .12 * noise(F, 4., 72)
    t = .85 * np.exp(-np.maximum(w, 0) / .24) + .46 * np.exp(-((w - .95 - .25 * noise(F, .6, 73)) / .2)**2) * smooth(-.05, .25, noise(F, .55, 74)) + .36 * np.exp(-np.maximum(w, 0) / 1.1); o.data.attributes.new('ring', 'FLOAT', 'POINT').data.foreach_set('value', t.astype(np.float32))
    V[:, 2] = WATER + .05 + .16 * np.exp(-np.maximum(d, 0) / .13) * (.35 + ridged(F, 2.6, 4)).clip(0) + .03 * noise(F, 2., 75); o.data.vertices.foreach_set('co', V.ravel()); o.data.update()
    r = np.random.default_rng(5); dm = Mat('spray', (.7, .8, .8), .15, Transmission_Weight=.6).mat; b0 = None; out = [o]
    for k in range(420):
        c = C[r.integers(len(C))]; ang = r.uniform(0, 6.28); L = abs(r.normal(0, .3)); z = max(0, r.exponential(.13)); b = ball(1, dm, seg=8) if b0 is None else b0.copy(); k and bpy.context.collection.objects.link(b); b0 = b0 or b; s_ = r.uniform(.006, .024) * (1.4 - min(z, .6)); b.matrix_world = Matrix.LocRotScale(Vector((c[0] + L * math.cos(ang), c[1] + L * math.sin(ang), WATER + .06 + z)), None, Vector((s_, s_, s_ * r.uniform(.8, 2.4)))); out.append(b)
    return out
def in_game(boss):
    w, h = size(1200, 900); k = .885
    for o in foam(): o.parent = boss
    def put():
        boss.scale = (k,) * 3; boss.rotation_euler = (0, 0, -math.pi / 2 - .42); boss.location = three(6.8, -WATER * k, 1.1); bpy.ops.mesh.primitive_plane_add(size=70, location=(0, 0, .02)); bpy.context.object.is_shadow_catcher = True; sky('kloofendal_overcast_puresky', .16, tint=(.8, .95, 1.)); light('SUN', three(-20, 27, 34), 6.2, (1, .84, .62), .012)     # one hard warm key from the right, little fill
        for i, (x, y, z, e, c) in enumerate(((22, 15, -13, 6500, (1, .8, .5)), (20, 12, 14, 2500, (.6, .82, 1)))): light('AREA', three(x, y, z), e, c, 5, three(7, 7, 0))
    contrast('god', f'{OUT}/contrast.png', put, w, h, 24 if DRAFT else 64, light_match=False, catcher=False); s = bpy.context.scene
    for o in bpy.data.objects:
        if o.is_shadow_catcher: o.is_shadow_catcher = False; o.is_holdout = True      # the sea still hides what is under it
    s.cycles.use_denoising = False; render(f'{OUT}/contrast_mask.png', w, h, 12, True); s.cycles.use_denoising = True; sea_mix(f'{OUT}/contrast')
def sea_mix(t):
    """Puts the parts together again so that shadow on the sea is deep teal instead of black, and thinner far away."""
    from PIL import Image; from scipy import ndimage as nd
    bg, re, mk, fg = [np.asarray(Image.open(f'{t}_{k}.png').convert('RGBA'), np.float32) / 255 for k in ('bg', 'real', 'mask', 'fg')]; at, am = re[..., 3:], np.minimum(mk[..., 3:], re[..., 3:]); am = np.where(at > .995, np.where(am > .9, 1, am), am); sh = np.clip((at - am) / np.maximum(1 - am, .02), 0, 1) * (am < .98); sh = .85 * nd.gaussian_filter(sh, (1.2, 1.2, 0))
    C = np.where(am > .98, re[..., :3], re[..., :3] * at / np.maximum(am, .02)).clip(0, 1); H = len(C); low = (np.arange(H) > .735 * H)[:, None, None]; solid = nd.binary_dilation(nd.binary_opening(am[..., 0] > .97, iterations=2), iterations=3)[..., None]; red = nd.binary_dilation((C[..., 0] > 1.45 * C[..., 1]) & (am[..., 0] > .5), iterations=1)[..., None]; thin = low & ~solid & ~red     # lace on the water: too few samples to be clean, so smooth it and keep it white
    am = np.where(thin, .35 * am + .65 * nd.gaussian_filter(am, (.8, .8, 0)), am); C = np.where(thin, np.array([.8, .88, .87]) * (.8 + .25 * nd.gaussian_filter(C.mean(-1, keepdims=True), (1, 1, 0))), C)
    lum = C.mean(-1, keepdims=True); C = np.where(low & ~thin & (np.ptp(C, axis=-1, keepdims=True) < .13), C * (1 - (k := np.clip((lum - .5) / .15, 0, 1))) + lum * np.array([.98, 1.08, 1.07]) * k, C).clip(0, 1)
    B = bg[..., :3]; deep = B * np.array([.2, .42, .5]) + np.array([.0, .035, .045]); O = B * (1 - sh) + deep * sh; O = O * (1 - am) + C * am; O = O * (1 - fg[..., 3:]) + fg[..., :3] * fg[..., 3:]; Image.fromarray((O.clip(0, 1) * 255).astype(np.uint8)).save(t + '.png')
def post(raw, out, sun):
    """Depth pass, then mist, sun shafts, bloom and grade."""
    from PIL import Image; from scipy import ndimage as nd
    s = bpy.context.scene; m = bpy.data.materials.new('depth'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); cd = n.new('ShaderNodeCameraData'); ge = n.new('ShaderNodeNewGeometry'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Position'], sx.inputs[0]); a = n.new('ShaderNodeMath'); a.operation = 'DIVIDE'; a.inputs[1].default_value = 100; l.new(cd.outputs['View Distance'], a.inputs[0]); b = n.new('ShaderNodeMath'); b.operation = 'DIVIDE'; b.inputs[1].default_value = 60; l.new(sx.outputs[2], b.inputs[0]); co = n.new('ShaderNodeCombineXYZ'); l.new(a.outputs[0], co.inputs[0]); l.new(b.outputs[0], co.inputs[1]); em = n.new('ShaderNodeEmission'); l.new(co.outputs[0], em.inputs[0]); o = n.new('ShaderNodeOutputMaterial'); l.new(em.outputs[0], o.inputs[0])
    bpy.context.view_layer.material_override = m; s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'; s.cycles.use_denoising = False; s.world.node_tree.nodes.clear(); w, h = Image.open(raw).size; dp = raw.replace('_raw', '_depth'); render(dp, w, h, 8, True); bpy.context.view_layer.material_override = None; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    grade(raw, dp, out, sun)
def grade(raw, dp, out, sun):
    from PIL import Image; from scipy import ndimage as nd
    I = np.asarray(Image.open(raw).convert('RGBA'), np.float32) / 255; D = np.asarray(Image.open(dp).convert('RGBA'), np.float32) / 255; h, w = I.shape[:2]; k = w / 1200; A = I[..., 3:]; d = D[..., 0] * 100; z = D[..., 1] * 60; L = I[..., :3]**2.2; Y, X = np.mgrid[:h, :w]; rs = np.hypot(X - sun[0], Y - sun[1]) / h
    bad = D[..., 3] < .5; idx = nd.distance_transform_edt(bad, return_distances=False, return_indices=True); d, z = d[tuple(idx)], z[tuple(idx)]
    lb, nl = nd.label(A[..., 0] > .3); sz = np.bincount(lb.ravel()); top = np.unique(lb[:2]); kill = [i for i in top if i and sz[i] < .002 * w * h]; A = np.where(np.isin(nd.grey_dilation(lb, 5), kill)[..., None], 0, A)   # crumbs of wall cut by the frame
    cl = fbm(np.stack([X.ravel() / w * 2.2, Y.ravel() / h * 5, X.ravel() * 0], 1), 1.1, 6, .58).reshape(h, w); g = np.exp(-(rs / .33)**2); sk = np.array([.07, .1, .115]) * (1 + 1.5 * cl[..., None]) + g[..., None] * np.array([1.5, .92, .42]) * (1 + .5 * cl[..., None])
    warm = np.exp(-(rs / .4)**2)[..., None]; fc = np.array([.06, .085, .095]) * (1 - warm) + np.array([1.0, .58, .25]) * .34 * warm; P = np.stack([X.ravel() / w * 3, Y.ravel() / h * 7, d.ravel() / 30], 1); nz = fbm(P, 1.3, 4).reshape(h, w); f = 1 - np.exp(-np.maximum(d - 18, 0) / 48 * (1 + .9 * nz)); low = (1 - np.exp(-np.maximum(d - 9, 0) / 16)) * np.exp(-np.maximum(z - WATER, 0) / 1.6) * (.55 + .8 * nz).clip(0, 1); f = np.clip(1 - (1 - f) * (1 - .65 * low), 0, 1)[..., None]; L = L * (1 - f) + fc * f; L = L * A + sk * (1 - A)
    src = (1 - A[..., 0]) * L.max(-1) * np.exp(-(rs / .42)**2); acc = np.zeros((h, w), np.float32); N = 70
    for i in range(N): q = 1 - .62 * i / N; acc += nd.affine_transform(src, [q, q], offset=[sun[1] * (1 - q), sun[0] * (1 - q)], order=1) * (1 - i / N)**.8
    acc = nd.gaussian_filter(acc / N, 2 * k); near = np.where(A[..., 0] > .5, .3 + .7 * smooth(19, 45, d), 1.)[..., None]; L = L + acc[..., None] * near * np.array([1, .66, .34]) * .95
    hi = np.maximum(L - .55, 0); L = L + sum(nd.gaussian_filter(hi, (r * k, r * k, 0)) * a for r, a in ((5, .25), (22, .22), (70, .2))); v = 1 - .5 * np.clip(np.hypot((X / w - .5) * 1.0, (Y / h - .48) * 1.05) * 1.5 - .25, 0, 1)**1.5; L = L * v[..., None]; L = L / (1 + .22 * L); G = np.clip(L * 1.12, 0, 1)**(1 / 2.2); G = np.clip(G + .012 * np.random.default_rng(0).normal(size=(h, w, 1)), 0, 1)
    x0, x1, y1, q = int(860 * k), int(912 * k), int(26 * k), int(14 * k); t = np.linspace(0, 1, x1 - x0)[None, :, None]; G[:y1, x0:x1] = G[:y1, x0-q:x0].mean((0, 1)) * (1 - t) + G[:y1, x1:x1+q].mean((0, 1)) * t + .012 * np.random.default_rng(1).normal(size=(y1, x1 - x0, 1))   # paints out a crumb of wall cut by the top of the frame
    Image.fromarray((G * 255).astype(np.uint8)).save(out)

def face():   # quick look at the head alone
    M = materials(); B = [sculpt(head_f, (-1.9, -5.7, 3.8), (2.2, 1.6, 8.2), R_(560), 'head', M['head'], HEAD_AT), sculpt(crown_f, (-2.0, -5.2, 5.7), (2.7, .2, 9.2), R_(340), 'crown', M['crown'])] + eyes(M); sky('studio_small_09', .3, seen=(.02, .025, .03)); light('AREA', (-6, -12, 12), 1500, size=3, target=HEAD); light('AREA', (6, 3, 9), 1500, (1, .7, .4), 3, HEAD)
    for i, c in enumerate(((6, -16.5, .7), (-9, -11, 4.5), (13, -4, 5))): camera(c, (.25, -3, 6), 17); render(f'{OUT}/_face{i}.png', 400, 400, 16)
if __name__ == '__main__':
    A = sys.argv[1:]; reset()
    if 'face' in A: face(); sys.exit()
    boss = build()
    if 'hero' in A: hero(boss); (reset(), globals().update(boss=build())) if len(set(A) - {'hero'}) else None
    if 'hero' in A and 'contrast' in A: reset(); boss = build()
    if 'contrast' in A: in_game(boss); reset(); boss = build() if len(set(A) & {'front', 'side', 'back', 'head'}) else None
    for v in ('front', 'side', 'back', 'head'):
        if v in A: studio(v)
