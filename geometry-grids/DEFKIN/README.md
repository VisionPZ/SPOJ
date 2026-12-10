# DEFKIN — Defense of a Kingdom (SPOJ)

<https://www.spoj.com/problems/DEFKIN/>

## Problem

A w by h grid has n crossbow towers, no two in the same row or column; a tower defends its whole row and column. Find the number of cells in the largest undefended rectangle. Coordinates are 1-based and w, h are up to 40000.

| item | bound |
|---|---|
| w, h | up to 40000 |
| towers n | 0 to min(w, h) |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
15 8 3
3 8
11 2
8 6
```

Output:

```
12
```

## Idea

An undefended cell needs a row and a column without towers, so the largest undefended rectangle is the largest gap between consecutive defended columns times the largest gap between consecutive defended rows. Add the borders 0 and w+1 (0 and h+1), sort, and take the maximum differences minus one.

## Why It Works

1. A cell is defended exactly when its row or column holds a tower.
2. A rectangle is undefended exactly when it avoids every tower row and column, so it lies between consecutive towers in both axes.
3. The best such rectangle uses the widest gap in each axis, and the choices are independent.
4. The borders guarantee the outer gaps are counted.

| term | meaning |
|---|---|
| `xs` | 0, w+1 and tower columns |
| `ys` | 0, h+1 and tower rows |
| gaps | difference minus one |

## Code

```cpp
    for (int index = 1; index < towerCount + 2; index++) {
      bestWidth = std::max(bestWidth, xs[index] - xs[index - 1] - 1);
      bestHeight = std::max(bestHeight, ys[index] - ys[index - 1] - 1);
    }
    std::printf("%lld\n", static_cast<long long>(bestWidth) * bestHeight);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n log n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n log n) per case |
| space | O(n) |
