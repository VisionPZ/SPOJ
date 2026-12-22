# RMOVIE — A Romantic Movie Outing (SPOJ)

<https://www.spoj.com/problems/RMOVIE/>

## Problem

A movie theater holds `10^9` rows and `1000` columns of empty seats, numbered from row `1` at the screen. Rows `1..L` are close seats, and rows `L+1..10^9` are far seats. Over `T` events, people enter or leave seats, and queries ask for the total inconvenience of two side-by-side close seats `(r, c)` and `(r, c+1)`.

The inconvenience of a seat `(r, c)` is the count of other occupied seats whose Manhattan distance to `(1, c)` is at most `r - 1`. If either queried seat is occupied, print `No`. After all events finish, print the minimum total inconvenience of any two distinct unoccupied far seats, ignoring each other.

Input starts with `L` and `T`, then `T` lines of `E r c` (enter), `L r c` (leave), or `S r c` (query). Output prints one line per `S` event, followed by one final line for the best far pair.

This table lists the statement bounds and judge limits:

| Item | Bound |
|---|---|
| Close rows `L` | `1 <= L <= 1000` |
| Columns | `1 <= c <= 1000` |
| Rows `r` | `1 <= r <= 10^9` |
| Events `T` | `1 <= T <= 500000` |
| Judge limit | 2 s, 1536 MB, 50000 B source |

Every close query stays inside rows `1..L`, and the sample uses small rows for clarity.

Sample input:

```
3 7
E 1 2
E 2 5
S 3 3
E 2 3
L 2 5
S 1 3
S 2 2
```

Sample output:

```
3
0
No
0
```

## Idea

Rotating the seat grid by 45 degrees turns each triangular field of vision into a corner rectangle. Think of tilting a square map until every diagonal wall becomes straight.

For close queries, a 2D Fenwick tree (a compact prefix-sum grid) tracks active seats in `(r - c + 1000, r + c - 1)` coordinates. Each close enter, leave, or query runs in `O(log^2 (L + 1000))` time. For the final far pair, each column needs only its two lowest open far rows, and two 1D Fenwick sweeps score all `2000` candidates in `O((T + 1000) log 2000)` time.

Checking every occupied seat per query takes `O(T^2)` time, which fails for `T = 500000`. The rotated grid cuts every close query to a few dozen integer additions.

## Why It Works

1. Seat `(r', c')` lies in the view of `(r, c)` when `r' + |c' - c| <= r`.
2. Splitting the absolute value gives two inequalities: `r' - c' <= r - c` and `r' + c' <= r + c`.
3. Both inequalities hold together if and only if `r' + |c' - c| <= r`.
4. Shifting to `diff = r - c + 1000` and `sum = r + c - 1` keeps every close seat inside `[1, L + 999] x [1, L + 999]`.
5. No seat in row `r' >= L` can block an unoccupied close seat with `r <= L`, so the 2D Fenwick tree ignores rows `>= L`.
6. For any column `c`, enlarging `r` only grows the field of vision. The two best open far seats in column `c` are its two smallest open rows `> L`.
7. At most `T` seats are ever occupied, so both open rows stay at or below `L + T + 2`. Seats above `L + T + 2` never affect the final answer.
8. A left-to-right sweep counts occupied seats with `c' <= c` and `r' - c' <= r - c`. A right-to-left sweep counts `c' > c` and `r' + c' <= r + c`.

This table maps each key coordinate and bound to its formula:

| Term | Formula | Range |
|---|---|---|
| `diffIndex` | `r - c + 1000` | `1 .. L + 999` |
| `sumIndex` | `r + c - 1` | `1 .. L + 999` |
| `maxFarRow` | `L + T + 2` | `<= 501002` |
| Candidate count | `2 * 1000` | `2000` |

Every close query and far candidate maps cleanly into small 32-bit integers.

Tracing the sample input confirms the rotated coordinates step by step:

| Event | Seat `(r, c)` | `(diff, sum)` | Output |
|---|---|---|---|
| `E 1 2` | `(1, 2)` | `(999, 2)` | — |
| `E 2 5` | `(2, 5)` | `(997, 6)` | — |
| `S 3 3` | `(3, 3)` and `(3, 4)` | `(1000, 5)` and `(999, 6)` | `1 + 2 = 3` |
| `E 2 3` | `(2, 3)` | `(999, 4)` | — |
| `L 2 5` | `(2, 5)` | `(997, 6)` | — |
| `S 1 3` | `(1, 3)` and `(1, 4)` | `(998, 3)` and `(997, 4)` | `0 + 0 = 0` |
| `S 2 2` | `(2, 2)` and `(2, 3)` | `(2, 3)` occupied | `No` |
| Final | `(4, 6)` and `(4, 7)` | both see `0` people | `0` |

Each sample query matches the rotated inequality count exactly.

## Code

**2D Fenwick tree.** Updates and queries a rectangle corner in rotated coordinates.

```nim
proc bit2DAdd(diffStart, sumStart: int, delta: int32) =
  var diffIndex = diffStart
  while diffIndex <= bitMax:
    let rowBase = diffIndex * bitStride
    var sumIndex = sumStart
    while sumIndex <= bitMax:
      bit2D[rowBase + sumIndex] += delta
      sumIndex += sumIndex and -sumIndex
    diffIndex += diffIndex and -diffIndex

proc bit2DSum(diffStart, sumStart: int): int32 =
  var total: int32 = 0
  var diffIndex = diffStart
  while diffIndex > 0:
    let rowBase = diffIndex * bitStride
    var sumIndex = sumStart
    while sumIndex > 0:
      total += bit2D[rowBase + sumIndex]
      sumIndex -= sumIndex and -sumIndex
    diffIndex -= diffIndex and -diffIndex
  result = total
```

