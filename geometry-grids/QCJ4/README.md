# QCJ4 - Minimum Diameter Circle (SPOJ)

<https://www.spoj.com/problems/QCJ4/>

## Problem

Given n points in the plane, print the diameter of the smallest circle that
encloses all of them, rounded to two decimal places. A point on the circle
counts as inside.

| item | bound |
|---|---|
| n | 1 to 300 |
| x, y | 0 to 1000, integers |

Sample:

```
4
1 1
1 0
0 1
0 0
```

Output:

```
1.41
```

## Idea

The smallest enclosing circle is fixed by one, two or three of the points, so
the incremental algorithm keeps it as a small set of boundary indices. Point i
is tested against the current circle; when it falls outside, it becomes a
boundary point and the two inner loops rebuild the circle while pinning it.
All containment tests are exact integer predicates: a point lies in the circle
with diameter ab when `(p-a)·(p-b) <= 0` (Thales), and in the circumcircle of
abc when the incircle determinant has the same sign as the orientation of the
triangle. The diameter itself is never taken from a center: for a pair it is
`|ab|`, and for a triple it is `abc / (2A)`, squared as
`|ab|²|ac|²|bc|² / cross²`.

## Why It Works

1. Invariant: after point i is processed the stored circle is the smallest
   circle enclosing points 0..i. A point inside changes nothing; an outside
   point must lie on the boundary of the new smallest circle, which is why it
   is pinned and the earlier points are rescanned.
2. Both predicates are exact. `(p-a)·(p-b) <= 0` is the diameter-circle test by
   Thales' theorem, and the incircle determinant is evaluated in `__int128`, so
   no epsilon decides a case.
3. For three non-collinear boundary points the circumcircle is the smallest
   enclosing circle of the triangle; for collinear points it is replaced by the
   diameter circle of the farthest pair.
4. Squared diameters avoid square roots until the final print: for a
   circumradius `R = abc/(4A)` the diameter is `abc/(2A)`, and `2A` is exactly
   the integer cross product.

## Code

```cpp
  if (circle.kind == 1) {
    const Point& a = points[circle.first];
    const Point& b = points[circle.second];
    return (point.x - a.x) * (point.x - b.x) + (point.y - a.y) * (point.y - b.y) <= 0;
  }
  const Point& a = points[circle.first];
  const Point& b = points[circle.second];
  const Point& c = points[circle.third];
  long long orientation = cross(a, b, c);
  __int128 determinant = incircle(a, b, c, point);
  return determinant * orientation >= 0;
```

```cpp
        if (cross(points[i], points[j], points[k]) == 0) {
          long long dIJ = dist2(points[i], points[j]);
          long long dIK = dist2(points[i], points[k]);
          long long dJK = dist2(points[j], points[k]);
          if (dIJ >= dIK && dIJ >= dJK) {
            circle = Circle{1, i, j, 0};
          } else if (dIK >= dJK) {
            circle = Circle{1, i, k, 0};
          } else {
            circle = Circle{1, j, k, 0};
          }
        } else {
          circle = Circle{2, i, j, k};
        }
```

```cpp
    long long m1 = dist2(a, b);
    long long m2 = dist2(a, c);
    long long m3 = dist2(b, c);
    long long area = cross(a, b, c);
    long long numerator = m1 * m2 * m3;
    long long denominator = area * area;
    diameter = std::sqrt(static_cast<double>(numerator) / static_cast<double>(denominator));
```

## Complexity

| measure | value |
|---|---|
| time | O(n³) worst case, O(n) expected |
| space | O(n) |

With n ≤ 300 the cubic bound is a few million exact predicate evaluations.
