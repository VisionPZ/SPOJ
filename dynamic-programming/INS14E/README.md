# INS14E — Glorious Gamblers (SPOJ)

https://www.spoj.com/problems/INS14E/

## Problem

An `M` by `N` grid holds non-negative integers `A[i][j]`. A token starts at `(1, 1)` and moves to `(M, N)` by stepping east, south, or south-east. At each cell before `(M, N)`, a fair coin picks whether the next step minimizes or maximizes the expected remaining sum, and we compute the expected total sum including both endpoints to six decimal places.

Input starts with `T`, the number of test cases. Each case gives `M` and `N`, then `M` lines of `N` integers for `A`. Output one line per case with the expected sum formatted to exactly six decimal places.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Grid dimensions `M, N` | `2 <= M, N <= 500` |
| Cell values `A[i][j]` | `0 <= A[i][j] <= 1,000,000` |
| Maximum answer | `749,500,000.000000` |
| Maximum input size | about `20 MB` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The large input size requires buffered reads and a direct integer parser.

Sample input:

```text
1
2 3
1 2 2
3 5 1
```

Sample output:

```text
8.250000
```

## Idea

Working backward from the finish line turns a branching coin game into one flat table scan, like filling in route costs from the destination back to the driveway. At any cell `(i, j)`, the expected total depends only on the cell's own value plus half of the lowest and highest values among its reachable neighbors. We run bottom-up dynamic programming (reusing solved sub-cells from the bottom-right corner upward) in `O(M * N)` time per grid using one row of 128-bit fixed-point numbers (exact integer part plus 64 fractional binary bits).

Searching every path takes exponential time because each step can branch up to three ways across up to 998 moves. Fixed-point arithmetic with 64 fractional bits also avoids binary floating-point rounding drift at values near `10^9`.

## Why It Works

1. From `(M, N)`, no move remains, so `dp[M][N] = A[M][N]`.
2. On the bottom row, only the east neighbor stays inside the grid, so `dp[M][j] = A[M][j] + dp[M][j + 1]`.
3. On the rightmost column, only the south neighbor stays inside the grid, so `dp[i][N] = A[i][N] + dp[i + 1][N]`.
4. At every interior cell, heads (probability `1/2`) picks the minimum neighbor value and tails (probability `1/2`) picks the maximum neighbor value.
5. Because moves only increase the row or column index, filling rows from `M` down to `1` and columns from `N` down to `1` guarantees every neighbor is already solved.
6. Only the current row and the saved diagonal value `diagHi`/`diagLo` are needed, reducing DP storage from `M * N` entries to `N` entries.
7. Every average divides by `2`, so the exact value at depth `k <= 64` has denominator dividing `2^64` and sits exactly in `(hi, lo)` with zero rounding error.
8. At depth up to `998`, each step drops at most half a `2^-64` bit, bounding total error below `500 * 2^-64` (under `3e-17`).
9. Round-half-to-even converts `(dpHi[0], dpLo[0])` to six decimal places, matching exact ties such as `1/128 = 0.0078125 -> 0.007812`.
10. Maximum payoff occurs when every cell equals `1,000,000`, giving `1,000,000 * (1 + (499 + 998) / 2) = 749,500,000.000000`, well inside a 32-bit integer part.

This table defines each term in the backward recurrence.

| Term | Meaning |
| --- | --- |
| `dp[i][j]` | Expected total payoff starting at cell `(i, j)` |
| `A[i][j]` | Payoff value stored at cell `(i, j)` |
| `S(i, j)` | In-bounds neighbors among east, south, and south-east |
| `minVal`, `maxVal` | Smallest and largest `dp` values across `S(i, j)` |
| `(dpHi, dpLo)` | Unsigned fixed-point value representing `dpHi + dpLo / 2^64` |

Every cell combines only `A[i][j]` with the two extreme values of `S(i, j)`.

Worked trace for the sample (`M = 2`, `N = 3`):

```text
cell (2,3) value=1 base -> 1.000000
cell (2,2) value=5 nbrs=[(2,3)=1.00] min=1.00 max=1.00 -> 6.000000
cell (2,1) value=3 nbrs=[(2,2)=6.00] min=6.00 max=6.00 -> 9.000000
cell (1,3) value=2 nbrs=[(2,3)=1.00] min=1.00 max=1.00 -> 3.000000
cell (1,2) value=2 nbrs=[(1,3)=3.00, (2,2)=6.00, (2,3)=1.00] min=1.00 max=6.00 -> 5.500000
cell (1,1) value=1 nbrs=[(1,2)=5.50, (2,1)=9.00, (2,2)=6.00] min=5.50 max=9.00 -> 8.250000
```

Cell `(1, 1)` finishes at `8.250000`, matching the sample output.

## Code

Bulk input refill and direct non-negative integer scanner:

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch >= '0' and ch <= '9':
      break
  var acc = ord(ch) - firstDigitCode
  while true:
    if not nextByte(ch):
      break
    if ch < '0' or ch > '9':
      break
    acc = acc * 10 + (ord(ch) - firstDigitCode)
  parsed = acc
  return true