`bitMax` equals `L + 999`, so both loops take at most `11` steps each. The flat `bit2D` array avoids nested heap allocations.

**Event loop.** Splits updates into close seats, bounded far seats, and queries.

```nim
  for eventIndex in 0 ..< totalEvents:
    let eventKind = nextEvent(inputData, scanPos)
    let rowValue = nextInt(inputData, scanPos)
    let colValue = nextInt(inputData, scanPos)
    if eventKind == 'E':
      if rowValue <= limitRow:
        closeOcc[colValue * closeRowStride + rowValue] = 1
        if rowValue < limitRow:
          bit2DAdd(rowValue - colValue + maxCols, rowValue + colValue - 1, 1)
      elif rowValue <= maxFarRow:
        let nodeIndex = int32(farRowList.len)
        farRowList.add int32(rowValue)
        farNextList.add farHead[colValue]
        farHead[colValue] = nodeIndex
    elif eventKind == 'L':
      if rowValue <= limitRow:
        closeOcc[colValue * closeRowStride + rowValue] = 0
        if rowValue < limitRow:
          bit2DAdd(rowValue - colValue + maxCols, rowValue + colValue - 1, -1)
      elif rowValue <= maxFarRow:
        let nodeIndex = int32(farRowList.len)
        farRowList.add int32(rowValue)
        farNextList.add farHead[colValue]
        farHead[colValue] = nodeIndex
    else:
      let leftSeatOffset = colValue * closeRowStride + rowValue
      let rightSeatOffset = (colValue + 1) * closeRowStride + rowValue
      if closeOcc[leftSeatOffset] != 0 or closeOcc[rightSeatOffset] != 0:
        outputBuffer.add "No\n"
      else:
        let leftCount = bit2DSum(rowValue - colValue + maxCols, rowValue + colValue - 1)
        let rightCount = bit2DSum(rowValue - (colValue + 1) + maxCols, rowValue + colValue)
        appendInt(outputBuffer, int(leftCount) + int(rightCount))
        outputBuffer.add '\n'
      flushOutput(outputBuffer, false)
```

Rows equal to `limitRow` still update `closeOcc` so blocked queries print `No`. Rows above `maxFarRow` are discarded because they never affect any answer.

**Far candidate extraction.** Toggles each column's far events to find its two lowest open rows.

```nim
    var cursor = farHead[col]
    while cursor != -1:
      let rowOffset = int(farRowList[cursor]) - limitRow
      colState[rowOffset] = colState[rowOffset] xor 1
      cursor = farNextList[cursor]
    var firstRow = limitRow + 1
    while colState[firstRow - limitRow] != 0:
      inc firstRow
    var secondRow = firstRow + 1
    while colState[secondRow - limitRow] != 0:
      inc secondRow
```

Each valid `E` and `L` flips `colState` once, so `1` marks an occupied seat at the end. A second walk collects those live rows and clears `colState` back to `0`.

**Left and right sweeps.** Scores all `2000` far candidates with two small 1D Fenwick trees.

```nim
  for col in 1 .. maxCols:
    let colBase = col * closeRowStride
    for rowValue in 1 .. limitRow:
      if closeOcc[colBase + rowValue] != 0:
        let pos = lowerBound(diffKeys, rowValue - col)
        if pos < diffLimit:
          bit1DAdd(bitDiff, diffLimit, pos + 1)
    for liveIndex in int(farLiveStart[col]) ..< int(farLiveEnd[col]):
      let rowValue = int(farLiveRows[liveIndex])
      let pos = lowerBound(diffKeys, rowValue - col)
      if pos < diffLimit:
        bit1DAdd(bitDiff, diffLimit, pos + 1)
    let firstPos = lowerBound(diffKeys, bestRowFirst[col] - col)
    let secondPos = lowerBound(diffKeys, bestRowSecond[col] - col)
    inconvFirst[col] = bit1DSum(bitDiff, firstPos + 1)
    inconvSecond[col] = bit1DSum(bitDiff, secondPos + 1)
```

Inserting before querying includes `c' = c`, and querying before inserting on the reverse pass keeps `c' > c`. No occupied seat is counted twice.

## Complexity

This table splits the total cost by phase (`W = 1000` columns, `M = L + W`):

| Phase | Time | Space |
|---|---|---|
| Bulk read and scan | `O(input bytes)` | `O(input bytes)` |
| Close updates and queries | `O(T log^2 M)` | `O(M^2 + L * W)` |
| Far seat extraction | `O(T + W)` | `O(T)` |
| Left and right sweeps | `O((T + L * W) log W)` | `O(W)` |
| Output buffer | `O(output bytes)` | `O(1)` |

These totals summarize the asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(T log^2 (L + W) + (T + L * W) log W)` |
| Space | `O((L + W)^2 + T)` |

A brute-force scan over all occupied seats per query runs in `O(T^2)` time. Rotating the coordinates and sweeping columns keeps the work near linear in `T`.
