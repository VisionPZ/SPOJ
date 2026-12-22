# MELAR10 — Electric Needs (SPOJ)

<https://www.spoj.com/problems/MELAR10/>

## Problem

A rectangular grid holds a few power plants. Each empty cell gets a priority equal to its distance from the nearest plant. Distance here is the larger of the row gap and the column gap. The empty cells are listed by priority, then by row, then by column. For each requested list position, report the cell that owns it.

Input holds several test cases. A case starts with N M P, then P plant coordinates, then Q, then Q positions. A line 0 0 0 ends the input. For each case, print one row column line per position, then a line holding a hyphen.

The bounds from the statement:

| Item | Bound |
|---|---|
| Grid size | 1 <= N, M <= 10^9 |
| Plants | 1 <= P <= 20 |
| Queries | 1 <= Q <= 50 |
| Position | 1 <= p <= N*M - P |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The grid product reaches 10^18, so all counts use 64-bit integers.

The sample input:

```
4 7 2
2 5
4 4
6
1 6 11 16 21 26
1000000000 1000000000 1
1 1
1
999999999999999999
0 0 0
```

The sample output:

```
1 4
3 3
4 5
2 7
4 7
4 1
-
1000000000 1000000000
-
```

## Idea

Every plant spreads a square ripple, one cell per step: ring d is the shoreline that appears when the ripple reaches radius d. So the cells at priority at most d are the union of P axis-aligned squares, and counting them is a rectangle-union problem.

The algorithm binary searches the distance d on that union area. It then binary searches the row on a prefix of the area, and walks the row's exact intervals. One area count costs O(P log P + P^2) after a small sort, and one query costs O((log max(N,M) + log N) * P^2).

The naive way lists all N*M cells, up to 10^18, which no program can walk. The square union compresses the grid to at most 2P+1 row bands, so the work depends on P, not on the grid size.

Takeaway: the grid is huge, but the plant count is tiny, so every count is a tiny union of squares.

## Why It Works

1. A cell is within distance d of a plant exactly when it lies in that plant's square of half-width d.
2. Every plant lies in its own square, and the plants are distinct, so area(d) - P counts the empty cells with priority at most d.
3. The area never decreases with d, so the smallest d whose count reaches the requested position is found by binary search.
4. Between two consecutive square edges, the covered columns of a row do not change, so each band contributes its height times a fixed width.
5. Rows are ordered before columns, so a monotone prefix count gives the row that owns the position, and the row's exact intervals give the column.

The main terms:

| Term | Meaning |
|---|---|
| area(d) | cells within distance d of some plant |
| area(d) - P | empty cells with priority at most d |
| offset | position minus the empty cells with smaller priority |
| exact row set | columns covered at d but not at d - 1 |

The offset is always positive and at most the size of the ring.

A script-traced example on the sample grid:

```
priority grid, X marks a plant:
3 3 2 1 1 1 2
3 2 2 1 X 1 2
3 2 1 1 1 1 2
3 2 1 X 1 2 2

rank: cell (priority)
1: (1,4) p=1
6: (3,3) p=1
11: (4,5) p=1
16: (2,7) p=2
21: (4,7) p=2
26: (4,1) p=3
```

The six cells match the sample output line for line, so the ordering rule is confirmed.

## Code

**Integer scanner over the whole input.** It reads every token from one buffer and skips any non-digit byte.

```nim
proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    inc pos
  value
```

The scanner walks the buffer once. There is no sign branch because the statement has no negative value. Each call costs the number of digits it reads.

**Column intervals of one row.** For a row and a radius, collect the square shadows of the plants whose square reaches that row.

```nim
proc mergedColumnIntervals(row: int64, radius: int64): seq[(int64, int64)] =
  var pieces: seq[(int64, int64)] = @[]
  for index in 0..<plantCount:
    let rowGap = abs(row - plantRow[index])
    if rowGap <= radius:
      var lowEdge = plantColumn[index] - radius
      if lowEdge < 1: lowEdge = 1
      var highEdge = plantColumn[index] + radius
      if highEdge > columnCount: highEdge = columnCount
      if lowEdge <= highEdge:
        pieces.add (lowEdge, highEdge)
```

Only plants within the radius contribute. The intervals arrive sorted by center, and the merge joins touching pieces so the width is exact.

**Union area by row bands.** Every square edge is a row boundary, so inside one band the covered columns are fixed.

```nim
  var total = 0'i64
  for boundIndex in 0..<rowBounds.len - 1:
    let rowLow = rowBounds[boundIndex]
    let rowHigh = rowBounds[boundIndex + 1] - 1
    if rowLow <= rowHigh:
      let merged = mergedColumnIntervals(rowLow, radius)
      var width = 0'i64
      for interval in merged:
        width += interval[1] - interval[0] + 1
      total += (rowHigh - rowLow + 1) * width
  total
```

The band count is at most 2P+1. Each band merges at most P intervals, so one area costs O(P^2).

**Exact ring selection.** Bands come from both radii, and each band is tested once.

```nim
  for boundIndex in 0..<rowBounds.len - 1:
    let rowLow = rowBounds[boundIndex]
    let rowHigh = rowBounds[boundIndex + 1] - 1
    if rowLow <= rowHigh:
      let exact = subtractIntervals(mergedColumnIntervals(rowLow, distance),
                                    mergedColumnIntervals(rowLow, distance - 1))
      let width = intervalWidth(exact)
      if width > 0:
        let slabCells = width * (rowHigh - rowLow + 1)
        if remaining > slabCells:
          remaining -= slabCells
        else:
          let answerRow = rowLow + (remaining - 1) div width
          let answerColumn = columnAt(exact, (remaining - 1) mod width + 1)
          return (answerRow, answerColumn)
  (-1'i64, -1'i64)
```

The difference of the two interval sets is the ring's columns. Whole bands are skipped by area, so the walk visits at most 4P+1 bands.

**Distance search per query.** The count is monotone in the radius.

```nim
  for _ in 0..<queryCount:
    let rank = nextInt(inputData, scanPos)
    var searchLow = 1'i64
    var searchTop = searchHigh
    while searchLow < searchTop:
      let middle = (searchLow + searchTop) div 2
      if unionArea(middle) - int64(plantCount) >= rank:
        searchTop = middle
      else:
        searchLow = middle + 1
    let distance = searchLow
    let previousArea = unionArea(distance - 1)
    let offset = rank - (previousArea - int64(plantCount))
```

The expression unionArea(middle) - plantCount is the number of empty cells within the radius. The search takes about 30 steps for a 10^9 grid.

## Complexity

The cost per phase:

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Area count | O(P log P + P^2) | O(P) |
| Distance search | O(log max(N,M)) area counts | O(P) |
| Row search and walk | O(log N) area counts plus O(P^2) | O(P) |
| Output | one buffered write per block | block buffer |

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(Q * P^2 * (log max(N,M) + log N)) |
| Space | O(P + input bytes) |

A program that lists every cell needs O(N*M) steps, up to 10^18. This one stays logarithmic in the grid size, which is the whole point.
