# DCEPCA02 — Ant Colony Optimization (SPOJ)

<https://www.spoj.com/problems/DCEPCA02/>

## Problem

Two ant types (A and B) spread across a rectangular grid from one shared start cell. Every occupied cell spawns type A ants in queen A's two directions and type B ants in queen B's two directions in one time unit. Print the sum of the earliest times type A and type B reach the target cell, or `-1` if either type cannot arrive.

The first line holds `T`, the number of test cases. Each case has four lines: grid dimensions `M N`, start cell `SX SY`, target cell `EX EY`, and a four-letter permutation of `LRUD`. The first two letters belong to queen A and the last two belong to queen B.

The table below lists all statement bounds and judge limits.

| item | bound |
| --- | --- |
| test cases `T` | `<= 10` |
| grid size `M`, `N` | `1..500` |
| row coordinates `SX`, `EX` | `0..M-1` |
| column coordinates `SY`, `EY` | `0..N-1` |
| judge limits | `1000 ms`, `1536 MB`, `50000 B` |

Direction `U` lowers the row by 1, `D` raises the row by 1, `L` lowers the column by 1, and `R` raises the column by 1.

Sample input:

```
3
5 5
1 1
3 4
LRUD
2 4
0 2
0 3
RULD
2 4
0 2
1 1
URDL
```

Sample output:

```
10
-1
6
```

## Idea

Think of the colony as ripples spreading across a calm pool, where the last step into the target decides the color of the arriving wave. Every cell fills as soon as its Manhattan distance (row difference plus column difference) from the start is reached, so we only inspect the two neighbor cells feeding each ant type into the target. Four constant-time distance checks solve each case instead of simulating up to 250,000 grid cells with breadth-first search. This reduces each test case to simple arithmetic.

## Why It Works

1. Any occupied cell spawns ants into all four adjacent in-bounds cells at the next time step, regardless of its own ant type.
2. On a rectangle, every cell has a shortest Manhattan path from the start that stays inside the grid.
3. By induction on distance, every cell is first occupied at time `|row - startRow| + |col - startCol|`.
4. When `start` equals `end`, both ant types stand at the target at time `0`, so the sum is `0`.
5. Otherwise, a type arrives along one of its two directions from the opposite neighbor `prev`, adding `1` step to the arrival time at `prev`.
6. If both neighbors for either type lie outside the grid, that type can never arrive, so the answer is `-1`.

The table below defines each term used in the arrival formula.

| term | meaning |
| --- | --- |
| `prevRow`, `prevCol` | adjacent cell that steps into `(endRow, endCol)` along `direction` |
| `unreachableTime` | sentinel returned when `prev` lies outside the grid |
| `firstTypeTime` | minimum arrival time among queen A's two directions |
| `secondTypeTime` | minimum arrival time among queen B's two directions |

Together, these four terms determine whether both ant types reach the target and when they arrive.

Tracing the three sample cases shows each branch of the rule.

| sample | type A checks | type B checks | output |
| --- | --- | --- | --- |
| `5x5`, `(1,1)->(3,4)`, `LRUD` | `L`: `(3,5)` outside; `R`: `(3,3)` dist `4`, time `5` | `U`: `(4,4)` dist `6`, time `7`; `D`: `(2,4)` dist `4`, time `5` | `5 + 5 = 10` |
| `2x4`, `(0,2)->(0,3)`, `RULD` | `R`: `(0,2)` dist `0`, time `1`; `U`: `(1,3)` dist `2`, time `3` | `L`: `(0,4)` outside; `D`: `(-1,3)` outside | `-1` |
| `2x4`, `(0,2)->(1,1)`, `URDL` | `U`: `(2,1)` outside; `R`: `(1,0)` dist `3`, time `4` | `D`: `(0,1)` dist `1`, time `2`; `L`: `(1,2)` dist `1`, time `2` | `4 + 2 = 6` |

Notice in sample 3 that `R` comes from `(1,0)` at distance `3`, so type A takes `4` steps instead of the direct distance `2`.

## Code

**Constants and buffered input.** All bytes are read into one vector in 64 KiB chunks and parsed with index scanners.

```cpp
static const std::size_t readChunkBytes = 65536;
static const std::size_t flushBlockBytes = 131072;
static const int unreachableTime = 1 << 29;

static std::vector<char> inputBuffer;
static std::size_t scanPos = 0;
static char outputBuffer[flushBlockBytes];
static std::size_t outputLen = 0;

static void readAllInput() {
    std::size_t totalRead = 0;
    for (;;) {
        inputBuffer.resize(totalRead + readChunkBytes);
        const std::size_t got = std::fread(&inputBuffer[totalRead], 1, readChunkBytes, stdin);
        totalRead += got;
        if (got < readChunkBytes) {
            break;
        }
    }
    inputBuffer.resize(totalRead);
}
```

The loop ends on the first short read at EOF.
Shrinking `inputBuffer` to `totalRead` prevents reading trailing garbage bytes.
Input reading runs in one linear pass over stdin.

**Scanners.** Integers and direction letters share `scanPos` across all test cases.

