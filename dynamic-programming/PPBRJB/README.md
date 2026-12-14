## Problem

A 4×N wall is tiled with 4×1 and 1×4 bricks. Let M be the number of complete tilings. For each of T test cases (1 ≤ T ≤ 20, 1 ≤ N ≤ 40) print the number of primes P with P ≤ M.

## Idea

Look at the leftmost column of the wall. If a vertical 4×1 brick covers it, the rest is a 4×(N-1) wall. Otherwise all four cells of that column must start 1×4 bricks, which forces four stacked horizontal bricks spanning columns 1..4, and the rest is a 4×(N-4) wall. Hence f(N) = f(N-1) + f(N-4) with f(0) = f(1) = f(2) = f(3) = 1, giving f(40) = 217286. A sieve marks composites up to that maximum, a prefix sum turns it into π(M), and each query is one lookup.

## Why It Works

The two cases for the leftmost column are disjoint and exhaustive: either one brick covers the full column height, or the top cell starts a 1×4 brick, which leaves no choice for the other three rows, so every tiling decomposes uniquely. The recurrence therefore counts each tiling exactly once. The sieve is exact up to the largest possible M, so the prefix count equals the number of primes ≤ M for every legal N.

## Code

The tiling recurrence:

```cpp
  for (int n = 4; n <= kMaxN; n++) {
    ways[n] = ways[n - 1] + ways[n - 4];
  }
```

The prime prefix counts:

```cpp
  for (int value = 1; value <= limit; value++) {
    primeCount[value] = primeCount[value - 1] + (composite[value] ? 0 : 1);
  }
```

## Complexity

Time O(limit log log limit + T) with limit = f(40) = 217286, memory O(limit).
