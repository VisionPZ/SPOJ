# MDT1 — Madotsuki Pattern (SPOJ)

https://www.spoj.com/problems/MDT1/

## Problem

Given a grid of characters `0`, `1`, and `?`, replace every `?` with `0` or `1` to maximize the count of overlapping `2 x 3` patterns `101 / 010`. Print that maximum count and the number of complete grids achieving it modulo `1,000,000,007`.

Note that the flipped block `010 / 101` does not count as a match.

Input contains multiple test cases until end of file. Each test case starts with integers `n` and `m`, followed by `n` rows of `m` characters from `0`, `1`, and `?`.

Output prints one line per test case: two space-separated integers for the maximum match count and the number of winning grids modulo `1,000,000,007`.

This table lists the stated limits for each test case and the judge.

| Parameter | Limit |
| :--- | :--- |
| Grid rows (`n`) | `n <= 1000` |
| Grid columns (`m`) | `m <= 10` |
| Modulo | `1,000,000,007` |
| Time limit | `3 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output follow verbatim.

```text
2 4
????
????
4 6
??????
?1010?
?0101?
??????
```

```text
1 8
6 4
```

## Idea

Slide a narrow zipper across the grid one cell at a time, keeping only the `m` cells along the jagged seam plus one status bit. This broken-profile dynamic program (filling a grid in reading order while tracking the boundary) replaces each pair of full rows with two choices per cell.

Every column step updates `2^m` profile masks in place with zero extra arrays or divisions. A naive row-by-row transition checks up to `2^m x 2^m` pairs per row, which is `25x` larger at `m = 10`.

For a `1000 x 10` grid, each cell costs `O(2^m)` time instead of `O(2^(2m))`.

## Why It Works

1. If `n < 2` or `m < 3`, no `2 x 3` block fits. The maximum count is `0`, and every `?` doubles the number of valid grids modulo `1,000,000,007`.
2. Before processing cell `(r, c)`, the `m`-bit `profile` stores row `r` at columns `0 .. c-1` and row `r-1` at columns `c .. m-1`.
3. Only one extra bit (`live` vs `idle`) captures all needed history from the discarded prefix of row `r-1`.
4. When the cell directly to the left holds `0`, `live = 1` means `(r-1, c-1)` holds `1`. That could start a pattern ending at `(r, c+1)`.
5. When the cell directly to the left holds `1`, `live = 1` means `(r-1, c-2) = 1`, `(r-1, c-1) = 0`, and `(r, c-2) = 0`. That could complete a pattern at `(r, c)`.
6. Those two conditions never apply at the same time, so one boolean flag covers both.
7. Updating column `c` only pairs `profileZero` (bit `c = 0`) with `profileOne = profileZero or (1 shl c)` (bit `c = 1`). No other pair touches those two slots, so every update runs in place.
8. Additions wrap modulo `1,000,000,007` with one subtract check instead of a division instruction.

This table lists every transition from `(profileZero, profileOne)` at column `c`, where `oldBit` is cell `(r-1, c)` and `newBit` is cell `(r, c)`.

| Condition | `oldBit` | `newBit` | Next Flag | Pattern Gain |
| :--- | :--- | :--- | :--- | :--- |
| Any | `0` | `0` | `idle` | `0` |
| Any | `1` | `0` | `live` | `1` if `c >= 2`, `live`, and bit `c-1 = 1` |
| Any | `1` | `1` | `idle` | `0` |
| Any | `0` | `1` | `live` if `c >= 1`, `live`, and bit `c-1 = 0` | `0` |

Splitting the inner loop by bit `c-1` removes all condition checks on `gain` and `nextFlag`.

The worked example traces the first sample (`2 x 4`, all `?`) across row `1` after seeding all `16` row-`0` profiles with `(0, 1)`.

| Step | Idle Max (Sum of Ways) | Live Max (Sum of Ways) | Winning Profiles (`bit3..bit0`) |
| :--- | :--- | :--- | :--- |
| Start (row `0`) | `0` (`16`) | none (`0`) | all `16` at `0` |
| After `(1, 0)` | `0` (`24`) | `0` (`8`) | none at `1` |
| After `(1, 1)` | `0` (`44`) | `0` (`20`) | none at `1` |
| After `(1, 2)` | `0` (`88`) | `1` (`2`) | live `0010` (`1`), `1010` (`1`) |
| After `(1, 3)` | `1` (`2`) | `1` (`6`) | idle `0010` (`1`), `1010` (`1`); live `0010` (`1`), `0100` (`2`), `0101` (`2`), `1010` (`1`) |

Merging `live` into `idle` at the end of row `1` produces `max = 1` and `2 + 6 = 8` total ways.

## Code

Role: merge one candidate `(best, ways)` pair into a destination slot without division.

```nim
template mergeState(destBest, destWays: var int32, srcBest, srcWays: int32) =
  if srcBest > destBest:
    destBest = srcBest
    destWays = srcWays
  elif srcBest == destBest and srcBest >= 0:
    var sumWays = destWays + srcWays
    if sumWays >= modValue:
      sumWays -= modValue
    destWays = sumWays
