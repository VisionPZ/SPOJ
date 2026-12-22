# MCIRCLE — Minion Circle (SPOJ)

https://www.spoj.com/problems/MCIRCLE/

## Problem

An `N x M` grid contains cells marked `B` (mutated minion) or `W` (normal minion). A `W` cell is safe if it sits on the grid border or touches another safe `W` cell orthogonally (up, down, left, or right). Determine whether turning one full row and one full column into `W` cells makes every `W` cell safe.

Input starts with `T`, the number of test cases. Each case gives integers `N` and `M`, followed by `N` rows of `M` characters (`B` or `W`). Print `YES` if a valid row-and-column pair exists, or `NO` otherwise.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10` |
| Grid dimensions `N, M` | `1 <= N, M <= 1000` |
| Cell characters | `B` or `W` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every cell on a grid with `N <= 2` or `M <= 2` already touches the border.

Sample input:

```text
1
3 3
BBB
BWB
BBB
```

Sample output:

```text
YES
```

## Idea

Checking every row-and-column pair repeats the same flood fill across the grid, like redrawing an entire map for each road you test. Instead, flood from the border once to erase every already-safe `W` cell, leaving only trapped `W` components (connected groups of `W` cells cut off from the border). Turning row `r` and column `c` into `W` forms a safe cross. It frees a trapped component when `r` lies in or beside its row span. The same holds for `c` and its column span.

Each trapped component collapses to one expanded row interval and one expanded column interval. A single prefix-and-suffix pass over rows tests every choice of `r` in `O(N)` time, avoiding an `O(N^2 * M^2)` brute-force search.

## Why It Works

1. Any cell on row `r` reaches the left and right borders along row `r`. Any cell on column `c` reaches the top and bottom borders along column `c`.
2. Every previously safe `W` cell stays safe when `B` cells flip to `W`.
3. Every cell outside a trapped component `K` that shares an edge with `K` starts as `B`. A new path from `K` to the border must step from some `(u, v)` in `K` onto a flipped cell in row `r` or column `c`.
4. That step exists if and only if `|u - r| <= 1` or `|v - c| <= 1` for some cell `(u, v)` in `K`.
5. Because `K` is 4-connected, each step changes row or column by at most `1`. So `K` contains at least one cell in every row from `minRow` to `maxRow` and every column from `minCol` to `maxCol`.
6. So row `r` frees `K` if and only if `minRow - 1 <= r <= maxRow + 1`. Column `c` frees `K` if and only if `minCol - 1 <= c <= maxCol + 1`.
7. For a fixed row `r`, every trapped component with `maxRow + 1 < r` or `minRow - 1 > r` remains uncovered by `r`. A valid column `c` exists if and only if the intersection of `[minCol - 1, maxCol + 1]` across all uncovered components is non-empty.

This table lists every term used in the interval check.

| Term | Meaning |
| --- | --- |
| `coverRowLo` | `minRow - 1`, the first row that frees the component |
| `coverRowHi` | `maxRow + 1`, the last row that frees the component |
| `coverColLo` | `minCol - 1`, the first column that frees the component |
| `coverColHi` | `maxCol + 1`, the last column that frees the component |
| `prefMaxColLo[r]`, `prefMinColHi[r]` | Tightest column interval required by components with `coverRowHi < r` |
| `curSuffLo`, `curSuffHi` | Tightest column interval required by components with `coverRowLo > r` |

The prefix and suffix bounds combine into `[max(prefMaxColLo[r], curSuffLo), min(prefMinColHi[r], curSuffHi)]` for each row `r`.

Worked trace on a `7 x 7` grid (`1`-indexed rows and columns):

```text
Grid (7x7):
  r=1: BBBBBBB
  r=2: BWBBWBB
  r=3: BBBBBBB
  r=4: BBBBBBB
  r=5: BWBBBBB
  r=6: BBBBBBB
  r=7: BBBBBBB
