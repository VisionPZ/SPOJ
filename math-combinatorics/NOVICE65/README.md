# NOVICE65 — Derangements HARD (SPOJ)

https://www.spoj.com/problems/NOVICE65/

## Problem

You are given an array of `N` integers where values can repeat. Count the distinct rearrangements where no position holds the same value it held in the original array.

Each input begins with the test-case count `T`. Each case has `N` on the first line and `N` space-separated integers `Ai` on the second line. Output one integer per line giving the number of valid rearrangements.

The table below lists the input bounds and judge limits.

| Constraint | Value |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Array length `N` | `1 <= N <= 15` |
| Element value `Ai` | `0 <= Ai < N` |
| Time limit | `0.402s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The small limits keep every answer inside a signed 64-bit integer.

```
Input:
2
5
1 1 2 2 3
6
0 0 0 1 1 1

Output:
4
1
```

## Idea

Think of each value's copies as cards with forbidden slots. We combine one value's fixed-point counts at a time using inclusion-exclusion (adding choices, then subtracting overlaps).

Only value frequencies matter. We precompute binomial coefficients and merge each value's exponential generating factor (a factorial-scaled polynomial) using binomial convolution. Each case uses at most 105 integer multiply-adds, while listing permutations takes up to `15!` steps.

One tiny polynomial pass replaces factorial-time permutation search.

## Why It Works

1. The original order of positions does not change the answer; only the frequency `c` of each distinct value matters.
2. If any value appears more than `N / 2` times, no valid placement exists, so the answer is `0`.
3. For a value with count `c`, choosing `r` copies to stay fixed leaves `d = c - r` copies free to move.
4. By inclusion-exclusion, weighting `d` free copies by `(-1)^(c - d) * C(c, d) / d!` cancels every arrangement with one or more fixed points.
5. Multiplying two exponential generating factors adds their degrees and multiplies each term pair by `C(prevDeg + offset, offset)`.
6. Summing the final scaled coefficients `polyCoeffs[0..N]` multiplies each degree `s` by `s!`, counting all valid distinct rearrangements.
7. Every intermediate value stays at or below `15! = 1307674368000`, which fits well inside a signed 64-bit integer (`int64`).

The table below lists each symbol in the convolution formula.

| Term | Meaning |
| :--- | :--- |
| `blockCount` | Frequency `c` of one distinct value |
| `offset` | Number `d` of that value's copies left unfixed |
| `factorCoeff` | Signed binomial weight `(-1)^(c - d) * C(c, d)` |
| `prevDeg` | Total unfixed count accumulated from earlier values |
| `combinedDeg` | Sum `prevDeg + offset` after merging the current value |
| `polyCoeffs[s]` | Scaled coefficient of `x^s / s!` in the merged product |

All terms remain exact integers with no division or rounding.

For sample case 1 (`1 1 2 2 3`), the value frequencies are `2`, `2`, and `1`.

| Step | Merged `polyCoeffs` | Running sum |
| :--- | :--- | :--- |
| Start | `[1]` | `1` |
| Merge `blockCount = 2` | `[1, -2, 1]` | `0` |
| Merge `blockCount = 2` | `[1, -4, 10, -12, 6]` | `1` |
| Merge `blockCount = 1` | `[-1, 5, -18, 42, -54, 30]` | `4` |

The final running sum equals `4`, matching the sample output.

## Code

Role: Parse non-negative integers from the single buffered input string without allocating tokens.

```nim
proc readNextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  var parsedValue = 0
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return parsedValue
```

`scanPos` advances once across the whole buffer, skipping spaces, tabs, newlines, and blank lines.
Using `inputData[scanPos] <= ' '` handles leading zeros, extra whitespace, and Windows line endings.
Total cost across the entire input is linear in the input byte count.

Role: Precompute Pascal's triangle up to `maxArraySize` (`15`) in 64-bit integers.

```nim
proc buildBinomialTable(): array[maxArraySize + 1, array[maxArraySize + 1, int64]] =
  for row in 0..maxArraySize:
    result[row][0] = 1'i64
    result[row][row] = 1'i64
    for col in 1..<row:
      result[row][col] = result[row - 1][col - 1] + result[row - 1][col]
