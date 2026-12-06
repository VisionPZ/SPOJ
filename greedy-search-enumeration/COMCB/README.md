# COMCB — Complete Chess Boards (SPOJ)

<https://www.spoj.com/problems/COMCB/>

## Problem

Given an X×Y board, find the lexicographically first knight's tour that visits every square exactly once, or `-1` if no such tour exists. A knight moves two squares in one direction and one square perpendicular to that direction.

Input and output format:

- First line: integer `t` (number of test cases).
- Each of the next `t` lines: two integers `X Y` — board dimensions (rows and columns).
- For each test case, one output line: a string of alternating column letters and row numbers (e.g. `A1B3C1...`) forming a valid knight's tour, or `-1` if the board has no tour.

| Constraint | Value |
|---|---|
| Rows X | ≤ 26 |
| Columns Y | ≤ 26 |
| Total squares X×Y | ≤ 26 |
| Time limit | 1 s |
| Memory | 256 MB |

Sample:

```
Input:
1
4 5

Output:
A1B3C1A2B4D3E1C2D4E2C3A4B2D1E3C4A3B1D2E4
```

## Idea

Find the path by trying every possible starting square in lexicographic order and running a depth-first search that picks the smallest legal next square at each step. The first complete tour discovered is the lexicographically smallest possible path because an earlier starting square or an earlier branch always beats any later alternative. Boards with 1 row, 2 rows, 3×3, 3×5, 3×6 or 4×4 have no knight's tour and are rejected immediately.

## Why It Works

1. **Lexicographic ordering of paths.** When comparing two paths, the first square decides the order; if they share the first square, the second square decides, and so on. Trying square A1 before A2 and smaller target squares before larger ones guarantees the first tour found is the answer.

2. **Knight move parity.** Every knight move flips the square color. An open tour visits each square once, taking X×Y−1 moves. When the board has an odd number of squares, the start and end must share the same color. When it has an even count, they must differ. This parity constraint is always satisfied when a tour exists.

3. **Known impossible shapes.** A knight on a 1×N or 2×N board cannot reach every square; the graph falls into disconnected fragments. For 3×3, 3×5, 3×6 and 4×4 boards, exhaustive search shows no Hamiltonian path exists. These cases are checked once per test case with no search needed.

## Code

```c
#include <stdio.h>
#include <string.h>

int boardRows, boardCols, totalCells;
int visited[26];
int solutionRow[26];
int solutionCol[26];
int tourFound;

int sortedDr[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
int sortedDc[8] = {-2, -2, -1, -1, 1, 1, 2, 2};
```

Move offsets in (dr, dc) order sorted by destination column then row, so the DFS tries moves that lead to the smallest lexicographic square first.

```c
void search(int currentRow, int currentCol, int depth) {
  solutionRow[depth] = currentRow;
  solutionCol[depth] = currentCol;
  if (tourFound) return;
  if (depth == totalCells - 1) {
    tourFound = 1;
    return;
  }
  int moveIndex, nextRow, nextCol, cellIndex;
  for (moveIndex = 0; moveIndex < 8; moveIndex++) {
    nextRow = currentRow + sortedDr[moveIndex];
    nextCol = currentCol + sortedDc[moveIndex];
    if (nextRow >= 0 && nextRow < boardRows && nextCol >= 0 && nextCol < boardCols) {
      cellIndex = nextRow * boardCols + nextCol;
      if (visited[cellIndex] == 0) {
        visited[cellIndex] = 1;
        search(nextRow, nextCol, depth + 1);
        if (tourFound) return;
        visited[cellIndex] = 0;
      }
    }
  }
}
```

Standard depth-first search that records the tour in two parallel arrays and backtracks when a move leads to a dead end. The early return on `tourFound` prevents exploring alternative paths once one is found.

```c
int isImpossible() {
  if (totalCells == 1) return 0;
  if (boardRows == 1 || boardCols == 1) return 1;
  if (boardRows == 2 || boardCols == 2) return 1;
  if (boardRows == 3 && boardCols == 3) return 1;
  if (boardRows == 3 && boardCols == 5) return 1;
  if (boardRows == 3 && boardCols == 6) return 1;
  if (boardRows == 5 && boardCols == 3) return 1;
  if (boardRows == 6 && boardCols == 3) return 1;
  if (boardRows == 4 && boardCols == 4) return 1;
  return 0;
}
```

Early-exit table for boards that provably have no knight's tour. The 1×1 board is handled separately — it is trivially complete.

```c
int main() {
  int testCount, colIndex, rowIndex, moveIndex;
  scanf("%d", &testCount);
  while (testCount--) {
    scanf("%d %d", &boardRows, &boardCols);
    totalCells = boardRows * boardCols;
    if (totalCells == 1) {
      printf("A1\n");
      continue;
    }
    if (isImpossible()) {
      printf("-1\n");
      continue;
    }
    tourFound = 0;
    for (colIndex = 0; colIndex < boardCols && tourFound == 0; colIndex++) {
      for (rowIndex = 0; rowIndex < boardRows && tourFound == 0; rowIndex++) {
        memset(visited, 0, sizeof(visited));
        visited[rowIndex * boardCols + colIndex] = 1;
        search(rowIndex, colIndex, 0);
        if (tourFound) {
          for (moveIndex = 0; moveIndex < totalCells; moveIndex++) {
            putchar('A' + solutionCol[moveIndex]);
            printf("%d", solutionRow[moveIndex] + 1);
          }
          putchar('\n');
        }
      }
    }
    if (tourFound == 0) printf("-1\n");
  }
  return 0;
}
```

The outer loop tries each starting square in column-first order (A1, A2, …, B1, B2, …), which matches the lexicographic ordering of paths. `memset` resets the visited array for each start. A found tour is printed immediately.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Known-impossible check | O(1) | O(1) |
| DFS per starting square | O(8^k) worst-case (k ≤ 26) | O(26) visited + path arrays |
| Output | O(S) where S = squares | O(S) output buffer |

Total: O(26 × 8^k) worst-case, but the early-exit table and the small board limit (≤26 squares) keep every test case below 1 ms on modern hardware. A naive backtracking without the impossibility table would explore all 8^25 paths on a 4×4 board — the table removes those cases in constant time. An expert would note that the problem size is tiny and a simple DFS with good move ordering is sufficient.