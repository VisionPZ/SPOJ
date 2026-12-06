# ADAQUBIC — Ada and TicTacToe (SPOJ)

<https://www.spoj.com/problems/ADAQUBIC/>

## Problem

Given an unfinished, valid 3x3x3 tic-tac-toe board where Ada plays `x` and started first, determine who wins when both players play optimally.

Input starts with `T`, followed by `T` boards each preceded by a blank line and given as 9 lines of 3 characters (top, middle, and bottom layers). Output `Ada` or `Vinit` on its own line for each case.

| item | bound |
|---|---|
| test cases T | 1 to 1000 |
| board | 9 lines of 3 characters per case |
| marks | `.` empty, `x` Ada, `o` Vinit |
| judge limit | 2000 ms, 1536 MB |

The board has 27 cells and 49 winning three-in-a-row lines.

Sample input:

```
7

..o
o.x
xox
x.x
...
x.o
...
o.o
.x.

.x.
...
..o
o.x
x..
..o
..x
...
...

o..
...
o.x
.x.
...
.x.
o.o
.xx
oox

..x
..x
.o.
..x
..x
xo.
o..
..o
...

...
..x
..x
.o.
..x
o..
...
...
x.o

...
..x
..o
...
...
xo.
ox.
...
.ox

o..
x..
...
oxx
..o
.ox
..o
.x.
.x.
```

Sample output:

```
Vinit
Vinit
Ada
Vinit
Ada
Vinit
Vinit
```

Each case names the player who forces a three-in-a-row under optimal play.

## Idea

Solving 3D tic-tac-toe is like checking a chess endgame where forcing checks narrow the tree to a single line. Every 3x3x3 game ends in a win because no complete two-coloring of the cube avoids a three-in-a-row, so each position has a binary outcome (win or loss for the side to move). A bitmask negamax search checks immediate wins and forced blocks first, tries threat-creating moves before quiet moves, and caches solved positions in a multiplicative-hash transposition table indexed by `(moverMask, rivalMask)`. Forcing moves and player-symmetric caching collapse the search tree.

## Why It Works

1. Representing each player's pieces as a 27-bit integer checks any of the 49 winning lines with three bit operations.
2. If the mover already has two marks on an unblocked line, the mover wins immediately; if the rival has two or more such threats, the mover loses immediately; if the rival has one threat, blocking that single cell is forced.
3. Trying cells on lines where the mover already has one mark and the rival has none creates immediate threats, forcing the rival into single-reply branches and exposing winning forks quickly.
4. Indexing the transposition table by `(moverMask, rivalMask)` shares cached results across both players and across all test cases, while a 64-bit multiplicative hash mixes both masks evenly into 2^21 slots.

| term | meaning |
|---|---|
| `winningLines` | all 49 three-cell bitmasks in the 3x3x3 cube |
| `moveOrder` | all 27 cells sorted by how many winning lines pass through them |
| `moverCanWin` | boolean negamax returning whether the side to move forces a win |
| `transpositionTable` | 2^21 packed 64-bit entries storing the 54-bit key and 2-bit verdict |

The four structures carry the geometry, move priority, search, and memoization.

A trace of Sample 2 (`1` test case with 7 marks, Vinit to move):

```
crossCount = 4, circleCount = 3 -> Vinit ('o') to move
immediate wins for o: none
forced blocks against x: none
o tries forcing cells in moveOrder -> finds winning line
result: Vinit
```

Forcing move ordering resolves the position without exploring quiet branches.

## Code

**Geometry and move ordering.** All 49 winning lines are built once, and cells are ordered by line degree (center first, then corners, face centers, and edges).

