# KFRIENDS — Friendly Knights (SPOJ)

https://www.spoj.com/problems/KFRIENDS/

## Problem

Several knights stand on distinct cells of a 100 by 100 chessboard. Every pair of knights one chess knight move apart receives a matching colored strap, and each knight must wear distinct colors. Find the minimum number of colors needed for each test case.

The input starts with `T`, the number of test cases (around 10). Each test case starts with `N` (`0 <= N <= 10000`).

Next come `N` lines holding row `X` and column `Y` (`1 <= X, Y <= 100`). Print one integer per line giving the minimum number of colors.

This table summarizes the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | around 10 |
| Knights per case `N` | `0 <= N <= 10000` |
| Coordinates `X`, `Y` | `1 <= X, Y <= 100` (distinct cells) |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

The sample input and output appear verbatim below.

Input:
```
2
3
1 1
2 3
3 2
4
1 1
2 3
2 1
1 3
```

Output:
```
2
1
```

## Idea

The minimum number of colors equals the largest number of neighboring knights around any single knight. Imagine coloring chessboard squares like a checkerboard: every knight move jumps from a dark square to a light square. Because no two knights on the same shade ever connect, the graph is bipartite (two-sided).

Kőnig's line coloring theorem states that every bipartite graph needs edge colors equal to its maximum degree (highest neighbor count). The program stamps each knight onto a padded flat board and checks its eight knight offsets as it arrives. Checking all pairs of knights directly would take `O(N^2)` work, whereas checking eight fixed offsets takes `O(N)`.

This direct degree count replaces full edge coloring while remaining exact.

## Why It Works

1. A knight move changes `X` and `Y` by `±1` and `±2` in some order.
2. The sum `X + Y` changes by `±1` or `±3`, so every move flips the parity (odd or even sum) of the cell.
3. Because every edge joins an even square to an odd square, the knight graph contains no odd cycles and is bipartite.
4. Any knight with `d` neighbors needs at least `d` distinct colors around its neck, so the answer is at least the maximum degree.
5. Kőnig's line coloring theorem guarantees that a bipartite graph with maximum degree `d` admits a valid edge coloring with exactly `d` colors.
6. With zero knights or zero neighboring pairs, the maximum degree is `0`, so `0` colors suffice.
7. Adding `BOARD_PAD = 2` on each side shifts coordinates into `3..102`, keeping all eight offsets inside `1..104`.
8. Incrementing `caseStamp` marks cells for the current test case and avoids clearing the entire board between cases.

This table lists every formula term and its role in the algorithm.

| Term | Formula | Role |
| --- | --- | --- |
| `BOARD_SIDE` | `MAX_COORD + 2 * BOARD_PAD + 1` | Padded board width (`105`) |
| `BOARD_CELLS` | `BOARD_SIDE * BOARD_SIDE` | Flat board array length (`11025`) |
| `cellIndex` | `(row + BOARD_PAD) * BOARD_SIDE + (col + BOARD_PAD)` | One-dimensional index for cell `(row, col)` |
| `KNIGHT_OFFSETS` | Eight `dr * BOARD_SIDE + dc` values | Index shifts for all standard knight moves |
| `caseStamp` | `1..testCases` | Tag identifying knights in the current case |

A step-by-step trace of both sample cases follows.

| Case | Inserted cell | Earlier neighbors found | Degrees after step | `maxColors` |
| --- | --- | --- | --- | --- |
| 1 | `(1, 1)` | none | `(1, 1): 0` | `0` |
| 1 | `(2, 3)` | `(1, 1)` | `(1, 1): 1`, `(2, 3): 1` | `1` |
| 1 | `(3, 2)` | `(1, 1)` | `(1, 1): 2`, `(2, 3): 1`, `(3, 2): 1` | `2` |
| 2 | `(1, 1)` | none | `(1, 1): 0` | `0` |
| 2 | `(2, 3)` | `(1, 1)` | `(1, 1): 1`, `(2, 3): 1` | `1` |
| 2 | `(2, 1)` | none | `(1, 1): 1`, `(2, 1): 0`, `(2, 3): 1` | `1` |
| 2 | `(1, 3)` | `(2, 1)` | `(1, 1): 1`, `(1, 3): 1`, `(2, 1): 1`, `(2, 3): 1` | `1` |

The trace finishes with `2` for case 1 and `1` for case 2, matching the sample output.

## Code

Board constants and offset table — pad the 100 by 100 grid so every knight probe avoids bounds checks.

