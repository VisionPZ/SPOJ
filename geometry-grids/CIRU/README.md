# CIRU - Circle (SPOJ)

<https://www.spoj.com/problems/CIRU/>

## Problem

Given N circles by center and radius, print the area of their union with 3 digits after the decimal point.

| item | bound |
|---|---|
| N | 1 to 1000 |
| Xi, Yi | -1000 to 1000 |
| Ri | 0 to 1000 |

A radius of 0 is a single point. Sample:

```
3
0 0 1
0 0 1
100 100 1
```

Output:

```
6.283
```

## Idea

The boundary of the union is made of arcs of the input circles that no other circle covers. For circle i and an overlapping circle j at distance d, the part of i's boundary hidden by j is the angular interval `[theta - alpha, theta + alpha]`, where `theta` is the direction from i's center to j's center and `alpha = acos((d^2 + ri^2 - rj^2) / (2 d ri))`. Merge all hidden intervals of a circle, and integrate `½(x dy - y dx)` along each uncovered arc with Green's theorem; the total over all circles is the union area. Circles contained in another circle are discarded first, and containment and overlap are decided with exact integer comparisons on `d^2`.

## Why It Works

1. A point on circle i's boundary belongs to the union boundary exactly when it is outside every other circle, so the visible set is the complement of the merged hidden intervals.
2. Every boundary component is traversed counterclockwise around the union, so Green's theorem gives `area = ∮ ½(x dy - y dx)` over exactly the visible arcs.
3. On an arc `x = cx + r cos t`, `y = cy + r sin t`, the integrand is `½(r^2 + cx r cos t + cy r sin t) dt`, whose integral from a to b is `½(r^2(b-a) + cx r(sin b - sin a) - cy r(cos b - cos a))`.
4. `d^2 >= (ri+rj)^2` means no overlap and `d^2 <= (rj-ri)^2` with `rj >= ri` means containment, both exact in integers, so only `acos` and the final quadrature are floating point.

## Code

```cpp
      long long d2 = dx * dx + dy * dy;
      long long reach = circles[i].r + circles[j].r;
      if (d2 >= reach * reach) continue;
      if (d2 == 0) continue;
      long long gap = circles[j].r - circles[i].r;
      if (gap >= 0 && d2 <= gap * gap) continue;
```

```cpp
      double cosine = (static_cast<double>(d2) + ri * ri - rj * rj) / (2.0 * d * ri);
      if (cosine > 1.0) cosine = 1.0;
      if (cosine < -1.0) cosine = -1.0;
      double alpha = std::acos(cosine);
```

```cpp
      if (left > covered) {
        area += 0.5 * (ri * ri * (left - covered) +
                       cx * ri * (std::sin(left) - std::sin(covered)) -
                       cy * ri * (std::cos(left) - std::cos(covered)));
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one circle | O(N log N) | O(N) |
| whole input | O(N^2 log N) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in the number of circles |
| space | linear in the number of circles |