Trapped components (1-indexed bbox -> expanded row/col cover):
  K1: rows [2, 2], cols [2, 2] -> row [1, 3], col [1, 3]
  K2: rows [2, 2], cols [5, 5] -> row [1, 3], col [4, 6]
  K3: rows [5, 5], cols [2, 2] -> row [4, 6], col [1, 3]
  r=1: uncovered=['K3'], need col in [1, 3] -> OK
  r=2: uncovered=['K3'], need col in [1, 3] -> OK
  r=3: uncovered=['K3'], need col in [1, 3] -> OK
  r=4: uncovered=['K1', 'K2'], need col in [4, 3] -> empty
  r=5: uncovered=['K1', 'K2'], need col in [4, 3] -> empty
  r=6: uncovered=['K1', 'K2'], need col in [4, 3] -> empty
  r=7: uncovered=['K1', 'K2', 'K3'], need col in [4, 3] -> empty
Answer: YES
```

Row `2` frees `K1` and `K2`, and column `2` frees `K3`. Adding a fourth cell `K4` at `(5, 5)` or `(6, 5)` makes every row return an empty column interval, giving `NO`.

## Code

Pragmas and padded static arrays drop runtime checks and keep neighbor offsets inside bounds.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxGridSize = 1000
  rowStride = 1024
  rowShift = 10
  colMask = 1023
  maxPaddedCells = (maxGridSize + 2) * rowStride
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 16
  firstDigitCode = 48
```

A power-of-two `rowStride = 1024` packs `(row, col)` into one integer index with shifts and masks instead of division. The 1-cell zero border around `[1 .. rowCount] x [1 .. colCount]` removes all four bounds checks inside the search loop. Cost: `O(maxGridSize * rowStride)` static memory.

The buffered reader fills `inputBuf` in 256 KiB chunks and parses integers without allocating strings.

```nim
proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Skipping bytes `<= ' '` ignores spaces, tabs, carriage returns, and blank lines. Because constraints keep `T`, `N`, and `M` positive, no sign branch is needed. Cost: `O(1)` per digit.

The grid loader zeros the padding frame and maps `W` to `1` and all other characters to `0`.

```nim
proc readGrid(rowCount: int, colCount: int) =
  let bottomBase = (rowCount + 1) shl rowShift
  for colIdx in 0 .. colCount + 1:
    cellState[colIdx] = 0'u8
    cellState[bottomBase + colIdx] = 0'u8
  var ch = '\0'
  for rowIdx in 1 .. rowCount:
    let rowBase = rowIdx shl rowShift
    cellState[rowBase] = 0'u8
    cellState[rowBase + colCount + 1] = 0'u8
    for colIdx in 1 .. colCount:
      while true:
        if not nextByte(ch):
          ch = 'B'
          break
        if ch > ' ':
          break
      if ch == 'W':
        cellState[rowBase + colIdx] = 1'u8
      else:
        cellState[rowBase + colIdx] = 0'u8
```

Clearing the frame rows and side walls on every case prevents state from leaking across test cases. Cost: `O(N * M)`.

The border flood-fill erases every `W` cell connected to any of the four rectangle edges using an iterative queue (`bfsQueue`).

```nim
  while headIdx < tailIdx:
    let currCell = int(bfsQueue[headIdx])
    inc headIdx
    enqueueIfWhite(currCell - 1, tailIdx)
    enqueueIfWhite(currCell + 1, tailIdx)
    enqueueIfWhite(currCell - rowStride, tailIdx)
    enqueueIfWhite(currCell + rowStride, tailIdx)
```

Using a flat queue avoids recursion and handles a `1000 x 1000` spiral without stack overflow. Cost: `O(N * M)` across the whole case.

The interior scan runs one BFS per remaining `W` component, computes its bounding box, and folds its expanded column interval into the row endpoint arrays.

```nim
        while headIdx < tailIdx:
          let currCell = int(bfsQueue[headIdx])
          inc headIdx
          let currRow = currCell shr rowShift
          let currCol = currCell and colMask
          if currRow < minRow: minRow = currRow
          if currRow > maxRow: maxRow = currRow
          if currCol < minCol: minCol = currCol
          if currCol > maxCol: maxCol = currCol
          enqueueIfWhite(currCell - 1, tailIdx)
          enqueueIfWhite(currCell + 1, tailIdx)
          enqueueIfWhite(currCell - rowStride, tailIdx)
          enqueueIfWhite(currCell + rowStride, tailIdx)
        let coverRowLo = minRow - 1
        let coverRowHi = maxRow + 1
        let coverColLo = int32(minCol - 1)
        let coverColHi = int32(maxCol + 1)
        if coverColLo > endMaxColLo[coverRowHi]:
          endMaxColLo[coverRowHi] = coverColLo
        if coverColHi < endMinColHi[coverRowHi]:
          endMinColHi[coverRowHi] = coverColHi
        if coverColLo > startMaxColLo[coverRowLo]:
          startMaxColLo[coverRowLo] = coverColLo
        if coverColHi < startMinColHi[coverRowLo]:
          startMinColHi[coverRowLo] = coverColHi
