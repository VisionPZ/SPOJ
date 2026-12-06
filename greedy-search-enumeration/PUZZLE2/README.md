# PUZZLE2 — Puzzle (SPOJ)

<https://www.spoj.com/problems/PUZZLE2/>

## Problem

Decide whether a pebble grid can be changed into a target grid using row flips and column swaps. A black button flips every pebble in one row. Two white buttons exchange two whole columns.

Input begins with K blocks. Each block gives N and M, then N rows of initial colors, one blank line, and N rows of final colors. Colors are the words BLUE and RED. Print YES or NO on one line per block.

| item | bound |
|---|---|
| blocks K | not bounded explicitly |
| rows N | 1 to 100 |
| columns M | 1 to 100 |
| judge limit | 500 ms, 1536 MB |

A row flip toggles a whole row. A white-button press exchanges two whole columns.

Sample input:

```
2
3 4
BLUE RED BLUE RED
RED BLUE BLUE RED
BLUE BLUE BLUE BLUE

BLUE RED BLUE RED
RED RED BLUE BLUE
BLUE BLUE BLUE BLUE
2 2
BLUE BLUE
BLUE RED

RED RED
RED RED
```

Sample output:

```
YES
NO
```

## Idea

One flip stencil is reused for every column, like one rubber stamp pressed on a whole sheet at once. Pick a row mask, XOR it into every column, then reorder the columns. The trick is to cancel the unknown mask: subtract one column from all columns of each grid, so the mask disappears.

The program reads each grid as columns of N bits packed into two 64-bit words. It writes every initial column as its XOR with the first initial column, sorts those M keys, then tries every final column as the partner of that anchor and compares the two sorted key lists. Each block costs O(M^2 log M) key comparisons plus O(N M) reading. Trying every row mask or every column order would cost exponential or factorial time. Takeaway: one anchor per grid removes the shared mask, and sorted XOR keys decide the match.

## Why It Works

1. Write BLUE as 1 and RED as 0, so a row flip toggles every bit in one row.
2. The chosen rows form one N-bit mask, and a flip XORs the mask into every column of the grid.
3. White buttons only reorder whole columns, and flips commute with swaps.
4. A transform exists exactly when some mask and some column order turn every initial column into its final column.
5. XOR both sides with the anchor column: the mask cancels, and the multiset of anchor differences must agree.
6. Two grids match when some final anchor reproduces the sorted key list of the initial anchor.

The decision uses four values.

| term | meaning |
|---|---|
| `Column` | one column stored as two 64-bit words |
| `initialKeys` | sorted XOR differences from the initial anchor |
| `finalKeys` | sorted XOR differences from one final anchor |
| `transformable` | whether some final anchor reproduces `initialKeys` |

The table names the values used by the comparison.

For a three-row example, the initial grid is below.

| row | colors |
|---|---|
| 0 | BLUE RED BLUE |
| 1 | BLUE RED RED |
| 2 | RED BLUE RED |

Its columns are `110`, `001`, `100`, read from the top row down. The anchor is `110`, so `initialKeys` is `000`, `010`, `111` after sorting.

The final grid is below.

| row | colors |
|---|---|
| 0 | BLUE BLUE RED |
| 1 | RED BLUE RED |
| 2 | BLUE BLUE RED |

Its columns are `101`, `111`, `000`. Anchor `111` gives differences `000`, `010`, `111`, which equal `initialKeys`, so the answer is YES. The mask here flips the last row only, a mask that is neither empty nor all rows.

## Code

**Input and scanning.** The reader loads the whole input once and skips separators.

```nim
import algorithm

const flushBlockBytes = 1 shl 17
const rowBitsPerWord = 64

type
  Column = tuple[lowWord, highWord: uint64]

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

proc nextColor(data: string, pos: var int): char =
  while pos < data.len and data[pos] != 'B' and data[pos] != 'R':
    pos += 1
  let foundColor = data[pos]
  pos += 1
  return foundColor
```

The color scanner stops at the first B or R.
Blank lines are skipped as ordinary separators.
The whole stream sits in one string, so every read is a pointer step.

**Column helpers.** Each grid becomes M columns of N bits.

```nim
proc setBit(column: var Column, rowIndex: int) =
  if rowIndex < rowBitsPerWord:
    column.lowWord = column.lowWord or (1'u64 shl rowIndex)
  else:
    column.highWord = column.highWord or (1'u64 shl (rowIndex - rowBitsPerWord))

proc xorColumn(left, right: Column): Column =
  (lowWord: left.lowWord xor right.lowWord,
   highWord: left.highWord xor right.highWord)

proc compareColumns(left, right: Column): int =
  if left.highWord < right.highWord:
    return -1
  if left.highWord > right.highWord:
    return 1
  if left.lowWord < right.lowWord:
    return -1
  if left.lowWord > right.lowWord:
    return 1
  return 0

proc readGrid(data: string, pos: var int, rowCount, columnCount: int): seq[Column] =
  result = newSeq[Column](columnCount)
  for rowIndex in 0 .. rowCount - 1:
    for columnIndex in 0 .. columnCount - 1:
      if nextColor(data, pos) == 'B':
        setBit(result[columnIndex], rowIndex)
```

Two words cover the 100 rows.
`setBit` sends row 64 and above to the high word.
The comparator orders by the high word first.

**Anchor keys and the decision.** One sort per grid and one sort per candidate anchor.

```nim
proc normalizedKeys(columns: seq[Column], baseIndex: int): seq[Column] =
  result = newSeq[Column](columns.len)
  let baseColumn = columns[baseIndex]
  for columnIndex in 0 .. columns.len - 1:
    result[columnIndex] = xorColumn(columns[columnIndex], baseColumn)
  sort(result, compareColumns)

proc transformable(initial, final: seq[Column]): bool =
  let initialKeys = normalizedKeys(initial, 0)
  for baseIndex in 0 .. final.len - 1:
    let finalKeys = normalizedKeys(final, baseIndex)
    var sameKeys = true
    for keyIndex in 0 .. initialKeys.len - 1:
      if initialKeys[keyIndex] != finalKeys[keyIndex]:
        sameKeys = false
        break
    if sameKeys:
      return true
  return false
```

The initial anchor is column zero.
Every final column takes a turn as the partner anchor.
The first matching key list returns YES.

**Block loop.** Both grids are read column by column and compared.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let blockCount = nextInt(inputData, scanPos)
for blockIndex in 0 .. blockCount - 1:
  let rowCount = nextInt(inputData, scanPos)
  let columnCount = nextInt(inputData, scanPos)
  let initialColumns = readGrid(inputData, scanPos, rowCount, columnCount)
  let finalColumns = readGrid(inputData, scanPos, rowCount, columnCount)
  if transformable(initialColumns, finalColumns):
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

Each grid is read row by row into column words.
One answer line is appended per block.
The buffer flushes every 128 KiB and once at the end.

## Complexity

Each block scans its two grids once and sorts at most M key lists.

| phase | time | space |
|---|---|---|
| input read | one pass over 2 N M colors | one input string |
| initial keys | M XORs and one sort | two key lists |
| anchor search | up to M sorts of M keys | two key lists |

A key is two 64-bit words, so a comparison costs constant time.

| measure | Big O |
|---|---|
| time per block | O(N M + M^2 log M) |
| space per block | O(N M) bits |
| time total | O(K (N M + M^2 log M)) |

Trying every row mask costs O(2^N N M) and every column order costs O(M!) time. Anchor keys reduce the decision to sorted lists.
