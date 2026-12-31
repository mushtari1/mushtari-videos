# Mushtari cars v2: signed-distance car bodies -> marching cubes -> Blender.
# Frame used while modelling: X = metres rearward from the nose (0..L), Y = lateral (>=0, mirrored), Z = up from ground.
import numpy as np, math

F = np.float32

def pchip(pts):
    xs = np.array([p[0] for p in pts], float); ys = np.array([p[1] for p in pts], float)
    n = len(xs); h = np.diff(xs); d = np.diff(ys) / h; m = np.zeros(n)
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = (d[0], d[-1]) if n > 2 else (d[0], d[0])
    if n > 2:
        m[0] = d[0] if d[0] * d[1] <= 0 else d[0]; m[-1] = d[-1]
    def f(x):
        x = np.asarray(x, float); xc = np.clip(x, xs[0], xs[-1])
        i = np.clip(np.searchsorted(xs, xc) - 1, 0, n - 2); t = (xc - xs[i]) / h[i]; hh = h[i]
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * hh * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * hh * m[i + 1])
    return f

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25

def smax(a, b, k): return -smin(-a, -b, k)

def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def spline_closed(pts, n=24):
    P = np.array(pts, float); m = len(P); out = []
    for i in range(m):
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out)

def poly_sdf(px, py, poly):
    """signed distance (negative inside) from points (px,py arrays, any broadcastable shape) to a closed polygon."""
    px = np.asarray(px, F); py = np.asarray(py, F); shp = np.broadcast(px, py).shape
    px = np.broadcast_to(px, shp).ravel(); py = np.broadcast_to(py, shp).ravel()
    P = np.asarray(poly, F); Q = np.roll(P, -1, 0)
    d = np.full(px.shape, 1e9, F); inside = np.zeros(px.shape, bool)
    for (ax, ay), (bx, by) in zip(P, Q):
        ex, ey = bx - ax, by - ay; wx, wy = px - ax, py - ay
        t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
        dx, dy = wx - ex * t, wy - ey * t; d = np.minimum(d, dx * dx + dy * dy)
        c = ((ay > py) != (by > py)) & (px < (bx - ax) * (py - ay) / (by - ay + 1e-12) + ax); inside ^= c
    d = np.sqrt(d); d[inside] *= -1
    return d.reshape(shp)

def seg_dist(px, py, line):
    px = np.asarray(px, F).ravel(); py = np.asarray(py, F).ravel(); P = np.asarray(line, F); d = np.full(px.shape, 1e9, F)
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        ex, ey = bx - ax, by - ay; wx, wy = px - ax, py - ay
        t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-12), 0, 1)
        dx, dy = wx - ex * t, wy - ey * t; d = np.minimum(d, dx * dx + dy * dy)
    return np.sqrt(d)

def pattern_sdf(kind, u, v, p):
    """grille infill patterns (our own): u = lateral, v = up. returns 2D sdf of the solid bars."""
    pitch, t = p.get('pitch', .03), p.get('t', .01)
    if kind == 'slats':
        w = np.abs(np.mod(v - p.get('v0', 0), pitch) - pitch / 2); return pitch / 2 - w - (pitch / 2 - t / 2)  # >0 outside bar
    if kind == 'slats_s':  # slats with a slant
        vv = v + p.get('slope', .12) * np.abs(u)
        return pattern_sdf('slats', u, vv, p)
    if kind == 'vbars':
        return pattern_sdf('slats', v, u, p)
    if kind == 'mesh':  # diamond mesh
        a = (u + v) / 1.414; b = (u - v) / 1.414
        da = np.abs(np.mod(a, pitch) - pitch / 2); db = np.abs(np.mod(b, pitch) - pitch / 2)
        return t / 2 - np.maximum(da, db) + 0 * u  # bars at the cell borders
    if kind == 'hex':
        s = pitch; q = np.stack(np.broadcast_arrays(u, v))
        # hexagonal cells: distance to the cell border
        k1 = np.array([1, 0]); k2 = np.array([.5, .866]); k3 = np.array([-.5, .866])
        r = np.zeros(np.broadcast(u, v).shape, F)
        for k in (k1, k2, k3):
            pr = (q[0] * k[0] + q[1] * k[1]) / s; r = np.maximum(r, np.abs(pr - np.round(pr)) * s)
        return t / 2 - (s / 2 - r) * 1.0 - 0 * u if False else (s * .5 - r) - t / 2
    if kind == 'studs':  # staggered horizontal dashes (our own pattern)
        row = np.floor(v / pitch); uu = u + (np.mod(row, 2) * p.get('stag', .5) * p.get('upitch', .06))
        du = np.abs(np.mod(uu, p.get('upitch', .06)) - p.get('upitch', .06) / 2) - p.get('ulen', .042) / 2
        dv = np.abs(np.mod(v, pitch) - pitch / 2) - t / 2
        return np.maximum(du, dv)
    raise ValueError(kind)


