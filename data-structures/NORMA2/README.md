# NORMA2 - Norma (SPOJ)

<https://www.spoj.com/problems/NORMA2/>

## Problem

An array of N integers is given. For every contiguous subsequence its price is `min * max * length`. Report the sum of all prices modulo 10^9 (the last 9 digits, without leading zeroes).

| item | bound |
|---|---|
| N | 1 to 500000 |
| values | 1 to 10^8 |
| cases per file | 1 |

Sample:

```
2
1
3
```

Output:

```
16
```

## Idea

Divide and conquer on the array. Subsequences inside one half are handled by the recursive calls. For the subsequences crossing the midpoint, fix the left endpoint `i` and let the right endpoint `j` grow. The minimum over `[i..mid]` only decreases as `i` moves left, and the minimum over `[mid+1..j]` only decreases as `j` grows, so the threshold where the overall minimum switches from the left value to the right value moves only rightwards. The same holds for the maximum with its own threshold.

Two monotone pointers `p` and `q` therefore split the right side into at most three ranges: both extremes from the left, one from each side, both from the right. Prefix sums of `minR`, `maxR`, `minR*j`, `maxR*j`, `minR*maxR` and `minR*maxR*j` answer each range in constant time.

## Why It Works

1. Every subsequence is counted exactly once: either it lies in the left half, in the right half, or it crosses the midpoint.
2. For a crossing subsequence, `min = min(minL, minR[j])` and `max = max(maxL, maxR[j])`, where `minL`, `maxL` belong to `[i..mid]` and `minR[j]`, `maxR[j]` to `[mid+1..j]`.
3. `minR` is non-increasing and `maxR` is non-decreasing in `j`; `minL` is non-increasing and `maxL` is non-decreasing as `i` moves left. Hence the pointers `p` (last `j` with `minR[j] >= minL`) and `q` (last `j` with `maxR[j] <= maxL`) never move left.
4. On each of the three ranges the product `min*max` is a known constant or a known single factor times a precomputed prefix sum, so the contribution of all `j` for one `i` is computed in O(1).
5. All arithmetic is done modulo 10^9 with 64-bit products; every factor is reduced below 10^9 before multiplication, so no overflow occurs.

| term | meaning |
|---|---|
| `minL`, `maxL` | extremes of `[i..mid]` |
| `minR[j]`, `maxR[j]` | extremes of `[mid+1..j]` |
| `p`, `q` | switch points for the minimum and the maximum |

## Code

```cpp
    while (p < m && minR[p + 1] >= minL) p++;
    while (q < m && maxR[q + 1] <= maxL) q++;
```

```cpp
      if (m >= q + 1) {
        long long term = (rangeSum(prefMMJ, q + 1, m) -
                          im1 * rangeSum(prefMM, q + 1, m) % MOD + MOD) % MOD;
        answer = (answer + term) % MOD;
      }
```

```cpp
  if (l == r) {
    answer = (answer + (a[l] % MOD) * (a[l] % MOD)) % MOD;
    return;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one level of divide and conquer | O(N) | O(N) |
| whole algorithm | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
