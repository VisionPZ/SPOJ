# KOSPC13B — Determine the vismin value ! (SPOJ)

<https://www.spoj.com/problems/KOSPC13B/>

## Problem

A line of `N` students each holds an integer board value `K`. For a query student `X`, choose another student `Y` with `K[Y] >= K[X]` to maximize `|X - Y| * min(K[X], K[Y])`, or take `0` if none exists. Compare the student's claimed value against this maximum and print `Maximum` on a tie, `Not possible` if higher, or the shortfall if lower.

Input gives `N`, then `N` integers `K`, then query pairs `(X, claimed)` until `0 0`. Output prints one line per query before the terminator.

The table below lists the problem constraints and judge limits.

| Item | Bound |
|---|---|
| Students `N` | `1 <= N <= 100000` |
| Board value `K` | `1 <= K <= 10^9` |
| Queries | `<= 10000` |
| Judge limit | 1s, 1536 MB, 50000 B source |

Because `N` and `K` multiply up to `99999 * 10^9`, the maximum value fits in a 64-bit integer.

Sample input:

```
5
5 3 6 7 1
1 13
1 18
1 15
4 5
5 4
0 0
```

Sample output:

```
2
Not possible
Maximum
Not possible
Maximum
```

## Idea

Imagine two running high-water marks sweeping across the line from left to right and from right to left. Since every valid partner `Y` satisfies `K[Y] >= K[X]`, the minimum term is fixed at `K[X]`, so maximizing the product means finding the farthest index `Y` with `K[Y] >= K[X]`. Two precomputed arrays—`prefixMax` and `suffixMax`—are monotonic, so two binary searches locate the leftmost and rightmost valid partners in `O(log N)` time per query. A naive scan checks all `N` students per query and wastes time repeating the same comparisons. Precomputing the running maxima turns each query into a pair of fast lookups.

## Why It Works

1. If `K[Y] >= K[X]`, then `min(K[X], K[Y])` equals `K[X]`, so the vismin value equals `|X - Y| * K[X]`.
2. `prefixMax[i]` stores the largest board value in `0..i`, so it never decreases.
3. The first index `leftPos <= studentIdx` with `prefixMax[leftPos] >= K[X]` must satisfy `K[leftPos] >= K[X]`, because no earlier index reaches `K[X]`.
4. Symmetrically, `suffixMax[i]` stores the largest value in `i..N-1` and never increases, so the last index `rightPos >= studentIdx` with `suffixMax[rightPos] >= K[X]` is the farthest valid partner on the right.
5. When no other valid partner exists, both searches stop at `studentIdx`, giving distance `0` and `maxVismin = 0`.
6. Products use `int64` because `(N - 1) * K` can exceed a 32-bit signed integer, and claimed guesses beyond `int64` safe bounds set `claimedOverflow` to `true` and print `Not possible`.

The table below defines the key quantities in the computation.

| Term | Meaning |
|---|---|
| `prefixMax[i]` | largest board value among indices `0..i` |
| `suffixMax[i]` | largest board value among indices `i..N-1` |
| `leftPos`, `rightPos` | leftmost and rightmost indices with value at least `boardValue` |
| `bestDist` | `max(studentIdx - leftPos, rightPos - studentIdx)` |
| `maxVismin` | `int64(bestDist) * int64(boardValue)` |

Every query reduces to finding two boundaries and one 64-bit multiplication.

A worked trace on the sample array `[5, 3, 6, 7, 1]` follows below.

```
boards: [5, 3, 6, 7, 1]
prefix: [5, 5, 6, 7, 7]
suffix: [7, 7, 7, 7, 1]
query (1, 13): val=5 left=1 right=4 dist=3 max=15 -> 2
query (1, 18): val=5 left=1 right=4 dist=3 max=15 -> Not possible
query (1, 15): val=5 left=1 right=4 dist=3 max=15 -> Maximum
query (4, 5): val=7 left=4 right=4 dist=0 max=0 -> Not possible
query (5, 4): val=1 left=1 right=5 dist=4 max=4 -> Maximum
```

All five query outcomes match the sample output verbatim.

## Code

**Boundary binary searches.** Locate the leftmost valid index in `prefixMax` and the rightmost valid index in `suffixMax`.