def mirror_sdf(m, X, Y, Z):
    """m = (cx, cy, cz, rx, ry, rz): housing centre (x fore-aft, y outward, z up) and half sizes.
    returns (housing sdf, sail+arm sdf). Housing: super-ellipsoid, rounder at the front, flat face at the rear."""
    cx, cy, cz, rx, ry, rz = m
    t = np.clip((Y - (cy - ry)) / (2 * ry), 0, 1)              # 0 inner end .. 1 outer end
    dx = X - cx + .025 * t; dy = Y - cy; dz = Z - cz
    hz = rz * (.78 + .22 * t)
    p = np.where(dx < 0, 2.4, 4.0)
    q = (np.abs(dx) / rx) ** p + (np.abs(dy) / ry) ** 3.2 + (np.abs(dz) / hz) ** 3.2
    hs = (q ** (1 / 3.2) - 1) * min(rx, ry, rz) * .9
    hs = np.maximum(hs, dx - rx * .45)                          # flat mirror-glass face toward the rear
    # arm: thin blade from the door to the lower inner part of the housing; sail: small black base at the window corner
    ay0, ay1 = cy - ry - .16, cy - ry * .4
    arm = np.maximum(np.maximum(np.abs(X - cx + .005) - .032, np.abs(Z - (cz - rz * .5)) - .011), np.maximum(ay0 - Y, Y - ay1))
    sail = np.maximum(np.maximum(np.abs(X - cx + .02) - .05 + .3 * np.maximum(Z - cz, 0), np.abs(Z - (cz - rz * .4)) - rz * .55), np.maximum((cy - ry - .2) - Y, Y - (cy - ry - .02)))
    return hs.astype(F), arm.astype(F)


