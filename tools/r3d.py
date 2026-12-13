"""Tiny ASCII renderer.

Surfaces are given as dense point samples (position, normal, material, part).
They are splatted into a sub-pixel z-buffer, lit (key + fill + rim + specular),
then every character cell gets one glyph: a line character where a silhouette or a
part boundary crosses it (oriented along the edge), otherwise a density ramp glyph.
"""
import math

INF = float("inf")


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return ((1, 0, 0), (0, c, -s), (0, s, c))
    if axis == "y":
        return ((c, 0, s), (0, 1, 0), (-s, 0, c))
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))


def mm(*ms):
    out = ms[0]
    for b in ms[1:]:
        a = out
        out = tuple(tuple(a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j] for j in range(3)) for i in range(3))
    return out


def norm(v):
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)


class Material:
    def __init__(self, albedo, spec=0.0, shin=24.0):
        self.albedo, self.spec, self.shin = albedo, spec, shin


def render(samples, M, mats, cols, rows, scale, cx, cy, dist=7.0, sx=3, sy=6,
           key=(-0.45, 0.75, 0.55), fill=(0.8, 0.1, 0.4), ambient=0.12, rim=0.25,
           shadow_px=0.006, shadow_dim=0.35, falloff=None, shade=None):
    """Return a Frame. M maps model space to world space (camera looks down -Z, Y up).
    scale: sub-pixels per world unit at the origin. (cx, cy): origin in sub-pixels.
    Points hidden from the key light (a simple shadow map, shadow_px world units per texel)
    only get the ambient and fill terms. Materials with albedo < 0 are flat shadows on the floor."""
    W, H = cols * sx, rows * sy
    zb = [INF] * (W * H)
    lum = [0.0] * (W * H)
    mat = [-1] * (W * H)
    part = [-1] * (W * H)
    L = norm(key)
    F = norm(fill)
    Hk = norm((L[0], L[1], L[2] + 1.0))
    # light-space basis
    up = (0.0, 1.0, 0.0) if abs(L[1]) < 0.9 else (1.0, 0.0, 0.0)
    T1 = norm((up[1] * L[2] - up[2] * L[1], up[2] * L[0] - up[0] * L[2], up[0] * L[1] - up[1] * L[0]))
    T2 = (L[1] * T1[2] - L[2] * T1[1], L[2] * T1[0] - L[0] * T1[2], L[0] * T1[1] - L[1] * T1[0])
    (a, b, c), (d, e, f), (g, h, i) = M
    world = []
    smap = {}
    inv = 1.0 / shadow_px
    for (px, py, pz), nrm, m, pt in samples:
        X = a * px + b * py + c * pz
        Y = d * px + e * py + f * pz
        Z = g * px + h * py + i * pz
        world.append((X, Y, Z))
        if mats[m].albedo < 0:
            continue
        key_ = (int((X * T1[0] + Y * T1[1] + Z * T1[2]) * inv), int((X * T2[0] + Y * T2[1] + Z * T2[2]) * inv))
        hgt = X * L[0] + Y * L[1] + Z * L[2]
        if hgt > smap.get(key_, (-INF, -1))[0]:
            smap[key_] = (hgt, pt)
    for (X, Y, Z), (_, (nx, ny, nz), m, pt) in zip(world, samples):
        k = dist / (dist - Z)
        u = int(cx + scale * X * k)
        v = int(cy - scale * Y * k)
        if u < 0 or v < 0 or u >= W or v >= H:
            continue
        j = v * W + u
        depth = dist - Z
        if depth >= zb[j]:
            continue
        zb[j] = depth
        mt = mats[m]
        mat[j] = m
        part[j] = pt
        if mt.albedo < 0:
            lum[j] = -mt.albedo
            continue
        Nx = a * nx + b * ny + c * nz
        Ny = d * nx + e * ny + f * nz
        Nz = g * nx + h * ny + i * nz
        ln = math.sqrt(Nx * Nx + Ny * Ny + Nz * Nz) or 1.0
        Nx, Ny, Nz = Nx / ln, Ny / ln, Nz / ln
        if Nz < 0:
            Nx, Ny, Nz = -Nx, -Ny, -Nz
        if shade:
            lum[j] = shade(Nx, Ny, Nz, X, Y, Z)
            continue
        key_ = (int((X * T1[0] + Y * T1[1] + Z * T1[2]) * inv), int((X * T2[0] + Y * T2[1] + Z * T2[2]) * inv))
        occ, occ_part = smap.get(key_, (-INF, -1))
        lit = occ_part == pt or (X * L[0] + Y * L[1] + Z * L[2]) > occ - 0.012
        dif = max(0.0, Nx * L[0] + Ny * L[1] + Nz * L[2]) * (1.0 if lit else shadow_dim)
        fil = max(0.0, Nx * F[0] + Ny * F[1] + Nz * F[2]) * 0.35
        rm = (1.0 - Nz) ** 3 * rim
        sp = (max(0.0, Nx * Hk[0] + Ny * Hk[1] + Nz * Hk[2]) ** mt.shin * mt.spec) if lit else 0.0
        lum[j] = mt.albedo * (ambient + dif * 0.85 + fil) + rm + sp
        if falloff:
            lum[j] *= falloff(X, Y, Z)
    return Frame(cols, rows, sx, sy, zb, lum, mat, part)


