# ROOKS — Chess part1 (SPOJ)

<https://www.spoj.com/problems/ROOKS/>

## Problem

An N×N board holds a non-negative number in every cell. Place two rooks on different squares so that the total of every square lying in a rook's row or column is as large as possible, where a square holding a rook is not counted and a square covered by both rooks counts once.

Input is the size N, then N lines of N integers. Output is the single maximum total.

| Item | Bound |
|---|---|
| Board size N | 2 to 300 |
| Cell value | 0 to 999 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The board is at most 300 wide, so an O(N^3) scan is fast and an O(N^4) one is not.

The sample input:

```
3
0 1 4
3 0 2
1 4 1
```

The sample output:

```
15
```

## Idea

Two rooks only matter through the rows and columns they occupy, so score whole lines instead of pairs of squares.

Think of crossing names off a list: each rook crosses out one row and one column, and every square on a crossed line pays out exactly once.

The program splits placements by shape. If the rooks share a row, the covered lines are that row and two columns, which is a top-two scan per row. The shared-column case is its mirror. If the rows and columns are all different, fixing the two rows makes the column choice separate into two independent lists, `P` and `Q`, so each row pair costs one O(N) pass with a top-two bookkeeping step.

Every row pair costs O(N), and there are O(N^2) row pairs, so the main scan is O(N^3). The shared-line scans are O(N^2). Trying every pair of squares instead is O(N^4), about 8.1 billion placements at N=300.

The takeaway: split by the shape of the placement, then let the column choice separate inside each row pair.

## Why It Works

1. A square is attacked exactly when it lies in a rook row or a rook column and does not hold a rook.
2. When the rooks share row r at columns c1 and c2, the covered lines are one row and two columns, so the total is `rowSum[r] + colSum[c1] + colSum[c2] - 2*board[r][c1] - 2*board[r][c2]`.
3. The shared-column case is the same formula with the roles of rows and columns swapped.
4. With distinct rows r1, r2 and distinct columns c1, c2, the four lines count their four crossing cells twice, and the two rook squares are then removed: `F = rowSum[r1] + rowSum[r2] + colSum[c1] + colSum[c2] - 2*board[r1][c1] - 2*board[r2][c2] - board[r1][c2] - board[r2][c1]`.
5. Grouping the column terms gives `F = rowSum[r1] + rowSum[r2] + P(c1) + Q(c2)`.
6. For fixed rows, c1 and c2 must differ, so only the two largest `P` values and the two largest `Q` values matter; when both winners are the same column, one side takes its runner-up.
7. Every legal placement is shared-row, shared-column, or distinct-distinct, so the maximum over the three scans is the answer.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `rowSum[r]` | sum of row r |
| `colSum[c]` | sum of column c |
| `P(c)` | `colSum[c] - 2*board[r1][c] - board[r2][c]`, column c scored as the first rook's column |
| `Q(c)` | `colSum[c] - 2*board[r2][c] - board[r1][c]`, column c scored as the second rook's column |
| `F` | `rowSum[r1] + rowSum[r2] + P(c1) + Q(c2)`, the attacked total for rooks at (r1,c1) and (r2,c2) |

The table names each quantity once, and `paired` in the code is the best `P(c1) + Q(c2)` for one row pair.

A script trace on the sample board:

```
board 3x3, row sums [5, 5, 6], col sums [4, 5, 7]
rows (0,1): P=[1, 3, -3] Q=[-2, 4, -1] -> both peak at column 1, take Q there and P second -> 5, total 15
rows (0,2): P=[3, -1, -2] Q=[2, -4, 1] -> both peak at column 0, take P there and Q second -> 4, total 15
rows (1,2): P=[-3, 1, 2] Q=[-1, -3, 3] -> both peak at column 2, take Q there and P second -> 4, total 15
two rooks sharing a row or column: 13
best two-rook placement overall: 15
brute force over every rook pair: 15
```

The trace shows three row pairs reach 15, the shared-line shapes reach 13, and a brute force over every rook pair agrees.

## Code

**Input.** Read the whole stream once and parse it with a hand scanner.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    inc pos
  value
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It reads each byte once and allocates nothing per token. Values are non-negative by the statement, so no sign branch is needed.

**Board load.** Store the board flat and build the row and column sums in the same pass.

```nim
let boardSize = nextInt(inputData, scanPos)
var board = newSeq[int](boardSize * boardSize)
var rowSum = newSeq[int](boardSize)
var colSum = newSeq[int](boardSize)
for row in 0 ..< boardSize:
  for col in 0 ..< boardSize:
    let cellValue = nextInt(inputData, scanPos)
    board[row * boardSize + col] = cellValue
    rowSum[row] += cellValue
    colSum[col] += cellValue
```

A flat sequence keeps the row and column arithmetic explicit. The nested loop is O(N^2), the same as the input size.

**Shared row.** Two rooks in one row take the two best column weights.

```nim
for row in 0 ..< boardSize:
  var bestWeight = negativeInfinity
  var secondWeight = negativeInfinity
  let rowOffset = row * boardSize
  for col in 0 ..< boardSize:
    let weight = colSum[col] - 2 * board[rowOffset + col]
    if weight > bestWeight:
      secondWeight = bestWeight
      bestWeight = weight
    elif weight > secondWeight:
      secondWeight = weight
  let candidate = rowSum[row] + bestWeight + secondWeight
  if candidate > best:
    best = candidate
```

The weight is the column's contribution when it holds a rook in this row. Two passes of the comparison keep the best and the runner-up, so each row costs O(N).

**Row-pair weights.** For fixed rows, score every column as a first-rook column and as a second-rook column.

```nim
    for col in 0 ..< boardSize:
      let columnSum = colSum[col]
      let firstValue = board[firstOffset + col]
      let secondValue = board[secondOffset + col]
      let pValue = columnSum - 2 * firstValue - secondValue
      let qValue = columnSum - 2 * secondValue - firstValue
      if pValue > pBest:
        pSecond = pBest
        pBest = pValue
        pIndex = col
      elif pValue > pSecond:
        pSecond = pValue
      if qValue > qBest:
        qSecond = qBest
        qBest = qValue
        qIndex = col
      elif qValue > qSecond:
        qSecond = qValue
```

`pValue` charges the first rook's square twice and the crossing square once, which is exactly F's column part. Both lists keep their best and runner-up, so one column pass serves the whole row pair.

**Combine.** The two chosen columns must differ.

```nim
    var paired: int
    if pIndex != qIndex:
      paired = pBest + qBest
    else:
      paired = max(pBest + qSecond, pSecond + qBest)
    let candidate = rowSum[rowFirst] + rowSum[rowSecond] + paired
    if candidate > best:
      best = candidate
```

When the two winners are the same column, the best legal pair uses the runner-up of one list. This branch is what the heuristic-trap cases check.

**Output.** One integer and one newline in a single write.

```nim
var outputBuffer = ""
outputBuffer.add $best
outputBuffer.add '\n'
stdout.write outputBuffer
```

The output is tiny, so no block flushing is needed.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(N^2) | O(N^2) |
| Board load and line sums | O(N^2) | O(N^2) |
| Shared row and column scans | O(N^2) | O(N) |
| Row-pair scan | O(N^3) | O(N) |
| Output | O(1) | O(1) |

The row-pair scan dominates, and the measured worst case sits far below the 1 s limit.

| Measure | Big O |
|---|---|
| Time | O(N^3) |
| Space | O(N^2) |

Enumerating every pair of squares is O(N^4), which is why the row-pair split matters.
