# ACPC10G — A Knights' Tale (SPOJ)

<https://www.spoj.com/problems/ACPC10G/>

## Problem

An infinite chessboard holds `N` identical knights on distinct squares and `N` distinct target squares. Each knight moves in a standard L-shape: one square along one axis and two squares along the other. Knights may share intermediate squares, and each target square must end up with one knight.

Each test case gives `N`, then `N` knight coordinates `(x, y)`, then `N` target coordinates `(x, y)`. A line containing `0` terminates the input. Print `k. m` for each 1-indexed case `k` and minimum total move count `m`.

The statement bounds are listed below.

| Item | Bound |
|---|---|
| Knights and targets `N` | `1` to `15` per case |
| Coordinates `x`, `y` | 32-bit signed integers |
| Output format | `k. m` per test case |
| Judge limits | `1000 ms`, `50000 B` source cap |

Coordinate differences can reach `4294967295`, so distance arithmetic and totals require 64-bit signed integers.

The sample input contains one case with two knights and two targets.

| Role | Squares |
|---|---|
| Knights | `(3, 5)`, `(6, 5)` |
| Targets | `(5, 3)`, `(7, 3)` |
| Output | `1. 3` |

Knight `(3, 5)` reaches `(7, 3)` in 2 moves, and knight `(6, 5)` reaches `(5, 3)` in 1 move.

## Idea

Because knights do not block each other, their paths are independent once you assign each knight to a target. The task splits into two parts: computing the shortest knight distance between every pair, and finding a minimum-weight perfect bipartite matching.

A closed-form formula computes each distance on the infinite board in `O(1)` time. After sorting the absolute differences so `deltaX >= deltaY`, only `(1, 0)` and `(2, 2)` break the general lower bound. Every other pair achieves `max(ceil(deltaX / 2), ceil((deltaX + deltaY) / 3))`, incremented by `1` when parity mismatches `deltaX + deltaY`.

The Hungarian algorithm solves the `N x N` assignment problem in `O(N^3)` time per test case. Bitmask DP takes `O(N * 2^N)` time, which is over 140 times slower at `N = 15`. The Hungarian method also runs cleanly on repeated cases inside a single stream.

## Why It Works

1. Knights may overlap freely during movement, so the total cost of any bijection equals the sum of individual shortest knight distances.
2. Every knight move reduces `deltaX` by at most `2` and `deltaX + deltaY` by at most `3`, so `max(ceil(deltaX / 2), ceil((deltaX + deltaY) / 3))` is a lower bound.
3. Every knight move flips the parity of `deltaX + deltaY`, so the step count must share that parity.
4. For all pairs except `(1, 0)` (which needs `3` steps) and `(2, 2)` (which needs `4` steps), greedy diagonal and axial reductions reach this bound.
5. The 1-indexed Hungarian algorithm maintains dual potentials `rowPotential` and `colPotential` with non-negative slacks on all edges.
6. After `N` augmentations, every matched edge has zero slack, which proves the matching minimizes the total cost.

The key variables used in the solver appear below.

| Name | Meaning |
|---|---|
| `deltaX`, `deltaY` | Sorted absolute axis gaps in `int64` |
| `costMatrix` | Pairwise knight distances from knight `i` to target `j` |
| `rowPotential`, `colPotential` | Dual potentials keeping reduced costs non-negative |
| `matchedRow` | Knight index matched to target column `j` |
| `minSlack`, `prevCol` | Shortest augmenting path slacks and parent columns |

Subtracting coordinates in `int64` prevents 32-bit overflow across the full signed range.

The sample distance matrix illustrates the matching step.

| Knight \ Target | `(5, 3)` | `(7, 3)` |
|---|---|---|
| `(3, 5)` | `4` | `2` |
| `(6, 5)` | `1` | `1` |

The `(2, 2)` offset produces cost `4`, forcing the optimal assignment `(3, 5) -> (7, 3)` and `(6, 5) -> (5, 3)` for a sum of `3`.

## Code

The input scanner skips all ASCII whitespace and parses signed 64-bit integers.

```nim
proc nextInt(): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputData.len:
    return 0'i64
  var sign = 1'i64
  if inputData[scanPos] == '-':
    sign = -1'i64
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  sign * value
```

Handling negative signs and accumulating in `int64` covers every 32-bit coordinate including `-2147483648`.

The distance function applies the two small exceptions and the parity-adjusted lower bound.

```nim
proc knightDistance(startX, startY, targetX, targetY: int64): int64 =
  var deltaX = if startX >= targetX: startX - targetX else: targetX - startX
  var deltaY = if startY >= targetY: startY - targetY else: targetY - startY
  if deltaX < deltaY:
    swap(deltaX, deltaY)
  if deltaX == 1'i64 and deltaY == 0'i64:
    return 3'i64
  if deltaX == 2'i64 and deltaY == 2'i64:
    return 4'i64
  var steps = (deltaX + 1'i64) shr 1
  let diagSteps = (deltaX + deltaY + 2'i64) div 3'i64
  if diagSteps > steps:
    steps = diagSteps
  if ((steps xor deltaX xor deltaY) and 1'i64) != 0'i64:
    inc steps
  steps
```

Every dividend is non-negative, so `shr 1` and `div 3` compute exact ceilings without sign surprises.

The Hungarian loop augments one knight at a time and updates dual potentials along the minimum slack.

```nim
  for rowIdx in 1..knightCount:
    matchedRow[0] = rowIdx
    var curCol = 0
    for j in 0..knightCount:
      minSlack[j] = Infinity
      colUsed[j] = false
    while true:
      colUsed[curCol] = true
      let curRow = matchedRow[curCol]
      var delta = Infinity
      var nextCol = 0
      for j in 1..knightCount:
        if not colUsed[j]:
          let slack = costMatrix[curRow][j] - rowPotential[curRow] - colPotential[j]
          if slack < minSlack[j]:
            minSlack[j] = slack
            prevCol[j] = curCol
          if minSlack[j] < delta:
            delta = minSlack[j]
            nextCol = j
      for j in 0..knightCount:
        if colUsed[j]:
          rowPotential[matchedRow[j]] += delta
          colPotential[j] -= delta
        else:
          minSlack[j] -= delta
      curCol = nextCol
      if matchedRow[curCol] == 0:
        break
    while true:
      let parentCol = prevCol[curCol]
      matchedRow[curCol] = matchedRow[parentCol]
      curCol = parentCol
      if curCol == 0:
        break
```

Resetting potentials and matching arrays before each case prevents state from leaking across consecutive test cases.

## Complexity

Each phase operates on fixed-size arrays bounded by `MaxKnights = 15`.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(input bytes)` | `O(input bytes)` |
| Cost matrix build | `O(N^2)` per case | `O(N^2)` |
| Hungarian matching | `O(N^3)` per case | `O(N)` |
| Buffered output | `O(output bytes)` | `O(2^18)` |

Fixed global arrays eliminate per-case heap allocations.

The overall per-case bounds remain tiny because `N <= 15`.

| Measure | Big O |
|---|---|
| Time per case | `O(N^3)` |
| Working space | `O(N^2)` |

Evaluating `N^3 = 3375` elementary integer operations per case handles large multi-case streams well inside the judge limit.
