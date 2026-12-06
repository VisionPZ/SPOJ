# SUDOKU — Sudoku (SPOJ)
<https://www.spoj.com/problems/SUDOKU/>

## Problem

Fill a 16 x 16 grid so every row, column, and 4 x 4 block holds each letter A-P exactly once. The input gives K puzzles (K at most 10). Each puzzle is 16 lines of 16 characters each, where a dash `-` marks an empty cell. Print the completed grid, one row per line, for every puzzle.

The judge limits are these:

| Input value | Maximum |
|---|---|
| Datasets K | 10 |
| Grid size | 16 x 16 |
| Symbols | A-P and `-` |
| Time limit | 10000 ms |
| Memory limit | 256 MB |

The given puzzles always have a unique solution.

## Idea

Model each cell-and-value choice as a row in an exact cover matrix, then solve it with Knuth's Algorithm X (Dancing Links). Think of a checkout sheet where every constraint is a column and every possible placement ticks the four columns it satisfies (one for the cell, one for the row-value pair, one for the column-value pair, one for the block-value pair). Choosing a row covers those four columns, and the puzzle is solved when every column is covered exactly once. Dancing Links removes and restores matrix nodes in constant time per operation, making backtracking fast enough for 16 x 16 puzzles.

The naive approach of testing each candidate cell by scanning its row, column and block costs 48 checks per trial. Dancing Links replaces those scans with linked-list cover operations that cost O(1) per removed row. Takeaway: an exact cover model turns the puzzle into a fast set-packing search.

## Why It Works

The exact cover matrix has 1024 columns and at most 4096 rows.

| Term | Meaning |
|---|---|
| 1024 columns | 256 cells + 256 row-value constraints + 256 col-value constraints + 256 block-value constraints |
| 4096 rows | one per (cell, value) pair; fixed cells contribute only one row each |
| Cover column | mark that constraint as satisfied by picking a row that contains it |
| Uncover | restore the column and its rows when backtracking |

A solved puzzle selects exactly 256 rows, one per cell, each covering 4 columns. Every constraint column is covered exactly once because every row, column and block needs each of the 16 values exactly once.

Worked example for the sample puzzle (first cell `(0,0)` is `-`):

1. The exact cover builder adds 16 rows for cell `(0,0)`, one per candidate letter A-P.
2. For each row, the four columns are: cell `(0,0)`, row-value `(0, letter)`, col-value `(0, letter)`, block-value `(0, letter)`.
3. Algorithm X picks the column with the fewest remaining rows (minimum remaining values heuristic), covers it, then recurses.
4. After 256 successful selections, every cell holds exactly one letter, every constraint column is covered once, and the grid is full.

## Code

```cpp
const int maximumNodes = 16 * 16 * 16 * 4 + 32768;
const int columnTotal = 16 * 16 * 4;
```

Node pool and column count for a 16 x 16 sudoku. 1024 constraint columns (256 cells + 256 row-value + 256 col-value + 256 block-value), each with up to 4096 row entries.

```cpp
int nodeLeft[maximumNodes], nodeRight[maximumNodes];
int nodeUp[maximumNodes], nodeDown[maximumNodes];
int nodeColumn[maximumNodes], nodeRow[maximumNodes];
int columnCount[columnTotal + 1];
```

Dancing Links node arrays. Every matrix entry is a node in four doubly-linked lists (horizontal within its row, vertical within its column).

```cpp
void buildColumnHeaders() {
    for (int i = 0; i <= columnTotal; ++i) {
        nodeLeft[i] = i - 1;
        nodeRight[i] = i + 1;
        nodeUp[i] = i;
        nodeDown[i] = i;
        columnCount[i] = 0;
    }
    nodeLeft[0] = columnTotal;
    nodeRight[columnTotal] = 0;
    nodePool = columnTotal + 1;
}
```

Set up a circular doubly-linked list of column headers. Index 0 is the root sentinel. The first and last columns wrap around to form a ring.

```cpp
void addDancingRow(int rowCode, int a, int b, int c, int d) {
    int cols[4] = {a, b, c, d};
    int nodes[4];
    for (int i = 0; i < 4; ++i) {
        int n = nodePool++;
        nodes[i] = n;
        nodeColumn[n] = cols[i];
        nodeRow[n] = rowCode;
        nodeUp[n] = nodeUp[cols[i]];
        nodeDown[n] = cols[i];
        nodeDown[nodeUp[cols[i]]] = n;
        nodeUp[cols[i]] = n;
        ++columnCount[cols[i]];
    }
    for (int i = 0; i < 4; ++i) {
        int prev = nodes[(i + 3) % 4];
        int next = nodes[(i + 1) % 4];
        nodeLeft[nodes[i]] = prev;
        nodeRight[nodes[i]] = next;
    }
}
```

Add one DLX row with four nodes, one per constraint column. Each node is linked into its column's vertical list (between the header and the previous topmost node). Then the four nodes are linked horizontally into a circular list for their row.

