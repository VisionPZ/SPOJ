# LINES - Lines (SPOJ)

<https://www.spoj.com/problems/LINES/>

## Problem

Bessie picks pairs of dots and draws the line through each pair, but she may never draw a line parallel to one already drawn. Given N distinct lattice points (2 ≤ N ≤ 200, coordinates -1000..1000), find the maximum number of lines she can draw. Multiple cases follow each other and N = 0 ends the file.

| item | bound |
|---|---|
| N | 2 to 200 |
| coordinate | -1000 to 1000 |
| cases | repeated until the terminating 0 |

Sample:

```
4
-1 1
-2 0
0 0
1 1
0
```

Output:

```
4
```

## Idea

A line through two dots has direction (dx, dy). Divide both components by gcd(|dx|, |dy|) and flip the sign so that dx > 0, or dx = 0 and dy > 0: two lines are parallel exactly when their canonical directions are equal. The best score is the number of distinct canonical directions among all pairs, since each direction is realized by some pair and one line per direction is pairwise non-parallel.

## Why It Works

1. A pair of dots determines the direction (dx, dy) with dx = xj - xi and dy = yj - yi.
2. (dx, dy) and (kx, ky) are parallel exactly when they reduce to the same primitive pair with the same sign convention.
3. Every distinct direction is produced by at least one pair, so drawing one line per direction is legal.
4. Any legal set holds at most one line per direction, so it cannot beat the number of distinct directions.

| term | meaning |
|---|---|
| `dx`, `dy` | coordinate difference of one pair |
| `divisor` | gcd of the absolute differences |
| key | packed canonical direction |

## Code

```cpp
        int divisor = std::gcd(dx, dy);
        if (dx < 0 || (dx == 0 && dy < 0)) {
          dx = -dx;
          dy = -dy;
        }
        if (divisor != 0) {
          dx /= divisor;
          dy /= divisor;
        }
```

```cpp
        slopes.insert((static_cast<long long>(dx + 2000) << 16) |
                      static_cast<long long>(dy + 2000));
```

```cpp
    if (std::scanf("%d", &pointCount) != 1) return 0;
    if (pointCount == 0) break;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N² log C) | O(N²) |

| measure | Big O |
|---|---|
| time | quadratic in N per case, with a gcd over the 2000-wide coordinate span |
| space | at most one entry per point pair |