class Frame:
    def __init__(self, cols, rows, sx, sy, zb, lum, mat, part):
        self.cols, self.rows, self.sx, self.sy = cols, rows, sx, sy
        self.W, self.H = cols * sx, rows * sy
        self.zb, self.lum, self.mat, self.part = zb, lum, mat, part

    def cell(self, r, c):
        W, sx, sy = self.W, self.sx, self.sy
        return [(v * W + u, u - c * sx, v - r * sy)
                for v in range(r * sy, r * sy + sy) for u in range(c * sx, c * sx + sx)]

    def grid(self, ramp, classify, edge_lo=0.14, edge_hi=0.8, flat=(), inner=None, pick=None):
        """List of rows; each row a list of (char, class) per cell."""
        out = []
        n = self.sx * self.sy
        for r in range(self.rows):
            row = []
            for c in range(self.cols):
                sub = self.cell(r, c)
                hit = [s for s in sub if self.part[s[0]] >= 0]
                cov = len(hit) / n
                if cov < edge_lo:
                    row.append((" ", None))
                    continue
                parts = {}
                for s in hit:
                    parts.setdefault(self.part[s[0]], []).append(s)
                front = min(parts, key=lambda p: sum(self.zb[s[0]] for s in parts[p]) / len(parts[p]))
                fr = parts[front]
                mats = {}
                for s in fr:
                    mats[self.mat[s[0]]] = mats.get(self.mat[s[0]], 0) + 1
                m = max(mats, key=mats.get)
                ch = None
                if m in flat:
                    if len(fr) < 0.3 * n:
                        row.append((" ", None))
                        continue
                    lum = sum(self.lum[s[0]] for s in fr) / len(fr)
                elif cov < edge_hi:
                    ch = edge_char(hit, self.sx, self.sy)
                    lum = sum(self.lum[s[0]] for s in hit) / len(hit)
                elif len(parts) > 1 and edge_lo * n <= len(fr) <= edge_hi * n and (inner is None or front in inner):
                    ch = edge_char(fr, self.sx, self.sy)
                    lum = sum(self.lum[s[0]] for s in fr) / len(fr)
                else:
                    lum = sum(self.lum[s[0]] for s in hit) / len(hit)
                if ch is None and pick:
                    row.append(pick(m, lum))
                elif ch is None:
                    k = min(len(ramp) - 1, max(1, int(lum * (len(ramp) - 1) + 0.5)))
                    row.append((ramp[k], classify(m, lum, False)))
                else:
                    row.append((ch, classify(m, lum, True)))
            out.append(row)
        return out


def edge_char(mask, sx, sy):
    """Line glyph for the boundary of the covered sub-pixels inside one cell."""
    # centroid of covered sub-pixels relative to the cell centre, in cell units (x: -.5..5, y: -.5..5)
    mx = sum((u + 0.5) / sx - 0.5 for _, u, _ in mask) / len(mask)
    my = sum((v + 0.5) / sy - 0.5 for _, _, v in mask) / len(mask)
    cov = len(mask) / (sx * sy)
    # covariance of the covered pixels gives the direction the edge runs in
    cxx = sum(((u + 0.5) / sx - 0.5 - mx) ** 2 for _, u, _ in mask) / len(mask)
    cyy = sum(((v + 0.5) / sy - 0.5 - my) ** 2 for _, _, v in mask) / len(mask)
    cxy = sum(((u + 0.5) / sx - 0.5 - mx) * ((v + 0.5) / sy - 0.5 - my) for _, u, v in mask) / len(mask)
    # the offset of the centroid points from the edge into the shape
    gx, gy = mx, my * 2.0          # cells are twice as tall as wide
    if abs(gx) < 0.02 and abs(gy) < 0.02:
        # thin structure through the middle: use its own orientation
        ang = 0.5 * math.degrees(math.atan2(2 * cxy * 2.0, cxx - cyy * 4.0))
        a = ang % 180
        if a < 22.5 or a >= 157.5:
            return "-"
        if a < 67.5:
            return "\\"
        if a < 112.5:
            return "|"
        return "/"
    ang = math.degrees(math.atan2(gy, gx)) % 180
    if ang < 22.5 or ang >= 157.5:
        return "|"
    if 67.5 <= ang < 112.5:
        near_far_side = cov < 0.35 if my > 0 else cov > 0.65
        if 0.35 <= cov <= 0.65:
            return "-"
        return "_" if near_far_side else "¯"
    return "/" if ang < 67.5 else "\\"
