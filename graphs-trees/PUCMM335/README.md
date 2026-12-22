# PUCMM335 — The Rook and The Rookette (SPOJ)

https://www.spoj.com/problems/PUCMM335/

## Problem

An 8 by 8 chessboard holds Danny (`$`), the princess (`?`), bombs (`#`), and empty squares (`.`). Danny moves one square up, down, left, or right per step and never enters a bomb. The King picks at most one square from `N` listed empty squares to block before Danny starts, aiming to maximize Danny's shortest path length.

Input contains one test case. The first 8 lines hold 8 characters each representing the board rows from `0` to `7`. The next line holds `N`, followed by `N` lines with 0-based coordinates `Xi Yi` (row and column) of empty squares.

Output prints one integer on a single line: the longest shortest path Danny faces under optimal play. The statement guarantees a valid path exists.

The table below lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Board size | `8 x 8` |
| Candidate count `N` | `0 <= N <= 10` |
| Coordinates `Xi, Yi` | `0 <= Xi, Yi <= 7` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The board holds only 64 squares and at most 10 candidate blocks.

Sample input:

```text
$......?
########
########
########
########
########
########
#######.
1
7 7
```

Sample output:

```text
7
```

## Idea

Think of a candidate block as a roadblock placed before checking the detour on a small city map. Blocking a square only helps the King when every shortest route must pass through that square.

The program runs two breadth-first searches (BFS, layer-by-layer grid search) to find each cell's distance from Danny and from the princess. For each unique candidate on some shortest path, it temporarily marks that square as a bomb and runs one BFS. A blind search over every candidate wastes extra passes on off-path squares that cannot change the distance.

Two initial searches filter the candidates, and at most 10 short BFS runs find the exact maximum.

## Why It Works

1. Adding one obstacle never shortens any shortest path, so blocking an eligible square always beats or ties skipping it.
2. A cell `v` lies on at least one shortest path if and only if `distFromStart[v] + distFromGoal[v] == baseDistance`.
3. If `distFromStart[v] + distFromGoal[v]` exceeds `baseDistance`, at least one shortest path avoids `v` completely, so blocking `v` leaves the distance unchanged.
4. Repeating the same candidate coordinate produces the same board, so tracking tested cells skips duplicate work.
5. Testing at most 10 candidates with a temporary mark and restore guarantees the exact minimax answer over all King choices.
6. The program initializes `bestDistance` to `baseDistance`, so `N = 0` returns the initial shortest path length directly.
7. Ignoring unreachable candidate states keeps the answer finite under the statement guarantee that a valid path always exists.

The table below defines each term used in the filter and search.

| Term | Meaning |
| --- | --- |
| `baseDistance` | Shortest 4-way distance from `$` to `?` on the initial board |
| `distFromStart[v]` | Shortest distance from `$` to cell `v`, or `-1` if unreachable |
| `distFromGoal[v]` | Shortest distance from `?` to cell `v`, or `-1` if unreachable |
| `bestDistance` | Largest finite shortest path length found across tested choices |

Matching the distance sum identifies every candidate square capable of forcing a detour.

The worked example below shows an 8 by 8 spiral board where blocking `(1, 0)` forces a detour from `14` to `38`.

```text
r0: $.......
r1: .######.
r2: ......#.
r3: .####.#.
r4: .#?##.#.
r5: .#....#.
r6: .######.
r7: ........
```

The table below evaluates four candidate squares on that board using `baseDistance = 14`.

| Candidate `(r, c)` | `distFromStart` | `distFromGoal` | Sum | Tested? | Blocked distance |
| --- | --- | --- | --- | --- | --- |
| `(0, 1)` | `1` | `15` | `16` | No | `14` |
| `(1, 0)` | `1` | `13` | `14` | Yes | `38` |
| `(0, 2)` | `2` | `16` | `18` | No | `14` |
| `(7, 7)` | `14` | `24` | `38` | No | `14` |

Only `(1, 0)` satisfies the shortest-path sum, and blocking it produces the optimal answer `38`.

## Code

Bulk input reads standard input once in 64 KiB chunks, and the scanners skip arbitrary whitespace and line endings.