```cpp
static bool readNextInt(int& value) {
    const std::size_t totalSize = inputBuffer.size();
    while (scanPos < totalSize && (inputBuffer[scanPos] < '0' || inputBuffer[scanPos] > '9')) {
        scanPos += 1;
    }
    if (scanPos >= totalSize) {
        return false;
    }
    int parsed = 0;
    while (scanPos < totalSize && inputBuffer[scanPos] >= '0' && inputBuffer[scanPos] <= '9') {
        parsed = parsed * 10 + (inputBuffer[scanPos] - '0');
        scanPos += 1;
    }
    value = parsed;
    return true;
}

static char readNextDirection() {
    const std::size_t totalSize = inputBuffer.size();
    while (scanPos < totalSize && static_cast<unsigned char>(inputBuffer[scanPos]) <= ' ') {
        scanPos += 1;
    }
    if (scanPos >= totalSize) {
        return '\0';
    }
    const char direction = inputBuffer[scanPos];
    scanPos += 1;
    return direction;
}
```

Skipping non-digits handles blank lines, tabs, spaces, and `CRLF` endings.
Every input coordinate is non-negative, so no sign check is needed.
Scanning takes constant work per byte.

**Block output.** Results append into one fixed 128 KiB buffer before writing.

```cpp
static void flushOutput() {
    if (outputLen > 0) {
        std::fwrite(outputBuffer, 1, outputLen, stdout);
        outputLen = 0;
    }
}

static void appendChar(char ch) {
    if (outputLen >= flushBlockBytes) {
        flushOutput();
    }
    outputBuffer[outputLen] = ch;
    outputLen += 1;
}

static void appendIntLine(int value) {
    if (outputLen + 16 > flushBlockBytes) {
        flushOutput();
    }
    if (value < 0) {
        outputBuffer[outputLen] = '-';
        outputLen += 1;
        value = -value;
    }
    if (value == 0) {
        outputBuffer[outputLen] = '0';
        outputLen += 1;
    } else {
        char digits[16];
        int digitCount = 0;
        while (value > 0) {
            digits[digitCount] = static_cast<char>('0' + (value % 10));
            value /= 10;
            digitCount += 1;
        }
        while (digitCount > 0) {
            digitCount -= 1;
            outputBuffer[outputLen] = digits[digitCount];
            outputLen += 1;
        }
    }
    appendChar('\n');
}
```

Flushing ahead when fewer than 16 bytes remain avoids buffer overflow.
Zero and `-1` are handled explicitly before digit extraction.
Each integer line takes at most 5 iterations for `M, N <= 500`.

**Neighbor timing.** Each candidate direction steps backward from the target cell.

```cpp
static int minValue(int first, int second) {
    return first < second ? first : second;
}

static int computeArrivalTime(
    int rowCount,
    int colCount,
    int startRow,
    int startCol,
    int endRow,
    int endCol,
    char direction
) {
    int prevRow = endRow;
    int prevCol = endCol;
    if (direction == 'U') {
        prevRow += 1;
    } else if (direction == 'D') {
        prevRow -= 1;
    } else if (direction == 'L') {
        prevCol += 1;
    } else if (direction == 'R') {
        prevCol -= 1;
    } else {
        return unreachableTime;
    }
    if (prevRow < 0 || prevRow >= rowCount || prevCol < 0 || prevCol >= colCount) {
        return unreachableTime;
    }
    return std::abs(prevRow - startRow) + std::abs(prevCol - startCol) + 1;
}
```

Stepping backward maps `U` to `row + 1`, `D` to `row - 1`, `L` to `col + 1`, and `R` to `col - 1`.
Checking bounds before measuring distance avoids counting impossible off-grid paths.
Each call runs in constant time.

**Test-case loop.** Each case combines the minimum time for queen A and queen B.

```cpp
int main() {
    readAllInput();
    int testCount = 0;
    if (!readNextInt(testCount)) {
        return 0;
    }
    for (int testIndex = 0; testIndex < testCount; testIndex += 1) {
        int rowCount = 0;
        int colCount = 0;
        int startRow = 0;
        int startCol = 0;
        int endRow = 0;
        int endCol = 0;
        readNextInt(rowCount);
        readNextInt(colCount);
        readNextInt(startRow);
        readNextInt(startCol);
        readNextInt(endRow);
        readNextInt(endCol);
        const char firstTypeFirstDir = readNextDirection();
        const char firstTypeSecondDir = readNextDirection();
        const char secondTypeFirstDir = readNextDirection();
        const char secondTypeSecondDir = readNextDirection();
        if (startRow == endRow && startCol == endCol) {
            appendIntLine(0);
        } else {
            const int firstTypeTime = minValue(
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, firstTypeFirstDir),
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, firstTypeSecondDir)
            );
            const int secondTypeTime = minValue(
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, secondTypeFirstDir),
                computeArrivalTime(rowCount, colCount, startRow, startCol, endRow, endCol, secondTypeSecondDir)
            );
            if (firstTypeTime >= unreachableTime || secondTypeTime >= unreachableTime) {
                appendIntLine(-1);
            } else {
                appendIntLine(firstTypeTime + secondTypeTime);
            }
        }
    }
    flushOutput();
    return 0;
}
```

Checking `startRow == endRow && startCol == endCol` avoids requiring a neighbor step when already at the target.
Comparing against `unreachableTime` handles any single blocked ant type cleanly.
The final `flushOutput` writes any remaining buffered lines before exit.

## Complexity

The table below tracks cost by phase across all `T` test cases.

| phase | time | space |
| --- | --- | --- |
| input read | linear in input bytes | input buffer |
| per test case | four neighbor checks | constant |
| output write | one line per case | fixed 128 KiB buffer |

Every phase stays independent of grid area `M * N`.

The table below summarizes total asymptotic bounds.

| measure | Big O |
| --- | --- |
| time | `O(T + input bytes)` |
| space | `O(input bytes)` |

A naive breadth-first simulation visits `O(T * M * N)` cells, whereas this method ignores grid area completely.

Arrival time depends only on four neighbor distances around the target.
