# FAKESCOR — Fake Scoreboard (SPOJ)

https://www.spoj.com/problems/FAKESCOR/

## Problem

Given team solve counts and problem solve counts, reconstruct a valid `N`/`Y` scoreboard.
When several scoreboards fit, output the lexicographically smallest row-major string, or `Impossible` if none exists.

Each case has three lines: `T` and `P`, then `T` team totals, then `P` problem totals.
Blank lines separate test cases, and `0 0` ends the input.
For each valid case, print `T` lines of `P` characters (`N` before `Y`), separating case outputs with one blank line.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Teams `T` and problems `P` | Integers from 1 to 80 |
| Team and problem totals | Integers from 0 to 90 |
| Case count | Multiple cases ending with `0 0` |
| Time limit | 7124 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Because totals can exceed `P` or `T` (up to 90), the solver rejects out-of-range counts before constructing any row.

Sample input:

```
2 2
1 2
1 1

3 3
2 1 2
1 2 2

3 5
3 3 1
3 1 1 0 2

0 0
```

Sample output:

```
Impossible

NYY
NNY
YYN

YNYNY
YYNNY
YNNNN
```

## Idea

Fill cells in row-major order, like picking the earliest letter in a slot while keeping later slots balanced.
At each cell, test whether placing `N` still leaves a valid completion for the remaining board.

We check completion with the Gale-Ryser theorem (the exact balance condition for binary matrices) on bucket-counted frequencies in `O(T)` time per cell.
A naive search tries both `N` and `Y` recursively and explodes exponentially on `80 x 80` boards.
This greedy cell-by-cell rule locks in the unique lexicographically smallest matrix directly.

## Why It Works

1. A matrix exists only when all team totals lie in `[0, P]`, all problem totals lie in `[0, T]`, and both sums match.
2. By Gale-Ryser, rows `teamNeed` and columns `d` match a binary matrix iff every `k`-row prefix sum fits the column bound.
   That bound is the sum of `min(d[j], k)` across all columns `j`.
3. To test `N` at `(rowIdx, colIdx)`, keep columns `0..colIdx` fixed.
   Assign the remaining `remTeamNeed` ones of `rowIdx` to the largest columns in `colIdx + 1..P - 1`.
4. By an exchange argument, lowering a larger column count never decreases `min(d[j], k)` more than lowering a smaller column count for any `k`.
   Therefore, decrementing the largest future columns gives the easiest remaining instance for rows `rowIdx + 1..T - 1`.
5. If placing `N` passes the count bounds and the Gale-Ryser check, we emit `N` because `N < Y`.
   Otherwise, since the previous state was feasible, placing `Y` stays feasible and we emit `Y`.
6. Counting frequencies in arrays indexed `0..81` avoids sorting on every cell and keeps `beforeFreq` and `afterFreq` updated in `O(1)` time.
7. On the final row (`remRows == 0`), each column holds `0` or `1`, so copying `probNeed[colIdx] > 0` finishes the row without calling `canPlaceZero`.

This table defines the main terms used in the solver.

| Term | Meaning |
| --- | --- |
| `rowPrefix[rowRank]` | Sum of the `rowRank` largest remaining future team totals |
| `beforeFreq[val]` | Count of columns left of `colIdx` with remaining demand `val` |
| `afterFreq[val]` | Count of columns right of `colIdx` with remaining demand `val` |
| `modFreq[val]` | Trial column frequency array after lowering `remTeamNeed` largest right columns |
| `geCols` | Count of columns with remaining demand at least `rowRank` |
| `colCap` | Cumulative sum of `min(d[j], rowRank)` across all columns |

Each term maps directly to one bucket array or scalar accumulator in the code.

This table traces the second sample (`T = 3, P = 3`, teams `[2, 1, 2]`, problems `[1, 2, 2]`).

| Cell | Remaining row need | Future `pref` | Choice | Reason |
| --- | --- | --- | --- | --- |
| `(0, 0)` | 2 | `[2, 3]` | `N` | Trial `[1, 1, 1]` gives `cap = [3, 3]` |
| `(0, 1)` | 2 | `[2, 3]` | `Y` | Remaining cells equal `remTeamNeed` |
| `(0, 2)` | 1 | `[2, 3]` | `Y` | Remaining cells equal `remTeamNeed` |
| `(1, 0)` | 1 | `[2]` | `N` | Trial `[1, 0, 1]` gives `cap = [2]` |
| `(1, 1)` | 1 | `[2]` | `N` | Trial `[1, 1, 0]` gives `cap = [2]` |
| `(1, 2)` | 1 | `[2]` | `Y` | Remaining cells equal `remTeamNeed` |
| `(2, 0)` | 2 | `[]` | `Y` | Final row copies `probNeed[0] = 1` |
| `(2, 1)` | 1 | `[]` | `Y` | Final row copies `probNeed[1] = 1` |
| `(2, 2)` | 0 | `[]` | `N` | Final row copies `probNeed[2] = 0` |

