# EQUI - Mean and median (SPOJ)

<https://www.spoj.com/problems/EQUI/>

## Problem

Given an odd N and N-1 pairwise distinct integers, count the integers that can be added (distinct from the given ones) so that the resulting N-element set has equal mean and median. Several test cases, ended by a line with -1.

| item | bound |
|---|---|
| N | odd, 3 to 499 |
| Z values | -10^14 to 10^14 |

Sample input:

```
5
0 2 6 4
7
1 2 3 4 5 8
3
-100000000000000 100000000000000
-1
```

Sample output:

```
3
1
3
```

## Idea

Sort the N-1 values and let K = (N-1)/2. A balanced set of N = 2K+1 numbers with median m satisfies sum = N*m, so the added value is X = N*m - sum. The median of the final set is either an existing value or X itself, which leaves three candidates:

1. X above the median: the median must be `z[K]`, so `X = N*z[K] - sum`, valid when `X > z[K]` and X is not already present.
2. X below the median: the median must be `z[K-1]`, so `X = N*z[K-1] - sum`, valid when `X < z[K-1]` and X is not already present.
3. X is the median: `X = sum/(N-1)` when N-1 divides the sum, valid when `z[K-1] < X < z[K]`.

At most three answers per case, so each test is a sort plus two binary searches.

## Why It Works

1. In a set of N = 2K+1 distinct numbers the median is the (K+1)-th smallest, with exactly K elements below it and K above it.
2. mean = median = m means `sum + X = N*m`, so a fixed median forces `X = N*m - sum`.
3. If X is above the median and the median is `z[j]`, then exactly j given values are below it, so j = K. If X is below the median, X is also below it, so j + 1 = K, i.e. j = K-1.
4. If X itself is the median, it must lie strictly between `z[K-1]` and `z[K]`, and `sum + X = N*X` gives `X = sum/(N-1)`.
5. The three candidates lie in disjoint intervals (above `z[K]`, below `z[K-1]`, strictly between them), so each balanced set is counted exactly once; the strict middle interval also guarantees X is not already present.

| term | meaning |
|---|---|
| `total` | sum of the N-1 given values |
| `k` | (N-1)/2, number of elements on each side of the median |
| `high` | candidate X above the median |
| `low` | candidate X below the median |

## Code

```cpp
    std::sort(values.begin(), values.end());
    long long total = 0;
    for (long long value : values) total += value;
    int k = (count - 1) / 2;
```

```cpp
    long long high = n * values[k] - total;
    if (high > values[k] &&
        !std::binary_search(values.begin(), values.end(), high)) {
      answer++;
    }
```

```cpp
    if (total % (n - 1) == 0) {
      long long middle = total / (n - 1);
      if (middle > values[k - 1] && middle < values[k]) answer++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |
| all input | O(total input size log N) | O(N) |
