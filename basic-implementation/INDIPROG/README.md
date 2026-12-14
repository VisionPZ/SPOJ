## Problem

SPOJ INDIPROG: for each pair `M N` (files copied / files total, `0 <= M <= N <= 10^9`, `N != 0`), print a 20-character progress bar. The first `K` characters are `*`, the rest `-`, where `K/20` is the closest fraction to `M/N` over `K = 0..20`; on a tie the greatest `K` wins. A percentage `P%` (no leading zeros) with `P/100` closest to `M/N` (same tie rule, `P = 0..100`) is centered over the bar: equal characters left and right when possible, otherwise one extra on the left. Input ends with `-1 -1`.

## Idea

Every comparison is done on integers. `|K/20 - M/N| = |K*N - 20*M| / (20*N)`, so minimizing the fraction distance is the same as minimizing `|K*N - 20*M|`; `|P/100 - M/N|` becomes `|P*N - 100*M|`. Both searches scan upward with `<=`, which keeps the greatest value on ties. The bar is built as 20 characters, the percentage string is placed with `left = ceil((20 - len) / 2)`, and the remaining bar characters fill the right side.

## Why It Works

The products fit in 64 bits (`20*M` and `K*N` are at most `2*10^10`; `100*M` and `P*N` at most `10^11`), so no rounding or overflow can change the ordering: the scan compares exact integers and the tie rule is enforced by accepting equal distances. Since `left + len + right = 20`, the bar's first `left` characters and the rest after the percentage reconstruct the full indicator, with the left side getting the extra character exactly when `20 - len` is odd. The terminating pair is consumed before any output, and a failed `scanf` simply ends the loop.

## Code

```cpp
        long long best = std::llabs(20 * m);
        long long bestK = 0;
        for (long long k = 1; k <= 20; ++k) {
            long long diff = std::llabs(k * n - 20 * m);
            if (diff <= best) {
                best = diff;
                bestK = k;
            }
        }
```

```cpp
        int left = (20 - len + 1) / 2;
        int right = 20 - len - left;
        char line[21];
        for (int i = 0; i < left; ++i) {
            line[i] = bar[i];
        }
        for (int i = 0; i < len; ++i) {
            line[left + i] = pct[i];
        }
        for (int i = 0; i < right; ++i) {
            line[left + len + i] = bar[left + len + i];
        }
```

## Complexity

Per test case: O(20 + 100) = O(1) time and O(1) memory; the whole input is processed in one pass.
