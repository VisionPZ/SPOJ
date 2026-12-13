# ZQUERY - Zero Query (SPOJ)

<https://www.spoj.com/problems/ZQUERY/>

## Problem

An array of N values, each -1 or 1, and M queries. For each query [L, R], report the length of the longest contiguous subarray inside [L, R] whose sum is 0; report 0 when none exists.

| item | bound |
|---|---|
| N, M | 1 to 50000 |
| values | -1 or 1 |
| time limit | 2s |
| source limit | 50000B |
| memory limit | 1536MB |

Sample:

```
6 4
1 1 1 -1 -1 -1
1 3
1 4
1 5
1 6
```

Output:

```
0
2
4
6
```

## Idea

Let `P[0..N]` be the prefix sums. A subarray `[i+1, j]` has sum 0 exactly when `P[i] == P[j]`, so a query `[L, R]` asks for the largest `j - i` with `i < j`, `P[i] == P[j]` and `L-1 <= i < j <= R`.

Process queries offline with a square-root decomposition on the left endpoint, block size `B`. Within one block of `l`, sort queries by `r` and keep the suffix `[blockEnd+1, r]` extended monotonically, storing the first and last occurrence of every prefix value in it and the best span found there. For each query, scan only the at most `B` positions of the left partial `[l, blockEnd]`, and combine them with the suffix: a span either lies fully in the suffix, fully in the left partial, or crosses, and a crossing span for value `v` is `lastSuffix[v] - firstLeft[v]`. Queries whose whole range fits in one block are answered by a direct scan.

## Why It Works

1. `P[j] - P[i] = 0` is equivalent to `P[i] == P[j]`, and the subarray length is `j - i`, so the query is a maximum distance between equal prefix values.
2. Every candidate span is either inside the suffix, inside the left partial, or crosses the boundary; the three cases are each maximized exactly.
3. Inside the left partial a scan in increasing position answers each ending position with its first occurrence, and for the crossing case the best partner of a first left occurrence is the last suffix occurrence of the same value.
4. The right endpoint only grows inside a block, so suffix extensions cost `O(N)` per block, and the left scan costs `O(B)` per query.

| term | meaning |
|---|---|
| `P` | prefix sums, values in `[-N, N]` |
| `B` | block size, `N / sqrt(M)` |
| `firstPos`, `lastPos` | first and last suffix occurrence per prefix value |

## Code

```cpp
  const int blockSize = std::max(
      1, static_cast<int>(static_cast<double>(n) /
                          std::sqrt(static_cast<double>(std::max(m, 1)))));
```

```cpp
    while (currentRight < q.right) {
      currentRight++;
      int v = prefix[currentRight] + offset;
      if (firstPos[v] == -1) {
        firstPos[v] = currentRight;
        touchedValues[touchedCount++] = v;
      }
      lastPos[v] = currentRight;
      int length = lastPos[v] - firstPos[v];
      if (length > suffixBest) suffixBest = length;
    }
```

```cpp
    for (int i = q.left; i <= blockEnd; i++) {
      int v = prefix[i] + offset;
      if (firstLeft[v] == -1) {
        firstLeft[v] = i;
        leftValues[leftCount++] = v;
        if (lastPos[v] != -1) {
          int length = lastPos[v] - i;
          if (length > best) best = length;
        }
      } else {
        int length = i - firstLeft[v];
        if (length > best) best = length;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| prefix sums | O(N) | O(N) |
| one block | O(N + q·B) | O(N) |
| all blocks | O(N²/B + M·B) | O(N) |
| with B = N/√M | O(N√M) | O(N) |
