# NWERC10G — Selling Land (SPOJ)

https://www.spoj.com/problems/NWERC10G/

## Problem

You receive a grid of grass (`.`) and swamp (`#`) squares.
Every grass square can serve as the south-east corner of at most one sold rectangle.
Rectangles can overlap, contain only grass, and earn a price proportional to their perimeter.
Print how many rectangles of each perimeter maximize total profit for each test case.

The first line holds the test case count `T`.
Each test case gives dimensions `n` and `m`, followed by `n` rows of `m` characters.
For each perimeter that appears at least once, print `<count> x <perimeter>` in increasing perimeter order.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 100` |
| Grid dimensions `n, m` | `1 <= n, m <= 1000` |
| Cell characters | `.` (grass) or `#` (swamp) |
| Time limit | `4.289 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

An all-swamp grid produces zero output lines for that test case.

Sample input:

```text
1
6 5
..#.#
.#...
#..##
...#.
#....
#..#.
```

Sample output:

```text
6 x 4
5 x 6
5 x 8
3 x 10
1 x 12
```

## Idea

Each grass cell independently picks the grass rectangle with the largest perimeter ending at that cell.
Count consecutive grass cells going straight up from each column to form a histogram for the current row.
Sweep left to right across the row with a monotonic stack (a stack kept strictly ordered) to track the best left edge.

For a rectangle of height `h` spanning columns `left..col`, the semi-perimeter equals `(h - left) + col + 1`.
The term `col + 1` stays constant at column `col`, so the best rectangle maximizes `h - left`.
A brute-force scan checks every top-left corner per cell and costs `O(n^2 * m^2)` time, which exceeds the judge limit.

## Why It Works

1. Any rectangle ending at `(row, col)` has height at most `min(heights[left..col])` and width `col - left + 1`.
2. Within a maximal run of columns sharing minimum height `h`, the leftmost index `left` maximizes `h - left`.
3. When `curHeight` arrives at `col`, popping every entry with `height >= curHeight` merges those columns into `startCol`.
4. If the stack still holds an entry with `prevDiff >= curHeight - startCol`, that earlier entry dominates `(curHeight, startCol)`.
5. Dropping a dominated entry preserves optimality because any later height capped by `curHeight` starts no earlier than `startCol` and earns strictly less than `prevDiff`.
6. When a later height drops below `prevHeight`, the stack pops the earlier entry and inherits an even smaller left column.
7. Therefore, the top entry always stores the maximum `h - left` across all valid widths ending at `col`.
8. Doubling `bestSemi` yields the exact perimeter, and indexing `semiCounts[bestSemi]` directly counts every perimeter in `O(1)` time.

This table maps each stack array and counter to its role.

| Variable | Value stored | Role |
| :--- | :--- | :--- |
| `columnHeights[colIdx]` | Consecutive `.` cells ending at current row | Current histogram bar height |
| `stackHeights[k]` | Bar height `h` | Strictly increasing heights on the stack |
| `stackCols[k]` | Leftmost column `startCol` | Earliest valid column for height `h` |
| `stackDiffs[k]` | `h - startCol` | Strictly increasing score; top gives best |
| `semiCounts[semi]` | Frequency of optimal semi-perimeter `semi` | Output counts in sorted order |

All arrays use fixed static sizes, so each test case resets only `colCount` heights and `rowCount + colCount` counters.

Worked trace for Row 5 (`#....`) of the sample grid, where `columnHeights` after updating each cell is `[0, 3, 4, 1, 2]`:

- At column `0` (`#`): reset `columnHeights[0] = 0` and clear `stackSize = 0`.
- At column `1` (`.`): `curHeight = 3`, `startCol = 1`, `curDiff = 2`. Push `(3, 1, 2)`. Best semi-perimeter is `2 + 1 + 1 = 4` (perimeter `8`).
- At column `2` (`.`): `curHeight = 4`, `startCol = 2`, `curDiff = 2`. Since `2 <= 2`, skip the push. Best semi-perimeter is `2 + 2 + 1 = 5` (perimeter `10`).
- At column `3` (`.`): `curHeight = 1`, pop `(3, 1, 2)` and inherit `startCol = 1`, `curDiff = 0`. Push `(1, 1, 0)`. Best semi-perimeter is `0 + 3 + 1 = 4` (perimeter `8`).
- At column `4` (`.`): `curHeight = 2`, `startCol = 4`, `curDiff = -2`. Since `-2 <= 0`, skip the push. Best semi-perimeter is `0 + 4 + 1 = 5` (perimeter `10`).

Across all six rows, the 20 grass cells yield `6 x 4`, `5 x 6`, `5 x 8`, `3 x 10`, and `1 x 12`.

## Code

Read raw bytes in 1 MiB blocks so large grids avoid per-line string allocation.

```nim
proc nextByte(): int =
  if inputPos >= inputLen:
    inputLen = readBuffer(stdin, addr inputBuffer[0], inputBlockBytes)
    inputPos = 0
    if inputLen <= 0:
      return -1
  result = ord(inputBuffer[inputPos])
  inc(inputPos)

proc nextInt(): int =
  var ch = nextByte()
  while ch >= 0 and ch <= asciiSpace:
    ch = nextByte()
  if ch < 0:
    return 0
  var parsed = 0
  while ch >= asciiZero and ch <= asciiNine:
    parsed = parsed * 10 + (ch - asciiZero)
    ch = nextByte()
  if ch >= 0 and inputPos > 0:
    dec(inputPos)
  result = parsed
```

`nextInt` steps back one byte on the delimiter so it never consumes a following grid cell.

Update column heights and maintain the strictly increasing monotonic stack for each row.

```nim
  for rowIdx in 0..<rowCount:
    var stackSize = 0
    for colIdx in 0..<colCount:
      let cell = nextGridCell()
      if cell == asciiHash:
        columnHeights[colIdx] = 0'i32
        stackSize = 0
      else:
        let curHeight = columnHeights[colIdx] + 1'i32
        columnHeights[colIdx] = curHeight
        var startCol = int32(colIdx)
        while stackSize > 0 and curHeight <= stackHeights[stackSize - 1]:
          dec(stackSize)
          startCol = stackCols[stackSize]
        let curDiff = curHeight - startCol
        if stackSize == 0 or curDiff > stackDiffs[stackSize - 1]:
          stackHeights[stackSize] = curHeight
          stackCols[stackSize] = startCol
          stackDiffs[stackSize] = curDiff
          inc(stackSize)
        let bestSemi = int(stackDiffs[stackSize - 1]) + colIdx + 1
        inc(semiCounts[bestSemi])
```

Each cell gets pushed at most once and popped at most once, keeping every row strictly `O(m)`.

Format positive perimeter counts into a 256 KiB output buffer and flush full blocks.

```nim
  for semi in 2..maxSemi:
    let count = semiCounts[semi]
    if count > 0'i32:
      appendInt(outputBuffer, count)
      outputBuffer.add(' ')
      outputBuffer.add('x')
      outputBuffer.add(' ')
      appendInt(outputBuffer, int32(semi * 2))
      outputBuffer.add('\n')
      flushIfNeeded(outputBuffer)
```

`main` calls `stdout.write(outputBuffer)` once more after the final case so no trailing lines stay buffered.

## Complexity

This table summarizes time and space cost for each phase and the complete program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input block reading and scanning | `O(T * n * m)` | `O(1)` (`1 MiB` buffer) |
| Histogram and stack pass per case | `O(n * m)` | `O(m)` |
| Counting and buffered output per case | `O(n + m)` | `O(n + m)` (`256 KiB` buffer) |
| Total (`T <= 100`, `n, m <= 1000`) | `O(T * n * m)` | `O(n + m)` |