```

Because each trapped cell sits strictly inside `2 .. rowCount - 1` and `2 .. colCount - 1`, all four expanded coordinates stay inside `1 .. rowCount` and `1 .. colCount`. Storing only the tightest constraint at each `coverRowLo` and `coverRowHi` avoids keeping a list of components. Cost: `O(N * M)` total.

Two linear sweeps over rows check whether any row leaves a valid column interval for all uncovered components.

```nim
  var curPrefLo = 1'i32
  var curPrefHi = int32(colCount)
  for rowIdx in 1 .. rowCount:
    prefMaxColLo[rowIdx] = curPrefLo
    prefMinColHi[rowIdx] = curPrefHi
    if endMaxColLo[rowIdx] > curPrefLo:
      curPrefLo = endMaxColLo[rowIdx]
    if endMinColHi[rowIdx] < curPrefHi:
      curPrefHi = endMinColHi[rowIdx]

  var curSuffLo = 1'i32
  var curSuffHi = int32(colCount)
  for rowIdx in countdown(rowCount, 1):
    var needLo = prefMaxColLo[rowIdx]
    if curSuffLo > needLo:
      needLo = curSuffLo
    var needHi = prefMinColHi[rowIdx]
    if curSuffHi < needHi:
      needHi = curSuffHi
    if needLo <= needHi:
      return true
    if startMaxColLo[rowIdx] > curSuffLo:
      curSuffLo = startMaxColLo[rowIdx]
    if startMinColHi[rowIdx] < curSuffHi:
      curSuffHi = startMinColHi[rowIdx]
```

Recording `prefMaxColLo[rowIdx]` and `prefMinColHi[rowIdx]` before applying `rowIdx` ensures only components with `coverRowHi < rowIdx` contribute. Likewise, testing before applying `startMaxColLo[rowIdx]` ensures only components with `coverRowLo > rowIdx` contribute. Cost: `O(N)`.

The output writer buffers `YES` and `NO` lines inside a 256 KiB array and flushes once at exit.

```nim
proc writeAnswer(possible: bool) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if possible:
    outputBuf[outputPos] = 'Y'
    outputBuf[outputPos + 1] = 'E'
    outputBuf[outputPos + 2] = 'S'
    outputBuf[outputPos + 3] = '\n'
    outputPos += 4
  else:
    outputBuf[outputPos] = 'N'
    outputBuf[outputPos + 1] = 'O'
    outputBuf[outputPos + 2] = '\n'
    outputPos += 3
```

Guarding with `flushMargin` keeps every write inside `outputBuf` without per-line syscalls. Cost: `O(1)` per test case.

## Complexity

Each cell enters the BFS queue at most once across both flood-fill phases, so total time scales linearly with grid area.

| Phase | Time | Space |
| --- | --- | --- |
| Read grid | `O(N * M)` | `O(N * M)` |
| Border flood-fill | `O(N * M)` | `O(N * M)` |
| Trapped component scan | `O(N * M)` | `O(N)` |
| Row prefix and suffix check | `O(N)` | `O(N)` |
| Total per test case | `O(N * M)` | `O(N * M)` |
| Total across `T` cases | `O(T * N * M)` | `O(N * M)` |

Reusing static arrays keeps memory fixed at roughly 5.5 MiB regardless of `T`. Testing every row-and-column pair with a separate flood fill takes `O(T * N^2 * M^2)` time. That approach fails on `1000 x 1000` grids.
