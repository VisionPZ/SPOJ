# LEAKCONT — Leaky containers (SPOJ)

Problem URL: https://www.spoj.com/problems/LEAKCONT/

## Problem

A rectangular room stores leaky acid containers on a grid of `R` rows and `C` columns. Each container sits in one cell and leaks across its row or column. Rotating existing containers is free. You also place `M` new containers inside corroded cells.

Find the minimum number of corroded cells after rotating existing containers and placing all `M` new containers.

- Input starts with `T`, the number of test cases.
- Each case gives `R`, `C`, `N`, and `M`.
- Next come `N` triples `(r, c, d)` with 1-based row `r`, column `c`, and direction `d` (`1` = column, `0` = row).
- Output prints one integer per line: the smallest corroded cell count for each test case.

The table below summarizes the problem bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10` |
| Grid size `R, C` | `1 <= R, C <= 100` |
| Existing containers `N` | `1 <= N <= 20` |
| New containers `M` | `1 <= M <= 20`, `M + N <= R * C` |
| Judge time / source | `1000 ms` / `50000 B` |

Because `N` and `M` stay small, the solver can inspect connected components of the container graph directly.

Sample input:

```text
2
4 6 4 4
1 2 0
2 4 0
3 2 1
3 5 1
50 50 5 10
1 35 1
17 44 0
17 46 1
42 35 1
42 46 0
```

Sample output:

```text
12
148
```

## Idea

Think of choosing corroded lines like rolling paint down full rows and full columns until every existing container lies under paint. Rotating an existing container is free, so its initial direction `d` does not affect the answer.

Model the `N` containers as edges in a bipartite graph between used rows and columns. Split the graph into connected components. For each component, enumerate subsets of its smaller side (at most `10` vertices, so `2^10 = 1024` subsets). Merge the reachable `(rows, cols)` counts with dynamic programming (tracking the fewest unpainted lines).

Trying all `2^40` choices of rows and columns directly is infeasible, whereas splitting by component keeps every subset loop at most `1024` steps.

## Why It Works

1. The corroded cells form `a` full rows and `b` full columns. Their union has area `a * C + b * R - a * b`.
2. Every existing container `(r, c)` sits in a chosen row or column. The chosen lines form a vertex cover (touching every edge).
3. Inside a connected component, any edge leaving the cover forces its covered endpoint to paint that line.
4. A component leaves `1` unpainted line only when the cover takes every vertex of a tree. Otherwise it leaves `0`.
5. Fixing a subset of the smaller side forces every larger-side vertex with an outside neighbor into the cover. Other larger-side vertices are optional.
6. The painted union must fit all `N + M` containers. At most `M` unpainted lines may wait for new containers.
7. Adding empty lines adds `1` unpainted line each. For fixed `totalRows < R`, integer division gives the smallest sufficient `extraCols`.
8. Painting the full grid `R * C` works when `R - usedRows <= M` or `C - usedCols <= M`.

The table below lists each formula used by the solver.

| Quantity | Formula |
| :--- | :--- |
| Corroded area | `totalRows * gridCols + totalCols * (gridRows - totalRows)` |
| Smaller side bound | `min(compRowCount, compColCount) <= (compEdgeCount + 1) div 2 <= 10` |
| Unpainted trees in a component | `1` if `isTree` and full component chosen, else `0` |
| Minimum extra columns | `max(0, ceil((totalContainers - rowArea) / (gridRows - totalRows)) - colIdx)` |

These four formulas turn a geometric placement problem into a small exact table merge.

Worked example for sample case 1 (`R = 4, C = 6, N = 4, M = 4`):

- Existing containers sit at `(1, 2)`, `(2, 4)`, `(3, 2)`, and `(3, 5)`, giving `N + M = 8` total containers.
- Component 1 contains rows `{1, 3}`, columns `{2, 5}`, and `3` edges (a tree of `4` vertices).
- Component 2 contains row `{2}`, column `{4}`, and `1` edge (a tree of `2` vertices).

The table below compares valid line covers that meet the capacity bound `area >= 8`.

| Chosen rows | Chosen columns | `a` | `b` | Area |
| :--- | :--- | :--- | :--- | :--- |
| `[]` | `[2, 4, 5]` | `0` | `3` | `12` |
| `[3]` | `[2, 4]` | `1` | `2` | `12` |
| `[1, 3]` | `[4]` | `2` | `1` | `14` |
| `[2, 3]` | `[2]` | `2` | `1` | `14` |
| `[1, 2, 3]` | `[]` | `3` | `0` | `18` |

The minimum corroded area across all valid covers is `12`, matching the sample output.

## Code

The scanner parses non-negative integers directly from one pre-read buffer.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < dataLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  return parsedValue
```

