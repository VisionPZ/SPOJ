# ACHESS — Adventurous Chess Masters (SPOJ)

https://www.spoj.com/problems/ACHESS/

## Problem

An 8 by 8 chessboard holds `P` chess pieces and `L` distinct magical squares.
A magical square counts as covered when at least one piece lands on it.
Find the maximum number of magical squares you can cover (`H`) and the minimum total moves needed (`M`).

Pieces may share squares and pass through occupied squares.
No piece starts on a magical square.
Each turn moves one piece by its rule on the 8 by 8 board.

- A `king` moves one square in any of the 8 directions.
- A `queen` moves any distance along a row, column, or diagonal.
- A `rook` moves any distance along a row or column.
- A `bishop` moves any distance along a diagonal.
- A `knight` moves in an L-shape (two squares along one axis and one along the other).
- A `pawn` moves one square forward or backward along the `x` coordinate (`y` stays fixed).

Input starts with `T`, the number of test cases.
Each test case gives `P` and `L`, then `P` piece lines (`x y kind`), then `L` unique target lines (`x y`).
Output `Case K: Secret reveals after moving H pieces with minimum number of moves M.` for each case.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Pieces `P` | Integer from 0 to 64 |
| Magical squares `L` | Integer from 0 to 64, all distinct |
| Coordinates `x, y` | Integers from 1 to 8 |
| Piece types | `king`, `queen`, `rook`, `bishop`, `knight`, `pawn` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Because all input integers are non-negative, the hand scanner skips separators and reads digits without a sign branch.

Sample input:

```
2
1 1
1 1 pawn
8 1
3 5
2 8 king
2 8 queen
7 5 bishop
1 1
2 2
3 6
6 3
4 4
```

Sample output:

```
Case 1: Secret reveals after moving 1 pieces with minimum number of moves 7.
Case 2: Secret reveals after moving 3 pieces with minimum number of moves 5.
```

## Idea

Assigning pieces to targets works like matching workers to jobs where every worker picks a distinct job.
Each pair gets a cost equal to the minimum moves for that piece to reach that square, or a large penalty if unreachable.
The Hungarian algorithm finds the minimum-cost assignment in `O(rows^2 * cols)` time per case.

Checking every possible assignment directly explodes factorially as `P` and `L` grow toward 64.
Encoding unreachability as a fixed penalty turns both goals (maximize `H`, then minimize `M`) into one assignment problem.

## Why It Works

1. Pieces never block or interact with each other, so each piece-target distance depends only on the piece type and two squares.
2. No piece starts on a magical square, so every covered target needs its own moved piece.
   Thus `H` equals the size of the maximum reachable matching, and `M` equals its minimum total moves.
3. For a king, queen, rook, bishop, or pawn, closed-form rules give exact move counts on an empty 8 by 8 board.
   A breadth-first search (BFS) from each of the 64 squares fills the exact knight distance table once at startup.
4. Any reachable piece reaches any reachable square in at most 7 moves.
   Across at most 64 pieces, the total real move count never exceeds 448.
5. Using `UnreachableCost = 10000` makes one missing edge cost more than all real edges combined.
   Minimizing the total assignment cost first minimizes the count of penalty edges (maximizing `H`), then minimizes `M`.
6. Transposing when `pieceCount > targetCount` keeps `rowCount <= colCount` so every row receives a column match.
7. Setting `colPot[c] = 0` keeps every unmatched column at dual potential zero.
   A positive column potential on an unmatched column would break optimality when `rowCount < colCount`.
8. Subtracting row minimums first and matching tight zero-slack edges greedily leaves fewer rows for the augmenting loop.

This table defines the key terms and symbols in the solver.

| Symbol | Meaning |
| --- | --- |
| `moveDist` | Precomputed `6 x 64 x 64` table of exact minimum moves |
| `UnreachableCost` | Penalty `10000` for unreachable piece-target pairs |
| `costMatrix` | Rectangular `rowCount x colCount` cost matrix with `rowCount <= colCount` |
| `rowPot`, `colPot` | Dual potentials maintaining `rowPot[r] + colPot[c] <= costMatrix[r][c]` |
| `colMatch`, `rowMatch` | Current partial matching arrays used during warm-start and augmentation |
| `minSlack` | Minimum reduced cost from the active alternating tree to each column |

After all rows match, counting assigned edges with cost below `UnreachableCost` yields both `H` and `M`.

This table shows the exact move costs for the second sample case.

| Piece at start | `(1, 1)` | `(2, 2)` | `(3, 6)` | `(6, 3)` | `(4, 4)` |
| --- | --- | --- | --- | --- | --- |
| `king` `(2, 8)` | `7` | `6` | `2` | `5` | `4` |
| `queen` `(2, 8)` | `2` | `1` | `2` | `2` | `2` |
| `bishop` `(7, 5)` | `2` | `2` | `10000` | `10000` | `2` |

Assign the king to `(3, 6)` for `2`, the queen to `(2, 2)` for `1`, and the bishop to `(4, 4)` for `2`.
That assignment covers all `H = 3` pieces with `M = 5` total moves.

## Code

Piece token reader distinguishing all six chess piece names by their leading letters:

