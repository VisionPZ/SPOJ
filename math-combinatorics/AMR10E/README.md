# AMR10E — Stocks Prediction (SPOJ)

<https://www.spoj.com/problems/AMR10E/>

## Problem

Each test defines a linear recurrence of order `R` (`1 <= R <= 8`) with seed values `S(1)..S(R)` and weights `a1..aR`.
For every month `n > R`, predicted sales equal `a1*S(n-1) + a2*S(n-2) + ... + aR*S(n-R)`.

Given `N` (`1 <= N <= 10^9`) and step `K` (`1 <= K <= 8`), sum the first `N` sampled months `S(K), S(2K), ..., S(NK)`.
There are at most `T <= 40` tests, and every seed and weight satisfies `0 <= value < 1,000,000,007`.
Output each sum modulo `1,000,000,007` on its own line.

## Idea

Walking month by month takes up to `N * K = 8 * 10^9` steps, which misses the time limit by a wide margin.
Instead, pack the last `R` sequence values into a state vector `v(t) = [S(t), S(t - 1), ..., S(t - R + 1)]`.
A single `R x R` companion matrix `companion` advances `v(t)` to `v(t + 1)`.

Raising `companion` to the power `K` produces `stepMatrix`, which jumps directly from `v(t)` to `v(t + K)`.
Adding one extra accumulator row forms an `(R + 1) x (R + 1)` matrix `trans` that tracks both the state and the running sum.
Binary exponentiation then computes `trans^remSteps * stateVec` in `O(log N)` matrix multiplications.

The table below shows how the solver splits the requested months into two parts.

| Range of `m` | Condition | How it adds `S(m * K)` |
| :--- | :--- | :--- |
| Prefix | `m * K < R` | Add `seeds[m * K - 1]` directly into `prefixSum` |
| Tail | `m * K >= R` | Compute terms up to `startIndex`, then apply `trans^remSteps` |

This split keeps the recurrence state valid at `startIndex` even when `K` is smaller than `R`.

## Why It Works

Let `firstBeyond = ceil(R / K)` and `startIndex = firstBeyond * K`.
Every index `m * K` with `m < firstBeyond` lies strictly inside the provided seed array `seeds[0..R-1]`.
If `N < firstBeyond`, the loop sums those seed entries directly and returns `prefixSum`.

Otherwise, the solver extends the sequence up to `startIndex`, which adds at most `K - 1 <= 7` terms.
At `t = startIndex`, the column vector `stateVec` holds `[S(startIndex), ..., S(startIndex - R + 1), 0]`.
Multiplying by `trans` updates the state by `K` steps and adds the old top entry `S(t)` into row `order`.

```nim
  var trans: Matrix
  for i in 0..<order:
    for j in 0..<order:
      trans[i][j] = stepMatrix[i][j]
  trans[order][0] = 1'i64
  trans[order][order] = 1'i64
```

After `remSteps = N - firstBeyond + 1` multiplications, row `order` holds the exact sum from `startIndex` through `N * K`.
Adding `prefixSum` modulo `1,000,000,007` produces the full sum from `S(K)` through `S(N * K)`.

Take the second sample: `N = 3`, `R = 2`, `K = 3`, `S = [1, 1]`, and `a = [1, 1]`.
Here `firstBeyond = 1`, `startIndex = 3`, `prefixSum = 0`, and `seqVals` reaches `[1, 1, 2]`.

Applying `trans` three times to `[2, 1, 0]` yields `[8, 5, 2]`, then `[34, 21, 10]`, then `[144, 89, 44]`.
Row `2` holds `44`, matching `S(3) + S(6) + S(9) = 2 + 8 + 34 = 44`.

## Code

To keep inner loops fast and overflow-free, `multiplyMatrices` accumulates each row in `uint64` and skips zero entries.
The largest possible row sum is `9 * (1,000,000,006)^2`, which is roughly half of `uint64`'s maximum value.

```nim
proc multiplyMatrices(leftMat, rightMat: Matrix, dim: int): Matrix =
  for i in 0..<dim:
    var rowSum: array[maxDim, uint64]
    for k in 0..<dim:
      let leftVal = uint64(leftMat[i][k])
      if leftVal == 0'u64:
        continue
      for j in 0..<dim:
        rowSum[j] += leftVal * uint64(rightMat[k][j])
    for j in 0..<dim:
      result[i][j] = int64(rowSum[j] mod modulusU64)
```

For the final exponentiation, the solver needs only the product of `trans^remSteps` with one column vector `stateVec`.
Multiplying the vector in place uses `multiplyMatrixVector` whenever a bit of `remSteps` is set, avoiding a second matrix accumulator.

```nim
  var remSteps = termCount - firstBeyond + 1'i64
  while remSteps > 0'i64:
    if (remSteps and 1'i64) != 0'i64:
      stateVec = multiplyMatrixVector(trans, stateVec, augDim)
    remSteps = remSteps shr 1
    if remSteps > 0'i64:
      trans = multiplyMatrices(trans, trans, augDim)
```

Input loads in one bulk `readBuffer` loop, parses integers with `readInt64`, and writes answers through a `256 KiB` output buffer.

## Complexity

Each test case computes `stepMatrix = companion^K` in `O(R^3 log K)` time.
Then it computes `trans^remSteps * stateVec` in `O((R + 1)^3 log N)` time.
With `T <= 40`, `R <= 8`, `K <= 8`, and `N <= 10^9`, total work is roughly `10^6` integer operations.

Memory usage stays `O(R^2)` for fixed stack matrices plus `O(input bytes)` for the bulk input buffer.
