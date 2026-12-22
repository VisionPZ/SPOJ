# CLZBICYC — Avantgarde and Bicycle (SPOJ)

Problem URL: https://www.spoj.com/problems/CLZBICYC/

## Problem

Given an `N × N` grid of altitudes, start at cell `S`, visit every friend cell `F`, and return to `S`.
Each step moves horizontally, vertically, or diagonally to an adjacent cell.
Find the smallest possible difference between the highest altitude and the lowest altitude visited during the trip.

The first line holds `N`.
The next `N` lines hold the grid characters `S` (once), `F` (at least once), and `.` (empty land).
The final `N` lines each hold `N` positive integers less than `10^6` giving each cell's altitude.
Output prints one integer: the minimum tiredness.

These limits bound every valid input and judge run.

| Item | Value |
| --- | --- |
| Grid size `N` | `2 <= N <= 50` |
| Cell altitude | `1 <= alt < 10^6` |
| Start `S` | Appears exactly once |
| Friends `F` | Appears at least once |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives a `3 × 3` grid with two friends.

```text
3
S..
.FF
...
3 2 4
7 4 2
2 3 1
```

The sample output prints the minimum altitude difference.

```text
2
```

## Idea

Treat the problem like choosing the narrowest elevation band on a hiking map so every destination stays connected to home.
Sort all distinct cell altitudes and slide two pointers, `lowIdx` and `highIdx`, across that sorted list.
For each candidate band `[lowAlt, highAlt]`, run an 8-directional breadth-first search (BFS, expanding layer by layer) from `startCell` to check whether every `F` is reachable.

Checking all `O(U^2)` altitude pairs repeats work on bands that already fail or exceed `bestDiff`.
Sliding `lowIdx` and `highIdx` together tests at most `2U` bands, where `U <= N^2` is the count of unique altitudes.

The task reduces to finding the narrowest altitude window that keeps `S` and all `F` in one 8-connected component.

## Why It Works

1. Because moves are symmetric and cells may repeat freely, a closed walk visiting all `F` and returning to `S` exists inside `[lowAlt, highAlt]` if and only if every `F` is reachable from `S` in that subgraph.
2. You can walk from `S` to each `F` and back to `S` along the same connecting path without leaving `[lowAlt, highAlt]`.
3. Every valid band must contain the altitudes of `S` and all `F`, so `lowAlt <= minRequiredAlt` and `highAlt >= maxRequiredAlt`.
4. Reachability is monotone: widening a valid band keeps it valid, and shrinking an invalid band keeps it invalid.
5. Therefore, `highIdx` never moves backward as `lowIdx` advances, and any pair with `spanDiff >= bestDiff` can advance `lowIdx` immediately.
6. Padding the grid with a one-cell border of `-1` eliminates bounds checks on all eight neighbor steps, and integer stamps in `seenStamp` reset visited state in `O(1)`.

This table maps each key symbol to its role.

| Symbol | Meaning |
| --- | --- |
| `uniqueAlts` | Strictly ascending distinct grid altitudes |
| `minRequiredAlt`, `maxRequiredAlt` | Lowest and highest altitude among `S` and all `F` |
| `maxLowIdx`, `minHighIdx` | Bounds keeping `S` and all `F` inside the band |
| `minPossibleDiff` | Lower bound `maxRequiredAlt - minRequiredAlt` |
| `bestDiff` | Narrowest valid altitude span found so far |

This trace walks through the sample grid where `uniqueAlts = [1, 2, 3, 4, 7]`, `minRequiredAlt = 2`, and `maxRequiredAlt = 4`.

| Band `[lowAlt, highAlt]` | `spanDiff` | Reached all `F`? | Visited cells | Action |
| --- | --- | --- | --- | --- |
| `[1, 4]` | `3` | Yes | `8` | Set `bestDiff = 3`, advance `lowIdx` |
| `[2, 4]` | `2` | Yes | `7` | Set `bestDiff = 2 = minPossibleDiff`, stop |

The search exits early after two checks because `bestDiff` equals `minPossibleDiff = 2`.

## Code

Bulk reading loads stdin in `65536`-byte chunks with no per-line allocations.

```nim
proc readAllInput(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + inputChunkBytes)
    let bytesRead = stdin.readBuffer(addr result[totalBytes], inputChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)
```

Growing `result` directly avoids an extra copy buffer.
Trimming to `totalBytes` at EOF discards the unused tail from the final read.
Reading takes `O(L)` time for `L` input bytes.

