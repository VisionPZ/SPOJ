# KOPC12G — K12-Bored of Suffixes and Prefixes (SPOJ)

<https://www.spoj.com/problems/KOPC12G/>

## Problem

Maintain an `N` by `N` grid of uppercase letters under whole-row and whole-column replacements. A count operation asks for the weighted total of one rectangle, where `A` is worth 1 through `Z` worth 26. Print one total per count operation.

Input starts with `T` cases. Each gives `N` and `q`, then `N` letter rows, then `q` operations. A replacement is `0 x y str`, where `x` selects a row or a column; a count is `1 x1 y1 x2 y2` with zero-based corners.

| item | bound |
|---|---|
| cases `T` | 1 to 10 |
| grid size `N` | 1 to 500 |
| operations `q` | 1 to 10000 |
| judge limit | 100 ms to 1 s, 1536 MB |

The sample is reproduced below.

```
1
4 3
ABCD
ABCD
ABCD
ABCD
1 0 0 3 3
0 0 2 PQRS
1 0 2 3 3
```

```
40
58
```

## Idea

Keep two ledgers: one permanent table of rectangle sums and one short list of recent row or column changes. That is like keeping a clean copy of a notebook plus a few sticky notes for edits made since the last rewrite. A count reads the clean table in constant time and then adds the contribution of each sticky note.

The program stores the current grid and a two-dimensional prefix table. A replacement writes its cells and records a prefix sum of the change along its row or column. A query combines four prefix values and then walks the short pending list. After 512 changes the grid is folded back into the clean prefix table. A full rebuild would cost `O(N^2)` per operation if done every time; here it runs only about once per 512 changes.

The takeaway: recompute the expensive table rarely and keep a small exact patch list for the rest.

## Why It Works

1. Each cell holds one weight from 1 to 26, so the current grid describes the matrix.
2. A row replacement changes exactly the cells of one row; a column replacement changes one cell in every row.
3. A clean two-dimensional prefix table answers any rectangle in four lookups.
4. A pending change stores its delta prefix along the changed line, so its contribution to any rectangle is one subtraction.
5. Adding the clean rectangle and every pending contribution gives the exact current total.
6. Rebuilding after a bounded number of changes keeps the pending list short and the clean table current.
7. A zero delta still costs a cell write but is not recorded, so it cannot pollute the patch list.

| term | meaning |
|---|---|
| `grid` | current weight of every cell |
| `basePrefix` | clean rectangle-prefix table |
| `pendingAxis` | 0 for a row change, 1 for a column change |
| `pendingIndex` | row or column that changed |
| `pendingPrefix` | delta prefix along that line |
| `rebuildThreshold` | number of changes allowed before a rebuild |

A trace of the sample follows.

| step | value |
|---|---|
| initial full rectangle | `4 * (1 + 2 + 3 + 4) = 40` |
| replace row 2 with `PQRS` | weights `16 17 18 19` |
| rows 0 through 3, columns 2 through 3 | `7 + 7 + 37 + 7 = 58` |

Both totals match the sample output.

## Code

**Input and buffer.** The scanner reads integers and letter tokens from one input string.

```nim
const flushBlockBytes = 1 shl 17
const firstLetterWeight = 64
const rebuildThreshold = 512

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let tokenStart = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[tokenStart .. pos - 1]
```

`nextToken` returns a replacement string without copying its separators.

`firstLetterWeight` converts an uppercase letter to its 1..26 weight.

**Clean table.** A row-by-row scan fills the two-dimensional prefix table.

```nim
  proc rebuildBase() =
    for row in 1 .. matrixSize:
      var rowSum = 0
      let rowBase = (row - 1) * matrixSize
      for column in 1 .. matrixSize:
        rowSum += grid[rowBase + column - 1]
        basePrefix[row * stride + column] = basePrefix[(row - 1) * stride + column] + rowSum
    pendingAxis.setLen 0
    pendingIndex.setLen 0
    pendingPrefix.setLen 0
    pendingCount = 0
```

`rowSum` accumulates the current grid row.

The table entry is the cell above plus the running row sum, which is the standard rectangle prefix.

**Replacement.** The new line is written cell by cell while its delta prefix is recorded.

```nim
    if operationKind == 0:
      let selector = nextInt(inputData, scanPos)
      let targetIndex = nextInt(inputData, scanPos)
      let replacement = nextToken(inputData, scanPos)
      let prefixOffset = pendingCount * stride
      var changed = false
      pendingPrefix.add 0
      if selector == 0:
        for column in 0 .. matrixSize - 1:
          let cellIndex = targetIndex * matrixSize + column
          let newWeight = int(replacement[column]) - firstLetterWeight
          let deltaValue = newWeight - grid[cellIndex]
          grid[cellIndex] = newWeight
          if deltaValue != 0:
            changed = true
          pendingPrefix.add pendingPrefix[prefixOffset + column] + deltaValue
      else:
        for row in 0 .. matrixSize - 1:
          let cellIndex = row * matrixSize + targetIndex
          let newWeight = int(replacement[row]) - firstLetterWeight
          let deltaValue = newWeight - grid[cellIndex]
          grid[cellIndex] = newWeight
          if deltaValue != 0:
            changed = true
          pendingPrefix.add pendingPrefix[prefixOffset + row] + deltaValue
```

`pendingPrefix[0]` is zero, so the prefix has one more entry than the line length.

A change with no nonzero delta is dropped and its prefix storage is released.

**Count.** The clean rectangle is adjusted by every pending line that crosses it.

```nim
    else:
      let topRow = nextInt(inputData, scanPos)
      let leftColumn = nextInt(inputData, scanPos)
      let bottomRow = nextInt(inputData, scanPos)
      let rightColumn = nextInt(inputData, scanPos)
      var regionTotal = basePrefix[(bottomRow + 1) * stride + rightColumn + 1] -
                        basePrefix[topRow * stride + rightColumn + 1] -
                        basePrefix[(bottomRow + 1) * stride + leftColumn] +
                        basePrefix[topRow * stride + leftColumn]
      for pending in 0 .. pendingCount - 1:
        let offset = pending * stride
        if pendingAxis[pending] == 0:
          let rowIndex = pendingIndex[pending]
          if rowIndex >= topRow and rowIndex <= bottomRow:
            regionTotal += pendingPrefix[offset + rightColumn + 1] -
                           pendingPrefix[offset + leftColumn]
        else:
          let columnIndex = pendingIndex[pending]
          if columnIndex >= leftColumn and columnIndex <= rightColumn:
            regionTotal += pendingPrefix[offset + bottomRow + 1] -
                           pendingPrefix[offset + topRow]
      appendOutput($regionTotal)
      outputBuffer.add '\n'
```

A row pending contributes only when its row lies inside the query rows.

A column pending contributes only when its column lies inside the query columns.

The rebuild is triggered when the pending count reaches `rebuildThreshold`.

## Complexity

The clean table is rebuilt only once per 512 changes.

| phase | time | space |
|---|---|---|
| grid read | `O(N^2)` | one grid and one table |
| replacement | `O(N)` cells and one prefix line | one pending line |
| count | `O(P)` pending lines plus four lookups | constant |
| rebuild | `O(N^2)` every 512 changes | no extra storage |
| output | one line per count | one block buffer |

| measure | Big O |
|---|---|
| time | `O(N^2 + qN + q * 512)` worst case per test |
| space | `O(N^2)` for the grid and prefix table |

Summing a rectangle cell by cell would cost `O(N^2)` per query, far more than the patch-list walk.
