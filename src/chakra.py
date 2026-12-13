#!/usr/bin/env python3
"""
Sudarshana (Nila) Chakra for a home temple - parametric, 3D-printable.

Parts:  wheel (standard or garland variant), base, optional mast.
Units:  millimetres.  Wheel centre is the origin, +Y is up, +Z faces the viewer,
        the flat back of the wheel is Z = 0 (this face goes on the print bed).

Usage:  python3 chakra.py [--scale 1.0] [--out out]
Needs:  pip install -r requirements.txt
"""
import argparse, json, math, os
import numpy as np
from shapely.geometry import Point, Polygon, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient
import manifold3d as m3
import trimesh

# ----------------------------------------------------------------- parameters
P = dict(
    N=8,            # spokes (ara) - and flames (jvala). Puri Nila Chakra = 8
    R_o=45.0,       # rim (nemi) outer radius
    R_i=36.0,       # rim inner radius
    T=4.0,          # back-plate thickness
    hub_r=11.0,     # hub (nabhi) radius
    flame_len=15.0, # radial reach of each flame beyond the rim
    tip_r=0.9,      # smallest tip radius anywhere (durability / printability)
    finial_h=24.0,  # teardrop loop above the rim
    neck=12.0,      # visible neck between rim and base
    tenon_w=14.0, tenon_len=12.5,
    fit=0.2,        # clearance per side, tenon in base slot
    base_h=34.0, base_r=32.0, base_top_r=17.0,
    mast_d=2.0,     # brass rod or printed mast
    mast_above=60.0,
    eyelet_d=2.6,   # garland variant thread holes
)

ARC = 48  # segments per quarter circle


def circ(x, y, r):
    return Point(x, y).buffer(r, ARC)


def tapered(points):
    """Union of tapered capsules through (x, y, r) control points (smoothed)."""
    pts = np.array(points, float)
    t = np.linspace(0, 1, len(pts))
    tt = np.linspace(0, 1, 40)
    # smooth interpolation (Catmull-Rom-like via cubic on each coordinate)
    from numpy.polynomial import polynomial as Pn
    deg = min(4, len(pts) - 1)
    xs, ys, rs = [Pn.polyval(tt, Pn.polyfit(t, pts[:, i], deg)) for i in range(3)]
    rs = np.maximum(rs, P['tip_r'])
    parts = []
    for i in range(len(tt) - 1):
        a = circ(xs[i], ys[i], rs[i]); b = circ(xs[i + 1], ys[i + 1], rs[i + 1])
        parts.append(a.union(b).convex_hull)
    return unary_union(parts)


def lens(r0, r1, w_mid, w_end):
    """Leaf-shaped spoke pointing along +Y from r0 to r1."""
    n = 40
    ys = np.linspace(r0, r1, n)
    s = (ys - r0) / (r1 - r0)
    w = w_end + (w_mid - w_end) * np.sin(np.pi * s) ** 1.2
    left = [(-w[i] / 2, ys[i]) for i in range(n)]
    right = [(w[i] / 2, ys[i]) for i in range(n)][::-1]
    return Polygon(left + right)


def rot(g, clock_deg):
    """Rotate clockwise from 12 o'clock about the wheel centre."""
    return affinity.rotate(g, -clock_deg, origin=(0, 0))


def flame_local():
    """One flame. Local frame: origin on rim, +Y radial out, +X = 'toward the top'."""
    L = P['flame_len'] / 15.0
    main = tapered([(0, -1.5, 4.8), (0.4, 3.5 * L, 4.3), (1.8, 8 * L, 3.3),
                    (4.2, 11.6 * L, 2.2), (6.8, 13.9 * L, 1.3), (9.0, 15 * L, 0.9)])
    counter = tapered([(-1.5, -1.0, 3.6), (-3.6, 3.2 * L, 2.9), (-5.6, 6.2 * L, 2.0),
                       (-7.0, 8.8 * L, 1.3), (-7.6, 11.0 * L, 0.9)])
    return main, counter


