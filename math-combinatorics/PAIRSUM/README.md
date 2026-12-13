# PAIRSUM - Pair Sum (SPOJ)

<https://www.spoj.com/problems/PAIRSUM/>

## Problem

Given N non-negative numbers and M queries, each query `u v` asks for the pairwise product sum of the range, that is every `a[i]*a[j]` with `u <= j <= i <= v`, including each square `a[i]*a[i]`.

| item | bound |
|---|---|
| N | up to 100000 |
| M | up to 100000 |
| a[i] | 0 to 1000000 |
| u, v | 0 <= u <= v < N |

Sample:

```
5
2 0 1 3 3
3
0 2
1 2
3 4
```

Output:

```
7
1
27
```

## Idea

For a range let `S = sum(a[i])` and `Q = sum(a[i]^2)`. The requested value is `(S*S + Q) / 2`. Prefix sums of `a` and of `a^2` give both `S` and `Q` for any range in constant time. `S` reaches `10^11` and `S*S` reaches `10^22`, so the product and the answer are computed in 128-bit integers.

## Why It Works

1. Expanding the square gives `S*S = sum(a[i]^2) + 2*sum(a[i]*a[j])` over all pairs `i != j`.
2. The query sums `a[i]*a[j]` exactly once for every pair with `j <= i` in the range, so it equals `(S*S + Q)/2`: each off-diagonal pair appears in both orders inside `S*S` and once in the query, while each square appears once in `S*S` and once in `Q`.
3. `S` and `Q` over `[u, v]` are `prefix[v+1] - prefix[u]`, so a single subtraction answers each query.
4. 64-bit arithmetic overflows at `S*S > 2^63`, 128-bit holds the full `10^22` range.

## Code

```cpp
    prefix[index + 1] = prefix[index] + value;
    squares[index + 1] = squares[index] + value * value;
```

```cpp
    i128 total = static_cast<i128>(prefix[v + 1] - prefix[u]);
    i128 square = static_cast<i128>(squares[v + 1] - squares[u]);
    print128((total * total + square) / 2);
```

## Complexity

| phase | time | space |
|---|---|---|
| build prefixes | O(N) | O(N) |
| all queries | O(M) | O(1) |
| total | O(N + M) | O(N) |
