# CH3D — Convex Hull 3D (SPOJ)

https://www.spoj.com/problems/CH3D/

## Problem

Given t separate clouds of points in 3D, compute the surface area and the volume of the convex hull of each cloud.

The input starts with t. Each test starts with N, then N lines with three real coordinates. The output has one line per test with two real numbers: the surface area first, then the volume, each with precision 0.01.

| Quantity | Value |
|----------|-------|
| Test cases t | ≤ 100 |
| Points per test N | 10 ≤ N ≤ 1000 |
| Coordinates | −10.0 ≤ Xi, Yi, Zi ≤ 10.0 |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Output precision | 0.01 |

Sample input:
```
1
10
0.00000 0.00000 0.00000
1.00000 0.00000 0.00000
0.00000 1.00000 0.00000
0.00000 0.00000 1.00000
1.00000 1.00000 0.00000
1.00000 0.00000 1.00000
0.00000 1.00000 1.00000
1.00000 1.00000 1.00000
0.50000 0.50000 0.50000
0.66666 0.77777 0.88888
```

Sample output:
```
6.0000 1.0000
```

The hull of the sample is the unit cube. The last two points sit inside it, so they do not change the answer.

## Idea

Grow the hull one point at a time. When a new point pokes out of the current hull, only the patch of faces facing it must be replaced. Picture a balloon wrapped around a growing set of pins: a new pin stretches the patch it touches and leaves the far side alone.

The program keeps a list of oriented triangular faces. For each new point it finds every face whose plane the point is in front of, deletes that patch, and joins the boundary loop of the patch to the point. This is an incremental 3D convex hull. Each point costs one scan of the current faces, at most 2N − 4, so a test costs O(N²).

The direct method tries every triple of points as a face and checks every other point against its plane. That costs O(N⁴) per test, far too slow for N = 1000.

## Why It Works

1. A triangle is on the hull exactly when every point lies on one side of its plane. The plane through a, b, c has normal `n = (b - a) × (c - a)`, and the side of a point q is `s = n · (q - a)`.
2. Faces are stored with an outward normal, so a point is outside a face when `s > 0`. A small tolerance treats roundoff and exactly coplanar points as "on the plane".
3. The faces visible from one outside point form a single connected patch. The edges between that patch and the rest of the hull form one closed loop, the horizon.
4. Removing the patch and joining every horizon edge to the new point closes the surface again. The result is the hull of the old points plus the new point.
5. A point that sees no face is already inside or on the hull, so it is skipped. This is how interior points and repeated points cost nothing.
6. Area is the sum of the triangle areas. Volume is the sum of the signed volumes of the tetrahedra formed with any interior point o. All terms are positive, so the sum has no cancellation.
7. A flat input has no volume. The program prints zeros for it.

| Term | Formula | Cost |
|------|---------|------|
| Face side | `s = n · (q - a)`, `n = (b - a) × (c - a)` | O(1) |
| Visibility scan | one side test per live face | O(F) |
| Horizon | one loop over the visible patch edges | O(H) |
| Surface area | `Σ ½ · |(b - a) × (c - a)|` | O(F) |
| Volume | `Σ (a - o) · ((b - o) × (c - o)) / 6` | O(F) |

Worked example with the sample. The eight corner points form a unit cube, and the two remaining points are inside. Each cube face is a unit square, so the area is 6 × 1 = 6. Take o as the cube center (0.5, 0.5, 0.5). Each face forms a pyramid of base 1 and height 0.5, so its volume is 1 × 0.5 / 3 = 0.166667. Six such pyramids give 1.000000. The printed line is `6.0000 1.0000`.

## Code

Plane and side test. Every face stores its normal and plane offset; the side test is then three multiplications and a subtraction.
```cpp
double sideOf(const Face &face, const Vec3 &p) {
  return face.normalX * p.x + face.normalY * p.y + face.normalZ * p.z
         - face.planeOffset;
}
```

Visibility scan. A point is outside only when the side is above the tolerance. Faces at or below it are kept, which includes coplanar faces.
```cpp
  for (int f = 0; f < slotCount; f++) {
    if (!slotAlive[f]) continue;
    if (sideOf(faceSlot[f], p) > EPS) {
      visibleMark[f] = 1;
      visibleFaces.push_back(f);
    }
  }
```

Horizon walk. The horizon edges are stored by their start vertex, so the loop can be followed from one edge to the next until it returns to the first.
```cpp
  int cursor = 0;
  for (int step = 0; step < horizonCount; step++) {
    if (used[cursor]) return false;
    used[cursor] = 1;
    order.push_back(cursor);
    int end = horizon[cursor].end;
    if (edgeStartStamp[end] != currentStamp) return false;
    cursor = edgeStartIndex[end];
  }
  if (cursor != 0) return false;
```

New faces. Each horizon edge (start, end) becomes the triangle (start, end, point). The three neighbor links point at the outside face and at the two adjacent new triangles.
```cpp
    face.vertex[0] = entry.start;
    face.vertex[1] = entry.end;
    face.vertex[2] = index;
    face.neighbour[0] = entry.outsideFace;
    face.neighbour[1] = newFaceIndex[order[(k + 1) % horizonCount]];
    face.neighbour[2] =
        newFaceIndex[order[(k + horizonCount - 1) % horizonCount]];
```

Area and volume. The center o is the average of all input points, which lies strictly inside a 3D hull. Every tetrahedron then has positive volume.
```cpp
    area += 0.5 * (b - a).cross(c - a).length();
    volume += (a - center).dot((b - center).cross(c - center)) / 6.0;
```

## Complexity

| Phase | Time | Space |
|-------|------|-------|
| Read one test | O(N) | O(N) |
| Build the first tetrahedron | O(N) | O(1) |
| Insert N points | O(N²) worst | O(N) |
| Area and volume | O(F) = O(N) | O(1) |
| One test | O(N²) | O(N) |
| All tests | O(t · N²) worst | O(N) |

F is the number of live faces, at most 2N − 4. The face scan dominates each insertion. Memory holds the points, the faces and three small arrays.

The naive triple enumeration costs O(N⁴) per test, which is about 10¹² checks for N = 1000.
