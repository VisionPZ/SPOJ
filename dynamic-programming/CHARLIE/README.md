# CHARLIE — Charlie and the Chocolate Factory (SPOJ)

https://www.spoj.com/problems/CHARLIE/

## Problem

A factory feeds `M` conveyor belts of `N` cells each. Every cell on a new belt sums five distinct cells from the previous belt modulo `10007`. Given the fixed five-cell rule and the state of the `M`-th belt, recover the unique state of the first belt modulo `10007`.

Input starts with `N` and `M`. The next `N` lines each list five distinct 1-based cell indices from `1` to `N`.

The final line gives the `N` integers on the `M`-th belt. Output prints the `N` integers on the first belt on one line, separated by spaces.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Cells per belt `N` | `5 <= N <= 100` |
| Conveyor belts `M` | `1 <= M < 2^31` |
| Sources per cell | `5` distinct indices in `[1, N]` |
| Modulus `primeMod` | `10007` (prime) |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

A unique solution modulo `10007` exists for every valid test case.

Sample input:

```text
6 3
1 2 3 4 5
1 2 3 4 6
1 2 3 5 6
1 2 4 5 6
1 3 4 5 6
2 3 4 5 6
13 12 12 12 14 12
```

Sample output:

```text
1 0 0 0 2 0
```

## Idea

Think of each belt transition as one stencil card. Square the card to jump `M - 1` steps instead of stamping it billions of times. Build the `N x N` transition matrix `A`, raise it to `M - 1` modulo `10007`, and solve one linear system.

Left-to-right binary exponentiation computes `A^(M - 1)` with at most `30` dense squarings and `30` sparse row-sum multiplies. Gauss-Jordan elimination over `GF(10007)` (integers modulo the prime `10007`) then recovers the first belt in one pass. Stepping backward or forward one belt at a time costs `O(M * N)`, which times out when `M` reaches `2^31 - 1`.

Combining matrix exponentiation with linear solving turns two billion belt steps into one millisecond-scale calculation.

## Why It Works

1. Define `A[r][c] = 1` when cell `r` sums cell `c` from the previous belt, and `0` otherwise.
2. One belt transition maps column vector `v` to `A * v mod 10007`.
3. Repeating that rule `M - 1` times gives `A^(M - 1) * x = y (mod 10007)`, where `x` is the first belt and `y` is the `M`-th belt.
4. When `M = 1`, zero transitions happen, so `x = y mod 10007` immediately.
5. Because `10007` is prime, every nonzero remainder has a modular inverse `v^(10007 - 2) mod 10007` by Fermat's little theorem.
6. The statement guarantees a unique solution, so `A^(M - 1)` is invertible over `GF(10007)` and Gauss-Jordan elimination finds a nonzero pivot in every column.
7. Because `A` commutes with its powers, `A * P` equals `P * A` and needs only five row additions per output entry instead of `N` multiplications.

The table below lists each term in the matrix reduction.

| Symbol | Formula | Role |
| :--- | :--- | :--- |
| `stepCount` | `M - 1` | number of transitions between belt `1` and belt `M` |
| `A` | `0/1` matrix (`5` ones per row) | single-step linear map over `GF(10007)` |
| `powerMatrix` | `A^(M - 1) mod 10007` | combined map from belt `1` to belt `M` |
| `pivotInv` | `v^(10005) mod 10007` | inverse used to normalize the pivot row |
| `beltState` | solution to `powerMatrix * x = y` | recovered cell counts on belt `1` |

Every dot product during squaring stays at or below `100 * 10006^2 = 10012003600`, which fits comfortably inside signed `int64`.

Worked example on the sample (`N = 6`, `M = 3`, `stepCount = 2`):

- Belt 1 is `x = [1, 0, 0, 0, 2, 0]`.
- One step produces belt 2: `A * x = [3, 1, 3, 3, 3, 2]`.
- Squaring `A` gives `powerMatrix = A^2` with `5` on the diagonal and `4` off the diagonal.
- Row 1 of `A^2 * x` is `5*1 + 4*0 + 4*0 + 4*0 + 4*2 + 4*0 = 13`.
- Repeating for all six rows yields `y = [13, 12, 12, 12, 14, 12]`.
- Solving `A^2 * x = y (mod 10007)` recovers `[1, 0, 0, 0, 2, 0]`.

Nim's `mod` keeps the sign of a negative dividend, so every subtraction adds `primeMod` when the difference drops below zero.

## Code

Each block below comes verbatim from `solution.nim`.

Bulk input scanner skips whitespace, accepts an optional minus sign, and parses integers without allocating token strings:

```nim
proc nextInt(buffer: string, scanPos: var int): int64 =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var isNegative = false
  if scanPos < totalLength and buffer[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0'i64
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10'i64 + int64(int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value
```

The scanner runs in `O(bytes)` time and handles blank lines, tabs, leading zeros, and missing trailing newlines.

Dense matrix squaring uses `ikj` loop order, skips zero entries, and takes the remainder once per row cell:

```nim
proc squareMatrix(current: var Matrix, scratch: var Matrix, accum: var RowAccum, cellCount: int) =
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    for colIdx in 0 ..< cellCount:
      accum[colIdx] = 0'i64
    for midIdx in 0 ..< cellCount:
      let leftVal = current[rowBase + midIdx]
      if leftVal == 0'i64:
        continue
      let midBase = midIdx * cellCount
      for colIdx in 0 ..< cellCount:
        accum[colIdx] += leftVal * current[midBase + colIdx]
    for colIdx in 0 ..< cellCount:
      scratch[rowBase + colIdx] = accum[colIdx] mod primeMod
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = scratch[entryIdx]
```

