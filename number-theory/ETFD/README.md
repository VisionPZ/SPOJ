# ETFD - Euler Totient Function Depth (SPOJ)

<https://www.spoj.com/problems/ETFD/>

## Problem

`depth(x)` is the number of Euler totient applications needed to reach 1, with `depth(1) = 0`. For each query `(m, n, k)` count the `x` in `[m, n]` with `depth(x) = k`.

| item | bound |
|---|---|
| test cases T | below 10001 |
| range | 1 <= m <= n <= 10^6 |
| depth k | 0 <= k < 20 |

Sample:

```
5
1 3 1
1 10 2
1 10 3
1 100 3
1 1000000 17
```

Output:

```
1
3
5
8
287876
```

## Idea

Sieve `phi` for every value up to 10^6, then derive `depth` in increasing order using `depth(x) = depth(phi(x)) + 1`. For each depth value build a prefix count, so a query is a difference of two prefix entries.

## Why It Works

1. For `x > 1`, `phi(x) < x`, so `depth(phi(x))` is already known when `depth(x)` is computed in increasing order; `depth(1) = 0` closes the chain.
2. The largest depth below 10^6 is 20, so at most 21 prefix arrays are needed.
3. `prefix[v]` counts the values `<= v` with the current depth, hence `prefix[n] - prefix[m-1]` is exactly the count in `[m, n]`.
4. Queries whose `k` exceeds every observed depth keep the initial answer 0.

```cpp
  for (int prime = 2; prime <= limit; prime++) {
    if (phi[prime] == prime) {
      for (int multiple = prime; multiple <= limit; multiple += prime) {
        phi[multiple] -= phi[multiple] / prime;
      }
    }
  }
```

```cpp
  for (int value = 2; value <= limit; value++) {
    depth[value] = depth[phi[value]] + 1;
    if (depth[value] > maxDepth) maxDepth = depth[value];
  }
```

## Code

```cpp
        answer[index] =
            static_cast<long long>(prefix[to[index]]) - prefix[from[index] - 1];
```

## Complexity

| phase | time | space |
|---|---|---|
| phi sieve | O(N log log N) | O(N) |
| depth table | O(N) | O(N) |
| prefix counts and queries | O(D (N + T)) | O(N + T) |

| measure | Big O |
|---|---|
| time | O(N log log N + D (N + T)) with N = 10^6, D = 20 |
| space | O(N + T) |
