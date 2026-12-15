# NPC2016A - Waca's runner game (SPOJ)

<https://www.spoj.com/problems/NPC2016A/>

## Problem

A square arena has side N. The runner starts at (X, Y), must reach all four sides (top, left, bottom, right), then return to (X, Y). Reaching a corner counts as reaching both of its sides. Print the minimum total distance, accepted within 1e-6.

| item | bound |
|---|---|
| N | 1 to 1000000 |
| X, Y | 0 to N |

Sample:

```
6 4 10
```

Output:

```
28.284271
```

## Idea

Reflect the arena across every side the runner touches. The whole closed tour then unfolds into one straight segment from (X, Y) to an image of (X, Y). Touching all four sides means reflecting across x=0, x=N, y=0 and y=N once each, and two reflections in the same axis compose to a translation of exactly 2N. The image is therefore (X ± 2N, Y ± 2N), so every valid tour is at least `sqrt((2N)^2 + (2N)^2) = 2*sqrt(2)*N` long, and touching the four sides in any order attains that length. The answer does not depend on X or Y.

## Why It Works

1. A touch of a side is a reflection of the remaining path across that side, so the tour straightens to a segment from the start to a reflected copy of the start.
2. Reflections in x=0 and x=N are `x -> -x` and `x -> 2N - x`; composing both gives `x -> x ± 2N`, a translation of 2N, and the same holds for y=0 and y=N.
3. After all four sides are touched the image is `(X ± 2N, Y ± 2N)`, so the segment length is `sqrt((2N)^2 + (2N)^2) = 2*sqrt(2)*N` regardless of the position.
4. The bound is tight: walking from (X, Y) to the four sides in cyclic order and back realizes exactly that length, so only N matters.

## Code

```cpp
  if (std::scanf("%d %d %d", &x, &y, &n) != 3) return 0;
```

```cpp
  std::printf("%.6f\n", 2.0 * std::sqrt(2.0) * static_cast<double>(n));
```

## Complexity

| phase | time | space |
|---|---|---|
| whole program | O(1) | O(1) |
