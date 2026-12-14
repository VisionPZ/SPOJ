# VCIRCLES - Circles (SPOJ)

<https://www.spoj.com/problems/VCIRCLES/>

## Problem

Given N circles by center and radius, print the total area they cover with 5
digits after the decimal point.

| item | bound |
|---|---|
| N | 1 to 50 |
| Xi, Yi | -10000 to 10000, with Xi-Ri, Xi+Ri, Yi-Ri, Yi+Ri inside the box |
| Ri | 0 to 10000 |

Sample:

```
2
5 6 3
5 5 5
```

Output:

```
78.53982
```

## Idea

The boundary of the union is made of arcs of the input circles that no other
circle covers. For circle i and an overlapping circle j at distance d, the part
of i's boundary hidden by j is the angular interval `[theta - alpha, theta + alpha]`,
where `theta` is the direction from i's center to j's center and
`alpha = acos((d^2 + ri^2 - rj^2) / (2 d ri))`. Merge all hidden intervals of a
circle, then integrate `(x dy - y dx) / 2` along every uncovered arc with Green's
theorem; summed over all circles this is the union area. Circles contained in
another circle are discarded first, and containment and overlap are decided with
exact integer comparisons on `d^2`. The accumulation uses `long double` because
the answer can reach 10^9 and the fifth decimal needs the extra digits.

## Why It Works

1. A point on circle i's boundary belongs to the union boundary exactly when it
   lies outside every other circle, so the visible set is the complement of the
   merged hidden intervals on `[0, 2*pi)`.
2. Every boundary component is traversed counterclockwise around the union
   region: outer boundaries positively, holes negatively, so Green's theorem
   gives `area = integral of (x dy - y dx) / 2` over exactly the visible arcs.
3. On an arc `x = cx + r cos t`, `y = cy + r sin t` the integrand is
   `(r^2 + cx r cos t + cy r sin t) dt`, whose integral from a to b is
   `(r^2(b-a) + cx r(sin b - sin a) - cy r(cos b - cos a)) / 2`.
4. `d^2 >= (ri+rj)^2` means no overlap and `d^2 <= (rj-ri)^2` with `rj >= ri`
   means containment, both exact in integers, so only `acos`, `atan2` and the
   final quadrature are floating point.

## Code

```cpp
    for (std::size_t j = 0; j < input.size() && !contained; j++) {
      if (i == j) continue;
      if (input[j].r < input[i].r) continue;
      long long dx = input[j].x - input[i].x;
      long long dy = input[j].y - input[i].y;
      long long gap = input[j].r - input[i].r;
      if (dx * dx + dy * dy <= gap * gap) contained = true;
    }
```

```cpp
      long double d = std::sqrt(static_cast<long double>(d2));
      long double rj = static_cast<long double>(circles[j].r);
      long double cosine =
          (static_cast<long double>(d2) + ri * ri - rj * rj) / (2.0L * d * ri);
      if (cosine > 1.0L) cosine = 1.0L;
      if (cosine < -1.0L) cosine = -1.0L;
      long double alpha = std::acos(cosine);
```

```cpp
      if (left > covered) {
        area += 0.5L * (ri * ri * (left - covered) +
                       cx * ri * (std::sin(left) - std::sin(covered)) -
                       cy * ri * (std::cos(left) - std::cos(covered)));
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one circle | O(N log N) | O(N) |
| whole input | O(N^2 log N) | O(N) |

With N <= 50 this is at most a few thousand interval operations.
