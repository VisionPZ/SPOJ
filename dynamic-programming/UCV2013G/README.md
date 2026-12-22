# UCV2013G — Schedules (SPOJ)

https://www.spoj.com/problems/UCV2013G/

## Problem

Two companies report start times on the same day for the same radio song. Pair entries from list A with entries from list B at most `S` seconds apart to maximize the number of pairs `K`, then minimize the average time gap `V`.

Input contains multiple test cases ending with `0 0 0`. Each test case gives `Na`, `Nb`, and `S`, followed by `Na` timestamps for A and `Nb` timestamps for B in `hh:mm:ss` format.

Output prints one line per test case: `K` and `V` rounded to one decimal place, or `No matches` when `K = 0`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Entries in A (`Na`) | `1 <= Na <= 200` |
| Entries in B (`Nb`) | `1 <= Nb <= 200` |
| Tolerance (`S`) | `0 <= S <= 7200` |
| Time range | Same day (`00:00:00` to `23:59:59`) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output follow verbatim.

```text
4 2 120
03:00:00 03:00:59 07:40:00 12:40:04
02:59:14 12:41:45
3 2 60
03:00:59 07:40:00 12:40:04
02:59:14 12:41:45
0 0 0
```

```text
2 73.5
No matches
```

## Idea

Imagine connecting sorted pins along two parallel tracks with rubber bands that never cross. Sorting both timestamp lists lets a dynamic program (a table that reuses smaller prefix answers) find the largest, tightest non-crossing pairing.

Each table cell compares three choices in constant time: skip A, skip B, or match the current pair. A general graph matching solver needs `O(N^3)` work, while this table runs in `O(Na * Nb)` time with a tiny packed score.

Sorting reduces a graph matching problem to a simple grid walk.

## Why It Works

1. Convert each `hh:mm:ss` timestamp into seconds since midnight (`0` to `86399`). Timestamps stay on the same day, so gaps never wrap around midnight.
2. Sort `timesA` and `timesB` in non-decreasing order.
3. For any two crossing edges `(a1, b2)` and `(a2, b1)` with `a1 <= a2` and `b1 <= b2`, uncrossing them to `(a1, b1)` and `(a2, b2)` preserves validity. Both new gaps stay at most `max(|a1 - b2|, |a2 - b1|) <= S`.
4. Uncrossing never increases total cost. At every point `t` on the timeline, uncrossed edges straddle `t` at most as many times as crossed edges do, so `|a1 - b1| + |a2 - b2| <= |a1 - b2| + |a2 - b1|`.
5. Repeating the uncross step removes every crossing while keeping `K` unchanged and total gap no larger. An optimal non-crossing matching always exists.
6. Pack `(matchCount, totalCost)` into one non-negative 32-bit integer `score = matchCount * matchUnit + (costMask - totalCost)` with `matchUnit = 1 shl 21` and `costMask = matchUnit - 1`.
7. The maximum possible total cost is `200 * 7200 = 1,440,000`, which stays below `costMask = 2,097,151`. Subtracting a gap never borrows from the match-count bits, and `200 * 2^21 + 2^21 - 1` fits in signed 32-bit integers.
8. Larger `score` always means more matches first, and smaller total cost on ties.
9. Divide `totalCost` by `matchCount` in `float64` and print one decimal place via `formatFloat(averageDiff, ffDecimal, 1)`. That matches C `printf("%.1f")` round-half-to-even formatting.

This table defines every term in the packed score and DP transition.

| Term | Meaning |
| :--- | :--- |
| `matchShift` | `21`, the bit count reserved for total cost |
| `matchUnit` | `1 shl 21 = 2,097,152`, value added per match |
| `costMask` | `matchUnit - 1 = 2,097,151`, baseline encoding zero cost |
| `prevRow[j]` | Best packed score for `timesA[0 .. i-2]` and `timesB[0 .. j-1]` |
| `currRow[j]` | Best packed score for `timesA[0 .. i-1]` and `timesB[0 .. j-1]` |
| `diff` | Absolute gap `|timesA[i-1] - timesB[j-1]|` in seconds |
| `finalScore` | Packed answer at `prevRow[countB]` after `countA` rows |

Every feasible pair `(matchCount, totalCost)` maps to a unique integer whose order matches the problem objective.

On the first sample case, sorted seconds are `A = [10800, 10859, 27600, 45604]` and `B = [10754, 45705]` with `S = 120`. This table shows decoded `(matchCount, totalCost)` values after each row.

| Row (`i`) | `j = 0` | `j = 1` (`10754`) | `j = 2` (`45705`) |
| :--- | :--- | :--- | :--- |
| `0` | `(0, 0)` | `(0, 0)` | `(0, 0)` |
| `1` (`10800`) | `(0, 0)` | `(1, 46)` | `(1, 46)` |
| `2` (`10859`) | `(0, 0)` | `(1, 46)` | `(1, 46)` |
| `3` (`27600`) | `(0, 0)` | `(1, 46)` | `(1, 46)` |
| `4` (`45604`) | `(0, 0)` | `(1, 46)` | `(2, 147)` |

Row `4`, column `2` holds `(2, 147)`, which prints `2 73.5`.

## Code

Compiler pragmas and constants set the optimization flags, buffer sizes, and packed-score layout.

```nim
{.push checks: off.}
{.passC: "-O3".}

import strutils

const maxEntries = 200
const maxStateCount = maxEntries + 1
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const secondsPerMinute = 60
const secondsPerHour = 3600
const matchShift = 21
const matchUnit: int32 = 1 shl matchShift
const costMask: int32 = matchUnit - 1
```