```

`inputBuf` reads up to `262,144` bytes per system call, and `readNextInt` skips spaces, tabs, blank lines, and line endings without allocating strings.
Because every stated input value is non-negative, the scanner stops only on non-digits or end-of-file.
Cost is linear in total input bytes.

Fixed-point output formatter with block buffering:

```nim
proc writeFixed6(hiVal, loVal: uint64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  let loLow = loVal and lowMask32
  let loHigh = loVal shr 32
  let prodLow = loLow * decimalScale
  let prodMid = loHigh * decimalScale + (prodLow shr 32)
  let fracInt = prodMid shr 32
  let fracRem = (prodMid shl 32) or (prodLow and lowMask32)
  var intPart = hiVal
  var decPart = fracInt
  if fracRem > halfBit64 or (fracRem == halfBit64 and (decPart and 1'u64) == 1'u64):
    inc decPart
    if decPart == decimalScale:
      decPart = 0'u64
      inc intPart
  if intPart == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var revDigits: array[24, char]
    var digitCount = 0
    var rem = intPart
    while rem > 0'u64:
      let quot = rem div 10'u64
      revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'u64))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '.'
  inc outputPos
  var fracDigits: array[6, char]
  var fracRemDigits = decPart
  for digitPos in countdown(5, 0):
    let quot = fracRemDigits div 10'u64
    fracDigits[digitPos] = char(firstDigitCode + int(fracRemDigits - quot * 10'u64))
    fracRemDigits = quot
  for digitPos in 0 .. 5:
    outputBuf[outputPos] = fracDigits[digitPos]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Splitting `loVal` into 32-bit halves computes `loVal * 1,000,000` exactly without 128-bit integer language extensions.
When rounding increments `decPart` to `1,000,000`, the carry resets `decPart` to zero and adds one to `intPart`.
Cost is constant per test case.

One-row backward minimax DP using fixed-point pairs:

```nim
proc lessFixed(leftHi, leftLo, rightHi, rightLo: uint64): bool {.inline.} =
  leftHi < rightHi or (leftHi == rightHi and leftLo < rightLo)

proc solveGrid(rowCount, colCount: int) =
  let totalCells = rowCount * colCount
  for cellIndex in 0 ..< totalCells:
    var value = 0
    discard readNextInt(value)
    cellValues[cellIndex] = int32(value)
  let lastRowOffset = (rowCount - 1) * colCount
  let lastCol = colCount - 1
  dpHi[lastCol] = uint64(cellValues[lastRowOffset + lastCol])
  dpLo[lastCol] = 0'u64
  for colIndex in countdown(lastCol - 1, 0):
    dpHi[colIndex] = dpHi[colIndex + 1] + uint64(cellValues[lastRowOffset + colIndex])
    dpLo[colIndex] = 0'u64
  for rowIndex in countdown(rowCount - 2, 0):
    let rowOffset = rowIndex * colCount
    var diagHi = dpHi[lastCol]
    var diagLo = dpLo[lastCol]
    dpHi[lastCol] = diagHi + uint64(cellValues[rowOffset + lastCol])
    dpLo[lastCol] = diagLo
    for colIndex in countdown(lastCol - 1, 0):
      let rightHi = dpHi[colIndex + 1]
      let rightLo = dpLo[colIndex + 1]
      let downHi = dpHi[colIndex]
      let downLo = dpLo[colIndex]
      var minHi = rightHi
      var minLo = rightLo
      var maxHi = downHi
      var maxLo = downLo
      if lessFixed(maxHi, maxLo, minHi, minLo):
        let swapHi = minHi
        let swapLo = minLo
        minHi = maxHi
        minLo = maxLo
        maxHi = swapHi
        maxLo = swapLo
      if lessFixed(diagHi, diagLo, minHi, minLo):
        minHi = diagHi
        minLo = diagLo
      elif lessFixed(maxHi, maxLo, diagHi, diagLo):
        maxHi = diagHi
        maxLo = diagLo
      diagHi = downHi
      diagLo = downLo
      let sumLo = minLo + maxLo
      let carry = if sumLo < minLo: 1'u64 else: 0'u64
      let sumHi = minHi + maxHi + carry
      var avgLo = (sumLo shr 1) or (sumHi shl 63)
      var avgHi = sumHi shr 1
      if (sumLo and 1'u64) == 1'u64 and (avgLo and 1'u64) == 1'u64:
        inc avgLo
        if avgLo == 0'u64:
          inc avgHi
      dpHi[colIndex] = avgHi + uint64(cellValues[rowOffset + colIndex])
      dpLo[colIndex] = avgLo
  writeFixed6(dpHi[0], dpLo[0])
```

`rowIndex` walks from `rowCount - 2` down to `0`, and `colIndex` walks from `lastCol - 1` down to `0`.
Saving `downHi` and `downLo` into `diagHi` and `diagLo` before overwriting `dpHi[colIndex]` preserves the south-east neighbor for `colIndex - 1`.
Cost is `O(rowCount * colCount)` with constant integer operations per cell.

Driver loop and final buffer flush:

```nim
proc main() =
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1 .. testCaseCount:
    var rowCount = 0
    var colCount = 0
    discard readNextInt(rowCount)
    discard readNextInt(colCount)
    solveGrid(rowCount, colCount)
  flushOutput()

main()
```

An empty input returns immediately, and `flushOutput()` writes any buffered lines before exit.
Cost is proportional to the number of test cases `T`.

## Complexity

Total work scales linearly with the number of input cells, `O(M * N)` per case, and uses about `1.5 MB` of static memory.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read grid values | `O(M * N)` | `O(M * N)` flat array (`1 MB` max) |
| Input and output buffers | `O(input bytes + T)` | `512 KB` fixed buffers |
| Backward DP sweep | `O(M * N)` | `O(N)` fixed-point row (`8 KB` max) |
| Format and write answer | `O(1)` per case | `O(1)` scratch digits |
| Total over `T` cases | `O(T * M * N)` | `O(M * N)` plus fixed I/O buffers |

A direct recursive path search explores up to `3^(M + N)` routes, which cannot finish even on modest grids.
This single-row DP handles the largest allowed grid in linear cell time with exact dyadic rounding.
