# DOORSPEN - Doors and Penguins

## Problem

Vendors at an exhibition hall each support either the Doors or the Penguin operating system, and their rectangular booths are already placed inside a 15000 by 15000 hall without overlapping or touching. Decide for every case whether one straight wall, not touching any booth, can separate the two groups. Each case starts with `D P`, then `D` and `P` booth lines `x1 y1 x2 y2` (southwest and northeast corners); `0 0` ends the input. For each case print `Case k: It is possible to separate the two groups of vendors.` or the `not possible` variant, with a blank line between cases. The limits are `1 <= D, P <= 500`, coordinates up to the hall size, 1 s time and 50000 B of source.

## Idea

A single straight wall is a line, and a line separates the two groups exactly when it strictly separates their unions of booths. For compact sets that is equivalent to the two **convex hulls** being disjoint, so the problem reduces to a convex-polygon intersection test.

The hull of each group is the hull of all its booth corners. Two convex polygons `A` and `B` intersect iff the origin lies in the Minkowski difference `A - B`, so the solution builds that difference by merging the angle-sorted edge vectors of `A` and of `-B` (both counter-clockwise), then tests the origin against every edge.

## Why It Works

- If a wall separates the groups, every booth lies strictly on one side, and a convex combination of booth points stays in the same open half-plane; the hulls are therefore disjoint.
- Conversely, two disjoint compact convex sets admit a strictly separating line, and that line touches no booth because every booth is inside its hull. Touching hulls admit no strictly separating line, matching the rule that the wall may be arbitrarily close but must not touch a booth.
- `A` intersects `B` iff `0` is in `A - B`: a point shared by both sets gives `a - b = 0`, and any `a - b = 0` is a shared point.
- For a counter-clockwise convex polygon, the origin is inside or on the boundary iff every edge has it on the left: `cross(v[i], v[i+1]) >= 0`. A negative value is a proven separating direction; all non-negative values mean intersection or touch.
- Merging edges by polar angle is exact integer work: the cross product orders the two already-sorted edge lists, and equal directions are summed.

## Code

Convex hull with the monotone chain, dropping collinear points:

```cpp
  std::sort(points.begin(), points.end(), pointLess);
  points.erase(std::unique(points.begin(), points.end(), pointEqual), points.end());
  int count = static_cast<int>(points.size());
  if (count <= 2) return points;
  std::vector<Point> hull(static_cast<size_t>(2 * count));
  int size = 0;
  for (int index = 0; index < count; index++) {
    while (size >= 2 &&
           cross(subtract(hull[size - 1], hull[size - 2]),
                 subtract(points[index], hull[size - 2])) <= 0) {
      size--;
    }
    hull[size++] = points[index];
  }
```

Minkowski difference by merging the edge vectors of the two hulls:

```cpp
      Point firstEdge = subtract(first[(firstIndex + 1) % firstCount], first[firstIndex]);
      Point secondEdge = subtract(second[(secondIndex + 1) % secondCount], second[secondIndex]);
      long long area = cross(firstEdge, secondEdge);
      if (area > 0 || (area == 0 && dot(firstEdge, secondEdge) < 0)) {
        edge = firstEdge;
        firstIndex++;
      } else if (area < 0) {
        edge = secondEdge;
        secondIndex++;
      } else {
        edge = add(firstEdge, secondEdge);
        firstIndex++;
        secondIndex++;
      }
```

Origin test against the difference polygon:

```cpp
static bool containsOrigin(const std::vector<Point> &polygon) {
  int count = static_cast<int>(polygon.size());
  for (int index = 0; index < count; index++) {
    if (cross(polygon[index], polygon[(index + 1) % count]) < 0) return false;
  }
  return true;
}
```

## Complexity

With `h_D` and `h_P` hull vertices (`h <= 4 * 500`), one case costs `O((D + P) log(D + P))` for sorting the corners, `O(h_D + h_P)` for the merged difference and the origin test, and `O(D + P)` memory. All arithmetic is 64-bit integer, exact for coordinates up to 15000.
