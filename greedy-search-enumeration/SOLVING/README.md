# SOLVING — Solving the Puzzle (SPOJ)

https://www.spoj.com/problems/SOLVING/

## Problem

Given a sliding board of size `n` by `n` with numbered tiles and one blank hole (`0`), output moves that restore row-major order. Shorter valid move sequences earn higher scores.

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

Solving the board works like sorting numbered books on a crowded shelf by keeping a few top layouts per empty slot position.

Small boards (`n <= 4`) and near-solved states run bounded weighted A* search (`solveBoxAStar`) with Manhattan distance and linear conflicts. Medium boards (`n = 5..7`) run a multi-slot hole-bucketed beam search (`runHoleBeam`) with Zobrist deduplication so parity limits never starve beam width. Large boards (`n >= 8`) run a fast unhashed beam pass, then a hashed multi-slot polish pass and even-parity bounding-box cleanup (`finishResidualBox`).

Naive whole-board search explodes on `10 x 10` boards, while layer peeling alone burns far more moves than a diversity-enforced beam.

## Why It Works

1. At any step on an `n x n` grid, only `floor(n^2 / 2)` hole cells share the current parity. Keeping `slotLimit` distinct states per hole cell prevents beam starvation on `5 x 5` through `7 x 7` boards.
2. The potential table `potentialTable[dist] = round(10 * dist^1.8)` pulls distant tiles strongly inward. Functions `rowInversions` and `colInversions` penalize row and column inversions in `O(n)` time per candidate.
3. Enabling the 4-neighbor misplaced check only when `bestManhattan <= 60` skips redundant work on scrambled boards. It also keeps the hole active around late misplaced pockets.
4. Once `runHoleBeam` leaves a small residual, `finishResidualBox` locates the smallest even-parity closed box containing all misplaced tiles. It solves that box inside its walls without disturbing outside tiles.
5. Immediate inverse moves (`UD`, `DU`, `LR`, `RL`) cancel on append in `pushMove`, trimming wasted steps.

Each scoring term guides a specific phase of search.

| Term | Role |
|---|---|
| `potentialTable[dist]` | Super-linear tile distance potential (`round(10 * dist^1.8)`) inside `runHoleBeam` |
| `rowInversions`, `colInversions` | Branchless row and column inversion delta for the moved tile |
| `lineConflicts` | Linear conflict count inside weighted A* (`solveBoxAStar`) |
| `n^3 / (m + 1)` | Per-case score awarded by the judge |

The combined heuristic keeps every board well under `10000` moves and finishes fast on constrained hardware.

Worked example generated from sample case 1 (`n = 4`):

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

Weighted A* finds this exact 5-move solution on the first expansion sequence.

## Code

Branchless row and column inversion deltas:

```cpp
static int rowInversions(const uint8_t* board, int row, int tile, int midCol) {
  int rowStart = row * boardSide;
  int count = 0;
  int targetCol = goalCol[tile];
  for (int col = 0; col < midCol; ++col) {
    uint8_t other = board[rowStart + col];
    count += (goalRow[other] == row) & (goalCol[other] > targetCol);
  }
  for (int col = midCol + 1; col < boardSide; ++col) {
    uint8_t other = board[rowStart + col];
    count += (goalRow[other] == row) & (goalCol[other] < targetCol);
  }
  return count;
}

static int colInversions(const uint8_t* board, int col, int tile, int midRow) {
  int count = 0;
  int targetRow = goalRow[tile];
  for (int row = 0; row < midRow; ++row) {
    uint8_t other = board[row * boardSide + col];
    count += (goalCol[other] == col) & (goalRow[other] > targetRow);
  }
  for (int row = midRow + 1; row < boardSide; ++row) {
    uint8_t other = board[row * boardSide + col];
    count += (goalCol[other] == col) & (goalRow[other] < targetRow);
  }
  return count;
}
```

Setting `goalRow[0] = 99` and `goalCol[0] = 99` skips the blank tile with no extra branch. Each call counts inversions involving `tile` in `O(n)` time.

Shared stamped hash table for A* and hashed beam search:

```cpp
static bool relaxAStarCost(uint64_t hashKey, int costSoFar) {
  int slot = static_cast<int>(hashKey & hashMask);
  while (hashStamp[slot] == currentStamp) {
    if (hashTableKey[slot] == hashKey) {
      if (costSoFar < hashBestCost[slot]) {
        hashBestCost[slot] = static_cast<uint16_t>(costSoFar);
        return true;
      }
      return false;
    }
    slot = (slot + 1) & hashMask;
  }
  hashStamp[slot] = currentStamp;
  hashTableKey[slot] = hashKey;
  hashBestCost[slot] = static_cast<uint16_t>(costSoFar);
  return true;
}

static bool insertBeamHash(uint64_t hashKey) {
  if (hashLoad >= hashResetLoad) {
    ++currentStamp;
    hashLoad = 0;
  }
  int slot = static_cast<int>(hashKey & hashMask);
  while (hashStamp[slot] == currentStamp) {
    if (hashTableKey[slot] == hashKey) {
      return false;
    }
    slot = (slot + 1) & hashMask;
  }
  hashStamp[slot] = currentStamp;
  hashTableKey[slot] = hashKey;
  ++hashLoad;
  return true;
}
```

`relaxAStarCost` stores best step counts for `solveBoxAStar` in `O(1)` expected time. `insertBeamHash` deduplicates Zobrist keys for `runHoleBeam` and resets the stamp before load exceeds 70%.

Multi-slot hole bucket insertion inside `runHoleBeam`:

```cpp
        if (slotLimit == 1) {
          int singleSlot = nextHole << 2;
          if (bucketStamp[nextHole] != currentStepStamp) {
            bucketStamp[nextHole] = currentStepStamp;
            activeSlots[nextBuf][candCount++] = static_cast<uint16_t>(singleSlot);
            chosenSlot = singleSlot;
          } else if (key < slotKey[singleSlot]) {
            chosenSlot = singleSlot;
          }
        } else {
          if (bucketStamp[nextHole] != currentStepStamp) {
            bucketStamp[nextHole] = currentStepStamp;
            bucketCount[nextHole] = 0;
          }
          if (bucketCount[nextHole] < slotLimit) {
            chosenSlot = (nextHole << 2) | bucketCount[nextHole]++;
            activeSlots[nextBuf][candCount++] = static_cast<uint16_t>(chosenSlot);
          } else {
            int worstSlot = nextHole << 2;
            for (int slotOffset = 1; slotOffset < slotLimit; ++slotOffset) {
              int candSlot = (nextHole << 2) | slotOffset;
              if (slotKey[candSlot] > slotKey[worstSlot]) {
                worstSlot = candSlot;
              }
            }
            if (key < slotKey[worstSlot]) {
              chosenSlot = worstSlot;
            }
          }
        }
```

When `slotLimit` equals 1, each hole cell keeps its single best candidate directly. When `slotLimit` exceeds 1, each hole cell keeps up to `slotLimit` distinct candidates and replaces the worst slot.

Corner pair placement inside `solveLayerBox`:

```cpp
      if (board[firstCorner] != firstCorner + 1 || board[secondCorner] != secondCorner + 1) {
        routeTileOrHole(firstCorner + 1, secondCorner);
        if (board[firstCorner] != secondCorner + 1 && holeCell == firstCorner) {
          pushMove(board, holeCell, isRow ? 1 : 3, moves);
        }
        if (board[firstCorner] == secondCorner + 1) {
          locked[firstCorner] = true;
          locked[secondCorner] = true;
          routeTileOrHole(-1, holeEntry);
          locked[firstCorner] = false;
          locked[secondCorner] = false;
          applyMoveSequence(board, holeCell, isRow ? "URDDLURULDDRULURD" : "LDRURDLLURDRULLDR", moves);
        } else {
          locked[firstCorner] = true;
          locked[secondCorner] = true;
          routeTileOrHole(secondCorner + 1, parkCell);
          locked[firstCorner] = false;
          locked[parkCell] = true;
          routeTileOrHole(-1, holeEntry);
          locked[parkCell] = false;
          locked[secondCorner] = false;
          applyMoveSequence(board, holeCell, isRow ? "URD" : "LDR", moves);
        }
      }
```

After `routeTileOrHole` positions the corner pair, fixed move sequences insert both tiles without touching locked cells. Both top rows and left columns share one loop.

Per-size parameter schedule in `solveCase`:

```cpp
    static const uint8_t paramTable[6][6] = {
        {36, 28, 3, 26, 55, 1},
        {36, 26, 2, 40, 60, 1},
        {32, 24, 2, 60, 65, 1},
        {30, 22, 1, 115, 65, 0},
        {28, 18, 1, 135, 65, 0},
        {26, 14, 1, 170, 65, 0}
    };
    const uint8_t* rowParams = paramTable[boardSide - 5];
    int beamWidth = lightBudget ? rowParams[0] : (boardSide == 10 && totalCubicWeight < 150000 ? 20 : rowParams[1]);
    int slotLimit = rowParams[2];
    int maxSteps = boardSide == 10 && !lightBudget ? 1420 : rowParams[3] * 10;
    int invWeight = rowParams[4];
    bool useHash = rowParams[5] != 0;
    int residual = runHoleBeam(startBoard, startHole, beamWidth, slotLimit, maxSteps, 55, invWeight, useHash, midBoard, midHole, beamMoves);
    if (boardSide >= 8 && residual > 0 && residual <= 48) {
      int polishedResidual = runHoleBeam(midBoard, midHole, 36, 2, 180, 50, 80, true, polishBoard, polishHole, polishMoves);
      if (polishedResidual < residual) {
        memcpy(midBoard, polishBoard, cellCount);
        midHole = polishHole;
        beamMoves.append(polishMoves);
        residual = polishedResidual;
      }
    }
    if (residual > 0) {
      finishResidualBox(midBoard, midHole, beamMoves);
    }
    bestMoves = beamMoves;
```

Each row of `paramTable` stores light-file width, heavy-file width, `slotLimit`, step limit divided by 10, `invWeight`, and `useHash`. Total cubic weight `totalCubicWeight` keeps runtime bounded across heavy and mixed inputs alike.

## Complexity

Total work per case stays bounded in board area `n^2` with fixed global buffers.

| Phase | Time | Space |
|---|---|---|
| Bulk input and output | `O(c * n^2 + totalMoves)` | `O(1)` fixed buffers |
| Hole-bucketed beam `runHoleBeam` | `O(maxSteps * beamWidth * n)` | `O(n^2 + maxSteps * beamWidth)` |
| Residual box check `isEvenClosedBox` | `O(n^4)` | `O(n^2)` |
| Fallback layer box `solveLayerBox` | `O(n^6)` worst case | `O(n^4)` |
| Weighted A* `solveBoxAStar` | Bounded (`<= 40000` nodes) | `O(astarNodeCap * maxCells)` |

Static arrays keep peak memory small and avoid per-case heap churn. Naive whole-board search requires up to `100!/2` states, which is intractable on `10 x 10` boards. Multi-slot hole-bucketed beam search with hashed polish and even-box cleanup stays fast, deterministic, and short.
