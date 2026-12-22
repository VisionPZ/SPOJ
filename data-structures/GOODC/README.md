# GOODC — Good Strategy (SPOJ)

Problem URL: https://www.spoj.com/problems/GOODC/

## Problem

Track `N` numbered contest problems as balloons arrive one per minute for `M` minutes. After each minute, print the easiest and hardest problems The Team has not solved, or `Make noise` if none remain.

Problem `i` is easier than problem `j` when `i` has more balloons, or when both tie and `i < j`. Type `1` marks a problem as solved by The Team and removes it from future answers. Type `2` adds one balloon for an opposing team and affects answers only when The Team has not solved that problem.

The first line holds `N` and `M`. Each of the next `M` lines holds event type `t_i` and problem number `p_i`. Print `M` lines: either two space-separated integers (`easiest hardest`) or `Make noise`.

This table lists the input bounds and judge limits.

| Item | Constraint or limit |
| --- | --- |
| Problems `N` | `1 <= N <= 10^6` |
| Minutes `M` | `1 <= M <= 10^6` |
| Event type `t_i` | `1` (The Team) or `2` (opposing team) |
| Problem number `p_i` | `1 <= p_i <= N` |
| Time limit | `4 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest valid input holds about ten million bytes, and the largest output holds about fifteen million bytes.

Sample input:

```text
3 8
2 2
2 1
1 1
2 3
2 3
1 2
1 3
2 1
```

Sample output:

```text
2 3
1 3
2 3
2 3
3 2
3 3
Make noise
Make noise
```

## Idea

Imagine two priority stacks sharing one scoreboard, like two desk trays holding copies of the highest and lowest scores. Pack each problem's balloon count and inverted number into one 64-bit key so larger keys mean easier problems.

A max-heap tracks the easiest problem with positive count, while a pointer scans unsolved zero-count problems if that heap empties. A min-heap starts filled with all `N` problems at count zero and refreshes stale tops in place. Scanning all `N` problems each minute costs `O(N * M)` work, while lazy heaps cut each minute to `O(log N)` amortized time.

## Why It Works

1. Every problem number fits in 20 bits because `10^6 < 2^20 = 1048576`.
2. Setting `key = (count << 20) | (IdMask - id)` makes higher counts yield strictly larger keys.
3. On equal counts, smaller `id` gives a larger `IdMask - id`, so max-key returns the easiest problem.
4. Min-key reverses both rules on the same encoding, returning the smallest count and largest `id` for the hardest problem.
5. Type `1` sets `solved[id] = true` and decrements `remainingCount`, so solved entries become invisible to both heaps.
6. Type `2` ignores solved problems because their balloon counts never affect remaining answers.
7. Every unsolved problem keeps an entry in `minHeap` with a recorded count less than or equal to its true count.
8. When the min-heap top is stale, replacing it with its true key preserves the heap invariant and happens at most once per increment.
9. When the max-heap holds no valid entry, every unsolved problem has count zero, so `zeroMaxPtr` finds the smallest unsolved ID.

This table defines each term used in the key and heap logic.

| Term | Meaning |
| --- | --- |
| `IdMask` | `2^20 - 1` (`1048575`), the 20-bit mask for problem IDs |
| `packEntry` | `(count << 20) \| (IdMask - id)` as a non-negative 64-bit integer |
| `counts[id]` | Current balloon count of unsolved problem `id` |
| `solved[id]` | True once The Team solves problem `id` |
| `zeroMaxPtr` | Smallest candidate ID that can still be unsolved with count zero |
| `remainingCount` | Count of problems The Team has not solved yet |

One key format drives both easiest and hardest queries without custom comparators.

This table traces the sample input minute by minute (asterisks mark solved problems).

| Minute | Event | Counts (1..3) | Solved | Easiest key | Hardest key | Output |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `2 2` | `0, 1, 0` | `none` | `(1, -2)` | `(0, -3)` | `2 3` |
| 2 | `2 1` | `1, 1, 0` | `none` | `(1, -1)` | `(0, -3)` | `1 3` |
| 3 | `1 1` | `2*, 1, 0` | `{1}` | `(1, -2)` | `(0, -3)` | `2 3` |
| 4 | `2 3` | `2*, 1, 1` | `{1}` | `(1, -2)` | `(1, -3)` | `2 3` |
| 5 | `2 3` | `2*, 1, 2` | `{1}` | `(2, -3)` | `(1, -2)` | `3 2` |
| 6 | `1 2` | `2*, 2*, 2` | `{1, 2}` | `(2, -3)` | `(2, -3)` | `3 3` |
| 7 | `1 3` | `2*, 2*, 3*` | `{1, 2, 3}` | - | - | `Make noise` |
| 8 | `2 1` | `3*, 2*, 3*` | `{1, 2, 3}` | - | - | `Make noise` |

Minute 8 shows a type-2 event arriving after all problems are solved, leaving `Make noise` unchanged.

## Code

This helper packs the count and inverted problem ID into one ordered 64-bit integer.

```nim
proc packEntry(countVal: int32; problemId: int32): int64 {.inline.} =
  (int64(countVal) shl IdBits) or int64(IdMask - int(problemId))
