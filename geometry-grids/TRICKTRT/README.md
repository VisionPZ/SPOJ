# TRICKTRT - Trick or Treat (SPOJ)

<https://www.spoj.com/problems/TRICKTRT/>

## Problem

There are n houses with Cartesian coordinates and n children. At midnight every child walks from one house back to a common meeting point fixed on the river, the line y = 0. Walking speed is 1, so the last child arrives after the largest Euclidean distance from a house to the meeting point. Find the meeting coordinate x on y = 0 that minimizes that largest distance, and print it together with the resulting time.

| item | bound |
|---|---|
| n | 1 to 50000 |
| x, y | -200000 to 200000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
1.5 1.5
3 0

1
0 0

4
1 4
4 4
-3 3
2 4

5
4 7
-4 0
7 -6
-2 4
8 -5

0
```

Output:

```
1.500000000 1.500000000
0.000000000 0.000000000
1.000000000 5.000000000
3.136363636 7.136363636
```

## Idea

For a meeting point X the arrival time is `f(X) = max over houses of sqrt((x - X)^2 + y^2)`, a maximum of convex functions. Instead of minimizing X directly, binary search the radius R. A house lies within distance R of some point on the line exactly when R >= |y|, and then the allowed X form the interval `[x - sqrt(R^2 - y^2), x + sqrt(R^2 - y^2)]`. All houses fit in one circle of radius R centered on the line exactly when the intersection of all these intervals is non-empty, and that condition is monotone in R. After 100 halvings, the midpoint of the final intersection is the meeting point, and the time is recomputed at it.

## Why It Works

1. For fixed R, each house allows a closed interval of meeting points (empty when R < |y|), so a feasible X exists iff the maximum lower endpoint does not exceed the minimum upper endpoint.
2. Growing R only widens every interval, so feasibility is monotone and binary search converges to the smallest feasible radius.
3. At the smallest feasible radius the intersection shrinks to the optimum, so its midpoint is accurate to about 1e-9 even though the radius itself is only known to double precision.
4. The printed time is evaluated directly at the chosen X, so it is consistent with the printed coordinate.

| term | meaning |
|---|---|
| `low`, `high` | bracket on the radius, `high` always feasible |
| `reach` | sqrt(R^2 - y^2) for one house |
| `lower`, `upper` | intersection of the allowed intervals |

## Code

```cpp
      const double remaining = middle * middle - ys[index] * ys[index];
      if (remaining < 0.0) {
        possible = false;
        break;
      }
      const double reach = std::sqrt(remaining);
      lower = std::max(lower, xs[index] - reach);
      upper = std::min(upper, xs[index] + reach);
```

```cpp
    const double meeting = 0.5 * (lower + upper);
    double slowest = 0.0;
    for (int index = 0; index < houseCount; index++) {
      const double dx = xs[index] - meeting;
      slowest = std::max(slowest, std::sqrt(dx * dx + ys[index] * ys[index]));
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one radius check | O(n) | O(1) |
| binary search | O(n log(range/eps)) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log(range/eps)) |
| space | O(n) |
