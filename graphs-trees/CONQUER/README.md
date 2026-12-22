# CONQUER — TWO KINGS (SPOJ)

https://www.spoj.com/problems/CONQUER/

## Problem

Each test case gives a 3D grid of cells owned by King 1 (`X`) or King 2 (`O`).
Two cells connect if they share a face, an edge, or a corner (26-neighbor connectivity).
On each turn, a king picks one enemy cell and conquers its whole connected enemy region.

King 1 moves first, and both kings play perfectly.
Print `X` if King 1 wins, else `O`.

Input starts with `t`, the number of test cases.
Each case gives `a`, `b`, `c`, then `a` layers of `b` rows with `c` characters each.
Blank lines may separate layers, and output prints `X` or `O` per case.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `t` | `1 <= t <= 50` |
| Dimensions `a, b, c` | `1 <= a, b, c <= 50` |
| Cell values | `X` (King 1) or `O` (King 2) |
| Time limit | `3000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Every input stays within these bounds.

Sample input:

```
3
2 3 5
OXOOO
OOXXX
XXXXO

XOXOO
XOOXO
OXXOX
1 1 6
OXOXXO
1 1 3
OOO
```

Sample output:

```
X
O
O
```

## Idea

Count the connected regions of `X` and the connected regions of `O`; King 1 wins whenever `X` has at least as many regions as `O`.
Like islands linked by bridges, flipping one enemy island absorbs the enemy piece and merges every friendly island touching it.

Use iterative breadth-first search (BFS) on a padded flat array to count each color's 26-connected components.
Zero-valued border cells remove all boundary checks inside the neighbor loop.
Each cell enters the queue once, beating full game-tree search which blows up exponentially with the number of regions.

## Why It Works

1. Contract each connected `X` region and each connected `O` region into one node of a bipartite graph.
2. Connect an `X` node to an `O` node whenever their regions contain 26-adjacent cells.
3. In a solid 3D box under 26-connectivity, this component graph is always a tree.
4. Let `xCount` be the number of `X` nodes and `oCount` be the number of `O` nodes.
5. On a move, `X` deletes one `O` node of degree `d` and merges its `d` adjacent `X` nodes into one.
6. That move changes `(xCount, oCount)` to `(xCount - d + 1, oCount - 1)`.
7. If `oCount = 0`, `X` already won; if `xCount = 0`, `O` already won.
8. If `oCount = 1` and `xCount >= 1`, `X` deletes the last `O` node and wins on the next move.
9. In any tree with `xCount = oCount >= 2`, the edge sum is `2 * oCount - 1`, so some `O` leaf has degree `1`.
10. Attacking that `O` leaf leaves `(xCount, oCount - 1)`, forcing `O` to move with fewer regions than `X`.
11. If `xCount > oCount >= 2`, the minimum `O` degree `d` satisfies `d - 1 <= floor((xCount - 1) / oCount) <= xCount - oCount`.
12. Attacking that minimum-degree `O` node keeps `xCount' > oCount'`, so `O` never catches up.
13. If `oCount > xCount`, every move by `X` shrinks `oCount` by `1` and shrinks `xCount` by at least `0`, leaving `oCount' >= xCount'`.
14. By induction, `O` then wins from that position when playing first.

The table below defines each term in the program.

| Term | Meaning |
| --- | --- |
| `layerCount`, `rowCount`, `colCount` | Grid dimensions `a`, `b`, `c` for the current case |
| `rowStride`, `layerStride` | Padded row and layer steps using size plus two border cells |
| `cellState` | Flat `uint8` grid storing `0` (border or visited), `1` (`O`), or `2` (`X`) |
| `queueBuffer` | Flat `int32` array holding pending cell indices for iterative BFS |
| `neighborOffsets` | The 26 index deltas for all face, edge, and corner neighbors |
| `componentCounts` | Region totals indexed by `1` for `O` and `2` for `X` |

Every border cell stays `0`, so neighbors outside the grid never match color `1` or `2`.

The script-generated trace below summarizes all three sample cases.

| Case | Dimensions | `X` regions | `O` regions | Rule check | Winner |
| --- | --- | --- | --- | --- | --- |
| 1 | `2 x 3 x 5` | 1 | 1 | `1 >= 1` | `X` |
| 2 | `1 x 1 x 6` | 2 | 3 | `2 < 3` | `O` |
| 3 | `1 x 1 x 3` | 0 | 1 | `0 < 1` | `O` |

In Case 1, all 15 `O` cells link through edge and corner neighbors into one region.
In Case 2, the regions form the 5-node path `O - X - O - X - O`, giving `O` one extra node.
In Case 3, `X` owns zero regions, so `O` wins immediately.

## Code

Header, constants, and flat static buffers:

```nim
{.push checks: off.}
{.passC: "-O3".}
const
  maxSide = 52
  maxCells = maxSide * maxSide * maxSide
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18

