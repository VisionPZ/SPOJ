## Problem

Given `Q` queries (`1 <= Q <= 10^5`), each with two integers `N` and `A` (`4 <= N <= 100`, `1 <= A <= 10^5`), output the lexicographically smallest sequence of `N` non-negative integers whose squares sum to `A`. If no solution exists, print `Impossible`.

Time limit: `0.600s-1s`. Source limit: `50000B`. Memory limit: `1536MB`.

## Idea

By Lagrange's four-square theorem, every non-negative integer `A` can be written as the sum of four squares. Since `N >= 4` is guaranteed in valid queries, the lexicographically smallest `N`-tuple always starts with `N - 4` zeros followed by the lexicographically smallest 4-tuple `(a, b, c, d)` satisfying `a^2 + b^2 + c^2 + d^2 = A`.

We precompute:

1. `pairThird[s]` and `pairFourth[s]`: the lexicographically smallest pair `(c, d)` with `0 <= c <= d` and `c^2 + d^2 = s` for all `s <= 100000` (only about 50,403 pairs).
2. `isSumOfThree[s]`: marked `false` only for integers of the form `4^k * (8m + 7)` (Legendre's three-square theorem).

For each distinct queried `A`, we lazily compute and cache the formatted string `"a b c d\n"` into a flat byte buffer:

- If `isSumOfThree[A]` is true, `a = 0`.
- Otherwise `A = 4^k * (8m + 7)`, so the smallest valid `a` is `1` when `k = 0` and `2^(k - 1)` when `k >= 1`.
- Scan `b = a, a + 1, ...` until `A - a^2 - b^2` is a sum of two squares.
- Take `(c, d) = (pairThird[r], pairFourth[r])` for `r = A - a^2 - b^2`.

To print each line rapidly under the 0.600s limit (up to ~20.6 MB output), we keep a constant 200-byte string of `"0 "` pairs and copy `2 * (N - 4)` bytes plus the cached `"a b c d\n"` entry into a 256 KB buffered output writer.

## Why It Works

1. Any lexicographically smallest tuple must be non-decreasing: swapping two out-of-order entries preserves the sum of squares and strictly reduces the tuple lexicographically.
2. Since `A` always has a 4-square representation, setting the first `N - 4` entries to `0` is always feasible and strictly optimal.
3. For the first entry `a`, choosing `a = 0` works exactly when `A` is a sum of three squares. When `A = 4^k * (8m + 7)`:
   - If `k = 0`, `A - 1^2 = 8m + 6` is not of the forbidden form, so `a = 1` is minimal.
   - If `k >= 1`, any `a` with 2-adic valuation `j < k - 1` leaves `A - a^2 = 4^j * (4^(k-j)*(8m+7) - odd^2)`. Because `k - j >= 2`, the factor inside parentheses is congruent to `7 mod 8`, so `A - a^2` is still forbidden.
   - Taking `a = 2^(k - 1)` yields `A - a^2 = 4^(k - 1) * (32m + 27)`, and `27 == 3 (mod 8)`, so it is a sum of three squares. Thus `a = 2^(k - 1)` is the exact minimum.
4. Given minimal `a`, scanning `b` upward from `a` stops at the first `b` where `r = A - a^2 - b^2` is a sum of two squares. No solution with `c < b` can exist for that `a` because otherwise `b` would have been found earlier. Therefore the lexicographically smallest `(c, d)` for `r` satisfies `a <= b <= c <= d`.
5. Since `Q <= 10^5` and `A <= 10^5`, caching each formatted `"a b c d\n"` ensures every distinct `A` is decomposed and formatted at most once.

## Code

Source: [solution.nim](solution.nim) (Nim 0.19.4, `{.push checks: off.}`, `{.passC: "-O3".}`, zero comments).

Key pieces:

- `initTables`: fills `pairThird` / `pairFourth`, marks `4^k * (8m + 7)` as false in `isSumOfThree`, and builds `zerosPrefix`.
- `buildCacheEntry`: computes the exact minimal `(a, b, c, d)` and formats it without division-modulo `%` into `cacheBytes`.
- `readNextInt` / `flushOutput`: chunked `256 KB` buffered input scanner and output writer with a final flush.
- `solveAll`: handles each query by copying `2 * (N - 4)` zero-prefix bytes and the cached tail bytes into `outputBuf`.

## Complexity

- Precomputation: `O(A)` time and space for `A = 100000` (50,403 pairs for `sum2`, ~16,667 excluded values for `sum3`, ~339,250 total `b`-scan iterations across all `A in 1..100000`).
- Per query: `O(N)` bytes copied (`N <= 100`) into the output buffer via two `copyMem` calls, plus amortized `O(1)` lookup after caching.
- Memory: about 2.5 MB of static global arrays (well under the 1536 MB limit).