```

The `srcBest >= 0` guard ignores unreachable `-1` states. Because both counts stay below `1,000,000,007`, their sum fits in signed `int32` and needs at most one subtraction. Cost is `O(1)`.

Role: handle degenerate grids where no `2 x 3` pattern fits.

```nim
proc countPowersOfTwo(cellCount: int, gridCells: string): AnswerPair =
  var totalWays: int32 = 1
  for cellIndex in 0 ..< cellCount:
    if gridCells[cellIndex] == '?':
      totalWays += totalWays
      if totalWays >= modValue:
        totalWays -= modValue
  result = (0'i32, totalWays)
```

Every `?` independently doubles `totalWays` without allocating or reading the DP tables. The loop runs `cellCount` times in `O(n m)` time.

Role: update one `(profileZero, profileOne)` pair in place when bit `c-1` is `0`.

```nim
proc updatePairPrevZero(profileZero, profileOne: int, allowZero, allowOne: bool) {.inline.} =
  let idleBestZero = bestIdle[profileZero]
  let idleWaysZero = waysIdle[profileZero]
  let idleBestOne = bestIdle[profileOne]
  let idleWaysOne = waysIdle[profileOne]
  let liveBestZero = bestLive[profileZero]
  let liveWaysZero = waysLive[profileZero]
  let liveBestOne = bestLive[profileOne]
  let liveWaysOne = waysLive[profileOne]
  if allowZero:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    var nextLiveBest = idleBestOne
    var nextLiveWays = idleWaysOne
    mergeState(nextLiveBest, nextLiveWays, liveBestOne, liveWaysOne)
    bestIdle[profileZero] = nextIdleBest
    waysIdle[profileZero] = nextIdleWays
    bestLive[profileZero] = nextLiveBest
    waysLive[profileZero] = nextLiveWays
  else:
    bestIdle[profileZero] = -1
    waysIdle[profileZero] = 0
    bestLive[profileZero] = -1
    waysLive[profileZero] = 0
  if allowOne:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, idleBestOne, idleWaysOne)
    mergeState(nextIdleBest, nextIdleWays, liveBestOne, liveWaysOne)
    bestIdle[profileOne] = nextIdleBest
    waysIdle[profileOne] = nextIdleWays
    bestLive[profileOne] = liveBestZero
    waysLive[profileOne] = liveWaysZero
  else:
    bestIdle[profileOne] = -1
    waysIdle[profileOne] = 0
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0
```

Loading all four input pairs into locals first lets both `profileZero` and `profileOne` overwrite their slots safely. No pattern can finish when bit `c-1` is `0`, and `liveBestZero` advances straight to `bestLive[profileOne]`. Cost is `O(1)`.

Role: update one `(profileZero, profileOne)` pair in place when bit `c-1` is `1`.

```nim
proc updatePairPrevOne(profileZero, profileOne: int, allowZero, allowOne: bool, patternGain: int32) {.inline.} =
  let idleBestZero = bestIdle[profileZero]
  let idleWaysZero = waysIdle[profileZero]
  let idleBestOne = bestIdle[profileOne]
  let idleWaysOne = waysIdle[profileOne]
  let liveBestZero = bestLive[profileZero]
  let liveWaysZero = waysLive[profileZero]
  let liveBestOne = bestLive[profileOne]
  let liveWaysOne = waysLive[profileOne]
  if allowZero:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    var nextLiveBest = idleBestOne
    var nextLiveWays = idleWaysOne
    if liveBestOne >= 0:
      mergeState(nextLiveBest, nextLiveWays, liveBestOne + patternGain, liveWaysOne)
    bestIdle[profileZero] = nextIdleBest
    waysIdle[profileZero] = nextIdleWays
    bestLive[profileZero] = nextLiveBest
    waysLive[profileZero] = nextLiveWays
  else:
    bestIdle[profileZero] = -1
    waysIdle[profileZero] = 0
    bestLive[profileZero] = -1
    waysLive[profileZero] = 0
  if allowOne:
    var nextIdleBest = idleBestZero
    var nextIdleWays = idleWaysZero
    mergeState(nextIdleBest, nextIdleWays, idleBestOne, idleWaysOne)
    mergeState(nextIdleBest, nextIdleWays, liveBestZero, liveWaysZero)
    mergeState(nextIdleBest, nextIdleWays, liveBestOne, liveWaysOne)
    bestIdle[profileOne] = nextIdleBest
    waysIdle[profileOne] = nextIdleWays
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0
  else:
    bestIdle[profileOne] = -1
    waysIdle[profileOne] = 0
    bestLive[profileOne] = -1
    waysLive[profileOne] = 0