```cpp
struct InputReader {
    std::vector<char> inputBuffer;
    std::size_t scanPos;

    InputReader() : scanPos(0) {
        inputBuffer.resize(inputInitialBytes);
        std::size_t totalBytes = 0;
        for (;;) {
            if (totalBytes + inputChunkBytes > inputBuffer.size()) {
                std::size_t nextSize = inputBuffer.size() * 2;
                if (nextSize < totalBytes + inputChunkBytes) {
                    nextSize = totalBytes + inputChunkBytes;
                }
                inputBuffer.resize(nextSize);
            }
            std::size_t readBytes = std::fread(
                &inputBuffer[totalBytes],
                1,
                inputChunkBytes,
                stdin
            );
            totalBytes += readBytes;
            if (readBytes < static_cast<std::size_t>(inputChunkBytes)) {
                break;
            }
        }
        inputBuffer.resize(totalBytes);
    }

    char nextBoardSymbol() {
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            ++scanPos;
            if (byteValue > ' ') {
                return static_cast<char>(byteValue);
            }
        }
        return '\0';
    }

    bool readNextInt(int &value) {
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            if (byteValue >= '0' && byteValue <= '9') {
                break;
            }
            ++scanPos;
        }
        if (scanPos >= inputBuffer.size()) {
            return false;
        }
        int parsed = 0;
        while (scanPos < inputBuffer.size()) {
            unsigned char byteValue = static_cast<unsigned char>(inputBuffer[scanPos]);
            if (byteValue < '0' || byteValue > '9') {
                break;
            }
            parsed = parsed * 10 + static_cast<int>(byteValue - '0');
            ++scanPos;
        }
        value = parsed;
        return true;
    }
};
```

`nextBoardSymbol` ignores spaces, tabs, blank lines, and carriage returns while collecting the 64 board symbols.
`readNextInt` parses non-negative integers including leading zeros and stops cleanly at end of file.
Input scanning makes one linear pass over the raw bytes.

The full BFS computes shortest distances from a single origin across all 64 board cells.

```cpp
void computeAllDistances(
    const unsigned char blockedCells[boardArea],
    int originCell,
    int distances[boardArea]
) {
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        distances[cellIndex] = -1;
    }
    if (originCell < 0 || originCell >= boardArea || blockedCells[originCell] != 0) {
        return;
    }
    int bfsQueue[boardArea];
    int queueHead = 0;
    int queueTail = 0;
    distances[originCell] = 0;
    bfsQueue[queueTail] = originCell;
    ++queueTail;
    while (queueHead < queueTail) {
        int currentCell = bfsQueue[queueHead];
        ++queueHead;
        int currentRow = currentCell / boardSide;
        int currentCol = currentCell - currentRow * boardSide;
        int nextDistance = distances[currentCell] + 1;
        for (int dirIndex = 0; dirIndex < 4; ++dirIndex) {
            int nextRow = currentRow + rowOffsets[dirIndex];
            int nextCol = currentCol + colOffsets[dirIndex];
            if (nextRow < 0 || nextRow >= boardSide || nextCol < 0 || nextCol >= boardSide) {
                continue;
            }
            int nextCell = nextRow * boardSide + nextCol;
            if (blockedCells[nextCell] != 0 || distances[nextCell] >= 0) {
                continue;
            }
            distances[nextCell] = nextDistance;
            bfsQueue[queueTail] = nextCell;
            ++queueTail;
        }
    }
}
```

A flat 64-element array queue avoids dynamic allocation and recursion.
Checking grid bounds before indexing prevents out-of-range reads along all four board edges.
Each call visits every cell and edge at most once.

The point-to-point BFS stops as soon as it reaches `goalCell` during candidate evaluation.

```cpp
int shortestPathDistance(
    const unsigned char blockedCells[boardArea],
    int startCell,
    int goalCell
) {
    if (startCell < 0 || goalCell < 0) {
        return -1;
    }
    if (startCell == goalCell) {
        return 0;
    }
    int distances[boardArea];
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        distances[cellIndex] = -1;
    }
    int bfsQueue[boardArea];
    int queueHead = 0;
    int queueTail = 0;
    distances[startCell] = 0;
    bfsQueue[queueTail] = startCell;
    ++queueTail;
    while (queueHead < queueTail) {
        int currentCell = bfsQueue[queueHead];
        ++queueHead;
        int currentRow = currentCell / boardSide;
        int currentCol = currentCell - currentRow * boardSide;
        int nextDistance = distances[currentCell] + 1;
        for (int dirIndex = 0; dirIndex < 4; ++dirIndex) {
            int nextRow = currentRow + rowOffsets[dirIndex];
            int nextCol = currentCol + colOffsets[dirIndex];
            if (nextRow < 0 || nextRow >= boardSide || nextCol < 0 || nextCol >= boardSide) {
                continue;
            }
            int nextCell = nextRow * boardSide + nextCol;
            if (blockedCells[nextCell] != 0 || distances[nextCell] >= 0) {
                continue;
            }
            if (nextCell == goalCell) {
                return nextDistance;
            }
            distances[nextCell] = nextDistance;
            bfsQueue[queueTail] = nextCell;
            ++queueTail;
        }
    }
    return -1;
}
```