Hand scanners skip whitespace and parse grid tiles and integers directly from `inputData`.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc(scanPos)
  var parsedValue = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc(scanPos)
  return parsedValue
```

Skipping non-digit bytes handles blank lines, tabs, carriage returns, and leading zeros safely because all altitudes are non-negative.
Subtracting `firstDigitValue` (`48`) converts ASCII digits to integers without string slicing.
Parsing the entire input takes `O(L)` time.

Sorting and deduplicating builds `uniqueAlts` and sets the legal pointer limits.

```nim
  allAlts.sort(cmp[int])
  var uniqueAlts = newSeq[int](cellCount)
  var uniqueCount = 0
  for idx in 0 ..< cellCount:
    let altValue = allAlts[idx]
    if uniqueCount == 0 or uniqueAlts[uniqueCount - 1] != altValue:
      uniqueAlts[uniqueCount] = altValue
      inc(uniqueCount)
  var minRequiredAlt = paddedAlt[startCell]
  var maxRequiredAlt = minRequiredAlt
  for idx in 0 ..< friendCount:
    let altValue = paddedAlt[friendCells[idx]]
    if altValue < minRequiredAlt:
      minRequiredAlt = altValue
    if altValue > maxRequiredAlt:
      maxRequiredAlt = altValue
```

Deduplicating in one pass stores at most `cellCount = N^2` values in strictly ascending order.
Scanning `startCell` and `friendCells` tightens the pointer range to bands that can legally include every required cell.
Sorting dominates this stage at `O(N^2 log N)` time.

The padded grid, fixed neighbor offsets, and two-pointer loop find the narrowest valid band.

```nim
  while friendCount > 0 and lowIdx <= maxLowIdx and highIdx < uniqueCount:
    let lowAlt = uniqueAlts[lowIdx]
    let highAlt = uniqueAlts[highIdx]
    let spanDiff = highAlt - lowAlt
    if spanDiff >= bestDiff:
      inc(lowIdx)
      continue
    inc(currentStamp)
    var headIndex = 0
    var tailIndex = 1
    var foundFriends = 0
    visitQueue[0] = int32(startCell)
    seenStamp[startCell] = currentStamp
    while headIndex < tailIndex and foundFriends < friendCount:
      let curCell = int(visitQueue[headIndex])
      inc(headIndex)
      for dirIndex in 0 ..< 8:
        let nextCell = curCell + offsets[dirIndex]
        if seenStamp[nextCell] != currentStamp:
          let nextAlt = paddedAlt[nextCell]
          if nextAlt >= lowAlt and nextAlt <= highAlt:
            seenStamp[nextCell] = currentStamp
            if isFriend[nextCell]:
              inc(foundFriends)
              if foundFriends == friendCount:
                break
            visitQueue[tailIndex] = int32(nextCell)
            inc(tailIndex)
    if foundFriends == friendCount:
      bestDiff = spanDiff
      if bestDiff == minPossibleDiff:
        break
      inc(lowIdx)
    else:
      inc(highIdx)
```

Incrementing `currentStamp` clears visited marks without zeroing `seenStamp`.
Border cells hold `-1`, so `nextAlt >= lowAlt` stops out-of-bounds steps automatically.
Stopping early on `foundFriends == friendCount` and `bestDiff == minPossibleDiff` avoids unnecessary work.

Buffered output writes the final answer through a `1 shl 18`-byte block buffer.

```nim
  var outputBuffer = newStringOfCap(flushBlockBytes)
  outputBuffer.add($bestDiff)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

The block check keeps memory fixed while the final flush emits the trailing remainder.
Writing takes `O(1)` time for the single integer output.

## Complexity

This table summarizes time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and parse | `O(L)` for `L` input bytes | `O(L + N^2)` |
| Sort and deduplicate altitudes | `O(N^2 log N)` | `O(N^2)` |
| Two pointers with padded BFS | `O(U * N^2)` for `U <= N^2` unique altitudes | `O(N^2)` |
| Buffered output write | `O(1)` | `O(1)` fixed block |
| Total | `O(L + U * N^2)` | `O(L + N^2)` |

With `N <= 50`, each BFS visits at most `2500` cells and exits early as soon as all `F` are reached.
Testing every `(lowAlt, highAlt)` pair directly takes `O(U^2 * N^2)` time, which performs orders of magnitude more searches.

Two pointers over sorted unique altitudes paired with a stamped flat-array BFS solve the full constraint range cleanly in milliseconds.