```

Passing `patternGain = 1` only when `colIndex >= 2` avoids adding a fake match at column `1`. The `liveBestOne >= 0` check keeps unreachable states at `-1` instead of turning them into `0`. Cost is `O(1)`.

Role: drive the full broken-profile DP across all rows and columns of one grid.

```nim
proc solveGrid(rowCount, colCount: int, gridCells: string): AnswerPair =
  let cellCount = rowCount * colCount
  if rowCount < 2 or colCount < 3:
    return countPowersOfTwo(cellCount, gridCells)
  let stateCount = 1 shl colCount
  initFirstRow(colCount, stateCount, gridCells)
  var rowOffset = colCount
  for rowIndex in 1 ..< rowCount:
    stepFirstColumn(stateCount, gridCells[rowOffset])
    for colIndex in 1 ..< colCount:
      stepColumn(colIndex, stateCount, gridCells[rowOffset + colIndex])
    for profile in 0 ..< stateCount:
      let liveBest = bestLive[profile]
      if liveBest >= 0:
        mergeState(bestIdle[profile], waysIdle[profile], liveBest, waysLive[profile])
        bestLive[profile] = -1
        waysLive[profile] = 0
    rowOffset += colCount
  var finalBest: int32 = -1
  var finalWays: int32 = 0
  for profile in 0 ..< stateCount:
    mergeState(finalBest, finalWays, bestIdle[profile], waysIdle[profile])
  result = (finalBest, finalWays)
```

Merging `bestLive` into `bestIdle` at the end of each row resets the live flag so no partial match wraps around to column `0` of the next row. Each row sweeps `colCount` columns over `stateCount / 2` pairs.

## Complexity

This table summarizes time and space per phase for one `n x m` test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Degenerate check (`n < 2` or `m < 3`) | `O(n m)` | `O(n m)` grid buffer |
| First-row initialization | `O(2^m)` | `O(2^m)` DP arrays |
| Row and column transitions | `O(n m 2^(m-1))` | `O(1)` extra |
| Row-end merge and final scan | `O(n 2^m)` | `O(1)` extra |
| Total per test case | `O(n m 2^m)` | `O(n m + 2^m)` |

With `n <= 1000` and `m <= 10`, the DP uses four flat `1024`-entry `int32` arrays (`16 KB` total) and performs roughly `5.1 x 10^6` pair updates in the worst case. By contrast, a full row-by-row transition checks `O(n 2^(2m))` pairs, which reaches `10^9` transitions per grid.

In-place pair updates over the jagged seam turn an exponential row jump into a compact `16 KB` sweep.
