# BLCONE - Birthday Party (SPOJ)

<https://www.spoj.com/problems/BLCONE/>

## Problem

Cersei buys paint and stores it inside a cone-shaped hat of height H and radius R, filling it up to height h. The paint is then used to paint the hat inside and out; the part submerged in paint needs no paint. Find h so that the paint volume equals the painted area, or H when the hat cannot hold enough.

| item | bound |
|---|---|
| parties N | up to 10000 |
| R, H | 1 to 100 |

Sample:

```
3
4 6
6 4
2 10
```

Output:

```
5.874692
3.916461
10.000000
```

## Idea

Paint poured into the hat forms a cone similar to the hat with ratio h/H, so its volume is `V(h) = πR²h³/(3H²)`. The painted surface is the full outer lateral area `πR√(R²+H²)` plus the inner lateral area above the paint, `πR√(R²+H²)(1 - h²/H²)`. Equating V(h) with the painted area and dividing by πR gives

`(R/3)h³ + √(R²+H²)·h² - 2√(R²+H²)·H² = 0`.

The left side is strictly increasing for h ≥ 0, so its root is found by bisection. When the left side is still negative at h = H, the hat is filled to the top.

## Why It Works

1. The paint at height h fills a cone similar to the hat with ratio h/H, so its volume is `(1/3)π(Rh/H)²h`.
2. The submerged inner surface is the lateral area of that same small cone, `π(Rh/H)·(h/H)√(R²+H²)`, subtracted from the inner lateral area.
3. The outer surface is painted entirely, so the painted area is `πR√(R²+H²)(2 - h²/H²)`.
4. After dividing by πR and multiplying by H², volume minus area is the cubic above, whose derivative `R·h² + 2√(R²+H²)·h` is positive for h > 0; hence it has at most one root.
5. If even the full hat's volume is smaller than the area it must cover, no h exists and the answer is H.

| term | meaning |
|---|---|
| `slant` | √(R²+H²), the slant height of the hat |
| `surplus(h)` | cubic left side, proportional to paint volume minus painted area |
| `hMax` | H, the full height of the hat |

## Code

```cpp
    const double slant = std::sqrt(r * r + hMax * hMax);
    const auto surplus = [&](double h) {
      return r * h * h * h / 3.0 + slant * h * h - 2.0 * slant * hMax * hMax;
    };
```

```cpp
    double level = hMax;
    if (surplus(hMax) >= 0.0) {
      double low = 0.0;
      double high = hMax;
      for (int step = 0; step < 100; step++) {
        const double mid = (low + high) / 2.0;
        if (surplus(mid) < 0.0) {
          low = mid;
        } else {
          high = mid;
        }
      }
      level = (low + high) / 2.0;
    }
    std::printf("%.6f\n", level);
```

## Complexity

| phase | time | space |
|---|---|---|
| one hat | O(1), 100 bisection steps | O(1) |
| whole input | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of hats |
| space | O(1) |
