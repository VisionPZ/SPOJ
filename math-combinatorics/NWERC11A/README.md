# NWERC11A — Binomial coefficients (SPOJ)

https://www.spoj.com/problems/NWERC11A/

## Problem

Given a positive integer `m`, find every pair of non-negative integers `(n, k)` whose binomial coefficient `C(n, k)` equals `m`.
List the count on the first line, then print all matching pairs sorted by `n` and then by `k`.

Input starts with `t`, the number of test cases.
Each test case provides one integer `m` on its own line.
For each case, output the number of pairs on one line, followed by space-separated `(n,k)` tokens on the next line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | 1 to 100 |
| Target integer `m` | 2 to 10^15 |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
2
2
15
```

Sample output:

```
1
(2,1)
4
(6,2) (6,4) (15,1) (15,14)
```

## Idea

Checking every column `k` in Pascal's triangle works like sliding a finger down one straight lane for a target number.
Because each lane rises strictly from row `2k` onward, binary search (halving the search range each step) finds any match in logarithmic steps.
Symmetry turns every left-half hit `(n, k)` into its twin `(n, n - k)` without searching the right half.

For `m <= 10^15`, the central value `C(2k, k)` passes `m` by `k = 27`.
So each test case tests at most 25 columns with binary search and adds column `k = 1` directly.
Testing every row up to `m` instead would take up to `10^15` checks per case.

The search costs about `O(k^2 log m)` integer steps per test case with constant memory.

## Why It Works

1. Since `m >= 2`, values `k = 0` and `k = n` never match because `C(n, 0) = C(n, n) = 1`.
2. Symmetry gives `C(n, k) = C(n, n - k)`, so every valid pair has a representative with `1 <= k <= floor(n / 2)`.
3. For any `n >= 2k`, the value `C(n, k)` is at least `C(2k, k)`.
   At `k = 26`, `C(52, 26) = 495918532948104 <= 10^15`, while `C(54, 27) = 1946939425648112 > 10^15`.
   Therefore `k` never exceeds `26`.
4. With `k` fixed, `C(n, k)` grows strictly as `n` increases from `2k`, so each column holds at most one solution.
5. Doubling the upper bound (`highRow`) from `2k` finds a valid bracket `[lowRow, highRow]` without assuming a tight constant cap.
6. Computing `C(rowIndex, chooseIndex)` multiplies by `(rowIndex - step + 1) / step` after canceling their greatest common divisor (`commonFactor`).
   Because `n >= 2k`, intermediate binomial values grow monotonically along `step`.
   Stopping whenever `reducedCurrent > targetValue div reducedNumerator` prevents 64-bit overflow while keeping exact comparisons.
7. Each matching column adds at most 2 pairs, so `pairList` holds at most 52 entries (`maxPairSlots = 64`).
   Insertion sort orders those entries by increasing `rowValue`, then increasing `chooseValue`.

This table defines the main terms used in the search.

| Term | Meaning |
| --- | --- |
| `targetValue` | Input integer `m` to represent as `C(n, k)` |
| `chooseIndex` | Left-half column `k` in `[2, 26]` |
| `rowIndex` | Candidate row `n >= 2 * chooseIndex` |
| `lowRow`, `highRow` | Binary search endpoints bracketing a possible row |
| `commonFactor` | Greatest common divisor of numerator and denominator step |
| `mirrorChoose` | Symmetric column `n - k` paired with `(n, k)` |
| `pairList` | Fixed buffer holding all matching `(n, k)` pairs |

Each candidate column contributes zero, one, or two distinct pairs to `pairList`.

This table traces `m = 3003` across columns `k = 1` to `k = 7`.

| Column `k` | `C(2k, k)` | Check against `3003` | Found row `n` | Pairs added |
| --- | --- | --- | --- | --- |
| 1 | 2 | continue | 3003 | `(3003,1)`, `(3003,3002)` |
| 2 | 6 | continue | 78 | `(78,2)`, `(78,76)` |
| 3 | 20 | continue | none | none |
| 4 | 70 | continue | none | none |
| 5 | 252 | continue | 15 | `(15,5)`, `(15,10)` |
| 6 | 924 | continue | 14 | `(14,6)`, `(14,8)` |
| 7 | 3432 | stop | none | none |

Sorting the 8 pairs yields `(14,6) (14,8) (15,5) (15,10) (78,2) (78,76) (3003,1) (3003,3002)`.

## Code

Greatest common divisor helper for fraction cancellation before multiplication.

```nim
proc greatestCommonDivisor(firstValue, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  return leftValue
```

This loop exits when `rightValue` reaches zero and runs in `O(log min(firstValue, secondValue))` steps.
Euclidean reduction guarantees numerator and denominator share no factor before multiplying.

Overflow-safe comparison between `C(rowIndex, chooseIndex)` and `targetValue`.

```nim
proc compareBinomial(rowIndex: int64, chooseIndex: int, targetValue: int64): int =
  var currentValue: int64 = 1
  for step in 1 .. chooseIndex:
    let rawNumerator = rowIndex - int64(step) + 1
    let rawDenominator = int64(step)
    let commonFactor = greatestCommonDivisor(rawNumerator, rawDenominator)
    let reducedNumerator = rawNumerator div commonFactor
    let reducedDenominator = rawDenominator div commonFactor
    let reducedCurrent = currentValue div reducedDenominator
    if reducedCurrent > targetValue div reducedNumerator:
      return 1
    currentValue = reducedCurrent * reducedNumerator
  if currentValue < targetValue:
    return -1
  if currentValue == targetValue:
    return 0
  return 1
```

The loop runs at most `chooseIndex` iterations (26 maximum) and keeps every product within `targetValue`.
Dividing `currentValue` by `reducedDenominator` stays exact because every binomial coefficient is an integer.
Returning `1` on overflow guards against wrapping signed 64-bit arithmetic when `rowIndex` is large.

Exponential bracketing and binary search along one column `chooseIndex`.

```nim
proc findRowForChoose(chooseIndex: int, targetValue: int64): int64 =
  var lowRow = int64(chooseIndex) * 2
  var highRow = lowRow
  while highRow < targetValue and compareBinomial(highRow, chooseIndex, targetValue) < 0:
    if highRow > targetValue div 2:
      highRow = targetValue
    else:
      highRow = highRow * 2
  while lowRow <= highRow:
    let midRow = lowRow + (highRow - lowRow) div 2
    let cmpResult = compareBinomial(midRow, chooseIndex, targetValue)
    if cmpResult == 0:
      return midRow
    elif cmpResult < 0:
      lowRow = midRow + 1
    else:
      highRow = midRow - 1
  return -1
```

Doubling stops once `highRow` reaches or exceeds the solution row, taking `O(log n)` steps.
Checking `highRow > targetValue div 2` avoids overflow while capping `highRow` at `targetValue`.
The midpoint formula `lowRow + (highRow - lowRow) div 2` avoids adding two large indices directly.

Buffered input scanner and output flush helpers.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteCode = ord(inputData[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + int64(byteCode - firstDigitCode)
    inc scanPos
  return parsedValue

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Skipping bytes at or below ASCII `spaceCode` (`32`) handles blanks, tabs, and carriage returns safely.
Each input byte is visited once, keeping parsing linear in input size.
Writing output in blocks up to `flushBlockBytes` (`1 shl 18`) avoids per-line flush overhead.

Per-case driver collecting, sorting, and formatting all matching pairs.

```nim
    let targetValue = nextInt64(inputData, scanPos)
    var pairCount = 0
    pairList[pairCount] = Pair(rowValue: targetValue, chooseValue: 1)
    inc pairCount
    if targetValue > 2:
      pairList[pairCount] = Pair(rowValue: targetValue, chooseValue: targetValue - 1)
      inc pairCount
    for chooseIndex in 2 .. maxChooseLimit:
      if compareBinomial(int64(chooseIndex) * 2, chooseIndex, targetValue) > 0:
        break
      let foundRow = findRowForChoose(chooseIndex, targetValue)
      if foundRow != -1:
        pairList[pairCount] = Pair(rowValue: foundRow, chooseValue: int64(chooseIndex))
        inc pairCount
        let mirrorChoose = foundRow - int64(chooseIndex)
        if mirrorChoose != int64(chooseIndex):
          pairList[pairCount] = Pair(rowValue: foundRow, chooseValue: mirrorChoose)
          inc pairCount
    for outerIdx in 1 ..< pairCount:
      let currentPair = pairList[outerIdx]
      var insertIdx = outerIdx
      while insertIdx > 0 and (
          pairList[insertIdx - 1].rowValue > currentPair.rowValue or
          (pairList[insertIdx - 1].rowValue == currentPair.rowValue and
           pairList[insertIdx - 1].chooseValue > currentPair.chooseValue)):
        pairList[insertIdx] = pairList[insertIdx - 1]
        dec insertIdx
      pairList[insertIdx] = currentPair
```

The `chooseIndex` loop stops immediately when `C(2k, k)` exceeds `targetValue`.
Mirror checks prevent duplicating central terms such as `(2,1)`, `(4,2)`, and `(52,26)`.
Insertion sort operates on at most 52 elements inside the fixed array `pairList`.

## Complexity

Let `K` be the largest column with `C(2K, K) <= m`, so `K <= 26` for `m <= 10^15`.

This table lists the time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(L)` for `L` input bytes | `O(L)` |
| Search columns `2 .. K` | `O(K^2 log m log K)` per case | `O(1)` |
| Sort at most `2K` pairs | `O(K^2)` per case | `O(K)` |
| Buffer and flush output | `O(B)` for `B` output bytes | `O(min(B, 2^18))` |
| Total across `t` cases | `O(L + B + t * K^2 log m log K)` | `O(L + min(B, 2^18))` |

With `t <= 100` and `K <= 26`, each test case runs a few hundred steps instead of scanning `10^15` rows.
The extra work beyond input and output stays tiny and uses fixed memory per case.
