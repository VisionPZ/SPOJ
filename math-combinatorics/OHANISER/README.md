# OHANISER - Ohani and the Number Table (SPOJ)

<https://www.spoj.com/problems/OHANISER/>

## Problem

Row 1 holds `1 2 ... N`. Every next row replaces adjacent pairs by their sums, so row 2 is `1+2, 2+3, ...`, and the last row holds one number. Given N, report that final number modulo 1000000007, prefixed by the case number.

| item | bound |
|---|---|
| cases T | up to 100000 |
| N | 1 to 100000 |

Sample:

```
2
1
2
```

Output:

```
Case 1: 1
Case 2: 3
```

## Idea

The value at the bottom is a binomial-weighted sum of the first row: `sum(C(N-1, i-1) * i)`. Rewriting with `k = i-1` gives `sum(C(N-1, k) * (k+1)) = (N-1) * 2^(N-2) + 2^(N-1) = (N+1) * 2^(N-2)` for N >= 2, and `1` for N = 1. Precompute the powers of two once up to the largest N seen, then each case is one multiplication.

## Why It Works

1. Each step of the table is a linear map: a new entry is the sum of two neighbours, so after `r` steps the coefficient of original entry `i` is `C(r, i-1)`.
2. After `N-1` steps the single remaining entry is `sum(C(N-1, i-1) * i)`.
3. With `k = i-1` this is `sum(C(N-1, k) * k) + sum(C(N-1, k)) = (N-1) * 2^(N-2) + 2^(N-1) = (N+1) * 2^(N-2)`.
4. N = 1 has no second row, so its answer stays `1`; the formula is applied only for N >= 2.
5. All values are taken modulo 1000000007, so the result fits in 64 bits at every step.

| term | meaning |
|---|---|
| `pow2[e]` | `2^e mod 1000000007` |
| `n - 2` | exponent used by the closed form |

## Code

```cpp
    std::vector<long long> pow2(maxN + 1);
    pow2[0] = 1;
    for (int i = 1; i <= maxN; ++i) pow2[i] = pow2[i - 1] * 2 % MOD;
```

```cpp
        long long ans = 1;
        if (n >= 2) ans = static_cast<long long>(n + 1) * pow2[n - 2] % MOD;
        std::printf("Case %d: %lld\n", i + 1, ans);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute powers | O(max N) | O(max N) |
| all cases | O(T) | O(T) |
| total | O(T + max N) | O(T + max N) |