class Car:
    def __init__(s, S):
        s.S = S; s.L = S['L']; s.hw = S['W'] / 2
        s.ztop = pchip(S['top']); s.zbot = pchip(S['bot']); s.plan = pchip(S['plan']); s.sec = pchip(S['sec'])
        s.crown = pchip(S.get('crownp', [(0, .04), (s.L, .03)]))
        s.nose = pchip(S['nose']); s.tail = pchip(S['tail'])
        s.roof = pchip(S['roof']) if S.get('roof') else None
        s.gplan = pchip(S['gplan']) if S.get('gplan') else None
        s.masks = {}
        for k, v in S.get('masks', {}).items():
            s.masks[k] = dict(v); s.masks[k]['poly'] = spline_closed(v['pts'], v.get('n', 16)) if v.get('smooth', True) else np.array(v['pts'], float)

    def slope_cos(s, f, x):
        e = 1e-3; g = (f(x + e) - f(x - e)) / (2 * e); return 1 / np.sqrt(1 + g * g)

    def hwidth(s, X, Z):
        S = s.S; zt = s.ztop(X); zb = s.zbot(X); zn = (Z - zb) / np.maximum(zt - zb, .05)
        w = s.plan(X) * s.sec(np.clip(zn, 0, 1.15))
        for c in S.get('creases', []):  # ridge lines: (zn at front, zn at rear, slope above/below, side 'up'/'dn', X range)
            zk = c['z0'] + (c['z1'] - c['z0']) * np.clip(X / s.L, 0, 1)
            win = sstep(c.get('x0', -1), c.get('x0', -1) + .25, X) * (1 - sstep(c.get('x1', 99) - .25, c.get('x1', 99), X))
            dz = (zn - zk) * (zt - zb)
            w = w - win * c['k'] * (np.maximum(dz, 0) if c.get('dir', 'up') == 'up' else np.maximum(-dz, 0))
        for a in S['axles']:
            d = np.sqrt((X - a) ** 2 + (Z - S['wr']) ** 2); Ra = S['wr'] + S['agap']
            w = w + S.get('haunch', .01) * np.exp(-((X - a) / S.get('haunchL', .55)) ** 2) * sstep(.1, .35, zn) * (1 - sstep(.75, 1.0, zn))
            w = w + S.get('lip', 0.0) * np.exp(-((d - Ra - S.get('lipw', .05)) / S.get('lipw', .05)) ** 2) * (Z > .1)
        return w

    def field(s, X, Y, Z, details=True):
        S = s.S; L = s.L; hw = s.hw
        zt = s.ztop(X).astype(F); zb = s.zbot(X).astype(F)
        yn = Y / hw
        ztop2 = zt - s.crown(X).astype(F) * yn ** 2
        if S.get('hoodlines'):  # two raised hood ridges
            hl = S['hoodlines']; win = (1 - sstep(hl['x1'] - .2, hl['x1'], X)) * sstep(.05, .3, X)
            ztop2 = ztop2 + (hl['h'] * win * np.exp(-((np.abs(Y) - hl['y']) / hl['w']) ** 2)).astype(F)
        d_top = (Z - ztop2) * s.slope_cos(s.ztop, X).astype(F)
        w = s.hwidth(X, Z).astype(F)
        d_side = Y - w
        Xn = s.nose(Z).astype(F) + S['noseA'] * np.abs(yn) ** S['noseP']
        Xr = L - s.tail(Z).astype(F) - S['tailA'] * np.abs(yn) ** S['tailP']
        d_front = (Xn - X) * .8; d_rear = (X - Xr) * .8; d_bot = zb - Z
        B = smax(d_side, d_top, S.get('r_ts', .03))
        B = smax(B, d_front, S.get('r_f', .05)); B = smax(B, d_rear, S.get('r_r', .05)); B = smax(B, d_bot, .02)
        if s.roof is not None:
            xm = S['roofmid']; yg = Y / S.get('gref', .65)
            Xe = X + np.where(X < xm, -S['bowf'], S['bowr']) * yg ** 2
            zr = s.roof(Xe).astype(F); cr = s.slope_cos(s.roof, Xe).astype(F)
            zr = zr - S.get('rcrown', .02) * yg ** 2
            d_gtop = (Z - zr) * cr
            gw = s.gplan(X).astype(F) - S['tumble'] * np.maximum(Z - zt, 0)
            d_gs = Y - gw
            G = smax(d_gs, d_gtop, S.get('r_roof', .06))
            G = np.maximum(G, (zt - .25) - Z)
            G = np.maximum(G, np.maximum(S['roof'][0][0] - X, X - S['roof'][-1][0]))
            if S.get('gfront'):  # upright windscreen limit (vans / cab-over)
                pass
            B = smin(B, G, S.get('r_belt', .012))
        if S.get('bed'):  # pickup load bed: cut a tub out of the rear
            b = S['bed']
            cut = np.maximum(np.maximum(b['x0'] - X, X - (L - b['wall'])), np.maximum(Y - (hw - b['wall'] - .02), b['floor'] - Z))
            B = smax(B, -cut, .01)
        # wheel arches
        for a in S['axles']:
            dc = np.sqrt((X - a) ** 2 + (Z - S['wr']) ** 2) - (S['wr'] + S['agap'])
            cut = np.maximum(dc, S['wellY'] - Y)
            B = smax(B, -cut, S.get('r_arch', .018))
        # wing mirrors: painted housing (rounded front, flat glass face to the rear) on a black sail and arm
        for m in S.get('mirrors', []):
            hs, ar = mirror_sdf(m, X, Y, Z)
            B = smin(B, smin(hs, ar, .012), .008)
        for r in S.get('rails', []):  # roof rails: x0,x1,y,zoff
            x0, x1, ry, zo = r
            zr = s.roof(X).astype(F) - S.get('rcrown', .02) * (ry / S.get('gref', .65)) ** 2
            box = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(np.abs(Y - ry) - .022, np.abs(Z - (zr + zo)) - .02))
            B = smin(B, box, .012)
        for bx in S.get('boxes', []):  # generic rounded boxes (x0,x1,y0,y1,z0,z1,r)
            x0, x1, y0, y1, z0, z1, rr = bx
            q = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(np.maximum(y0 - Y, Y - y1), np.maximum(z0 - Z, Z - z1)))
            B = smin(B, q, rr)
        if details:
            B0 = B
            for k, m in s.masks.items():
                if m.get('cut', 0) <= 0 and not m.get('groove') and not m.get('bars'): continue
                view = m['view']
                if view == 'front': u, v, inz = Y, Z, X < m.get('xlim', .9)
                elif view == 'rear': u, v, inz = Y, Z, X > L - m.get('xlim', .9)
                else: u, v, inz = X, Z, Y > m.get('ylim', hw - .25)
                ps = poly_sdf(u, v, m['poly'])
                if m.get('cut', 0) > 0:
                    dep = m['cut']
                    cut = np.maximum(ps, -(B0 + dep)); cut = np.where(inz, cut, 1)
                    B = smax(B, -cut, m.get('rc', .004))
                    if m.get('bars'):
                        pat = pattern_sdf(m['bars'], u, v, m.get('bp', {}))
                        bars = np.maximum(np.maximum(pat, ps + .004), np.maximum(-(B0 + dep + .01), B0 + m.get('barin', .006)))
                        bars = np.where(inz, bars, 1); B = np.minimum(B, bars)
                if m.get('groove'):
                    g = m['groove']; cut = np.maximum(np.abs(ps) - g / 2, -(B0 + .004)); cut = np.where(inz, cut, 1)
                    B = np.maximum(B, -cut)
        return B


def evaluate(car, h, ymax=None, zmax=None, details=True):
    L = car.L; ymax = ymax or car.hw + .3; zmax = zmax or car.S['H'] + .12
    xs = np.arange(-.06, L + .06, h, dtype=F); ys = np.arange(0, ymax, h, dtype=F); zs = np.arange(car.S.get('zmin', .05), zmax, h, dtype=F)
    vol = np.empty((len(xs), len(ys), len(zs)), F); step = max(1, int(1.5e6 // (len(ys) * len(zs))))
    Y = ys[None, :, None]; Z = zs[None, None, :]
    for i in range(0, len(xs), step):
        X = xs[i:i + step, None, None]
        vol[i:i + step] = car.field(X, Y, Z, details)
    return vol, (xs[0], ys[0], zs[0]), h


def march(vol, org, h):
    import mcubes
    V, T = mcubes.marching_cubes(-vol.astype(np.float64), 0)
    V = V * h + np.array(org)
    return V, T.astype(np.int64)