Reading the choice column row by row produces `NYY`, `NNY`, and `YYN`.

## Code

Initial range, sum, and Gale-Ryser feasibility check before building any row:

```nim
proc checkInitialFeasible(teamCount, problemCount: int;
                          teamNeed, probNeed: array[MaxDim, int];
                          rowFreq: var array[MaxDim, int]): bool =
  var teamSum = 0
  var probSum = 0
  for val in 0..problemCount:
    rowFreq[val] = 0
  var colFreq: array[MaxDim, int]
  for teamIdx in 0..<teamCount:
    let need = teamNeed[teamIdx]
    if need < 0 or need > problemCount:
      return false
    teamSum += need
    inc rowFreq[need]
  for probIdx in 0..<problemCount:
    let need = probNeed[probIdx]
    if need < 0 or need > teamCount:
      return false
    probSum += need
    inc colFreq[need]
  if teamSum != probSum:
    return false
  var rowPrefix = 0
  var geCols = problemCount
  var colCap = 0
  var rowRank = 0
  for val in countdown(problemCount, 0):
    var cnt = rowFreq[val]
    while cnt > 0:
      inc rowRank
      rowPrefix += val
      geCols -= colFreq[rowRank - 1]
      colCap += geCols
      if rowPrefix > colCap:
        return false
      dec cnt
  return true
```

Rejects totals outside `[0, P]` or `[0, T]` (such as 90) and mismatched sums in `O(T + P)` time.
Checks `rowPrefix > colCap` for ranks `1..teamCount` while walking `rowFreq` from largest to smallest.

Testing whether setting cell `(rowIdx, colIdx)` to `N` keeps a valid completion:

```nim
proc canPlaceZero(remTeamNeed, remRows, curColNeed, problemCount: int;
                  beforeFreq, afterFreq, rowPrefix: array[MaxDim, int]): bool =
  if afterFreq[remRows + 1] > remTeamNeed:
    return false
  var modFreq: array[MaxDim, int]
  var remLeft = remTeamNeed
  var carryDown = 0
  for val in countdown(remRows + 1, 1):
    let avail = afterFreq[val]
    var take = avail
    if take > remLeft:
      take = remLeft
    remLeft -= take
    modFreq[val] = beforeFreq[val] + (avail - take) + carryDown
    carryDown = take
  if remLeft > 0:
    return false
  modFreq[0] = beforeFreq[0] + afterFreq[0] + carryDown
  inc modFreq[curColNeed]
  var geCols = problemCount
  var colCap = 0
  for rowRank in 1..remRows:
    geCols -= modFreq[rowRank - 1]
    colCap += geCols
    if rowPrefix[rowRank] > colCap:
      return false
  return true
```

Rejects immediately when more than `remTeamNeed` right columns demand all `remRows + 1` remaining rows.
Shifts `remTeamNeed` counts down by one from the largest buckets in `afterFreq` without sorting, then runs Gale-Ryser in `O(remRows)` time.

Row-major construction with `O(1)` forced-cell shortcuts and incremental frequency updates:

```nim
      for colIdx in 0..<problemCount:
        let curColNeed = probNeed[colIdx]
        let remColsAfter = problemCount - 1 - colIdx
        dec afterFreq[curColNeed]
        var placeZero = false
        if remTeamNeed == 0:
          placeZero = true
        elif remTeamNeed > remColsAfter:
          placeZero = false
        elif curColNeed == 0:
          placeZero = true
        elif curColNeed == remRows + 1:
          placeZero = false
        else:
          placeZero = canPlaceZero(remTeamNeed, remRows, curColNeed,
                                   problemCount, beforeFreq, afterFreq, rowPrefix)
        if placeZero:
          outputBuffer.add('N')
          inc beforeFreq[curColNeed]
        else:
          outputBuffer.add('Y')
          dec remTeamNeed
          dec probNeed[colIdx]
          inc beforeFreq[curColNeed - 1]
      outputBuffer.add('\n')
```

Handles forced `N` and `Y` cells before calling `canPlaceZero`, keeping `beforeFreq` strictly below `remRows + 1`.
Appends characters to `outputBuffer` and flushes in `FlushBlockBytes` blocks.

## Complexity

This table breaks down time and space by phase for one test case of size `T x P`.

| Phase | Time | Extra space |
| --- | --- | --- |
| Initial check (`checkInitialFeasible`) | `O(T + P)` | `O(T + P)` |
| Row prefix build per row | `O(T * (T + P))` | `O(T)` |
| Cell decisions (`canPlaceZero`) | `O(T^2 * P)` | `O(T)` |
| Buffered output | `O(T * P)` | `O(FlushBlockBytes)` |
| Total per case | `O(T^2 * P)` | `O(T + P + FlushBlockBytes)` |

For `T = P = 80`, the worst-case bound is tiny, and all working arrays stay fixed at `MaxDim = 82` on the stack.
By contrast, backtracking over all `T * P` cells takes `O(2^(T * P))` time in the worst case.
