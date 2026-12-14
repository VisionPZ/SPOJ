# ICAMPSEQ - Four-dimensional maximum distance (SPOJ)

<https://www.spoj.com/problems/ICAMPSEQ/>

## Problem

Given N points with four real coordinates (A, B, C, D), find the maximum of F(i, j) = |Ai - Aj| + |Bi - Bj| + |Ci - Cj| + |Di - Dj| over all pairs, printed with exactly 3 decimals.

| item | bound |
|---|---|
| N | up to 100000 |
| coordinates | -10^9 to 10^9, real numbers |

Sample:

```
2
1.0 1.0 2.0 0.5
1.0 1.0 0.5 2.0
```

Output:

```
3.000
```

## Idea

F(i, j) is the Manhattan distance between two points in 4 dimensions. It equals the maximum, over the 16 sign vectors s in {-1, +1}^4, of the dot product s·(Pi - Pj). For a fixed s the best pair is the point with the largest s·P minus the point with the smallest s·P, so one pass keeps 16 maxima and 16 minima.

## Why It Works

1. For any pair and any coordinates, |x - y| = max(x - y, y - x), so the sum of four absolute differences is the maximum over all 2^4 choices of signs.
2. Swapping the maximum over pairs with the maximum over signs is valid because both maxima range over finite sets.
3. For one fixed sign vector, max over i, j of s·(Pi - Pj) is achieved by the largest and the smallest s·P, both tracked online.
4. Hence the largest of the 16 spread values is exactly max F(i, j).

## Code

```cpp
      long double total = 0.0L;
      for (int axis = 0; axis < 4; axis++) {
        if ((mask >> axis) & 1) {
          total += values[axis];
        } else {
          total -= values[axis];
        }
      }
      if (total > high[mask]) high[mask] = total;
      if (total < low[mask]) low[mask] = total;
```

```cpp
  for (int mask = 0; mask < 16; mask++) {
    long double candidate = high[mask] - low[mask];
    if (candidate > best) best = candidate;
  }
  std::printf("%.3Lf\n", best);
```

## Complexity

| phase | time | space |
|---|---|---|
| one point | O(16) | O(1) |
| whole input | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in N |
| space | constant, 32 accumulators |
