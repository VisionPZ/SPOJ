# SWAP_MED — Swap (Medium - Level 200) (SPOJ)

https://www.spoj.com/problems/SWAP_MED/

## Problem

Given two sequences `a` and `b` of length `n` with integer entries in `0 .. k - 1`, you can swap `a[i]` and `b[i]` at any index `i`. Count how many ordered initial pairs `(a, b)` can be turned into two non-decreasing sequences, modulo `10^9 + 7`.

Input gives `T` on the first line, followed by `T` lines each containing two space-separated integers `n` and `k`. Output prints the answer modulo `10^9 + 7` on one line per case.

The table lists the constraints and judge limits.

| Item | Value |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10^5` |
| Smaller dimension `min(n, k)` | `1 <= min(n, k) <= 200` |
| Larger dimension `max(n, k)` | `1 <= max(n, k) < 10^18` |
| Modulus | `10^9 + 7` |
| Time limit | `20 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The large gap between `min(n, k)` and `max(n, k)` means the solver must precompute over the small side and evaluate the large side directly.

Sample input:

```
6
2 1
1 2
1 3
2 2
3 2
2 3
```

Sample output:

```
1
4
9
11
26
46
```

## Idea

Think of filling a pair of sorted ledgers one allowed number at a time, choosing which slots stay paired and which wait for a larger match.

Sort each column into `(min(a[i], b[i]), max(a[i], b[i])) = (x[i], y[i])`. The pair is solvable if and only if both `x` and `y` are non-decreasing, and each strict pair `x[i] < y[i]` contributes a swap factor of `2`.

We precompute small counts with a value-sweep dynamic programming (DP) table and extend the large dimension using Newton interpolation (a polynomial written in falling factorials). When `n <= 200`, the answer is a degree-`2n` polynomial in `k`; when `k <= 200`, it equals `P_k(n) + 2^n * Q_k(n)`.

A naive DP over all indices takes `O(n * k^2)` per test case, which cannot finish when `max(n, k)` reaches `10^18`.

Precomputing tables once turns every query into at most `600` modular multiplications.

## Why It Works

1. Sorting each pair lets us place `x[i] = min(a[i], b[i])` into `a` and `y[i] = max(a[i], b[i])` into `b`. Both sequences stay non-decreasing only when `x[1] <= ... <= x[n]` and `y[1] <= ... <= y[n]`.
2. Each column with `x[i] = y[i]` gives `1` original ordered pair, and each column with `x[i] < y[i]` gives `2`. The weight of a valid `(x, y)` pair is `2^(count of x[i] < y[i])`.
3. Processing values `v = 0 .. k - 1` tracks `upperIdx` (count of `x[i] <= v`) and `lowerIdx` (count of `y[i] <= v`), with `0 <= lowerIdx <= upperIdx <= n`.
4. Advancing one value splits into two atomic phases. First, raise `lowerIdx` with weight `1` (raising both together once `lowerIdx == upperIdx` for equal pairs `x[i] = y[i] = v`); second, raise `upperIdx` with weight `2` (creating strict pairs `x[i] = v < y[i]`).
5. For fixed `n`, a valid pair sequence uses at most `2n` distinct values, so choosing those values from `k` gives a polynomial in `k` of degree `2n` with `F(n, 0) = 0`.
6. For fixed `k`, the distinct pairs `(x[i], y[i])` form a chain with at most `k` diagonal points (`x = y`, factor `z / (1 - z)`) and at most `2k - 3` strict points (`x < y`, factor `2z / (1 - 2z)`).
7. Toggling the minimum point `(0, 0)` cancels every chain at `z -> infinity`, so the generating function is strictly proper. Thus `F(n, k) = P_k(n) + 2^n * Q_k(n)` holds for all `n >= 0`, with `deg(P_k) = k - 1` and `deg(Q_k) = 2k - 4` for `k >= 2`.
8. Applying forward differences `k` times kills `P_k(n)` and yields `2^n * (I + 2 * Delta)^k Q_k(n)`, where `Delta` shifts Newton coefficients down by one. Inverting `I + 2 * Delta` `k` times recovers `Q_k`, and subtracting `2^n * Q_k(n)` recovers `P_k`.
9. Because `10^9 + 7` is prime, Fermat's theorem reduces `2^n` modulo `10^9 + 6`, and a two-part lookup table computes `2^n` in one multiply. Pre-multiplying each Newton coefficient by `1 / j!` removes divisions from query time.

