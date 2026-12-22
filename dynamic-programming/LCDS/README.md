# LCDS — Longest Common Difference Subsequence (SPOJ)

Problem link: https://www.spoj.com/problems/LCDS/

## Problem

You receive two integer sequences.
Find the longest pair of equal-length subsequences whose matching adjacent steps are identical.

A subsequence keeps element order and may drop elements.
The first line holds `NA` and `NB`, the sequence lengths.

The next two lines hold sequence `A` and sequence `B`.
Print one line with the maximum subsequence length.

The table below lists the input bounds and judge limits.

| Item | Value |
| :--- | :--- |
| Sequence lengths (`NA`, `NB`) | `1 <= NA, NB <= 1000` |
| Element values | `-10^9 <= value <= 10^9` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Because both sequences are non-empty, any single pair of elements forms a valid answer of length `1`.

Sample input:

```text
4 3
1 5 8 3
3 10 5
```

Sample output:

```text
3
```

## Idea

Imagine sliding one sequence up or down on a ruler until as many points line up from left to right as possible.
Two subsequences share every adjacent step when every paired element has the same difference `A[i] - B[j]`.

We group all `NA * NB` pairs by difference using a stable radix sort (a digit-by-digit bucket sort).
Inside each group, we find the longest strictly increasing column sequence using patience sorting.

The sort costs `O(NA * NB)` time, and patience sorting costs `O(log min(NA, NB))` per pair.
A naive search compares every subset pair or checks every prior pair in `O((NA * NB)^2)` time, which exceeds the time limit.
Grouping by constant difference turns the problem into independent one-dimensional increasing subsequence scans.

## Why It Works

1. Matching steps imply one constant shift.
   If `AL[k+1] - AL[k] = BL[k+1] - BL[k]`, rearranging gives `AL[k+1] - BL[k+1] = AL[k] - BL[k]`.
   Every matched pair in a valid answer shares one difference `d = A[i] - B[j]`.

2. Shifting makes every difference an unsigned 32-bit key.
   Because values stay inside `[-10^9, 10^9]`, the raw difference fits inside `[-2 * 10^9, 2 * 10^9]`.
   Adding `diffOffset = 2_000_000_000` maps every difference into `[0, 4 * 10^9]`, which fits in 32 bits.

3. Descending column order prevents chaining inside one row.
   We emit pairs with `firstIdx` increasing and `secondIdx` decreasing.
   Because all three radix passes are stable, every equal-difference group keeps that order.

   In one row, the larger column arrives first.
   The smaller column can replace an entry in `tails`, but never extend it.

4. Skipping small groups preserves the exact maximum.
   A group with at most `bestLength` pairs cannot beat the current answer.
   Once `bestLength` reaches `min(NA, NB)`, no longer subsequence can exist and the program returns early.

The formula table maps each quantity in the reduction to its closed form.

| Term | Formula |
| :--- | :--- |
| Difference key | `shiftedDiff = uint64(firstValue - secondSeq[secondIdx] + diffOffset)` |
| Packed record | `(shiftedDiff shl colBits) or uint64(secondIdx)` |
| Bucket counts | 11 bits, 11 bits, and 10 bits (`2048`, `2048`, `1024` buckets) |
| Upper bound | `maxPossible = min(firstLength, secondLength)` |

The radix sort uses three cache-friendly passes instead of comparison sorting or hash tables.

The script-generated trace below runs on the sample `A = [1, 5, 8, 3]` and `B = [3, 10, 5]`.

```text
Sorted pairs (diff, row i, col j):
diff=-9: [(0, 1)]
diff=-7: [(3, 1)]
diff=-5: [(1, 1)]
diff=-4: [(0, 2)]
diff=-2: [(0, 0), (2, 1), (3, 2)]
diff=0: [(1, 2), (3, 0)]
diff=2: [(1, 0)]
diff=3: [(2, 2)]
diff=5: [(2, 0)]

Trace for diff=-2:
  pair (0, 0) -> append, tails=[0]
  pair (2, 1) -> append, tails=[0, 1]
  pair (3, 2) -> append, tails=[0, 1, 2]
Final answer: 3
```

Only the group with `diff = -2` contains three pairs in increasing column order, yielding `3`.

## Code

Each block below comes verbatim from `solution.nim` with its role and cost.

Constants define ASCII digit conversion, output buffering, difference shifting, and radix bit widths.

```nim
const
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  diffOffset = 2_000_000_000'i64
  bucketBits = 11
  bucketSize = 1 shl bucketBits
  bucketMask = uint64(bucketSize - 1)
  topBucketSize = 1 shl (32 - 2 * bucketBits)
  colBits = 16
  colMask = 0xFFFF'u64
```

`firstDigitValue` converts ASCII digits without library calls.
`diffOffset` keeps `shiftedDiff` non-negative inside 32 bits.
`colBits = 16` stores `secondIdx` up to `65535` with no overlap into the difference field.

`nextInt` parses signed integers directly from the buffered input string.

```nim
proc nextInt(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  var isNegative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif scanPos < inputData.len and inputData[scanPos] == '+':
    inc scanPos
  var parsedValue = 0'i64
  while scanPos < inputData.len:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10'i64 + int64(digitValue)
    inc scanPos
  if isNegative: -parsedValue else: parsedValue
```