def build_2d(garland=False):
    """Return list of relief layers: (name, polygon, z0, z1, chamfer)."""
    N, Ro, Ri, T = P['N'], P['R_o'], P['R_i'], P['T']
    step = 360.0 / N
    L = []

    rim = circ(0, 0, Ro).difference(circ(0, 0, Ri))
    hub = circ(0, 0, P['hub_r'])
    spoke = lens(P['hub_r'] - 2, Ri + 1.5, 6.8, 3.4)
    spokes = unary_union([rot(spoke, i * step) for i in range(N)])
    ridge = lens(P['hub_r'] + 0.5, Ri - 0.5, 3.4, 1.8)
    ridges = unary_union([rot(ridge, i * step) for i in range(N)])

    # flames sit between the spokes, mirrored left/right so that every one
    # leans up toward the mast (as the rim figures do on the Puri chakra)
    main, counter = flame_local()
    fl = unary_union([main, counter])
    flames = []
    for k in range(N // 2):
        th = (k + 0.5) * step                       # clock angle on the right side
        g = affinity.scale(fl, xfact=-1, origin=(0, 0))   # +X local -> anticlockwise (up)
        g = affinity.translate(g, 0, Ro - 1.0)
        g = rot(g, th)
        flames += [g, affinity.scale(g, xfact=-1, origin=(0, 0))]
    flames = unary_union(flames)

    # finial: open teardrop loop on top of the rim, mast passes behind it
    fh = P['finial_h']
    y0 = Ro - 0.5
    tear = tapered([(0, y0 + 7.6, 8.2), (0, y0 + 12, 6.8), (0, y0 + 16.5, 4.4),
                    (0, y0 + 20, 2.9), (0, y0 + fh - 2.5, 2.5)])
    collar = box(-6.5, Ro - 1.5, 6.5, Ro + 2.4).buffer(1.0, ARC)
    hole = tear.buffer(-2.9, ARC)
    hole = hole.intersection(box(-20, y0 + 4.6, 20, y0 + fh - 7.0))
    finial = tear.union(collar).difference(hole)

    # neck + flange (sits on the base) + tenon (inside the base)
    yb = -Ro
    neck = unary_union([
        Polygon([(-6.5, yb + 1.5), (6.5, yb + 1.5), (4.6, yb - 3.5), (-4.6, yb - 3.5)]),
        circ(0, yb - 5.6, 5.4),
        Polygon([(-4.4, yb - 7.5), (4.4, yb - 7.5), (8.5, yb - P['neck'] + 2.4), (-8.5, yb - P['neck'] + 2.4)]),
        box(-10.5, yb - P['neck'], 10.5, yb - P['neck'] + 2.6),
    ]).buffer(0.6, ARC).buffer(-0.6, ARC)
    tw = P['tenon_w']
    tenon = box(-tw / 2, yb - P['neck'] - P['tenon_len'], tw / 2, yb - P['neck'] + 0.5)

    body = unary_union([rim, hub, spokes, flames, finial, neck])
    L.append(('body', body, 0, T, 0.6))
    L.append(('tenon', tenon, 0, T, 0.0))

    # relief
    L.append(('rim_outer', circ(0, 0, Ro - 0.9).difference(circ(0, 0, Ro - 3.1)), T, T + 1.3, 0.5))
    L.append(('rim_inner', circ(0, 0, Ri + 3.1).difference(circ(0, 0, Ri + 0.9)), T, T + 1.3, 0.5))
    L.append(('spoke_ridges', ridges.difference(circ(0, 0, P['hub_r'] - 0.2)), T, T + 1.5, 1.0))
    L.append(('hub_ring', circ(0, 0, P['hub_r'] - 0.7).difference(circ(0, 0, P['hub_r'] - 3.0)), T, T + 1.6, 0.5))
    L.append(('flame_pillow', flames.difference(circ(0, 0, Ro + 0.6)).buffer(-1.3, ARC), T, T + 1.2, 0.7))
    L.append(('finial_band', finial.difference(circ(0, 0, Ro + 0.3)).buffer(-0.85, ARC), T, T + 1.2, 0.5))
    L.append(('neck_bulb', circ(0, yb - 5.6, 4.2), T, T + 1.6, 'dome'))
    L.append(('neck_flange', box(-9.6, yb - P['neck'] + 0.7, 9.6, yb - P['neck'] + 1.9).buffer(0.4), T, T + 0.9, 0.4))

    rb = (Ro + Ri) / 2
    studs = [affinity.translate(circ(0, 0, 3.2), rb * math.sin(math.radians(i * step)),
                                rb * math.cos(math.radians(i * step))) for i in range(N)]
    holes = []
    if garland:
        e = P['eyelet_d'] / 2
        for s in studs:
            c = s.centroid
            if abs(c.x) < 1e-6:            # skip top/bottom (mast groove, neck)
                L.append(('stud', s, T, T + 2.2, 'dome'))
                continue
            L.append(('eyelet', s, T, T + 1.5, 0.5))
            holes.append(circ(c.x, c.y, e))
        L.append(('hub_eyelet', circ(0, 0, 5.2), T, T + 2.0, 0.6))
        holes.append(circ(0, 0, e))
    else:
        for s in studs:
            L.append(('stud', s, T, T + 2.2, 'dome'))
        L.append(('hub_dome', circ(0, 0, 6.6), T, T + 3.2, 'dome'))
    return L, holes


def slices(layer, dz=0.2):
    """Expand a layer into (polygon, z_bottom, z_top) slabs incl. chamfer / dome."""
    name, poly, z0, z1, ch = layer
    out = []
    if ch == 'dome':
        h = z1 - z0
        r = math.sqrt(poly.area / math.pi)
        n = max(2, int(round(h / dz)))
        for i in range(n):
            zt = z0 + h * (i + 1) / n
            f = (i + 0.5) / n                       # 0 base -> 1 top
            inset = r * (1 - math.sqrt(max(0.0, 1 - f ** 2)))   # elliptical cap
            g = poly.buffer(-inset, ARC)
            if not g.is_empty:
                out.append((g, z0, zt))
        return out
    if not ch:
        return [(poly, z0, z1)]
    n = max(1, int(round(ch / dz)))
    out.append((poly, z0, z1 - ch))
    for i in range(n):
        g = poly.buffer(-ch * (i + 0.5) / n, ARC)
        if not g.is_empty:
            out.append((g, z0, z1 - ch + ch * (i + 1) / n))
    return out


def to_cs(poly):
    polys = [poly] if isinstance(poly, Polygon) else list(poly.geoms)
    rings = []
    for p in polys:
        if p.is_empty or not isinstance(p, Polygon):
            continue
        p = orient(p, 1.0)
        rings.append(np.array(p.exterior.coords)[:-1])
        for i in p.interiors:
            rings.append(np.array(i.coords)[:-1])
    return m3.CrossSection(rings)


def extrude(poly, z0, z1):
    return m3.Manifold.extrude(to_cs(poly), z1 - z0).translate((0, 0, z0))


def build_wheel(garland=False):
    layers, holes = build_2d(garland)
    slabs = [s for l in layers for s in slices(l)]
    solid = m3.Manifold.batch_boolean([extrude(*s) for s in slabs], m3.OpType.Add)
    cut = []
    for h in holes:
        cut.append(extrude(h, -1, 20))
    # mast groove in the back: rim top -> finial apex
    g = P['mast_d'] + 0.3
    groove = box(-g / 2, P['R_i'] + 0.8, g / 2, P['R_o'] + P['finial_h'] + 2)
    cut.append(extrude(groove, -1, g))
    solid = solid - m3.Manifold.batch_boolean(cut, m3.OpType.Add)
    return solid, slabs, layers


def base_profile():
    R, H, Rt = P['base_r'], P['base_h'], P['base_top_r']
    return [(0, 0), (R - 0.8, 0), (R, 0.8), (R, 4.0), (R - 0.8, 4.8), (R - 2.4, 4.8),
            (R - 2.4, 6.6), (R - 3.2, 7.4), (R - 4.4, 7.4), (Rt - 1.6, H - 5.0),
            (Rt, H - 4.2), (Rt, H - 0.8), (Rt - 0.8, H), (0, H)]


def build_base():
    prof = base_profile()
    cs = m3.CrossSection([np.array(prof)])
    base = cs.revolve(192)                       # revolves about Y, Y -> Z
    f = P['fit']
    slot = box(-P['tenon_w'] / 2 - f, -P['T'] / 2 - f, P['tenon_w'] / 2 + f, P['T'] / 2 + f)
    d = P['tenon_len'] + 0.6
    base = base - extrude(slot, P['base_h'] - d, P['base_h'] + 1)
    # self-supporting ballast pocket (45 deg cone) under the slot
    pr = 15.0
    pocket = m3.CrossSection([np.array([(0, -1), (pr, -1), (pr, 2.5), (0, 2.5 + pr)])]).revolve(96)
    return base - pocket


def build_mast():
    d = P['mast_d']
    glue = P['R_o'] + P['finial_h'] - P['R_i'] - 1.0
    Ln = glue + P['mast_above']
    shaft = box(-d / 2, 0, d / 2, Ln)
    tip = Polygon([(-d / 2, Ln - 0.5), (-2.4, Ln + 3.5), (0, Ln + 10), (2.4, Ln + 3.5), (d / 2, Ln - 0.5)])
    return extrude(unary_union([shaft, tip]).buffer(0.25).buffer(-0.25), 0, d), Ln + 10


def mesh_of(man):
    m = man.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(m.vert_properties)[:, :3], faces=np.asarray(m.tri_verts), process=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--out', default='out')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    report = {}
    parts = {}
    w, slabs, layers = build_wheel(False); parts['chakra_wheel_standard'] = w
    wg, slabs_g, _ = build_wheel(True);    parts['chakra_wheel_garland'] = wg
    parts['chakra_base'] = build_base()
    mast, mast_len = build_mast();         parts['chakra_mast_addon'] = mast
    for name, man in parts.items():
        t = mesh_of(man)
        if a.scale != 1.0:
            t.apply_scale(a.scale)
        t.export(os.path.join(a.out, name + '.stl'))
        report[name] = dict(watertight=bool(t.is_watertight), volume_cm3=round(t.volume / 1000, 2),
                            bbox_mm=[round(float(x), 1) for x in t.extents],
                            com=[round(float(x), 2) for x in t.center_mass], tris=len(t.faces))
    report['mast_len'] = mast_len
    json.dump(report, open(os.path.join(a.out, 'report.json'), 'w'), indent=1)
    print(json.dumps(report, indent=1))
    return slabs, slabs_g, layers


if __name__ == '__main__':
    main()
