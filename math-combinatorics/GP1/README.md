# GP1 - Geometric progression (SPOJ)

<https://www.spoj.com/problems/GP1/>

## Problem

A geometric progression has at least 6 terms and an integer ratio. Given its 3rd term, its 3rd-last term and its sum, print the number of terms and the whole series. Values fit in 64 bits.

| item | bound |
|---|---|
| test cases | at most 100 |
| every value | 0 to 2^64 - 1 |
| terms n | at least 6 |

Sample input:

```
1
4 64 511
```

Sample output:

```
9
1 2 4 8 16 32 64 128 256
```

## Idea

Write the series as `a, a r, a r^2, ...` with `n` terms. The 3rd term is `a r^2` and the 3rd-last term is `a r^(n-3)`, so their quotient is `q = r^(n-5)`. The ratio is thus an exact `k`-th root of `q` for `k = n - 5`, and `k` ranges from 1 to 63 because `r >= 2` and `q` fits in 64 bits.

For every `k`, compute the floor `k`-th root of `q` by binary search, keep it only when `r^k == q` exactly, then recover `a = third / r^2` and verify the complete series: every term, the 3rd-last position and the sum. The first `k` that verifies gives `n = k + 5`. Ratio 1 is detected by `third == third_last != 0`, giving `n = sum / a`; zero terms are handled as a separate degenerate shape.

| term | meaning |
|---|---|
| `third` | 3rd term, `a r^2` |
| `third_last` | 3rd-last term, `a r^(n-3)` |
| `q` | `third_last / third` = `r^(n-5)` |

## Why It Works

1. In any valid series `third` divides `third_last` and `q = r^(n-5)`, so the true ratio is an exact integer root of `q`.
2. The root is found by binary search on `r^k <= q` with exact 128-bit powers, so no floating-point rounding can select a wrong ratio.
3. `a = third / r^2` is exact for a valid series, and the full check recomputes all terms with early exit above the sum, rejecting any candidate that does not reproduce `third_last` and the sum.
4. Products use `unsigned __int128` and are capped by the sum, so no 64-bit overflow can fake a match.

## Code

```cpp
          u64 root = kth_root(q, k);
          if (root < 2 || !power_equals(root, k, q)) continue;
```

```cpp
      if (term != 0 && (u128)r > (u128)sum / term) return false;
      term *= r;
```

```cpp
    if (third == third_last && third != 0 && sum % third == 0) {
      u64 candidate = sum / third;
```

## Complexity

| phase | time | space |
|---|---|---|
| root search | O(64^2 log q) | O(1) |
| series check | O(n) | O(1) |
| printing | O(n) | O(1) |

| measure | Big O |
|---|---|
| time | bounded search plus linear output |
| space | O(1) |