```cpp
void coverColumn(int colIndex) {
    nodeRight[nodeLeft[colIndex]] = nodeRight[colIndex];
    nodeLeft[nodeRight[colIndex]] = nodeLeft[colIndex];
    for (int i = nodeDown[colIndex]; i != colIndex; i = nodeDown[i]) {
        for (int j = nodeRight[i]; j != i; j = nodeRight[j]) {
            nodeDown[nodeUp[j]] = nodeDown[j];
            nodeUp[nodeDown[j]] = nodeUp[j];
            --columnCount[nodeColumn[j]];
        }
    }
}
```

Knuth's cover operation: remove the column header from the header list, then remove every row that uses this column by unlinking each of its other nodes from their columns. The column count tracks how many rows remain for the minimum-value heuristic.

```cpp
void uncoverColumn(int colIndex) {
    for (int i = nodeUp[colIndex]; i != colIndex; i = nodeUp[i]) {
        for (int j = nodeLeft[i]; j != i; j = nodeLeft[j]) {
            nodeDown[nodeUp[j]] = j;
            nodeUp[nodeDown[j]] = j;
            ++columnCount[nodeColumn[j]];
        }
    }
    nodeRight[nodeLeft[colIndex]] = colIndex;
    nodeLeft[nodeRight[colIndex]] = colIndex;
}
```

Restore everything the cover operation removed, in reverse order. Dancing Links makes restoration O(1) per node because the pointers are still intact in the node's data fields.

```cpp
int searchDlx(int depth) {
    if (nodeRight[0] == 0) {
        solutionSize = depth;
        return 1;
    }
    int bestCount = 1000000, bestCol = -1;
    for (int i = nodeRight[0]; i != 0; i = nodeRight[i]) {
        if (columnCount[i] < bestCount) {
            bestCount = columnCount[i];
            bestCol = i;
            if (bestCount == 1) break;
        }
    }
    if (bestCol == -1) return 0;
    coverColumn(bestCol);
    for (int i = nodeDown[bestCol]; i != bestCol; i = nodeDown[i]) {
        solutionRows[depth] = nodeRow[i];
        for (int j = nodeRight[i]; j != i; j = nodeRight[j]) {
            coverColumn(nodeColumn[j]);
        }
        if (searchDlx(depth + 1)) return 1;
        for (int j = nodeLeft[i]; j != i; j = nodeLeft[j]) {
            uncoverColumn(nodeColumn[j]);
        }
    }
    uncoverColumn(bestCol);
    return 0;
}
```

Algorithm X search with the minimum remaining values heuristic. Pick the column with the fewest rows, cover it, then try each row in that column. If no column remains, the solution is complete. Backtracking restores state by uncovering in reverse order.

```cpp
void solvePuzzle() {
    buildColumnHeaders();
    for (int r = 0; r < 16; ++r) {
        for (int c = 0; c < 16; ++c) {
            int boxCode = (r / 4) * 4 + (c / 4);
            int cellCol = r * 16 + c + 1;
            if (puzzle[r][c] != '-') {
                int v = puzzle[r][c] - 'A';
                int rowCode = r * 256 + c * 16 + v;
                int rowValCol = 256 + r * 16 + v + 1;
                int colValCol = 512 + c * 16 + v + 1;
                int boxValCol = 768 + boxCode * 16 + v + 1;
                addDancingRow(rowCode, cellCol, rowValCol, colValCol, boxValCol);
            } else {
                for (int v = 0; v < 16; ++v) {
                    int rowCode = r * 256 + c * 16 + v;
                    int rowValCol = 256 + r * 16 + v + 1;
                    int colValCol = 512 + c * 16 + v + 1;
                    int boxValCol = 768 + boxCode * 16 + v + 1;
                    addDancingRow(rowCode, cellCol, rowValCol, colValCol, boxValCol);
                }
            }
        }
    }
    if (searchDlx(0)) {
        for (int i = 0; i < solutionSize; ++i) {
            int code = solutionRows[i];
            int r = code / 256;
            int c = (code / 16) % 16;
            int v = code % 16;
            puzzle[r][c] = 'A' + v;
        }
    }
}
```

Build the exact cover matrix: 1024 constraint columns (cell, row-value, col-value, block-value) and one DLX row per (cell, value) option. Fixed cells contribute only their given value; empty cells contribute all 16 values. After search, decode each selected row back into a cell position and letter.

```cpp
int main() {
    int datasetCount;
    scanf("%d", &datasetCount);
    while (datasetCount--) {
        for (int i = 0; i < 16; ++i) {
            scanf("%s", puzzle[i]);
        }
        solvePuzzle();
        for (int i = 0; i < 16; ++i) {
            puts(puzzle[i]);
        }
    }
    return 0;
}
```

Read K datasets, solve each one, print the filled grid.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Build matrix | O(rows) | O(nodes) |
| Algorithm X search | O(rows ^ 256) worst case | O(nodes) |
| Total per puzzle | ~sub-millisecond typical | 300 KB |

**Total:** O(rows ^ 256) worst-case exponential, but the MRV heuristic and the sparse constraint model keep typical runs under 10 ms. The naive backtracking that tests 48 peers per check would visit orders of magnitude more states for the same puzzle.