`maxStateCount` fits indices `0 .. 200`. `matchUnit` keeps all costs inside the lower 21 bits with zero borrow.

`readAllInput` loads all bytes from standard input in 64 KiB chunks into one string buffer.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This avoids per-line syscall overhead and keeps parsing immune to blank lines or CRLF endings. Total cost is linear in input byte length.

`readNextInt` and `readNextTimestamp` parse unsigned integers and `hh:mm:ss` timestamps directly from the input buffer.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc readNextTimestamp(inputData: string, scanPos: var int, totalSeconds: var int32): bool =
  var hours = 0
  var minutes = 0
  var seconds = 0
  if not readNextInt(inputData, scanPos, hours):
    return false
  if not readNextInt(inputData, scanPos, minutes):
    return false
  if not readNextInt(inputData, scanPos, seconds):
    return false
  totalSeconds = int32(hours * secondsPerHour + minutes * secondsPerMinute + seconds)
  result = true
```

Skipping non-digits handles spaces, tabs, colons, CRLF, and blank separators without allocating tokens. Missing digits at EOF return `false` cleanly.

`sortTimestamps` orders each list in place with insertion sort.

```nim
proc sortTimestamps(values: var array[maxEntries, int32], entryCount: int) =
  for rightIndex in 1 ..< entryCount:
    let currentValue = values[rightIndex]
    var insertIndex = rightIndex
    while insertIndex > 0 and values[insertIndex - 1] > currentValue:
      values[insertIndex] = values[insertIndex - 1]
      dec insertIndex
    values[insertIndex] = currentValue
```

With at most 200 elements, insertion sort avoids recursion and allocation. Worst-case work is at most `200 * 199 / 2 = 19,900` shifts per list.

`solveSchedule` fills two rolling rows of packed scores and unpacks the final match count and total cost.

```nim
proc solveSchedule(
  timesA: array[maxEntries, int32],
  countA: int,
  timesB: array[maxEntries, int32],
  countB: int,
  tolerance: int32,
  prevRow: var seq[int32],
  currRow: var seq[int32]
): tuple[matchCount: int32, totalCost: int32] =
  for colIndex in 0 .. countB:
    prevRow[colIndex] = costMask
  for rowIndex in 1 .. countA:
    let timeA = timesA[rowIndex - 1]
    currRow[0] = costMask
    for colIndex in 1 .. countB:
      var bestScore = prevRow[colIndex]
      let skipBScore = currRow[colIndex - 1]
      if skipBScore > bestScore:
        bestScore = skipBScore
      var diff = timeA - timesB[colIndex - 1]
      if diff < 0:
        diff = -diff
      if diff <= tolerance:
        let matchScore = prevRow[colIndex - 1] + matchUnit - diff
        if matchScore > bestScore:
          bestScore = matchScore
      currRow[colIndex] = bestScore
    swap(prevRow, currRow)
  let finalScore = prevRow[countB]
  let matchCount = finalScore shr matchShift
  let totalCost = costMask - (finalScore and costMask)
  result = (matchCount, totalCost)
```

`swap(prevRow, currRow)` exchanges sequence pointers in constant time. The inner loop executes `countA * countB` times (at most `40,000`), using only integer adds, subtracts, and compares.

`main` loops until `0 0 0`, formats each answer into a reusable 256 KiB buffer, and flushes in blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var countA = 0
  var countB = 0
  var toleranceInt = 0
  var timesA: array[maxEntries, int32]
  var timesB: array[maxEntries, int32]
  var prevRow = newSeq[int32](maxStateCount)
  var currRow = newSeq[int32](maxStateCount)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while readNextInt(inputData, scanPos, countA):
    if not readNextInt(inputData, scanPos, countB):
      break
    if not readNextInt(inputData, scanPos, toleranceInt):
      break
    if countA == 0 and countB == 0 and toleranceInt == 0:
      break
    for indexA in 0 ..< countA:
      discard readNextTimestamp(inputData, scanPos, timesA[indexA])
    for indexB in 0 ..< countB:
      discard readNextTimestamp(inputData, scanPos, timesB[indexB])
    sortTimestamps(timesA, countA)
    sortTimestamps(timesB, countB)
    let outcome = solveSchedule(
      timesA,
      countA,
      timesB,
      countB,
      int32(toleranceInt),
      prevRow,
      currRow
    )
    if outcome.matchCount == 0:
      outputBuffer.add "No matches\n"
    else:
      let averageDiff = float64(outcome.totalCost) / float64(outcome.matchCount)
      outputBuffer.add $outcome.matchCount
      outputBuffer.add ' '
      outputBuffer.add formatFloat(averageDiff, ffDecimal, 1)
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Reusing `timesA`, `timesB`, `prevRow`, `currRow`, and `outputBuffer` eliminates per-case heap allocations. The final flush prints any remaining buffered output before exit.

## Complexity

This table summarizes time and space cost per test case across all phases.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input and scanning | `O(input bytes)` total | `O(input bytes)` |
| Sort both schedules | `O(Na^2 + Nb^2)` | `O(Na + Nb)` |
| Non-crossing DP | `O(Na * Nb)` | `O(Nb)` |
| Buffered output | `O(output bytes)` total | `O(1)` (`256 KiB` cap) |
| Total per case | `O(Na^2 + Nb^2 + Na * Nb)` | `O(Na + Nb)` |

Since `Na, Nb <= 200`, the quadratic sort and DP together stay tiny compared to a general `O((Na + Nb)^3)` min-cost max-flow or Hungarian algorithm.

Each case fits easily in CPU cache and finishes in microseconds.
