# SOLVING — Solving the Puzzle (SPOJ)

https://www.spoj.com/problems/SOLVING/

## Problem

Given a sliding board of size `n` by `n` with numbered tiles and one blank hole (`0`), output moves that slide the hole to restore row-major order. Shorter valid move sequences earn higher scores.

Each input begins with `c`, the number of test cases. Each case gives `n`, followed by `n` rows of `n` integers representing the board. Output one line per case with letters `U`, `D`, `L`, and `R` moving the hole.

Constraints and judge limits appear below.

| Item | Value |
|---|---|
| Test cases `c` | `<= 200` |
| Board side `n` | `3 <= n <= 10` |
| Max moves `m` | `<= 10000` |
| Score per case | `n^3 / (m + 1)` |
| Time limit | `1s` |
| Memory limit | `1536MB` |
| Source limit | `10000B` |

Every case has at most 100 cells and rewards fewer hole moves.

Sample input and output follow verbatim.

```text
Input:
2

4
1   2  7  3
5   6  0  4
9  10 11  8
13 14 15  12

3
0 1 2
4 5 3
7 8 6

Output:
URDDD
RRDD
```

## Idea

Solving the board works like tiling a bathroom floor one outer L-shaped strip at a time from the top-left corner inward.

Small or nearly solved boards run bounded IDA* (iterative deepening A* search) with Manhattan distance plus linear conflicts. Larger boards peel outer top rows and left columns layer by layer down to a `3 x 3` corner, then solve the corner with IDA*. Routing each single tile uses BFS (breadth-first search) over `(tile, hole)` pairs, keeping every individual move optimal.

Naive whole-board search explodes combinatorially on `10 x 10` boards, while layer peeling finishes fast and stays far below `10000` moves.

## Why It Works

1. Every legal `n x n` sliding configuration obeys a parity invariant, so layer peeling always leaves a solvable smaller subgrid.
2. When placing a tile in rows `layer` or columns `layer` before the last two cells, removing the locked strip keeps the remaining unlocked cells connected.
3. For the last two cells of a row or column (`idxA`, `idxB`), moving `valA` into `idxB` first and solving inside an 8-cell corner box (`336` states) fixes both cells without disturbing locked tiles.
4. Adjacent inverse moves (`UD`, `DU`, `LR`, `RL`) cancel immediately when appended to `moveSeq`, trimming wasted steps.
5. Exact `(tile, hole)` BFS avoids dead-end traps and cuts total hole moves compared to naive separate tile and hole paths.

Each formula term plays a fixed role during reduction.

| Term | Role |
|---|---|
| `state = (tIdx shl 7) or hIdx` | Packs tile and hole indices into one `int16` BFS state |
| `hCost = Manhattan + 2 * linearConflicts` | Admissible heuristic for bounded IDA* |
| `n^3 / (m + 1)` | Per-case score awarded by the judge |

Packed states keep the BFS tables small and cache friendly.

Worked example generated from the sample case 1 (`n = 4`):

```text
Start:
1  2  7  3
5  6  0  4
9 10 11  8
13 14 15 12

U -> hole moves to (0,2), swapping with 7
R -> hole moves to (0,3), swapping with 3
D -> hole moves to (1,3), swapping with 4
D -> hole moves to (2,3), swapping with 8
D -> hole moves to (3,3), swapping with 12

Result: URDDD (5 moves, score = 64 / 6 = 10.67)
```

Five moves restore the entire `4 x 4` board to row-major order.

## Code

Hole step and inverse-move cancellation:

```nim
proc stepHole(dir: int) =
  let nextIdx = holeIdx + dirRow[dir] * side + dirCol[dir]
  let moved = board[nextIdx]
  board[holeIdx] = moved
  board[nextIdx] = 0
  tilePos[moved] = holeIdx
  tilePos[0] = nextIdx
  holeIdx = nextIdx
  if moveSeq.len > 0 and moveSeq[moveSeq.len - 1] == moveChars[invDir[dir]]:
    moveSeq.setLen(moveSeq.len - 1)
  else:
    moveSeq.add moveChars[dir]
```

This updates `board`, `tilePos`, and `holeIdx` in `O(1)` time. Checking the tail of `moveSeq` cancels immediate backtracks on the fly.

Exact `(tile, hole)` shortest-path routing:

