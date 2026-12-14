# DCEPC12H - ICPC Expectations (SPOJ)

<https://www.spoj.com/problems/DCEPC12H/>

## Problem

N teams get distinct ranks 1..N. K of them are from our college, and K is prime. Find the expected median rank of our K teams, printed with at least 6 decimals.

| item | bound |
|---|---|
| cases T | up to 500 |
| N | 1 to 100 |
| K | 1 to 10, K <= N |

Sample:

```
1
3 3
```

Output:

```
2.0000000
```

## Idea

The K ranks are a uniformly random K-subset of 1..N. Reflecting every rank with `r -> N+1-r` maps a subset to an equally likely subset and maps its median to `N+1-median`. Taking expectations gives `E = N+1-E`, so `E = (N+1)/2`. The same answer comes from the order-statistic sum for odd K, where the median is rank `r` exactly when `m` chosen ranks are below it and `m` are above it, with `m = (K-1)/2`:

```
P(median = r) = C(r-1, m) * C(N-r, m) / C(N, K)
```

The code evaluates that exact rational sum for odd K and uses the symmetric closed form for even K.

## Why It Works

1. Every K-subset of ranks is equally likely, and the median of a subset is the middle element (average of the two middle elements when K is even).
2. The rank reflection is a bijection on subsets and preserves likelihood, so the median distribution is symmetric around `(N+1)/2`.
3. A distribution symmetric around a center has that center as its mean, so the expected median is exactly `(N+1)/2` for every K.
4. For odd K the code instead counts subsets whose median equals each rank `r`: choose `m` ranks below `r` and `m` above it. Dividing the rank-weighted count by `C(N, K)` gives the same expectation, and both paths print the exact rational value rounded to 7 decimals.

## Code

```cpp
  u64 result = 1;
  for (int i = 1; i <= k; i++) {
    result = result * (u64)(n - k + i) / (u64)i;
  }
  return result;
```

```cpp
      int below = (collegeCount - 1) / 2;
      u64 denominator = binomial(teamCount, collegeCount);
      u64 numerator = 0;
      for (int rank = 1; rank <= teamCount; rank++) {
        u64 ways = binomial(rank - 1, below) * binomial(teamCount - rank, below);
        numerator += (u64)rank * ways;
      }
      printRatio(numerator, denominator);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N * K) | O(1) |
| all cases | O(T * N * K) | O(1) |

| measure | Big O |
|---|---|
| time | linear in T * N * K |
| space | O(1) |
