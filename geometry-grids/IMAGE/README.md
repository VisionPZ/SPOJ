# IMAGE — Image Perimeters (SPOJ)

<https://www.spoj.com/problems/IMAGE/>

## Problem

A rectangular grid of `.` (empty) and `X` (object) cells is given. Two `X` cells are adjacent if they touch in any of the 8 directions (edge or corner). An object is a set of `X` cells reachable from one another through adjacent `X` cells. The technician clicks on a cell, and the object containing that cell is selected. The perimeter of that object must be printed. Each cell is a unit square. Input contains multiple grids. Each grid starts with a line of four integers: rows, columns, click row, click column (1-based, top-left is row 1 column 1). Then rows lines of `.` and `X` follow. Input ends with `0 0 0 0`.

| Value | Bound |
|---|---|
| Grid rows | 1–20 |
| Grid columns | 1–20 |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

### Sample

```
Input:
2 2 2 2
XX
XX
6 4 2 3
.XXX
.XXX
.XXX
...X
..X.
X...
5 6 1 3
.XXXX.
X....X
..XX.X
.X...X
..XXX.
7 7 2 6
XXXXXXX
XX...XX
X..X..X
X..X...
X..X..X
X.....X
XXXXXXX
7 7 4 4
XXXXXXX
XX...XX
X..X..X
X..X...
X..X..X
X.....X
XXXXXXX
0 0 0 0

Output:
8
18
40
48
8
```

## Idea

Treat each `X` as a unit square with four sides. Count every side that is not shared with another `X` inside the same object. This is like counting the exposed edges of a block of squares stacked on a table.

Flood-fill (BFS) from the clicked cell in all 8 directions to mark every `X` in the same object. For each marked `X`, add 4 to the perimeter, then subtract 1 for each cardinal neighbor (up, down, left, right) that is also part of the object. Shared diagonals do not hide any edge, so they do not affect the count.

## Why It Works

1. Each cell starts with 4 sides, one per direction.
2. When two `X` cells share a cardinal edge, that edge is interior — neither cell exposes that side. Subtracting 1 from each cell accounts for one hidden side per cell.
3. Each shared edge is counted twice (once from each cell), which is correct: one unit of edge disappears from both sides.
4. Diagonally adjacent cells do not share an edge, so they do not reduce the count.
5. The problem guarantees no enclosed holes, so every shared edge belongs to two cells of the same object — no interior perimeter is added.

## Code

```cpp
const int maxDimension = 22;
const int maxSize = maxDimension * maxDimension;
const int bufferSize = 1 << 18;
```
Grid and queue sizes cover the maximum 20×20 with a safety margin. The IO buffer reads the whole input at once.

```cpp
  auto nextLine = [&]() {
    while (scanPos < (int)bytesRead && inputBuffer[scanPos] != '.' && inputBuffer[scanPos] != 'X')
      scanPos += 1;
  };
```
Skips whitespace between grid rows. Each row line has no blanks, so the next `colCount` characters are the row data.

```cpp
    if (grid[startRow][startCol] != 'X') {
      appendInt(perimeter);
      outputBuffer[outputPos] = '\n';
      outputPos += 1;
      continue;
    }
```
A click on empty space produces no object and a zero perimeter.

```cpp
      perimeter += 4;
      if (currentRow > 0 && grid[currentRow - 1][currentCol] == 'X')
        perimeter -= 1;
      if (currentRow + 1 < rowCount && grid[currentRow + 1][currentCol] == 'X')
        perimeter -= 1;
      if (currentCol > 0 && grid[currentRow][currentCol - 1] == 'X')
        perimeter -= 1;
      if (currentCol + 1 < colCount && grid[currentRow][currentCol + 1] == 'X')
        perimeter -= 1;
```
Add 4 for the cell, subtract 1 for each cardinal neighbor in the object. Only cardinal neighbors hide an edge.

```cpp
    const int deltaRow[] = {-1, -1, -1, 0, 0, 1, 1, 1};
    const int deltaCol[] = {-1, 0, 1, -1, 1, -1, 0, 1};
```
Eight-directional offsets for BFS: all adjacent cells including diagonals.

```cpp
  auto appendInt = [&](int value) {
    if (outputPos + 16 > bufferSize) flush();
    int pos = outputPos + 15;
    int end = pos;
    if (value == 0) {
      outputBuffer[outputPos] = '0';
      outputPos += 1;
      return;
    }
    while (value > 0) {
      outputBuffer[pos] = '0' + (value % 10);
      value /= 10;
      pos -= 1;
    }
```
Hand-digit writer places digits from the end of a fixed-size scratch area, then copies them to the output buffer. Avoids the per-number allocation of `sprintf` or `std::to_string`.

```cpp
    if (outputPos + 16 > bufferSize) flush();
```
Flushes the 128 KiB output buffer before it overflows. One flush at the end writes the remaining bytes.

## Complexity

| Phase | Work | Space |
|---|---|---|
| Read input | O(total bytes) | 128 KB |
| BFS per grid | O(rows × cols) | O(rows × cols) |
| Output | O(object count) | 128 KB |

**Time:** O(total cells) — each cell is visited at most once. **Space:** constant grid size (20×20). A naive approach that computes perimeter by scanning every cell of the grid for each object cell would be O(n²) per object. BFS visits only the cells of the selected object.