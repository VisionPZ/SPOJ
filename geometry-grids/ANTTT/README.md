# ANTTT - Ant on the sticks (SPOJ)

<https://www.spoj.com/problems/ANTTT/>

## Problem

n straight sticks (line segments) lie on the ground. The Ant walks along a stick and may switch to another stick only where the two intersect or touch. For each query (x, y) decide whether the Ant can travel from stick x to stick y.

| item | bound |
|---|---|
| tests t | up to 100 |
| sticks n | up to 1000 |
| queries m | up to 1000 |
| coordinates | -10000 to 10000 |

## Idea

Two sticks are neighbours when they share at least one point, so the answer to a query is connectivity in the segment intersection graph. A disjoint-set forest unions every intersecting pair once, and each query becomes a comparison of two representatives.

Intersection is decided with exact integer orientation tests: bounding boxes reject disjoint pairs, opposite orientation signs on both segments prove a proper crossing, and a zero orientation plus a bounding-box containment check covers touching, collinear overlap and degenerate point sticks.

## Why It Works

1. The set of sticks the Ant can reach from x is exactly the connected component of x in the intersection graph.
2. Union-find keeps those components: after all intersecting pairs are unioned, `find(x) == find(y)` holds iff some chain of pairwise intersecting sticks joins x and y.
3. Orientation signs are exact in 64-bit integers: `d1*d2 < 0` on both segments means the segments properly cross, and a zero with the endpoint inside the other bounding box means they touch.
4. Bounding-box rejection only removes pairs whose projections on x or y are disjoint, and such segments cannot share a point.

## Code

```cpp
    if (first.maxX < second.minX || second.maxX < first.minX ||
        first.maxY < second.minY || second.maxY < first.minY) {
        return false;
    }
```

```cpp
    if (d1 != 0 && d2 != 0 && d3 != 0 && d4 != 0) {
        return true;
    }
```

```cpp
                if (groups.find(i) == groups.find(j)) {
                    continue;
                }
                if (intersect(segments[i], segments[j])) {
                    groups.unite(i, j);
                    --components;
                }
```

## Complexity

| phase | time | space |
|---|---|---|
| pairwise intersections | O(n^2) | O(n) |
| queries | O(m alpha(n)) | O(n) |

| measure | Big O |
|---|---|
| time | O(n^2 + m alpha(n)) per test |
| space | O(n) |