Accumulating into `accum` cuts modulo divisions from `N^3` to `N^2` per squaring, and `int64` prevents overflow on `100` products.

Sparse multiplication updates `current` to `A * current mod primeMod` by summing the five source rows directly:

```nim
proc multiplyByBase(current: var Matrix, scratch: var Matrix, sources: SourceTable, cellCount: int) =
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    let srcBase = rowIdx * fanIn
    let baseZero = sources[srcBase] * cellCount
    let baseOne = sources[srcBase + 1] * cellCount
    let baseTwo = sources[srcBase + 2] * cellCount
    let baseThree = sources[srcBase + 3] * cellCount
    let baseFour = sources[srcBase + 4] * cellCount
    for colIdx in 0 ..< cellCount:
      let totalSum = current[baseZero + colIdx] +
                     current[baseOne + colIdx] +
                     current[baseTwo + colIdx] +
                     current[baseThree + colIdx] +
                     current[baseFour + colIdx]
      scratch[rowBase + colIdx] = totalSum mod primeMod
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = scratch[entryIdx]
```

Each entry sums at most `5 * 10006 = 50030`, so one sparse multiply costs `O(N^2)` additions instead of `O(N^3)`.

Left-to-right binary exponentiation builds `A^(M - 1)` from the highest set bit of `stepCount` downward:

```nim
proc raiseTransition(current: var Matrix, scratch: var Matrix, accum: var RowAccum, sources: SourceTable, cellCount: int, stepCount: int64) =
  let entryCount = cellCount * cellCount
  for entryIdx in 0 ..< entryCount:
    current[entryIdx] = 0'i64
  for rowIdx in 0 ..< cellCount:
    let rowBase = rowIdx * cellCount
    let srcBase = rowIdx * fanIn
    for edgeIdx in 0 ..< fanIn:
      current[rowBase + sources[srcBase + edgeIdx]] = 1'i64
  var topBit = 0
  var probe = stepCount shr 1
  while probe > 0'i64:
    inc topBit
    probe = probe shr 1
  for bitPos in countdown(topBit - 1, 0):
    squareMatrix(current, scratch, accum, cellCount)
    if (stepCount and (1'i64 shl bitPos)) != 0'i64:
      multiplyByBase(current, scratch, sources, cellCount)
```

Starting at `A` performs at most `30` squarings for `M < 2^31`, and `1'i64 shl bitPos` avoids 32-bit shift overflow.

Gauss-Jordan elimination with partial pivoting reduces `powerMatrix` to the identity matrix and transforms `beltState` into the solution:

```nim
proc solveLinearSystem(matrix: var Matrix, rhs: var BeltVector, cellCount: int) =
  for colIdx in 0 ..< cellCount:
    var pivotRow = colIdx
    let pivotBaseDiag = colIdx * cellCount + colIdx
    if matrix[pivotBaseDiag] == 0'i64:
      for candidateRow in colIdx + 1 ..< cellCount:
        if matrix[candidateRow * cellCount + colIdx] != 0'i64:
          pivotRow = candidateRow
          break
    let colRowBase = colIdx * cellCount
    if pivotRow != colIdx:
      let pivotRowBase = pivotRow * cellCount
      for swapCol in colIdx ..< cellCount:
        swap(matrix[colRowBase + swapCol], matrix[pivotRowBase + swapCol])
      swap(rhs[colIdx], rhs[pivotRow])
    let pivotInv = modPow(matrix[pivotBaseDiag], primeMod - 2'i64)
    matrix[pivotBaseDiag] = 1'i64
    for scaleCol in colIdx + 1 ..< cellCount:
      matrix[colRowBase + scaleCol] = (matrix[colRowBase + scaleCol] * pivotInv) mod primeMod
    rhs[colIdx] = (rhs[colIdx] * pivotInv) mod primeMod
    for targetRow in 0 ..< cellCount:
      if targetRow == colIdx:
        continue
      let targetBase = targetRow * cellCount
      let factor = matrix[targetBase + colIdx]
      if factor == 0'i64:
        continue
      matrix[targetBase + colIdx] = 0'i64
      for elimCol in colIdx + 1 ..< cellCount:
        var nextEntry = matrix[targetBase + elimCol] - ((factor * matrix[colRowBase + elimCol]) mod primeMod)
        if nextEntry < 0'i64:
          nextEntry += primeMod
        matrix[targetBase + elimCol] = nextEntry
      var nextRhs = rhs[targetRow] - ((factor * rhs[colIdx]) mod primeMod)
      if nextRhs < 0'i64:
        nextRhs += primeMod
      rhs[targetRow] = nextRhs
```

Eliminating both above and below the pivot skips a separate back-substitution pass, and the negative check keeps every entry inside `[0, 10006]`.

## Complexity

Let `N` be the number of cells (`<= 100`) and `M` be the number of belts (`< 2^31`).

The table below lists time and space for every phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(N)` | `O(input bytes)` |
| Matrix exponentiation | `O(N^3 log M)` | `O(N^2)` |
| Gauss-Jordan elimination | `O(N^3)` | `O(1)` extra |
| Buffered output | `O(N)` | `O(flushBlockBytes)` |
| Total | `O(N^3 log M)` | `O(N^2 + flushBlockBytes)` |

At `N = 100` and `M = 2^31 - 1`, `powerMatrix` uses `30` squarings of about `10^6` operations each. Naive belt-by-belt simulation takes `O(M * N)` steps, which exceeds `2 * 10^11` operations at the upper bound.

Fixed global `100 x 100` arrays keep memory small while running well under the time limit.
