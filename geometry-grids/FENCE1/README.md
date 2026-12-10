# FENCE1 — Build a Fence (SPOJ)

<https://www.spoj.com/problems/FENCE1/>

## Problem

A straight wall bounds one side of a yard. A fence of length L has both endpoints on the wall and encloses the maximum area with it. Print that area rounded to two decimals for each L, ending at L = 0.

| item | bound |
|---|---|
| L | 1 to 100 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
0
```

Output:

```
0.16
```

## Idea

Among all curves of a fixed length closing a region with a straight line, the semicircle maximizes the area. With perimeter `L = pi * r` the radius is `r = L/pi`, so the area is `pi * r^2 / 2 = L^2 / (2 pi)`.

## Why It Works

1. The isoperimetric inequality for a boundary made of the wall segment and a curve of length L says the semicircle is optimal.
2. The semicircle's arc length equals the fence length, so `pi * r = L`.
3. The half-disk area is `pi * r^2 / 2`, which simplifies to `L^2 / (2 pi)`.

| term | meaning |
|---|---|
| `length` | fence length L |
| `acos(-1.0)` | pi |

## Code

```cpp
    std::printf("%.2f\n", length * length / (2 * std::acos(-1.0)));
```

## Complexity

| phase | time | space |
|---|---|---|
| one length | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(input lines) |
| space | O(1) |