```

Using `IdMask - problemId` guarantees non-negative low bits for every `problemId <= 10^6`, keeping bit shifts exact.

The buffered reader and hand digit scanner load stdin in 256 KiB blocks without heap allocations.

```nim
proc readNextInt32(parsed: var int32): bool =
  var curByte = '\0'
  while true:
    if not nextByte(curByte):
      return false
    if curByte > ' ':
      break
  var acc = 0'i32
  while curByte >= '0' and curByte <= '9':
    acc = acc * 10'i32 + int32(ord(curByte) - FirstDigitCode)
    if not nextByte(curByte):
      break
  parsed = acc
  return true
```

Checking `curByte > ' '` skips spaces, tabs, carriage returns, and blank lines before reading digits.

The buffered writer formats digits into a fixed scratch array and flushes every 256 KiB block.

```nim
proc appendPairLine(easiestId: int32; hardestId: int32) {.inline.} =
  if outputPos > OutputBufSize - FlushMargin:
    flushOutput()
  appendInt(easiestId)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(hardestId)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

`FlushMargin = 32` exceeds the widest line (`16` bytes), so writes never cross the end of `outputBuf`.

The max-heap stores updated positive counts, and the min-heap refreshes stale entries in place.

```nim
proc findEasiest(): int32 {.inline.} =
  while maxHeapLen > 0:
    let topEntry = maxHeap[0]
    let topCount = int32(topEntry shr IdBits)
    let topId = int32(IdMask - int(topEntry and IdMask64))
    if solved[topId] or counts[topId] != topCount:
      popMax()
    else:
      return topId
  while zeroMaxPtr <= problemCount and (solved[zeroMaxPtr] or counts[zeroMaxPtr] > 0'i32):
    inc zeroMaxPtr
  return zeroMaxPtr

proc findHardest(): int32 {.inline.} =
  while true:
    let topEntry = minHeap[0]
    let topCount = int32(topEntry shr IdBits)
    let topId = int32(IdMask - int(topEntry and IdMask64))
    if solved[topId]:
      popMin()
    elif counts[topId] != topCount:
      replaceMinTop(packEntry(counts[topId], topId))
    else:
      return topId
```

Each loop runs only while stale or solved entries sit at the root, keeping `minHeap` size capped at `N`.

The main loop fills `minHeap` in sorted descending-ID order with zero swaps and processes all `M` events.

```nim
  minHeapLen = int(problemCount)
  for heapIdx in 0 ..< minHeapLen:
    minHeap[heapIdx] = int64(IdMask - (int(problemCount) - heapIdx))
  var eventType = 0'i32
  var problemId = 0'i32
  for stepIdx in 0'i32 ..< minuteCount:
    if not readNextInt32(eventType):
      break
    if not readNextInt32(problemId):
      break
    if eventType == 1'i32:
      if not solved[problemId]:
        solved[problemId] = true
        dec remainingCount
    else:
      if not solved[problemId]:
        let nextCount = counts[problemId] + 1'i32
        counts[problemId] = nextCount
        pushMax(packEntry(nextCount, problemId))
    if remainingCount == 0'i32:
      appendMakeNoise()
    else:
      let easiestId = findEasiest()
      let hardestId = findHardest()
      appendPairLine(easiestId, hardestId)
  flushOutput()
```

The final `flushOutput()` writes any remaining bytes in `outputBuf` before exit.

## Complexity

Each event pushes at most one entry into `maxHeap`, and each stale entry pops or refreshes at most once.

This table breaks down the time and memory cost of each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Initialize `minHeap` | `O(N)` | `O(N)` |
| Parse `M` events | `O(M)` | `O(1)` buffer (`256 KiB`) |
| Heap pushes, pops, and refreshes | `O(M log N)` | `O(N + M)` |
| Zero-count pointer sweep | `O(N)` total | `O(1)` |
| Buffer and flush output | `O(M)` | `O(1)` buffer (`256 KiB`) |
| Total | `O(N + M log N)` | `O(N + M)` |

A brute-force scan checks all `N` problems per minute and runs in `O(N * M)` time, which fails for `N = M = 10^6`. Lazy dual heaps with packed keys finish well inside the time limit while keeping static memory near 21 MB.