Returning on first discovery of `goalCell` avoids expanding later layers.
The loop returns `-1` when blocking a square disconnects the two pieces.
Worst-case work stays bounded by the 64 squares and 4 directions per square.

Buffered output formats the answer digits into one small array and writes them in one call.

```cpp
void writeAnswer(int answerValue) {
    char outputBuffer[outputCapacityBytes];
    int outputLen = 0;
    if (answerValue < 0) {
        outputBuffer[outputLen] = '-';
        ++outputLen;
        answerValue = -answerValue;
    }
    char digits[outputCapacityBytes];
    int digitCount = 0;
    do {
        digits[digitCount] = static_cast<char>('0' + (answerValue % 10));
        ++digitCount;
        answerValue /= 10;
    } while (answerValue > 0);
    while (digitCount > 0) {
        --digitCount;
        outputBuffer[outputLen] = digits[digitCount];
        ++outputLen;
    }
    outputBuffer[outputLen] = '\n';
    ++outputLen;
    std::fwrite(outputBuffer, 1, static_cast<std::size_t>(outputLen), stdout);
}
```

The `do-while` loop formats `0` properly as a single digit before appending the newline.
One `std::fwrite` emits the entire output line with no extra flushes.
Output work is constant time.

The main routine loads the board, filters candidate blocks with both distance arrays, and tracks the maximum detour.

```cpp
    int distFromStart[boardArea];
    int distFromGoal[boardArea];
    computeAllDistances(blockedCells, startCell, distFromStart);
    computeAllDistances(blockedCells, goalCell, distFromGoal);

    int baseDistance = (goalCell >= 0) ? distFromStart[goalCell] : -1;
    int bestDistance = baseDistance;

    int candidateCount = 0;
    if (!reader.readNextInt(candidateCount)) {
        candidateCount = 0;
    }

    unsigned char testedCells[boardArea];
    for (int cellIndex = 0; cellIndex < boardArea; ++cellIndex) {
        testedCells[cellIndex] = 0;
    }

    for (int candIndex = 0; candIndex < candidateCount; ++candIndex) {
        int candRow = 0;
        int candCol = 0;
        if (!reader.readNextInt(candRow) || !reader.readNextInt(candCol)) {
            break;
        }
        if (candRow < 0 || candRow >= boardSide || candCol < 0 || candCol >= boardSide) {
            continue;
        }
        int candCell = candRow * boardSide + candCol;
        if (blockedCells[candCell] != 0 || candCell == startCell || candCell == goalCell) {
            continue;
        }
        if (testedCells[candCell] != 0) {
            continue;
        }
        testedCells[candCell] = 1;
        if (distFromStart[candCell] < 0 || distFromGoal[candCell] < 0) {
            continue;
        }
        if (distFromStart[candCell] + distFromGoal[candCell] != baseDistance) {
            continue;
        }
        blockedCells[candCell] = 1;
        int candDistance = shortestPathDistance(blockedCells, startCell, goalCell);
        blockedCells[candCell] = 0;
        if (candDistance > bestDistance) {
            bestDistance = candDistance;
        }
    }

    writeAnswer(bestDistance);
```

`testedCells` stops duplicate coordinates from triggering extra searches.
Restoring `blockedCells[candCell] = 0` immediately after each search prevents state leaks across candidates.
The loop runs at most `candidateCount` iterations.

## Complexity

Here `V = 64` counts squares, `E <= 224` counts edges, and `N <= 10` counts candidate blocks.

The table below gives time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Two initial BFS passes | `O(V + E)` | `O(V)` |
| Candidate evaluation | `O(N * (V + E))` | `O(V)` |
| Write output | `O(1)` | `O(1)` |
| Total | `O(input bytes + (N + 2) * (V + E))` | `O(input bytes + V)` |

Because `V`, `E`, and `N` are small constants, total work after reading input stays constant and well below the limit.

Exploring all simple paths with backtracking instead of BFS would blow up exponentially on an open 8 by 8 grid.

Overall, two distance arrays prune off-path candidates and bounded BFS computes the exact minimax answer instantaneously.