```nim
  while head < tail:
    let state = int(pQueue[head])
    inc head
    let tIdx = state shr 7
    let hIdx = state and 127
    for dir in 0..3:
      let nr = rowOf[hIdx] + dirRow[dir]
      let nc = colOf[hIdx] + dirCol[dir]
      if nr < 0 or nr >= side or nc < 0 or nc >= side: continue
      let nh = nr * side + nc
      if locked[nh]: continue
      let nt = if nh == tIdx: hIdx else: tIdx
      let nxtS = (nt shl 7) or nh
      if pSeen[nxtS] == stamp32: continue
      pSeen[nxtS] = stamp32
      pParent[nxtS] = int16(state)
      pMove[nxtS] = int8(dir)
      if nt == dest:
        goalS = nxtS
        head = tail
        break
      pQueue[tail] = int16(nxtS)
      inc tail
```

The BFS visits at most `n^4 <= 10000` states using a monotonic stamp `stamp32` to avoid clearing arrays. Packing `tIdx` and `hIdx` with bit shifts eliminates division inside the inner loop.

Corner pair placement using the 8-cell BFS box:

```nim
proc placePair(idxA, idxB, parkB, holeDest, pushDir: int) =
  let valA = idxA + 1
  let valB = idxB + 1
  if board[idxA] != valA or board[idxB] != valB:
    moveTile(valA, idxB)
    if tilePos[valB] != idxA and holeIdx == idxA: stepHole(pushDir)
    locked[idxB] = true
    locked[idxA] = true
    if tilePos[valB] != idxA:
      moveTile(valB, parkB)
      locked[idxA] = false
      let posB = tilePos[valB]
      locked[posB] = true
      moveHole(holeDest)
      locked[posB] = false
    else:
      moveHole(holeDest)
      locked[idxA] = false
    locked[idxB] = false
    solveBox(valA, idxA, valB, idxB)
  locked[idxA] = true
  locked[idxB] = true
```

Pushing the hole out of `idxA` before locking avoids trapping it inside the corner leaf. `solveBox` then finishes both tiles inside a 336-state subspace.

Layer reduction loop and final `3 x 3` IDA*:

```nim
  if side == 3:
    discard tryIda(0, 500000)
  elif not tryIda(0, 8000):
    for layer in 0..side - 4:
      for col in layer..side - 3:
        let dest = layer * side + col
        moveTile(dest + 1, dest)
        locked[dest] = true
      let baseR = layer * side + side - 2
      boxCells = [baseR, baseR + 1, baseR + side - 1, baseR + side, baseR + side + 1,
        baseR + 2 * side - 1, baseR + 2 * side, baseR + 2 * side + 1]
      placePair(baseR, baseR + 1, baseR + side + 1, baseR + side, 1)
      for row in layer + 1..side - 3:
        let dest = row * side + layer
        moveTile(dest + 1, dest)
        locked[dest] = true
      let baseC = (side - 2) * side + layer
      boxCells = [baseC, baseC + side, baseC - side + 1, baseC + 1, baseC + side + 1,
        baseC - side + 2, baseC + 2, baseC + side + 2]
      placePair(baseC, baseC + side, baseC + side + 1, baseC + 1, 3)
    discard tryIda(side - 3, 500000)
```

Each iteration shrinks the unlocked board by one row and one column. The remaining `3 x 3` corner finishes optimally in at most 31 moves.

## Complexity

Total work per case is polynomial in board area `n^2` with bounded search on small cases.

| Phase | Time | Space |
|---|---|---|
| Input parsing | `O(n^2)` | `O(n^2)` |
| Single-tile `(tile, hole)` BFS | `O(n^4)` per tile | `O(n^4)` |
| Layer reduction (all tiles) | `O(n^6)` worst case | `O(n^4)` |
| 8-cell corner `solveBox` | `O(1)` (`336` states) | `O(1)` |
| Final `3 x 3` IDA* | `O(1)` (bounded) | `O(1)` |
| Total per case | `O(n^6)` (`n <= 10`) | `O(n^4)` |

For `n = 10`, fixed global arrays fit in under 150 KB and never reallocate across cases. Naive whole-board BFS requires up to `100!/2` states, which is intractable. Layer peeling trades global optimality on large boards for guaranteed speed and short valid move paths.
