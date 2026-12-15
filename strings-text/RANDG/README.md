# RANDG - Red And Green (SPOJ)

<https://www.spoj.com/problems/RANDG/>

## Problem

A row of squares is painted red or green. Repainting a square with either color is allowed; after painting, every red square must be further left than any green square. Print the minimum number of repaints. Each line is one test case, read until EOF.

| item | bound |
|---|---|
| cases | until EOF |
| string length | 1 to 50 |
| characters | `R` or `G` |

Sample:

```
RGRGR
RRRGGGGG
GGGGRRR
RGRGRGRGRGRGRGRGR
```

Output:

```
2
0
3
8
```

## Idea

A valid final row is `R` repeated k times followed by `G` repeated n-k times, for some split k between 0 and n. For a fixed k the repaints needed are the G squares in the prefix plus the R squares in the suffix. The answer is the minimum of that cost over all n+1 splits, evaluated in one sweep that tracks `greenBefore` and `redAfter`.

## Why It Works

1. If every red square is left of every green square, the row is exactly `R^k G^(n-k)` for some k.
2. For split k, every G in the prefix and every R in the suffix must be repainted, and repainting exactly those squares produces the split row.
3. So the optimal cost is the minimum of `greenBefore(k) + redAfter(k)` over all k.
4. Sweeping k from 0 to n updates the two counters by one each step, visiting every split once.

| term | meaning |
|---|---|
| `greenBefore` | G squares left of the split |
| `redAfter` | R squares at or right of the split |

## Code

```cpp
    int best = redTotal;
    int greenBefore = 0;
    int redAfter = redTotal;
```

```cpp
      int cost = greenBefore + redAfter;
      if (cost < best) best = cost;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input length |
| space | O(1) |
