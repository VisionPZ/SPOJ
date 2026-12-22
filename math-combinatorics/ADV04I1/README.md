# ADV04I1 — Boards (Hard) (SPOJ)

<https://www.spoj.com/problems/ADV04I1/>

## Problem

Count the number of distinct `n`-cell boards with level left and bottom borders, non-increasing column heights from left to right, and a valid domino tiling.

Each input starts with `T` (`1 <= T <= 100`) followed by `T` values of `n` (`1 <= n <= 100`). Print one count per test case.

Two boards that are transposes of each other count as different boards. For `n = 2`, both the `2 x 1` and `1 x 2` shapes qualify, so the answer is `2`.

## Idea

A board with non-increasing column heights and aligned left and bottom edges is a Young diagram of an integer partition of `n`.

Color the cells like a checkerboard. A Young diagram admits a domino tiling if and only if it has an empty 2-core, which means its black and white cell counts are equal.

The table lists the generating function view for the first few even sizes.

| `n` | `m = n / 2` | Tileable boards |
| --- | --- | --- |
| `2` | `1` | `2` |
| `4` | `2` | `5` |
| `6` | `3` | `10` |
| `8` | `4` | `20` |

Every empty-2-core partition of `n = 2m` corresponds to an ordered pair of partitions whose total size is `m`. So the answer is `0` for odd `n`, and for even `n = 2m` it equals the coefficient of `x^m` in `prod_{k >= 1} (1 - x^k)^(-2)`.

## Why It Works

Walk along the upper-right boundary of the Young diagram from bottom-right to top-left. Record `0` for each left step and `1` for each up step.

Removing a domino on the rim swaps a pair of boundary steps that sit two indices apart (`100` to `001` or `110` to `011`). Split the step sequence into even-indexed and odd-indexed positions. Each domino removal swaps an adjacent `10` inside one subsequence and leaves the other subsequence unchanged.

Repeated swaps reduce both subsequences independently to their sorted forms. That produces two unconstrained partitions whose sizes sum to `(n - |core|) / 2`, where `core` is the staircase 2-core left behind. The signed checkerboard balance determines the 2-core uniquely, so the 2-core is empty if and only if black and white cells match in count.

Therefore, the count of domino-tileable Young diagrams of size `n = 2m` is the number of 2-colored partitions of `m`. Running the standard unbounded knapsack loop twice over parts `1..50` builds the exact table in `dp[0..50]`.

The maximum answer occurs at `n = 100` (`m = 50`) and equals `103679156`. That value fits comfortably inside both 32-bit and 64-bit signed integers.

## Code

The DP table fills `dp[0..50]` with two passes of unbounded partition transitions:

```nim
dp[0] = 1
for c in 1..2:
  for p in 1..M:
    for s in p..M: inc dp[s], dp[s - p]
```

Each query answers `0` for odd `n` and `dp[n shr 1]` for even `n`:

```nim
for i in 1..nextInt():
  let n = nextInt()
  if n < 0: break
  res.add(if (n and 1) == 0: $dp[n shr 1] else: "0")
  res.add('\n')
stdout.write(res)
```

## Complexity

Let `M = 50` be half the maximum value of `n`, and let `T` be the number of test cases.

- **Time:** `O(M^2 + T)` — two passes of nested loops over `1..M`, then constant-time lookup per query.
- **Space:** `O(M)` — one array of `51` integers plus fixed input and output buffers.