```cpp
static void buildTables() {
  int linePos = 0;
  for (int firstCoord = 0; firstCoord < 3; ++firstCoord) {
    for (int secondCoord = 0; secondCoord < 3; ++secondCoord) {
      uint32_t maskA = 0U;
      uint32_t maskB = 0U;
      uint32_t maskC = 0U;
      for (int thirdCoord = 0; thirdCoord < 3; ++thirdCoord) {
        maskA |= 1U << cellIndex(firstCoord, secondCoord, thirdCoord);
        maskB |= 1U << cellIndex(firstCoord, thirdCoord, secondCoord);
        maskC |= 1U << cellIndex(thirdCoord, firstCoord, secondCoord);
      }
      winningLines[linePos++] = maskA;
      winningLines[linePos++] = maskB;
      winningLines[linePos++] = maskC;
    }
  }
  for (int fixedCoord = 0; fixedCoord < 3; ++fixedCoord) {
    winningLines[linePos++] =
        (1U << cellIndex(fixedCoord, 0, 0)) | (1U << cellIndex(fixedCoord, 1, 1)) | (1U << cellIndex(fixedCoord, 2, 2));
    winningLines[linePos++] =
        (1U << cellIndex(fixedCoord, 0, 2)) | (1U << cellIndex(fixedCoord, 1, 1)) | (1U << cellIndex(fixedCoord, 2, 0));
    winningLines[linePos++] =
        (1U << cellIndex(0, fixedCoord, 0)) | (1U << cellIndex(1, fixedCoord, 1)) | (1U << cellIndex(2, fixedCoord, 2));
    winningLines[linePos++] =
        (1U << cellIndex(0, fixedCoord, 2)) | (1U << cellIndex(1, fixedCoord, 1)) | (1U << cellIndex(2, fixedCoord, 0));
    winningLines[linePos++] =
        (1U << cellIndex(0, 0, fixedCoord)) | (1U << cellIndex(1, 1, fixedCoord)) | (1U << cellIndex(2, 2, fixedCoord));
    winningLines[linePos++] =
        (1U << cellIndex(0, 2, fixedCoord)) | (1U << cellIndex(1, 1, fixedCoord)) | (1U << cellIndex(2, 0, fixedCoord));
  }
  for (int firstDiag : {0, 2}) {
    for (int secondDiag : {0, 2}) {
      winningLines[linePos++] = (1U << cellIndex(0, firstDiag, secondDiag)) | (1U << cellIndex(1, 1, 1)) |
                                (1U << cellIndex(2, 2 - firstDiag, 2 - secondDiag));
    }
  }
```

The 49 masks cover 27 axis-aligned lines, 18 face diagonals, and 4 space diagonals.
Sorting cells by degree puts the center (13 lines) and corners (7 lines) ahead of edges (4 lines).

**Boolean negamax search.** Immediate wins, forced blocks, transposition lookup, and threat-first move ordering prune the game tree.

```cpp
static bool moverCanWin(uint32_t moverMask, uint32_t rivalMask) {
  uint32_t occupiedMask = moverMask | rivalMask;
  if (occupiedMask == fullBoardMask) {
    return false;
  }

  uint32_t blockMask = 0U;
  uint32_t threatMask = 0U;
  for (int lineIdx = 0; lineIdx < lineCount; ++lineIdx) {
    uint32_t lineMask = winningLines[lineIdx];
    if ((lineMask & rivalMask) == 0U) {
      uint32_t missingBits = lineMask & ~moverMask;
      if ((missingBits & (missingBits - 1U)) == 0U) {
        return true;
      }
      if (missingBits != lineMask) {
        threatMask |= missingBits;
      }
    } else if ((lineMask & moverMask) == 0U) {
      uint32_t missingBits = lineMask & ~rivalMask;
      if ((missingBits & (missingBits - 1U)) == 0U) {
        blockMask |= missingBits;
      }
    }
  }

  if (blockMask != 0U) {
    if ((blockMask & (blockMask - 1U)) != 0U) {
      return false;
    }
    return !moverCanWin(rivalMask, moverMask | blockMask);
  }

  uint64_t stateKey = static_cast<uint64_t>(moverMask) | (static_cast<uint64_t>(rivalMask) << cellCount);
  uint32_t slotIndex = static_cast<uint32_t>((stateKey * hashMultiplier) >> (64 - tableBits)) & tableMask;
  uint64_t cachedEntry = transpositionTable[slotIndex];
  if ((cachedEntry & stateKeyMask) == stateKey && (cachedEntry >> 54) != 0ULL) {
    return (cachedEntry >> 54) == 2ULL;
  }
```

Checking immediate wins and forced blocks before hashing avoids table lookups on tactical nodes.
The Fibonacci multiplier mixes both 27-bit masks into the 21-bit table index.

**Buffered driver.** One bulk read parses all `T` boards, maps the mover outcome to `Ada` or `Vinit`, and writes one output buffer.

```cpp
    bool crossToMove = (crossCount == circleCount);
    bool adaWins = true;
    if ((crossMask | circleMask) != 0U) {
      bool currentWins = crossToMove ? moverCanWin(crossMask, circleMask) : moverCanWin(circleMask, crossMask);
      adaWins = crossToMove ? currentWins : !currentWins;
    }
    outputBuffer.append(adaWins ? "Ada\n" : "Vinit\n");
```

The empty board resolves immediately because the first player always wins on a 3x3x3 cube.

## Complexity

Precomputed tables build once and the transposition table stays warm across all `T` cases.

| phase | time | space |
|---|---|---|
| table setup | 49 lines, 27 cells | constant |
| per visited node | 49 bitmask checks | 16 MB transposition table |
| I/O | one bulk read and one write | input + output buffers |

Search depth never exceeds 27 plies.

| measure | Big O |
|---|---|
| time | O(49 * V) over V visited states across all T cases |
| space | O(2^21) table slots (16 MB) |

A naive minimax search without threat pruning or proper hashing visits tens of millions of duplicate states. Threat-first boolean negamax with multiplicative hashing solves all 1000 boards in milliseconds.
