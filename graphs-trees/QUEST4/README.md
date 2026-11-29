# QUEST4 — Dungeon of Death (SPOJ)

<https://www.spoj.com/problems/QUEST4/>

## Problem

Cover every missing tile of a 120 by 120 grid with the fewest planks. Each plank
covers one full row or one full column, and planks may overlap.

Input: t, then for each room n and n coordinate pairs x y. Output: one minimum
plank count per room.

| Item | Bound |
|---|---|
| Rooms t | t ≤ 20 |
| Missing tiles n | n ≤ 10,010 |
| Coordinates | 0 ≤ x, y < 120 |
| Judge limit | 1 s, 1536 MB |

Only 120 rows and 120 columns exist, so the search space is small.

The sample case:

```
2
3
1 0
2 0
3 0
4
1 1
2 2
3 3
4 4
```

```
1
4
```

## Idea

Treat rows and columns as two sides of a bipartite graph, with each missing tile
as an edge. Picking planks is picking vertices that touch every edge. Like
labelling every road by naming one of its two endpoints, you want the fewest
labels.

König's theorem turns this minimum vertex cover into a maximum matching. An
augmenting-path search grows the matching one row at a time. Trying all row
subsets costs 2 to the 120; matching costs about 120 times the edge count.

| Step | Cost per room |
|---|---|
| Read and mark tiles | O(n) |
| Clear the 120 by 120 grid | O(120²) |
| One augmenting search | O(120²) worst case |
| Matching over all rows | O(120 × n) |

The grid size is fixed, so each room stays small.

## Why It Works

1. A row plank covers every missing tile in that row. A column plank covers
   every missing tile in that column.
2. Build a graph with one vertex per row and one per column. Each missing tile
   becomes an edge joining its row to its column.
3. A set of planks covers all tiles exactly when the matching vertices touch
   every edge. That is a vertex cover.
4. König's theorem says the smallest vertex cover has the size of the largest
   matching in a bipartite graph.
5. An augmenting path flips matched and unmatched edges to raise the matching
   size by one. Repeating it from each row reaches the maximum.

| Term | Meaning |
|---|---|
| row vertex | one of the 120 horizontal planks |
| column vertex | one of the 120 vertical planks |
| edge | a missing tile at that row and column |
| matching | edges with no shared endpoint |
| cover | vertices touching every edge |

The table connects grid objects to graph objects.

Script-traced answers from the oracle:

```
room 1: tiles (1,0) (2,0) (3,0) -> one column covers all -> 1
room 2: tiles (1,1) (2,2) (3,3) (4,4) -> four separate edges -> 4
```

Both room answers match the statement sample.

## Code

**Graph storage.** One boolean per possible tile and one match per column.

```nim
const gridSize = 120
const flushBlockBytes = 1 shl 18

var tilePresent: array[gridSize, array[gridSize, bool]]
var matchedColumn: array[gridSize, int]
```

The two arrays are globals, so recursive searches never copy them.

**Augmenting search.** Try to free a column for the current row.

```nim
proc augment(row: int, visited: var array[gridSize, bool]): bool =
  for column in 0 .. gridSize - 1:
    if tilePresent[row][column] and not visited[column]:
      visited[column] = true
      if matchedColumn[column] == -1 or augment(matchedColumn[column], visited):
        matchedColumn[column] = row
        return true
  return false
```

The visited flag prevents cycles within one search. Recursion reassigns the row
that previously held the column.

**Bulk input reader.** A hand scanner skips whitespace in the whole buffer.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value
```

All input lines enter one string. No token object is built per coordinate.

**Driver.** Build each graph, run matching, then buffer the answers.

```nim
var outputBuffer = ""
let roomCount = nextInt(inputData, scanPos)
for roomIndex in 1 .. roomCount:
  for row in 0 .. gridSize - 1:
    for column in 0 .. gridSize - 1:
      tilePresent[row][column] = false
  for column in 0 .. gridSize - 1:
    matchedColumn[column] = -1
  let missingCount = nextInt(inputData, scanPos)
  for missingIndex in 1 .. missingCount:
    let row = nextInt(inputData, scanPos)
    let column = nextInt(inputData, scanPos)
    tilePresent[row][column] = true
  var matchingCount = 0
  for row in 0 .. gridSize - 1:
    var visited: array[gridSize, bool]
    if augment(row, visited):
      matchingCount = matchingCount + 1
  outputBuffer.add $matchingCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

Clearing before each room removes stale tiles. One fresh visited array starts
each augmenting search.

## Complexity

The grid is fixed at 120 by 120, and each room adds up to 10,010 edges.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input buffer |
| Mark tiles | O(n) | 120² flags |
| Matching | O(120 × n) worst case | 120 match slots |
| Output | one write per 256 KiB block | block buffer |

Twenty rooms stay well inside one second.

| Measure | Big O |
|---|---|
| Time | O(t × V × E) worst case, V = 120 |
| Space | O(V²) |

Checking all row subsets costs O(2^V × E), which grows far faster than matching.
