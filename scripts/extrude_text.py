#!/usr/bin/env python3
"""Export actual contour-extruded text as OBJ. Requires numpy, fonttools, shapely, mapbox-earcut."""
import argparse
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
import mapbox_earcut as earcut
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely import make_valid

class OutlinePen(BasePen):
    def __init__(self, glyphs, units):
        super().__init__(glyphs)
        self.units, self.rings, self.current = units, [], []
    def _moveTo(self, p):
        self.current = [np.asarray(p, dtype=float) / self.units]
    def _lineTo(self, p):
        self.current.append(np.asarray(p, dtype=float) / self.units)
    def _qCurveToOne(self, b, c):
        a = self.current[-1]
        b, c = (np.asarray(p, dtype=float) / self.units for p in (b, c))
        for t in np.linspace(0.125, 1, 8):
            self.current.append((1-t)**2*a + 2*(1-t)*t*b + t*t*c)
    def _curveToOne(self, b, c, d):
        a = self.current[-1]
        b, c, d = (np.asarray(p, dtype=float) / self.units for p in (b, c, d))
        for t in np.linspace(0.1, 1, 10):
            self.current.append((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d)
    def _closePath(self):
        if len(self.current) > 2:
            self.rings.append(np.asarray(self.current))
        self.current = []
    def _endPath(self):
        self._closePath()

def polygons(g):
    if g.geom_type == "Polygon":
        return [g]
    return [p for v in getattr(g, "geoms", []) for p in polygons(v)]

def create_mesh(text, font_path, font_index=0, thickness=0.09, tracking=0.025):
    font = TTFont(font_path, fontNumber=font_index)
    glyphs, cmap, units = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    @lru_cache(maxsize=1024)
    def glyph(ch):
        if ord(ch) not in cmap:
            raise ValueError(f"Font lacks character {ch!r}; choose a font that supports all text.")
        name = cmap[ord(ch)]
        pen = OutlinePen(glyphs, units); glyphs[name].draw(pen)
        shape = None
        for ring in pen.rings:
            poly = Polygon(ring)
            if not poly.is_valid:
                poly = make_valid(poly)
            if not poly.is_empty:
                shape = poly if shape is None else shape.symmetric_difference(poly)
        return ([orient(p, sign=1) for p in polygons(shape)] if shape is not None else []), glyphs[name].width/units

    triangles, normals = [], []
    def add(points, n):
        triangles.append(points); normals.append(n)
    xoff = 0.0
    for ch in text:
        parts, advance = glyph(ch)
        for p in parts:
            if p.area < 1e-8:
                continue
            rings = [np.asarray(p.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in p.interiors]
            verts = np.vstack(rings)
            ends = np.cumsum([len(r) for r in rings], dtype=np.uint32)
            idx = earcut.triangulate_float64(np.ascontiguousarray(verts, dtype=np.float64), ends)
            for trip in idx.reshape(-1, 3):
                xy = verts[trip]
                if np.linalg.det(np.stack((xy[1]-xy[0], xy[2]-xy[0]))) < 0:
                    xy = xy[::-1]
                add([(x+xoff, y, thickness) for x,y in xy], (0,0,1))
                add([(x+xoff, y, 0) for x,y in xy[::-1]], (0,0,-1))
            for ring in (p.exterior, *p.interiors):
                pts = np.asarray(ring.coords)
                for a,b in zip(pts[:-1], pts[1:]):
                    dx,dy = b-a
                    length = math.hypot(dx,dy)
                    if length < 1e-8:
                        continue
                    n = (dy/length,-dx/length,0)
                    p0,p1 = (a[0]+xoff,a[1],0),(b[0]+xoff,b[1],0)
                    p2,p3 = (b[0]+xoff,b[1],thickness),(a[0]+xoff,a[1],thickness)
                    add([p0,p1,p2], n); add([p0,p2,p3], n)
        xoff += advance+tracking
    if not triangles:
        raise ValueError("The text did not contain any visible glyphs.")
    v = np.asarray(triangles, dtype=float)
    flat = v.reshape(-1, 3)
    flat[:, :2] -= (flat[:, :2].min(0)+flat[:, :2].max(0))/2
    return v, np.asarray(normals)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", required=True)
    ap.add_argument("--font", required=True, type=Path, help="Local authorized font file (TTF, OTF, TTC)")
    ap.add_argument("--font-index", type=int, default=0, help="Face index for TTC font collection")
    ap.add_argument("--thickness", type=float, default=0.09, help="Extrusion depth in em units")
    ap.add_argument("--tracking", type=float, default=0.025)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    if not 0 < a.thickness <= 1:
        ap.error("--thickness must be in (0,1]")
    if not a.font.is_file():
        ap.error("Font file does not exist")
    v,n = create_mesh(a.text, a.font, a.font_index, a.thickness, a.tracking)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with a.output.open("w", encoding="utf-8") as f:
        f.write("# Native extruded typography; normalized em; front = +Z\n")
        for t in v:
            for x,y,z in t:
                f.write(f"v {x:.8f} {y:.8f} {z:.8f}\n")
        for x,y,z in n:
            f.write(f"vn {x:.8f} {y:.8f} {z:.8f}\n")
        for i in range(len(v)):
            a1 = i*3+1; j=i+1
            f.write(f"f {a1}//{j} {a1+1}//{j} {a1+2}//{j}\n")
    print(f"{a.output}: {len(v)} triangles, depth {a.thickness} em")

if __name__ == "__main__":
    main()
