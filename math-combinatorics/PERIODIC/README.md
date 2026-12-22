# PERIODIC — Periodic Points (SPOJ)

<https://www.spoj.com/problems/PERIODIC/>

## Problem

Given a piecewise linear map `f` from `[0, m]` to `[0, m]`, count solutions to `f^n(x) = x` modulo `mod`.
The map takes integer values at integers and draws straight segments on each unit interval `[k, k + 1]`.

Input contains test cases separated by blank lines, ending with `0`.
Each case gives `m`, then `m + 1` integers from `f(0)` through `f(m)`, then `n` and `mod`.
Print the solution count modulo `mod`, or `Infinity` when infinitely many solutions exist.

The bounds from the statement:

| Item | Bound |
|---|---|
| Interval count `m` | `1 <= m <= 80` |
| Map values `f(k)` | `0 <= f(k) <= m` |
| Period `n` | `1 <= n <= 5000` |
| Modulus `mod` | `2 <= mod <= 10000` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Because `m <= 80`, matrix exponentiation on unit intervals fits inside the one-second limit.

The sample case:

```
2
2 0 2
2 10

3
0 1 3 2
1 137

3
2 3 0 3
20 10000

0
```

```
4
Infinity
9074
```

## Idea

Think of each unit interval as a station on a train line that stretches across covered stations at every step.
Each closed loop of `n` interval transitions traps one unique fixed point, unless the loop has slope `+1` everywhere.

We first test for `Infinity` using signed unit-slope interval lifts.
Then we compute the trace of the interval matrix power `M^n` modulo `mod` by repeated squaring.
We subtract closed loops on directed endpoint rays (half-neighborhoods of integers) and add integer fixed points of `f^n`.

Composing `f` explicitly creates exponentially many linear segments as `n` grows to `5000`.
Tracking interval loops and endpoint rays solves each case in `O(m^3 log n)` time.

## Why It Works

1. Any non-integer fixed point `x` never hits an integer at any step, because `f` maps integers to integers.
2. Each closed walk of length `n` on non-constant unit intervals maps one closed subinterval `J` linearly onto its starting interval.
3. If every step has unit slope (`+1` or `-1`) with product `+1`, `f^n(x) = x` holds on all of `J` (`Infinity`).
4. Otherwise `J` contains a unique fixed point, and a decreasing bijection never fixes an endpoint.
5. An endpoint `e` stays fixed by an increasing walk iff its ray (`e + eps` or `e - eps`) returns in `n` steps.
6. Subtracting returning rays removes integer fixed points from `tr(M^n)`, and adding `intFixed` restores each one once.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `M[i][j]` | `1` if non-constant interval `[i, i + 1]` covers `[j, j + 1]` |
| `unitNext` | Directed unit-slope transition on `(interval, orientation)` pairs |
| `rayNext` | Out-degree `<= 1` transition on directed endpoint rays |
| `intervalTrace` | Sum of diagonal entries of `M^n` modulo `mod` |
| `rayTrace` | Count of rays fixed by `rayNext^n` modulo `mod` |
| `intFixed` | Count of integers `k` with `f^n(k) = k` modulo `mod` |
| `answer` | `(intervalTrace - rayTrace + intFixed) mod mod` |

Each term maps directly to one small array or matrix step in the program.

A script-traced worked example from the sample cases:

```
f=[2, 0, 2], n=2, mod=10
M=[[1, 1], [1, 1]]
tr(M^n) mod 10 = 4
rayNext=[3, 0, 0, 3]
tr(S^n) mod 10 = 1
intFixed = 1
answer = (4 - 1 + 1) mod 10 = 4
---
f=[2, 3, 0, 3], n=20, mod=10000
M=[[0, 0, 1], [1, 1, 1], [1, 1, 1]]
tr(M^n) mod 10000 = 9074
rayNext=[4, 5, 5, 0, 0, 5]
tr(S^n) mod 10000 = 3
intFixed = 3
answer = (9074 - 3 + 3) mod 10000 = 9074
```

Both traces match the sample output directly without constructing any piecewise linear segment list.

## Code

**Functional binary lifting.** This helper composes a partial function on up to `160` nodes `steps` times.