```

Building the table once avoids recomputing binomial values inside the test-case loop.
All entries stay below `2^15`, so addition cannot overflow `int64`.
The table build executes `15 * 14 / 2` additions once per run.

Role: Multiply one value's signed binomial factor into the running polynomial and sum the final coefficients.

```nim
proc countMultisetDerangements(
  freqTable: array[maxArraySize + 1, int],
  arrayLength: int,
  binomTable: array[maxArraySize + 1, array[maxArraySize + 1, int64]]
): int64 =
  var polyCoeffs: array[maxArraySize + 1, int64]
  var nextCoeffs: array[maxArraySize + 1, int64]
  polyCoeffs[0] = 1'i64
  var currentDegree = 0
  for elemValue in 0..<arrayLength:
    let blockCount = freqTable[elemValue]
    if blockCount == 0:
      continue
    let nextDegree = currentDegree + blockCount
    for degIdx in 0..nextDegree:
      nextCoeffs[degIdx] = 0'i64
    for offset in 0..blockCount:
      var factorCoeff = binomTable[blockCount][offset]
      if ((blockCount - offset) and 1) != 0:
        factorCoeff = -factorCoeff
      for prevDeg in 0..currentDegree:
        let combinedDeg = prevDeg + offset
        nextCoeffs[combinedDeg] += polyCoeffs[prevDeg] * factorCoeff * binomTable[combinedDeg][offset]
    for degIdx in 0..nextDegree:
      polyCoeffs[degIdx] = nextCoeffs[degIdx]
    currentDegree = nextDegree
  var totalCount = 0'i64
  for degIdx in 0..currentDegree:
    totalCount += polyCoeffs[degIdx]
  return totalCount
```

The inner loop runs for `offset` in `0..blockCount` and `prevDeg` in `0..currentDegree`.
Clearing `nextCoeffs[0..nextDegree]` before each merge prevents stale entries from earlier steps or cases.
Total loop work per case is bounded by `N^2`, at most `105` pair updates when `N = 15`.

Role: Read all input lines into one buffer, count value frequencies per case, and flush buffered answers in large blocks.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

let binomTable = buildBinomialTable()
var scanPos = 0
var outputBuffer = ""
let testCount = readNextInt(inputData, scanPos)

for caseIdx in 0..<testCount:
  let arrayLength = readNextInt(inputData, scanPos)
  var freqTable: array[maxArraySize + 1, int]
  var maxFreq = 0
  for elemIdx in 0..<arrayLength:
    let elemValue = readNextInt(inputData, scanPos)
    inc freqTable[elemValue]
    if freqTable[elemValue] > maxFreq:
      maxFreq = freqTable[elemValue]
  let answer =
    if maxFreq * 2 > arrayLength:
      0'i64
    else:
      countMultisetDerangements(freqTable, arrayLength, binomTable)
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

Appending a space after each line prevents adjacent numbers from merging across line breaks.
The `maxFreq * 2 > arrayLength` check returns `0` immediately whenever a majority value has no valid slot.
Writing blocks of `flushBlockBytes` (`262144` bytes) avoids per-line output overhead.

## Complexity

The table below lists time and space per phase for input size `B` bytes, test count `T`, and maximum array length `N`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(B)` | `O(B)` |
| Binomial table setup | `O(N^2)` | `O(N^2)` |
| All test cases | `O(T * N^2)` | `O(N)` |
| Buffered output | `O(T * log(N!))` | `O(flushBlockBytes)` |
| Total | `O(B + T * N^2)` | `O(B + N^2)` |

Generating all permutations directly takes `O(T * N * N!)` time, whereas binomial convolution finishes in `O(T * N^2)` time.