The table maps each formula term to its role and degree bound.

| Term | Role | Bound |
| :--- | :--- | :--- |
| `dpGrid[u][l]` | Weighted count with `u` values `x <= v` and `l` values `y <= v` | `0 <= l <= u <= 596` |
| `cnFolded[n][j]` | Falling-factorial coefficient of `F(n, k)` for small `n` | `0 <= j <= 2n` |
| `pkFolded[k][j]` | Falling-factorial coefficient of `P_k(n)` for small `k` | `0 <= j <= k - 1` |
| `qkFolded[k][j]` | Falling-factorial coefficient of `Q_k(n)` for small `k` | `0 <= j <= 2k - 4` |
| `powTwoLow`, `powTwoHigh` | Split table for `2^(e mod (10^9 + 6))` | `2^15` entries each |

Each row fits inside static arrays totaling under `4 MB`.

Tracing `advanceDpLayer` for `k = 1` and `k = 2` up to `n = 3` shows the exact counts.

| Value step | `u = 0` | `u = 1` | `u = 2` | `u = 3` | Diagonal `F(0..3, k)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `k = 1` | `[1]` | `[2, 1]` | `[4, 2, 1]` | `[8, 4, 2, 1]` | `[1, 1, 1, 1]` |
| `k = 2` | `[1]` | `[4, 4]` | `[12, 14, 11]` | `[32, 40, 36, 26]` | `[1, 4, 11, 26]` |

The diagonal entries match the sample answers `F(1, 2) = 4`, `F(2, 2) = 11`, and `F(3, 2) = 26`.

## Code

Split-table modular exponentiation computes `2^n mod (10^9 + 7)` in constant time.

```nim
proc powTwoMod(exponent: int64): int64 {.inline.} =
  var reduced = exponent
  if reduced >= phiMod:
    reduced = reduced mod phiMod
  let lowPart = int64(powTwoLow[int(reduced and tableMask)])
  let highPart = int64(powTwoHigh[int(reduced shr tableShift)])
  result = (lowPart * highPart) mod modValue
```

It reduces exponents modulo `phiMod = 10^9 + 6`, which avoids overflow for `n < 10^18`. The two lookups multiply modulo `modValue` in `O(1)`.

One value-sweep DP step runs both atomic phases in place.

```nim
proc advanceDpLayer(limitN: int) =
  for upperIdx in 0 .. limitN:
    for lowerIdx in 1 .. upperIdx:
      dpGrid[upperIdx][lowerIdx] = addMod32(dpGrid[upperIdx][lowerIdx], dpGrid[upperIdx][lowerIdx - 1])
    if upperIdx < limitN:
      dpGrid[upperIdx + 1][upperIdx + 1] = addMod32(dpGrid[upperIdx + 1][upperIdx + 1], dpGrid[upperIdx][upperIdx])
  for upperIdx in 0 ..< limitN:
    for lowerIdx in 0 .. upperIdx:
      let baseVal = dpGrid[upperIdx][lowerIdx]
      let doubled = addMod32(baseVal, baseVal)
      dpGrid[upperIdx + 1][lowerIdx] = addMod32(dpGrid[upperIdx + 1][lowerIdx], doubled)