```nim
proc readPieceKind(): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if (ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z'):
      break
    inc scanPos
  let startPos = scanPos
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if not ((ch >= 'a' and ch <= 'z') or (ch >= 'A' and ch <= 'Z')):
      break
    inc scanPos
  if startPos >= dataLen:
    return KindPawn
  var firstCh = inputData[startPos]
  if firstCh >= 'A' and firstCh <= 'Z':
    firstCh = char(ord(firstCh) + 32)
  if firstCh == 'q':
    return KindQueen
  if firstCh == 'r':
    return KindRook
  if firstCh == 'b':
    return KindBishop
  if firstCh == 'p':
    return KindPawn
  if startPos + 1 < scanPos:
    var secondCh = inputData[startPos + 1]
    if secondCh >= 'A' and secondCh <= 'Z':
      secondCh = char(ord(secondCh) + 32)
    if secondCh == 'i':
      return KindKing
  return KindKnight
```

The second loop advances `scanPos` past the entire word so no trailing letters corrupt the next integer read.
The first two letters separate all six piece names in `O(token length)` time.

Dual initialization and greedy warm-start before the augmenting loop:

```nim
  for r in 1 .. rowCount:
    var best = InfCost
    for c in 1 .. colCount:
      let val = costMatrix[r][c]
      if val < best:
        best = val
    rowPot[r] = best
  for c in 1 .. colCount:
    colPot[c] = 0'i32
    colMatch[c] = 0
  colMatch[0] = 0
  for r in 1 .. rowCount:
    rowMatch[r] = 0
    for c in 1 .. colCount:
      if colMatch[c] == 0 and costMatrix[r][c] - rowPot[r] - colPot[c] == 0'i32:
        rowMatch[r] = c
        colMatch[c] = r
        break
```

Keeping `colPot[c] = 0'i32` avoids giving unmatched columns a false discount when `rowCount < colCount`.
This warm-start matches tight rows immediately in `O(rowCount * colCount)` time.

Shortest augmenting path loop and extraction of real matches:

```nim
  for startRow in 1 .. rowCount:
    if rowMatch[startRow] != 0:
      continue
    colMatch[0] = startRow
    var zeroCol = 0
    for c in 1 .. colCount:
      minSlack[c] = InfCost
      usedCol[c] = false
    usedCol[0] = false
    while true:
      usedCol[zeroCol] = true
      let curRow = colMatch[zeroCol]
      var delta = InfCost
      var nextCol = 0
      for c in 1 .. colCount:
        if not usedCol[c]:
          let curSlack = costMatrix[curRow][c] - rowPot[curRow] - colPot[c]
          if curSlack < minSlack[c]:
            minSlack[c] = curSlack
            prevCol[c] = zeroCol
          if minSlack[c] < delta:
            delta = minSlack[c]
            nextCol = c
      for c in 0 .. colCount:
        if usedCol[c]:
          rowPot[colMatch[c]] += delta
          colPot[c] -= delta
        else:
          minSlack[c] -= delta
      zeroCol = nextCol
      if colMatch[zeroCol] == 0:
        break
    while true:
      let parentCol = prevCol[zeroCol]
      colMatch[zeroCol] = colMatch[parentCol]
      zeroCol = parentCol
      if zeroCol == 0:
        break
  movedCount = 0
  totalMoves = 0
  for c in 1 .. colCount:
    let r = colMatch[c]
    if r != 0:
      let edgeCost = costMatrix[r][c]
      if edgeCost < UnreachableCost:
        inc movedCount
        totalMoves += int(edgeCost)
```

Each unmatched row runs one Dijkstra-style slack search using `colMatch[0]` as a dummy anchor.
Only matched edges with cost below `UnreachableCost` contribute to `movedCount` and `totalMoves`.

Matrix orientation dispatch keeping the shorter side as rows:

```nim
    if pieceCount > 0 and targetCount > 0:
      if pieceCount <= targetCount:
        for i in 0 ..< pieceCount:
          let kind = pieceKind[i]
          let srcSq = piecePos[i]
          for j in 0 ..< targetCount:
            costMatrix[i + 1][j + 1] = moveDist[kind][srcSq][targetPos[j]]
        solveMinCostMatching(pieceCount, targetCount, movedCount, totalMoves)
      else:
        for i in 0 ..< targetCount:
          let dstSq = targetPos[i]
          for j in 0 ..< pieceCount:
            costMatrix[i + 1][j + 1] = moveDist[pieceKind[j]][piecePos[j]][dstSq]
        solveMinCostMatching(targetCount, pieceCount, movedCount, totalMoves)
```

Transposing directly during table lookup skips a separate copy pass and keeps `rowCount <= colCount`.

## Complexity

Let `S = 64` be the number of chessboard squares and `R = min(P, L)`, `C = max(P, L)`.

- Precomputation: `O(6 * S^2)` once at startup, running 64 small BFS calls for knights and direct formulas for other pieces.
- Per test case: `O(R^2 * C)` worst-case time for the Hungarian loop and `O(P + L)` to parse the case.
- Total time for `T` test cases: `O(S^2 + T * R^2 * C)` plus linear buffered input and output.
- Extra space: `O(6 * S^2)` static tables plus the input buffer and the `FlushBlockBytes` output buffer.

A brute-force permutation search checks up to `C! / (C - R)!` assignments per case, which is impossible at `R = 63, C = 64`.
