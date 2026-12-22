# DCD — DCD (SPOJ)

https://www.spoj.com/problems/DCD/

## Problem

You pick any subset of `N` borrowed amounts to add and any subset of `M` demanded amounts to subtract. Find the closed integer interval `[S, S + D - 1]` containing the most outcome counts, counting distinct subset choices separately.

If several intervals tie for the highest count, choose one where `S` is a reachable outcome. If ties remain, choose the smallest `S`.

Each test case starts with `N` and `M`, where `N + M <= 17`. Next come `N` non-negative integers `Ni`, then `M` non-negative integers `Mi`, then `D`, possibly split across lines. Input ends at EOF with at most 200 test cases.

Print one line per test case containing `S T E`, separated by single spaces. Here `T = S + D - 1` and `E` is the total number of subset choices whose outcome lies in `[S, T]`.

This table lists every stated bound and judge limit.

| Item | Limit |
| --- | --- |
| Test cases | At most `200` |
| Combined count `N + M` | At most `17` |
| Amount `Ni`, `Mi` | `0` to `10^15` |
| Interval length `D` | `1` to `10^15` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `20000 B` |

The sample input and output below show two test cases.

```text
2 0
1 2
1
4 1
5 6 9 9
2
5
```

```text
0 0 1
11 15 9
```

Both outputs satisfy `T = S + D - 1` and start at a reachable outcome.

## Idea

Think of merging two sorted decks of cards that differ only by a fixed shift. Subtracting any subset of `M` amounts equals adding the complementary subset and shifting every total left by `minusTotal`, the sum of all `M` amounts.

Pull out every zero amount first because each zero doubles every total's count without changing any sum. Sort the remaining amounts ascending. Build all subset sums in sorted order by merging the current list with a shifted copy of itself.

A two-pointer sliding window scans the sorted totals once to find the best interval `[S, S + D - 1]`. Sorting from scratch would repeat comparisons that each merge already avoids, costing `O(K 2^K)` per case instead of `O(2^K)`.

## Why It Works

1. Complementing the chosen subset of `M` turns every `-Mi` decision into a `+Mi` decision minus `minusTotal`. That shift translates every outcome identically, so optimal counts and tie order stay unchanged.
2. Zero amounts contribute `0` whether chosen or skipped. Multiplying the final count by `2^zeroCount` preserves exact multiplicity while shrinking the merged arrays.
3. Merging a sorted list `A` with `A + addValue` preserves sorted order and yields every subset sum including the new item. When the largest element in `A` is at most `addValue`, the two halves do not overlap, so a direct copy suffices.
4. An interval starting at a non-reachable value can slide right to the first reachable value inside it. No counts are lost. Checking only reachable values with strict `>` updates picks the minimum valid `S`.
5. Every total fits in signed 64-bit integers because `17 * 10^15 = 1.7 * 10^16` lies far below `2^63 - 1`. Placing `sentinelSum = high(int64) div 4` after the final element stops the right pointer without a bounds check.

This table maps each formula term to its meaning in the program.

| Term | Meaning |
| --- | --- |
| `minusTotal` | Sum of all `M` demanded amounts subtracted once at the end |
| `zeroCount` | Number of zero amounts removed before merging |
| `maxDiff` | `D - 1`, the gap between `S` and `T` |
| `sourcePtr[windowRight] <= windowLimit` | Condition keeping the right pointer inside `[S, S + D - 1]` |
| `waysInWindow` | `windowRight - windowLeft`, counting reachable sums in the window |
| `startValue` | `bestRawStart - minusTotal`, shifting the best start back |
| `totalWays` | `bestCount shl zeroCount`, restoring zero-amount multiplicities |

Take the second sample case: `N = [5, 6, 9, 9]`, `M = [2]`, and `D = 5`. Here `minusTotal = 2`, `zeroCount = 0`, and the sorted items are `[2, 5, 6, 9, 9]`.

This trace lists the sorted totals after each merge step.

| Step | Sorted totals |
| --- | --- |
| Start | `[0]` |
| Add `2` | `[0, 2]` |
| Add `5` | `[0, 2, 5, 7]` |
| Add `6` | `[0, 2, 5, 6, 7, 8, 11, 13]` |
| Add `9` | `[0, 2, 5, 6, 7, 8, 9, 11, 11, 13, 14, 15, 16, 17, 20, 22]` |
| Add `9` | `[0, 2, 5, 6, 7, 8, 9, 9, 11, 11, 11, 13, 14, 14, 15, 15, 16, 16, 17, 17, 18, 20, 20, 20, 22, 22, 23, 24, 25, 26, 29, 31]` |

Subtract `2` from all 32 totals to obtain the sorted outcomes.

```text
-2, 0, 3, 4, 5, 6, 7, 7, 9, 9, 9, 11, 12, 12, 13, 13, 14, 14, 15, 15, 16, 18, 18, 18, 20, 20, 21, 22, 23, 24, 27, 29
```

The table below shows the highest-count windows of length `5`.

| Window | Count | Chosen? |
| --- | --- | --- |
| `[9, 13]` | `8` | No, lower count |
| `[11, 15]` | `9` | Yes, smallest tied `S` |
| `[12, 16]` | `9` | No, larger `S` |
| `[14, 18]` | `8` | No, lower count |

The program outputs `11 15 9`.

## Code

