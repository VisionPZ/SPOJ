# AHORCADO — B Beware, the end of the world (SPOJ)

<https://www.spoj.com/problems/AHORCADO/>

## Problem

You receive pairs of 2D snapshots showing zombie marks (`*`) and empty squares (`.`). Decide if every previous zombie matches a distinct present zombie within one step in any direction, or by staying put.

Each test case starts with `R C`. Next come `R` rows of `C` characters for the previous snapshot, `N`, and `R` rows for the present snapshot.

The input ends with `0 0`. Print `VALID` when a valid matching exists, or `NOT VALID` otherwise.

The bounds from the statement:

| Item | Bound |
|---|---|
| Grid dimensions | `2 <= R, C <= 20` |
| Previous zombies | at most `9` per case |
| Present zombies | up to `R * C` (`400`, false positives allowed) |
| Input terminator | `0 0` |
| Judge limit | `0.100s` |

The small grid and low zombie count keep each matching graph tiny, so input scanning dominates total runtime.

The sample case:

```
5 4
....
....
.*..
....
....
N
....
....
..*.
....
....
6 6
......
.*..*.
......
......
......
......
N
......
....*.
......
....*.
......
..*...
0 0
```

```
VALID
NOT VALID
```

## Idea

Think of assigning guests to nearby chairs where you can ask one guest to shift to another open chair. This problem is a bipartite matching (pairing items from two separate groups without reuse) using Kuhn's augmenting-path search. Each previous zombie only checks its 3-by-3 neighborhood in the present grid, giving at most nine edges per zombie.

A naive permutation search checks up to `9!` orders, while augmenting paths finish in a few hundred steps per case. Matchings are found fast without wasting work on distant cells.

## Why It Works

Four facts guarantee correctness for every pair of grids.

1. A valid present grid must contain at least as many `*` marks as the previous grid. Extra `*` marks are allowed as false positives.
2. Each previous zombie moves at most one row and one column, so Chebyshev distance (the maximum of row and column gaps) is at most `1`.
3. Every matching edge connects a previous zombie to a present `*` inside its clipped 3-by-3 box. Cells outside that box cannot help any zombie.
4. Kuhn's search finds an augmenting path (an alternating chain of unused and used edges) whenever one exists. If one previous zombie fails to match, no full matching exists.

The main terms and arrays:

| Term | Meaning |
|---|---|
| `prevRows`, `prevCols` | coordinates of each `*` in the previous snapshot |
| `presentStamp` | grid stamp marking present `*` cells for the current case |
| `neighborCells` | flat cell indices (`nearRow * cols + nearCol`) inside each 3-by-3 box |
| `matchStamp`, `matchOwner` | which previous zombie currently owns each present cell |
| `visitedStamp` | stamp preventing cycles during one augmenting-path search |

Stamping arrays with increasing counters skips clearing arrays between test cases and between searches.

A worked example from `gen.py --trace`:

```
Prev (2x3):
..*
*..
Curr (2x3):
.**
...
Neighbors:
  prev[0] (0,2) -> [(0, 1), (0, 2)]
  prev[1] (1,0) -> [(0, 1)]
Result: VALID
```

Greedy matching pairs `prev[0]` with `(0, 1)` and strands `prev[1]`. Augmenting search moves `prev[0]` to `(0, 2)` and assigns `prev[1]` to `(0, 1)`, yielding `VALID`.

## Code

**Bulk input scanner.** Reads raw bytes in 256 KiB chunks and skips whitespace between tokens.

```cpp
int readByte() {
    if (inputPos >= inputEnd) {
        inputEnd = static_cast<int>(fread(inputBuffer, 1, inputBufferCapacity, stdin));
        inputPos = 0;
        if (inputEnd == 0) {
            return -1;
        }
    }
    return static_cast<unsigned char>(inputBuffer[inputPos++]);
}
```

The buffer holds `inputBufferCapacity` (`262144`) bytes. Skipping whitespace handles blank lines, tabs, trailing spaces, and CRLF line endings. Input reading runs in linear time over the input size.

**Buffered output writer.** Copies each verdict into one output buffer and flushes in blocks.

```cpp
void appendOutput(const char* text, int length) {
    if (outputPos + length > outputBufferCapacity) {
        flushOutput();
    }
    for (int idx = 0; idx < length; ++idx) {
        outputBuffer[outputPos++] = text[idx];
    }
}
```

Each call writes `6` bytes for `VALID\n` or `10` bytes for `NOT VALID\n`. Flushing only when full avoids a system call per test case. Output buffering runs in constant amortized time per byte.

**Augmenting-path matcher.** Tries to assign `prevIndex` to a free or reassignable neighbor cell.

```cpp
bool tryMatchZombie(int prevIndex) {
    const int adjCount = neighborCount[prevIndex];
    for (int adjIndex = 0; adjIndex < adjCount; ++adjIndex) {
        const int cell = neighborCells[prevIndex][adjIndex];
        if (visitedStamp[cell] == currentDfsStamp) {
            continue;
        }
        visitedStamp[cell] = currentDfsStamp;
        if (matchStamp[cell] != currentCaseStamp || tryMatchZombie(matchOwner[cell])) {
            matchStamp[cell] = currentCaseStamp;
            matchOwner[cell] = prevIndex;
            return true;
        }
    }
    return false;
}
```

`adjCount` is at most `9`. Checking `visitedStamp[cell] == currentDfsStamp` prevents revisiting a cell in the same search. Reassigning `matchOwner[cell]` resolves greedy conflicts in one recursive step.

**Neighbor construction.** Builds the clipped 3-by-3 adjacency list for each previous zombie.

```cpp
                const int baseRow = prevRows[prevIndex];
                const int baseCol = prevCols[prevIndex];
                const int rowLow = baseRow > 0 ? baseRow - 1 : 0;
                const int rowHigh = baseRow + 1 < rows ? baseRow + 1 : rows - 1;
                const int colLow = baseCol > 0 ? baseCol - 1 : 0;
                const int colHigh = baseCol + 1 < cols ? baseCol + 1 : cols - 1;
                int adjCount = 0;
                for (int nearRow = rowLow; nearRow <= rowHigh; ++nearRow) {
                    for (int nearCol = colLow; nearCol <= colHigh; ++nearCol) {
                        if (presentStamp[nearRow][nearCol] == currentCaseStamp) {
                            neighborCells[prevIndex][adjCount++] = nearRow * cols + nearCol;
                        }
                    }
                }
                neighborCount[prevIndex] = adjCount;
                if (adjCount == 0) {
                    valid = false;
                    break;
                }
```

Clipping bounds avoids out-of-range reads along grid borders. Flattening each coordinate with `nearRow * cols + nearCol` maps every cell to a unique slot below `400`. An empty neighbor list fails the case immediately.

## Complexity

Let `P` be the number of previous zombies (at most `9`) and `E` be the total neighbor edges (at most `9 * P`).

| Phase | Time per case | Space |
|---|---|---|
| Input read | `O(R * C)` | `256 KiB` buffer |
| Build neighbors | `O(P * 9)` | `O(R * C)` fixed arrays |
| Matching search | `O(P * E)` | `O(R * C)` stamps and owners |
| Output | `O(1)` | `256 KiB` buffer |

Stamps keep space fixed across the entire input stream with zero heap allocations.

The overall asymptotic bounds per case:

| Measure | Big O |
|---|---|
| Time | `O(R * C + P * E)` |
| Space | `O(R * C)` |

Testing all `P!` permutations takes `O(P!)` time per case, while augmenting paths bound the matching work to `O(P^2)` with fixed memory.