It skips blank lines, tabs, carriage returns, and extra spaces.
The explicit `'-'` branch avoids corrupting negative sequence values.
Cost is `O(input bytes)` total across the file.

`solve` emits all packed pairs, counts all three radix histograms in one pass, and runs three stable scatter passes.

```nim
  var writeIdx = 0
  for firstIdx in 0 ..< firstLength:
    let firstValue = firstSeq[firstIdx]
    var secondIdx = secondLength - 1
    while secondIdx >= 0:
      let shiftedDiff = uint64(firstValue - secondSeq[secondIdx] + diffOffset)
      pairsMain[writeIdx] = (shiftedDiff shl colBits) or uint64(secondIdx)
      inc countsLow[int(shiftedDiff and bucketMask)]
      inc countsMid[int((shiftedDiff shr bucketBits) and bucketMask)]
      inc countsHigh[int(shiftedDiff shr (2 * bucketBits))]
      inc writeIdx
      dec secondIdx
```

The inner loop counts `secondIdx` downward from `secondLength - 1` to `0`.
Counting all three histograms during generation saves two full scans over `pairsMain`.
Cost is `O(NA * NB)` time and space.

Three prefix-sum and scatter loops sort `pairsMain` by `shiftedDiff` without comparisons.

```nim
  var runningOffset = 0
  for bucketIdx in 0 ..< bucketSize:
    let bucketCount = countsLow[bucketIdx]
    countsLow[bucketIdx] = runningOffset
    runningOffset += bucketCount
  for pairIdx in 0 ..< totalPairs:
    let packedPair = pairsMain[pairIdx]
    let bucketKey = int((packedPair shr colBits) and bucketMask)
    pairsTemp[countsLow[bucketKey]] = packedPair
    inc countsLow[bucketKey]
```

The second and third passes repeat the same pattern for bits `11..21` and `22..31`.
Forward iteration from `0` to `totalPairs - 1` keeps every equal-difference group in generation order.
All three passes together cost `O(NA * NB + 5120)` time.

The group scan finds each equal-difference run and computes its longest increasing column subsequence.

```nim
  while groupStart < totalPairs:
    let currentDiff = pairsTemp[groupStart] shr colBits
    var groupEnd = groupStart + 1
    while groupEnd < totalPairs and (pairsTemp[groupEnd] shr colBits) == currentDiff:
      inc groupEnd
    if groupEnd - groupStart > bestLength:
      var tailLength = 0
      for pairIdx in groupStart ..< groupEnd:
        let colValue = uint16(pairsTemp[pairIdx] and colMask)
        if tailLength == 0 or colValue > tails[tailLength - 1]:
          tails[tailLength] = colValue
          inc tailLength
        else:
          var lowIdx = 0
          var highIdx = tailLength - 1
          while lowIdx < highIdx:
            let midIdx = (lowIdx + highIdx) shr 1
            if tails[midIdx] < colValue:
              lowIdx = midIdx + 1
            else:
              highIdx = midIdx
          tails[lowIdx] = colValue
      if tailLength > bestLength:
        bestLength = tailLength
        if bestLength == maxPossible:
          return bestLength
    groupStart = groupEnd
```

The guard `groupEnd - groupStart > bestLength` skips small runs immediately.
The binary search replaces the first element greater than or equal to `colValue`, enforcing strict increase.
Cost is `O(sum(groupSize * log(tailLength)))`, bounded by `O(NA * NB * log min(NA, NB))`.

`main` loads all input lines into one string, invokes `solve`, and writes the result through a block-flushed buffer.

```nim
proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
  var scanPos = 0
  let firstLength = int(nextInt(inputData, scanPos))
  let secondLength = int(nextInt(inputData, scanPos))
  var firstSeq = newSeq[int64](firstLength)
  for firstIdx in 0 ..< firstLength:
    firstSeq[firstIdx] = nextInt(inputData, scanPos)
  var secondSeq = newSeq[int64](secondLength)
  for secondIdx in 0 ..< secondLength:
    secondSeq[secondIdx] = nextInt(inputData, scanPos)
  let answer = solve(firstSeq, secondSeq)
  var outputBuffer = ""
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Appending a space after each line keeps adjacent tokens separate when line breaks vary.
`outputBuffer` flushes once at the end and respects the `flushBlockBytes` block ceiling.
Cost is `O(input bytes + output bytes)`.

## Complexity

Let `P = NA * NB` and `M = min(NA, NB)`.
The table below summarizes time and space cost for every phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(NA + NB)` tokens | `O(input bytes)` |
| Pair generation and histograms | `O(P)` | `O(P)` |
| Three-pass radix sort | `O(P + 2^11)` | `O(P)` |
| Patience sorting across groups | `O(P log M)` worst case | `O(M)` |
| Output write | `O(1)` | `O(1)` |
| Total | `O(P log M)` | `O(P)` |

With `NA = NB = 1000`, `P` is `10^6` and the two packed `uint64` buffers occupy `16 MB`.
A naive quadratic chain search over all `P` pairs takes `O(P^2)` (`10^12` steps) and misses the time limit.
This solution stays deterministic with no hash collisions and no recursion.