```cpp
const int MAX_COORD = 100;
const int BOARD_PAD = 2;
const int BOARD_SIDE = MAX_COORD + 2 * BOARD_PAD + 1;
const int BOARD_CELLS = BOARD_SIDE * BOARD_SIDE;
const int IO_BUFFER_SIZE = 1 << 16;

const int KNIGHT_OFFSETS[8] = {
    -2 * BOARD_SIDE - 1,
    -2 * BOARD_SIDE + 1,
    -BOARD_SIDE - 2,
    -BOARD_SIDE + 2,
    BOARD_SIDE - 2,
    BOARD_SIDE + 2,
    2 * BOARD_SIDE - 1,
    2 * BOARD_SIDE + 1
};
```

Each entry in `KNIGHT_OFFSETS` shifts `cellIndex` by one legal knight step. `BOARD_CELLS` fixes the static arrays at 11025 integers.

Buffered byte reader and integer parser — scan non-negative integers from a 64 KiB `inputBuffer`.

```cpp
static int nextByte() {
    if (inputPos >= inputLen) {
        inputLen = static_cast<int>(fread(inputBuffer, 1, IO_BUFFER_SIZE, stdin));
        inputPos = 0;
        if (inputLen == 0) {
            return -1;
        }
    }
    return inputBuffer[inputPos++];
}

static bool readInt(int &value) {
    int currentByte = nextByte();
    while (currentByte != -1 && (currentByte < '0' || currentByte > '9')) {
        currentByte = nextByte();
    }
    if (currentByte == -1) {
        return false;
    }
    int parsedValue = 0;
    while (currentByte >= '0' && currentByte <= '9') {
        parsedValue = parsedValue * 10 + (currentByte - '0');
        currentByte = nextByte();
    }
    value = parsedValue;
    return true;
}
```

`nextByte` refills `inputBuffer` with `fread` when `inputPos` reaches `inputLen`. `readInt` skips whitespace, handles CRLF and leading zeros, and stops cleanly at EOF.

Buffered digit writer — emit each answer (`0..8`) and a newline into `outputBuffer`.

```cpp
static void flushOutput() {
    if (outputLen > 0) {
        fwrite(outputBuffer, 1, outputLen, stdout);
        outputLen = 0;
    }
}

static void writeDigitLine(int value) {
    if (outputLen + 2 > IO_BUFFER_SIZE) {
        flushOutput();
    }
    outputBuffer[outputLen++] = static_cast<char>('0' + value);
    outputBuffer[outputLen++] = '\n';
}
```

Because a chess knight has at most eight neighbors, every answer fits in one ASCII digit. `writeDigitLine` flushes only when fewer than two bytes remain in `outputBuffer`.

Single-pass solver loop — stamp each knight and update incident neighbor counts online.

```cpp
        for (int i = 0; i < knightCount; ++i) {
            int row = 0;
            int col = 0;
            if (!readInt(row) || !readInt(col)) {
                break;
            }
            int cellIndex = (row + BOARD_PAD) * BOARD_SIDE + (col + BOARD_PAD);
            if (seenStamp[cellIndex] == caseStamp) {
                continue;
            }
            seenStamp[cellIndex] = caseStamp;
            int currentDegree = 0;
            for (int moveIndex = 0; moveIndex < 8; ++moveIndex) {
                int neighborIndex = cellIndex + KNIGHT_OFFSETS[moveIndex];
                if (seenStamp[neighborIndex] == caseStamp) {
                    ++currentDegree;
                    int updatedDegree = ++neighborCount[neighborIndex];
                    if (updatedDegree > maxColors) {
                        maxColors = updatedDegree;
                    }
                }
            }
            neighborCount[cellIndex] = currentDegree;
            if (currentDegree > maxColors) {
                maxColors = currentDegree;
            }
        }
```

Each new cell checks all eight offsets against `seenStamp` and increments both its own `currentDegree` and each existing neighbor's `neighborCount`. Checking `seenStamp[cellIndex] == caseStamp` also ignores any accidental duplicate cell.

## Complexity

Let `T` be the number of test cases, `N` the knights in a case, and `B = BOARD_CELLS = 11025`.

This table reports the time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan | `O(sum N)` | `O(IO_BUFFER_SIZE)` |
| Degree updates | `O(sum N)` (eight checks per knight) | `O(B)` |
| Output write | `O(T)` | `O(IO_BUFFER_SIZE)` |
| Total | `O(T + sum N)` | `O(B + IO_BUFFER_SIZE)` |

In contrast, comparing every pair of knights costs `O(N^2)` per case and explicitly coloring edges requires extra adjacency storage and augmenting-path searches. Linear single-pass degree counting finishes well inside the limit with fixed memory under 220 KB.