```nim
proc advanceFunctional[N: static[int]](
    nextArr: var array[N, int],
    currentArr: var array[N, int],
    stepArr: var array[N, int],
    scratchArr: var array[N, int],
    nodeCount: int,
    steps: int) =
  for i in 0 ..< nodeCount:
    currentArr[i] = i
    stepArr[i] = nextArr[i]
  var remainingSteps = steps
  while remainingSteps > 0:
    if (remainingSteps and 1) != 0:
      for i in 0 ..< nodeCount:
        let pos = currentArr[i]
        currentArr[i] = if pos < 0: -1 else: stepArr[pos]
    remainingSteps = remainingSteps shr 1
    if remainingSteps > 0:
      for i in 0 ..< nodeCount:
        let pos = stepArr[i]
        scratchArr[i] = if pos < 0: -1 else: stepArr[pos]
      for i in 0 ..< nodeCount:
        stepArr[i] = scratchArr[i]
```

The loop runs `O(log n)` iterations over `nodeCount <= 160` states.
Checking `pos < 0` guards dead transitions from constant intervals.
Total cost per call is `O(m log n)`.

**Matrix multiply modulo `mod`.** This routine multiplies two `size x size` matrices with delayed modular reduction.

```nim
proc multiplyMatrices(leftSlot, rightSlot, destSlot, size, modulus: int) =
  let modVal = uint64(modulus)
  for rowIdx in 0 ..< size:
    for colIdx in 0 ..< size:
      rowSums[colIdx] = 0'u64
    let rowBase = rowIdx * size
    for midIdx in 0 ..< size:
      let leftVal = matPool[leftSlot][rowBase + midIdx]
      if leftVal != 0'u32:
        let midBase = midIdx * size
        for colIdx in 0 ..< size:
          rowSums[colIdx] += uint64(leftVal * matPool[rightSlot][midBase + colIdx])
    for colIdx in 0 ..< size:
      matPool[destSlot][rowBase + colIdx] = uint32(rowSums[colIdx] mod modVal)
```

Products fit in `uint32` because `9999 * 9999 < 2^27`.
Row sums fit in `uint64` because `80 * 9999^2 < 2^33`.
Skipping zero entries speeds sparse maps and cuts division calls to one per output cell.

**Core solver.** This function tests for `Infinity`, raises `M` to `period`, and applies the endpoint correction.

```nim
  if hasUnitSlope:
    advanceFunctional(unitNext, unitCurrent, unitStep, unitScratch, rayCount, period)
    for i in 0 ..< intervalCount:
      if unitCurrent[i * 2] == i * 2:
        return -1

  var baseSlot = 0
  var resultSlot = 1
  var scratchSlot = 2
  let totalCells = intervalCount * intervalCount
  for idx in 0 ..< totalCells:
    matPool[baseSlot][idx] = 0'u32
  for i in 0 ..< intervalCount:
    var lowVal = mapValues[i]
    var highVal = mapValues[i + 1]
    if lowVal > highVal:
      let swapVal = lowVal
      lowVal = highVal
      highVal = swapVal
    let rowBase = i * intervalCount
    for j in lowVal ..< highVal:
      matPool[baseSlot][rowBase + j] = 1'u32

  var remainingSteps = period
  var hasResult = false
  while remainingSteps > 0:
    if (remainingSteps and 1) != 0:
      if not hasResult:
        for idx in 0 ..< totalCells:
          matPool[resultSlot][idx] = matPool[baseSlot][idx]
        hasResult = true
      else:
        multiplyMatrices(resultSlot, baseSlot, scratchSlot, intervalCount, modulus)
        let swapSlot = resultSlot
        resultSlot = scratchSlot
        scratchSlot = swapSlot
    remainingSteps = remainingSteps shr 1
    if remainingSteps > 0:
      multiplyMatrices(baseSlot, baseSlot, scratchSlot, intervalCount, modulus)
      let swapSlot = baseSlot
      baseSlot = scratchSlot
      scratchSlot = swapSlot
```

Rotating `baseSlot`, `resultSlot`, and `scratchSlot` avoids copying full `80 x 80` arrays after each multiply.
Initializing `resultSlot` on the first set bit skips an identity multiply.
Returning `-1` stops immediately when any signed unit-slope interval returns with orientation `+1`.

## Complexity

One test case splits into the following phases.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(bytes)` | `O(bytes)` |
| Infinity check | `O(m log n)` | `O(m)` |
| Matrix power `M^n` | `O(m^3 log n)` | `O(m^2)` |
| Ray and integer lifts | `O(m log n)` | `O(m)` |
| Output buffer | `O(1)` per case | `O(1)` block |

Matrix exponentiation dominates runtime, and fixed static pools keep memory flat across test cases.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(m^3 log n)` |
| Space | `O(m^2)` |

Direct piecewise-linear composition grows exponentially in `n`, whereas interval matrices stay polynomial in `m` and logarithmic in `n`.
