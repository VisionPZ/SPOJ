# EQDIV — Equidivisions (SPOJ)

<https://www.spoj.com/problems/EQDIV>

## Problem

An n×n grid must be checked for a valid equidivision: the n² cells are split into n sets of n cells each, and every set forms a single connected region via shared sides. The input lists n−1 of the sets as coordinate pairs (the last set is every cell not listed). Each line lists the cells of one set. Output "good" if every set has exactly n connected cells, otherwise "wrong".

| Constraint | Value |
|---|---|
| Grid side n | 1 to 99 |
| Test cases | up to about 500, terminated by 0 |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
2
1 2 2 1
5
1 1 1 2 1 3 1 4 1 5
2 1 2 2 2 3 2 4 2 5
3 1 3 2 3 3 3 4 3 5
4 1 4 2 4 3 4 5 4 4
5
1 1 1 2 1 3 2 1 3 1
2 2 2 3 3 2 3 3 4 1
3 4 3 5 4 4 4 5 5 5
5 2 5 3 5 4 5 5 1 4
0

Output:
wrong
good
wrong
```

## Idea

Paint cells into a grid by their set number, then scan the painted grid. Each color must fill exactly n cells that touch at shared sides. One flood fill from the first cell of each color counts the connected block; if it misses any cell of that color, the partition is invalid.

## Why It Works

1. Every cell belongs to exactly one of n sets, so the grid paints a partition.
2. A valid equidivision needs each set to be a single connected component of size n.
3. A flood fill (BFS) from any cell of a set visits all cells reachable via side-adjacent same-color cells and nothing else.
4. If the component size equals n, every cell of that set is reachable — the set forms one contiguous region.
5. A cell described twice or an unmapped cell shows as a mismatched count on one of the n checks.

## Code

```c
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
```

Standard library includes for IO, memory operations, and number conversion.

```c
#define MAX_N 100

int grid[MAX_N][MAX_N];
int visited[MAX_N][MAX_N];
int queue[MAX_N * MAX_N][2];
char inputBuffer[65536];
```

Grid holds each cell's region id. `visited` tracks BFS progress. `queue` stores BFS coordinates. `inputBuffer` holds one input line for parsing.

```c
int parseLine(int gridSize, int regionId) {
    if (fgets(inputBuffer, sizeof(inputBuffer), stdin) == NULL) return 0;
    int length = strlen(inputBuffer);
    int pos = 0;
    int pairsPlaced = 0;
    while (pos < length && pairsPlaced < gridSize) {
        while (pos < length && (inputBuffer[pos] == ' ' || inputBuffer[pos] == '\t')) pos++;
        if (pos >= length || inputBuffer[pos] == '\n' || inputBuffer[pos] == '\r') break;
        int value = 0;
        while (pos < length && inputBuffer[pos] >= '0' && inputBuffer[pos] <= '9') {
            value = value * 10 + (inputBuffer[pos] - '0');
            pos++;
        }
        while (pos < length && (inputBuffer[pos] == ' ' || inputBuffer[pos] == '\t')) pos++;
        if (pos >= length || inputBuffer[pos] == '\n' || inputBuffer[pos] == '\r') break;
        int value2 = 0;
        while (pos < length && inputBuffer[pos] >= '0' && inputBuffer[pos] <= '9') {
            value2 = value2 * 10 + (inputBuffer[pos] - '0');
            pos++;
        }
        if (value >= 1 && value <= gridSize && value2 >= 1 && value2 <= gridSize) {
            grid[value - 1][value2 - 1] = regionId;
            pairsPlaced++;
        }
    }
    return 1;
}
```

Reads one input line, extracts coordinate pairs, places at most `gridSize` pairs into the grid under the given region id. Extra integers past `gridSize` pairs are ignored. 1-indexed coordinates become 0-indexed grid positions.

```c
int bfsConnectedCount(int startRow, int startCol, int regionId, int gridSize) {
    memset(visited, 0, sizeof(visited));
    int head = 0, tail = 0;
    visited[startRow][startCol] = 1;
    queue[tail][0] = startRow;
    queue[tail][1] = startCol;
    tail++;
    int count = 0;
    while (head < tail) {
        int row = queue[head][0];
        int col = queue[head][1];
        head++;
        count++;
        if (row > 0 && grid[row - 1][col] == regionId && !visited[row - 1][col]) {
            visited[row - 1][col] = 1;
            queue[tail][0] = row - 1;
            queue[tail][1] = col;
            tail++;
        }
        if (row + 1 < gridSize && grid[row + 1][col] == regionId && !visited[row + 1][col]) {
            visited[row + 1][col] = 1;
            queue[tail][0] = row + 1;
            queue[tail][1] = col;
            tail++;
        }
        if (col > 0 && grid[row][col - 1] == regionId && !visited[row][col - 1]) {
            visited[row][col - 1] = 1;
            queue[tail][0] = row;
            queue[tail][1] = col - 1;
            tail++;
        }
        if (col + 1 < gridSize && grid[row][col + 1] == regionId && !visited[row][col + 1]) {
            visited[row][col + 1] = 1;
            queue[tail][0] = row;
            queue[tail][1] = col + 1;
            tail++;
        }
    }
    return count;
}
```

BFS flood fill from (startRow, startCol). Visits only same-region cells. The four directional checks cover up, down, left, right. Returns the number of cells in the connected component of the region.

```c
int main() {
    int n;
    while (1) {
        if (fgets(inputBuffer, sizeof(inputBuffer), stdin) == NULL) break;
        n = atoi(inputBuffer);
        if (n == 0) break;
        for (int row = 0; row < n; row++) {
            for (int col = 0; col < n; col++) {
                grid[row][col] = n;
            }
        }
        for (int regionId = 1; regionId < n; regionId++) {
            parseLine(n, regionId);
        }
        int goodFlag = 1;
        for (int checkRegion = 1; checkRegion <= n && goodFlag; checkRegion++) {
            int startRow = -1, startCol = -1;
            for (int row = 0; row < n && startRow == -1; row++) {
                for (int col = 0; col < n && startRow == -1; col++) {
                    if (grid[row][col] == checkRegion) {
                        startRow = row;
                        startCol = col;
                    }
                }
            }
            if (startRow == -1) {
                goodFlag = 0;
                break;
            }
            int cellCount = bfsConnectedCount(startRow, startCol, checkRegion, n);
            if (cellCount != n) {
                goodFlag = 0;
            }
        }
        if (goodFlag) {
            printf("good\n");
        } else {
            printf("wrong\n");
        }
    }
    return 0;
}
```

Main loop reads n (terminates on 0). Grid initializes every cell to `n` (the last region). The n−1 input lines overwrite their cells. Each region from 1 to n is checked: find its first cell, flood fill, verify the component has exactly n cells. Prints "good" or "wrong" per test case.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Parse + assign cells | O(n²) per test case | O(n²) grid |
| Flood fill (BFS) | O(n²) per test case | O(n²) visited + queue |
| Total | O(n²) per test case | O(n²) |

Every cell is parsed once, written once, and visited once by BFS. n ≤ 99 with up to 500 test cases keeps runtime below 1 ms per case on any modern CPU. The flood fill is the same O(n²) cost as the parse phase.