Bulk input scanner and integer parser.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= spaceChar:
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if inputData[scanPos] == minusChar:
    isNegative = true
    inc scanPos
  var accumulator: int64 = 0
  while scanPos < totalLen:
    let charCode = int(inputData[scanPos])
    if charCode < firstDigitCode or charCode > lastDigitCode:
      break
    accumulator = accumulator * 10 + int64(charCode - firstDigitCode)
    inc scanPos
  parsedValue = if isNegative: -accumulator else: accumulator
  return true
```

It skips whitespace, handles an optional minus sign, and builds each 64-bit integer without token allocation. Checking `scanPos >= totalLen` ends cleanly at EOF. It runs in `O(input bytes)` total across the file.

Ascending insertion sort for the non-zero items.

```nim
proc sortItemsAscending(itemCount: int) =
  for outerIdx in 1 ..< itemCount:
    let currentValue = itemValues[outerIdx]
    var shiftIdx = outerIdx - 1
    while shiftIdx >= 0 and itemValues[shiftIdx] > currentValue:
      itemValues[shiftIdx + 1] = itemValues[shiftIdx]
      dec shiftIdx
    itemValues[shiftIdx + 1] = currentValue
```

Putting smaller items first keeps early merges short and triggers the non-overlapping copy path more often. With `itemCount <= 17`, insertion sort performs at most `136` shifts in `O(K^2)` time.

Doubling merge that generates sorted subset sums.

```nim
  for itemIdx in 0 ..< itemCount:
    let addValue = itemValues[itemIdx]
    if sourcePtr[currentLen - 1] <= addValue:
      for copyIdx in 0 ..< currentLen:
        let baseValue = sourcePtr[copyIdx]
        targetPtr[copyIdx] = baseValue
        targetPtr[copyIdx + currentLen] = baseValue + addValue
    else:
      var leftIdx = 0
      var rightIdx = 0
      var writeIdx = 0
      while leftIdx < currentLen and rightIdx < currentLen:
        let leftValue = sourcePtr[leftIdx]
        let rightValue = sourcePtr[rightIdx] + addValue
        let takeLeft = leftValue <= rightValue
        targetPtr[writeIdx] = if takeLeft: leftValue else: rightValue
        inc leftIdx, ord(takeLeft)
        inc rightIdx, ord(not takeLeft)
        inc writeIdx
      while leftIdx < currentLen:
        targetPtr[writeIdx] = sourcePtr[leftIdx]
        inc leftIdx
        inc writeIdx
      while rightIdx < currentLen:
        targetPtr[writeIdx] = sourcePtr[rightIdx] + addValue
        inc rightIdx
        inc writeIdx
    currentLen = currentLen shl 1
    let tempPtr = sourcePtr
    sourcePtr = targetPtr
    targetPtr = tempPtr
```

Swapping `sourcePtr` and `targetPtr` avoids copying the array back after every step. Using `ord(takeLeft)` keeps the merge loop branch-friendly when sums interleave. The total work across all `itemCount` steps is `2 * (2^itemCount - 1)`, which is `O(2^itemCount)`.

Sentinel two-pointer window and output restoration.

```nim
  sourcePtr[currentLen] = sentinelSum
  let maxDiff = spanLength - 1
  var windowRight = 0
  var bestCount = 0
  var bestRawStart: int64 = 0
  for windowLeft in 0 ..< currentLen:
    let windowLimit = sourcePtr[windowLeft] + maxDiff
    while sourcePtr[windowRight] <= windowLimit:
      inc windowRight
    let waysInWindow = windowRight - windowLeft
    if waysInWindow > bestCount:
      bestCount = waysInWindow
      bestRawStart = sourcePtr[windowLeft]
    if windowRight == currentLen:
      break
  let startValue = bestRawStart - minusTotal
  let endValue = startValue + maxDiff
  let totalWays = int64(bestCount) shl zeroCount
```

The sentinel stops `windowRight` at `currentLen` without an extra comparison per step. Duplicate values at `windowLeft` give strictly smaller counts after their first index, so strict `>` keeps the exact count and smallest `S`. Breaking once `windowRight == currentLen` skips tail positions that cannot beat `bestCount`.

Block-buffered output flush and main driver loop.

```nim
proc flushOutput(forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen 0
```

Writing only when `outputBuffer` reaches `flushBlockBytes` (`262144` bytes) or at EOF keeps system calls minimal. Reusing the buffer via `setLen 0` avoids repeated allocations.

## Complexity

Let `T` be the test-case count and `K = N + M` be the combined item count. Write `S = 2^(K - zeroCount)` for the merged subset-sum count. The solver runs in `O(T * 2^K)` time and `O(2^K)` space.

This table breaks down cost per phase across one full run.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and parse integers | `O(input bytes)` | `O(input bytes)` |
| Sort non-zero items per case | `O(T * K^2)` | `O(K)` |
| Doubling merge per case | `O(T * S)` | `O(S)` |
| Two-pointer window per case | `O(T * S)` | `O(1)` extra |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| Total | `O(T * 2^K + input bytes)` | `O(2^K + input bytes)` |

Two static arrays of `2^17 + 4` 64-bit integers occupy about `2 MB` total and are reused across every test case. A naive comparison sort over all `2^K` subset sums would cost `O(T * K * 2^K)`, doing roughly `17` times more work on full cases.