```nim
proc findLeftmostAtLeast(prefixMax: seq[int32], rightLimit: int, target: int32): int =
  var low = 0
  var high = rightLimit
  while low < high:
    let mid = (low + high) shr 1
    if prefixMax[mid] >= target:
      high = mid
    else:
      low = mid + 1
  result = low

proc findRightmostAtLeast(suffixMax: seq[int32], leftLimit: int, lastIndex: int, target: int32): int =
  var low = leftLimit
  var high = lastIndex
  while low < high:
    let mid = (low + high + 1) shr 1
    if suffixMax[mid] >= target:
      low = mid
    else:
      high = mid - 1
  result = low
```

`findLeftmostAtLeast` rounds `mid` down so `high = mid` shrinks the interval, avoiding an infinite loop. `findRightmostAtLeast` rounds `mid` up so `low = mid` advances cleanly. Each call runs at most `ceil(log2(N))` iterations, costing `O(log N)` time.

**Prefix and suffix preprocessing.** Build both monotonic arrays in two linear sweeps.

```nim
  var prefixMax = newSeq[int32](studentCount)
  var runningMax = boardValues[0]
  prefixMax[0] = runningMax
  for idx in 1 ..< studentCount:
    if boardValues[idx] > runningMax:
      runningMax = boardValues[idx]
    prefixMax[idx] = runningMax
  var suffixMax = newSeq[int32](studentCount)
  let lastIndex = studentCount - 1
  runningMax = boardValues[lastIndex]
  suffixMax[lastIndex] = runningMax
  for idx in countdown(lastIndex - 1, 0):
    if boardValues[idx] > runningMax:
      runningMax = boardValues[idx]
    suffixMax[idx] = runningMax
```

Using `int32` holds every legal value up to `10^9` while cutting memory in half. Each sweep visits `studentCount` entries once, costing `O(N)` time total.

**Query loop.** Parse each pair, handle the `0 0` sentinel, compute `maxVismin` in 64 bits, and buffer the answer.

```nim
  while scanPos < inputData.len:
    let studentNum = int(nextInt32(inputData, scanPos))
    if scanPos >= inputData.len and studentNum == 0:
      break
    let claimedValue = nextInt64Clamped(inputData, scanPos, claimedOverflow)
    if studentNum == 0 and (not claimedOverflow and claimedValue == 0):
      break
    let studentIdx = studentNum - 1
    let boardValue = boardValues[studentIdx]
    let leftPos = findLeftmostAtLeast(prefixMax, studentIdx, boardValue)
    let rightPos = findRightmostAtLeast(suffixMax, studentIdx, lastIndex, boardValue)
    let leftDist = studentIdx - leftPos
    let rightDist = rightPos - studentIdx
    var bestDist = leftDist
    if rightDist > bestDist:
      bestDist = rightDist
    let maxVismin = int64(bestDist) * int64(boardValue)
    if claimedOverflow or claimedValue > maxVismin:
      outputBuffer.add "Not possible\n"
    elif claimedValue == maxVismin:
      outputBuffer.add "Maximum\n"
    else:
      appendInt64(outputBuffer, maxVismin - claimedValue)
      outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)
```

Checking both `studentNum == 0` and `claimedValue == 0` avoids exiting early when a student claims `0`. Casting to `int64` prevents overflow on `bestDist * boardValue`. `flushOutput` writes in `1 shl 18` byte blocks and finishes with a final forced flush.

## Complexity

The phase-by-phase time and space bounds appear below.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` in one `readBuffer` loop | `O(input bytes)` |
| Prefix and suffix build | `O(N)` | `O(N)` (`int32` arrays) |
| Queries (`Q` items) | `O(Q log N)` | `O(1)` extra |
| Output | `O(Q * log(maxVismin))` digits | `O(1)` (`1 shl 18` buffer) |

No sorting, tree, or hash container appears in any phase.

The total asymptotic bounds follow below.

| Measure | Big O |
|---|---|
| Time | `O(N + Q log N)` |
| Space | `O(N)` |

A naive per-query scan costs `O(N * Q)` time, whereas prefix and suffix binary searches scale effortlessly to the full limits.