```

The first loop computes row prefix sums and carries the diagonal upward with weight `1`. The second loop pushes every state down one row with weight `2`. All values stay in `int32` via `addMod32` with no divisions, costing `O(limitN^2)` per value step.

Table construction saves small answers, extracts `cnFolded`, and inverts `(I + 2 * Delta)^k` for `pkFolded` and `qkFolded`.

```nim
  for valueCount in 2 .. maxSmall:
    let degP = valueCount - 1
    let degQ = valueCount * 2 - 4
    let spanLen = degP + degQ + 2
    for idx in 0 ..< spanLen:
      workDiff[idx] = fkValues[valueCount][idx]
    for step in 1 .. valueCount:
      let lastIdx = spanLen - step - 1
      for idx in 0 .. lastIdx:
        workDiff[idx] = subMod32(workDiff[idx + 1], workDiff[idx])
    for idx in 0 .. degQ:
      workQ[idx] = int32((int64(workDiff[idx]) * int64(invPowTwo[idx])) mod modValue)
    for order in 1 .. degQ:
      var idx = degQ
      while idx >= order:
        workQ[idx] = subMod32(workQ[idx], workQ[idx - 1])
        dec idx
    for step in 1 .. valueCount:
      var idx = degQ - 1
      while idx >= 0:
        let doubled = addMod32(workQ[idx + 1], workQ[idx + 1])
        workQ[idx] = subMod32(workQ[idx], doubled)
        dec idx
    for idx in 0 .. degQ:
      workEval[idx] = workQ[idx]
    for seqLen in 0 .. degP:
      let qTerm = (int64(powTwoLow[seqLen]) * int64(workEval[0])) mod modValue
      workP[seqLen] = subMod32(fkValues[valueCount][seqLen], int32(qTerm))
      for idx in 0 ..< degQ:
        workEval[idx] = addMod32(workEval[idx], workEval[idx + 1])
    for order in 1 .. degP:
      var idx = degP
      while idx >= order:
        workP[idx] = subMod32(workP[idx], workP[idx - 1])
        dec idx
    for idx in 0 .. degP:
      pkFolded[valueCount][idx] = int32((int64(workP[idx]) * int64(invFact[idx])) mod modValue)
    for idx in 0 .. degQ:
      qkFolded[valueCount][idx] = int32((int64(workQ[idx]) * int64(invFact[idx])) mod modValue)
```

`spanLen` covers indices `0 .. 3k - 4`, matching the `k` coefficients of `P_k` plus `2k - 3` coefficients of `Q_k`. Shifting `workEval` forward produces `Q_k(0 .. k - 1)` using additions only. Each iteration runs in `O(k^2)`, summing to `O(maxSmall^3)`.

Query dispatch selects the direct table, the `k`-polynomial, or the `n`-polynomial split.

```nim
proc evalPair(seqLength, valueCount: int64): int64 {.inline.} =
  if seqLength <= maxSmall and valueCount <= maxSmall:
    return int64(fkValues[int(valueCount)][int(seqLength)])
  if seqLength <= maxSmall:
    let kMod = valueCount mod modValue
    let nIdx = int(seqLength)
    return evalSmallK(nIdx, nIdx * 2, kMod)
  if valueCount == 1:
    return 1
  let kIdx = int(valueCount)
  let nMod = seqLength mod modValue
  let pPart = evalPolyP(kIdx, kIdx - 1, nMod)
  let qPart = evalPolyQ(kIdx, kIdx * 2 - 4, nMod)
  result = (pPart + powTwoMod(seqLength) * qPart) mod modValue
```

Handling `valueCount == 1` separately avoids a negative degree `kIdx * 2 - 4`. Each falling-factorial evaluation loops over pre-divided coefficients in `O(min(n, k))`.

Bulk input reads stdin once into a single buffer, scans `int64` tokens by byte range, and flushes output in `1 shl 18`-byte blocks.

```nim
proc main() =
  initMathTables()
  initPairTables()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount: int64 = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var seqLength: int64 = 0
  var valueCount: int64 = 0
  for caseIndex in 0 ..< caseCount:
    if not readNextInt(inputData, scanPos, seqLength):
      break
    if not readNextInt(inputData, scanPos, valueCount):
      break
    outputBuffer.add $evalPair(seqLength, valueCount)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

Using `readNextInt` skips blank lines, tabs, and CRLF endings without allocating tokens. Flushing at `flushBlockBytes` bounds buffer memory and avoids per-line stream overhead.

## Complexity

Let `M = 200` be the maximum value of `min(n, k)` and `T` be the number of test cases.

The table breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Math and `2^n` split tables | `O(M + sqrt(mod))` | `O(sqrt(mod))` |
| Value-sweep DP (`k <= 400`) | `O(M^3)` | `O(M^2)` |
| Newton and `(I + 2 * Delta)` inversion | `O(M^3)` | `O(M^2)` |
| Answering all `T` queries | `O(T * M)` | `O(1)` extra |
| Total | `O(M^3 + T * M)` | `O(M^2 + sqrt(mod))` |

Overall cost is `O(M^3 + T * M)` time and `O(M^2 + sqrt(mod))` space, well under the limits for `M = 200` and `T = 10^5`. By contrast, running DP per query costs `O(T * max(n, k) * min(n, k)^2)`, which cannot handle `max(n, k) < 10^18`.

Precomputing the `M`-sized polynomial bases pays once and answers every huge query in linear time in `min(n, k)`.