var
  inputData = ""
  lineBuffer = ""
  outputBuffer = ""
  scanPos = 0
  cellState: array[maxCells, uint8]
  queueBuffer: array[maxCells, int32]
  neighborOffsets: array[26, int32]
```

Setting `maxSide = 52` reserves one sentinel border on each side of the `50 x 50 x 50` cube.
The static arrays allocate `maxCells = 140608` entries once outside the test loop.

Input scanner procs for integers and grid cells:

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  parsedValue

proc nextCell(): uint8 =
  while scanPos < inputData.len:
    let currentChar = inputData[scanPos]
    inc scanPos
    if currentChar == 'X':
      return 2'u8
    if currentChar == 'O':
      return 1'u8
  0'u8
```

`nextInt` parses non-negative integers in place with zero allocations.
`nextCell` skips blank lines, spaces, tabs, and line endings while returning `2` for `X` and `1` for `O`.

Bulk input read:

```nim
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

Reading all lines into `inputData` removes per-token stream overhead.
Appending `' '` separates adjacent lines so numbers never merge across line breaks.

Grid padding, 26-neighbor offset table, and input load:

```nim
  let rowStride = colCount + 2
  let layerStride = (rowCount + 2) * rowStride
  let totalSlots = (layerCount + 2) * layerStride
  for slotIndex in 0 ..< totalSlots:
    cellState[slotIndex] = 0'u8

  var offsetPos = 0
  for layerDelta in -1 .. 1:
    for rowDelta in -1 .. 1:
      for colDelta in -1 .. 1:
        if layerDelta != 0 or rowDelta != 0 or colDelta != 0:
          neighborOffsets[offsetPos] = int32(layerDelta * layerStride + rowDelta * rowStride + colDelta)
          inc offsetPos

  for layerIndex in 1 .. layerCount:
    let layerBase = layerIndex * layerStride
    for rowIndex in 1 .. rowCount:
      var cellIndex = layerBase + rowIndex * rowStride + 1
      for colIndex in 1 .. colCount:
        cellState[cellIndex] = nextCell()
        inc cellIndex
```

Looping over `0 ..< totalSlots` clears both the interior cells and all six sentinel faces before loading the case.
The triple loop over `-1 .. 1` builds all `26` relative offsets once per test case.

Iterative BFS component count and buffered output:

```nim
  var componentCounts: array[3, int]
  for layerIndex in 1 .. layerCount:
    let layerBase = layerIndex * layerStride
    for rowIndex in 1 .. rowCount:
      var cellIndex = int32(layerBase + rowIndex * rowStride + 1)
      for colIndex in 1 .. colCount:
        let cellColor = cellState[cellIndex]
        if cellColor != 0'u8:
          inc componentCounts[cellColor]
          cellState[cellIndex] = 0'u8
          var headIndex = 0
          var tailIndex = 1
          queueBuffer[0] = cellIndex
          while headIndex < tailIndex:
            let activeIndex = queueBuffer[headIndex]
            inc headIndex
            for offsetIndex in 0 .. 25:
              let neighborIndex = activeIndex + neighborOffsets[offsetIndex]
              if cellState[neighborIndex] == cellColor:
                cellState[neighborIndex] = 0'u8
                queueBuffer[tailIndex] = neighborIndex
                inc tailIndex
        inc cellIndex

  if componentCounts[2] >= componentCounts[1]:
    outputBuffer.add 'X'
  else:
    outputBuffer.add 'O'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

Clearing `cellState[neighborIndex]` to `0` at enqueue time marks it visited and stops duplicate pushes.
The loop scans `0 .. 25` without bounds checks because sentinel zeros block exiting the grid.

The program writes `outputBuffer` once at the end, flushing early only past `flushBlockBytes`.

## Complexity

Let `N` be `a * b * c` for one case.
Let `T` be the sum of `N` across all `t` cases.

The table below gives time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read input into `inputData` | `O(T)` | `O(T)` |
| Zero padded grid and build offsets | `O((a + 2)(b + 2)(c + 2))` per case | `O(maxCells)` |
| Load cells with `nextCell` | `O(N)` per case | `O(maxCells)` |
| Iterative 26-neighbor BFS | `O(26 * N)` per case | `O(maxCells)` |
| Total across all cases | `O(T)` | `O(T + maxCells)` |

Each cell enters `queueBuffer` at most once and checks 26 neighbors.
Big-O time is `O(t * a * b * c)`.
Big-O space is `O(t * a * b * c)` for input plus `O(a * b * c)` for the grid.

A naive game-tree search explores exponential move sequences and times out on small cubes.
Counting both colors' connected regions reduces the war to one linear sweep per case.