It skips whitespace, blank lines, and tabs in one linear pass and stops at the next non-digit.

The subset loop inspects every subset of the component's smaller side (`smallSide <= 10`).

```nim
    let subsetLimit = 1 shl smallSide
    for chosenMask in 0 ..< subsetLimit:
      let chosenSmall = popCountTable[chosenMask]
      var forcedLarge = 0
      for i in 0 ..< largeSide:
        if (largeMask[i] and (not chosenMask)) != 0:
          inc forcedLarge
      if forcedLarge < minLargeForSmall[chosenSmall]:
        minLargeForSmall[chosenSmall] = forcedLarge
```

The check `largeMask[i] and (not chosenMask)` detects any unchosen neighbor on the smaller side. That neighbor forces vertex `i` into the cover.

The merge step records the minimum unpainted-line count for every reachable `(rowIdx, colIdx)` pair.

```nim
    for rowIdx in 0 .. curMaxRows:
      for colIdx in 0 .. curMaxCols:
        let curValue = minUncovered[rowIdx][colIdx]
        if curValue >= infinityCost:
          continue
        for i in 0 ..< optCount:
          let targetRow = rowIdx + optAddRows[i]
          let targetCol = colIdx + optAddCols[i]
          let candidate = curValue + optAddTrees[i]
          if candidate < nextUncovered[targetRow][targetCol]:
            nextUncovered[targetRow][targetCol] = candidate
```

Because `rowIdx` and `colIdx` are bounded by `usedRows <= 20` and `usedCols <= 20`, each component updates at most `441` table cells.

The final loop adds empty rows and computes the smallest sufficient number of empty columns directly.

```nim
      for extraRows in 0 .. maxExtraRows:
        let totalRows = rowIdx + extraRows
        if totalRows >= gridRows:
          break
        let maxExtraCols = if emptyCols < spareNew - extraRows: emptyCols else: spareNew - extraRows
        let rowArea = totalRows * gridCols
        let colStep = gridRows - totalRows
        var extraCols = 0
        if rowArea < totalContainers:
          let neededCols = (totalContainers - rowArea + colStep - 1) div colStep
          extraCols = neededCols - colIdx
          if extraCols < 0:
            extraCols = 0
        if extraCols <= maxExtraCols:
          let totalCols = colIdx + extraCols
          if totalCols < gridCols:
            let corrodedArea = rowArea + totalCols * colStep
            if corrodedArea < bestCorroded:
              bestCorroded = corrodedArea
```

Rounding up `(totalContainers - rowArea) / colStep` skips an inner loop over `extraCols`. The bound `extraCols <= spareNew - extraRows` ensures new containers paint all unpainted lines.

## Complexity

Every phase runs inside tight fixed bounds, giving fast worst-case behavior per test case.

The table below lists the time and space cost for each phase with `N <= 20`, `M <= 20`, and `R, C <= 100`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Component decomposition | `O(N)` | `O(R + C + N)` |
| Subset scan per component | `O(2^(min(r_i, c_i)) * max(r_i, c_i))` | `O(2^(N div 2))` table |
| Component DP merge | `O(N^2 * sum(r_i * c_i))` | `O(N^2)` |
| Empty-line area search | `O(N^2 * M)` | `O(1)` |
| Total per test case | `O(N * 2^(N / 2) + N^2 * (N + M))` | `O(R + C + N^2 + 2^(N / 2))` |

Fixed arrays hold all tables, and `2^(N / 2) <= 1024` keeps runtime tiny. Naive enumeration over all subsets takes `O(2^(2 * N))` time.
