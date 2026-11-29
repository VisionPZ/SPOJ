# TCUTTER — Tin Cutter (SPOJ)

<https://www.spoj.com/problems/TCUTTER/>

## Problem

Count the holes left by a sequence of horizontal and vertical cuts in a tin plate. A hole is an enclosed region; one plain cut makes none.

Input holds blocks. Each block starts with `segmentCount`, followed by that many integer lines `x1 y1 x2 y2`. A line containing `0` ends the input. Output one hole count per block.

| Item | Bound |
|---|---|
| Cuts per block `segmentCount` | at most 100 |
| Coordinates | integers fitting in `int` |
| Cut direction | horizontal or vertical only |
| Judge limit | 1 s |

The small cut count keeps the compressed grid tiny.

The sample case:

```
4
0 1 1 1
1 1 1 0
1 0 0 0
0 0 0 1
2
0 1 2 1
1 2 1 0
0
```

```
1
0
```

## Idea

Turn the cuts into walls on a tiny chessboard. Only the cut coordinates matter, so compress them into grid lines. A cut blocks walls between adjacent cells, and DSU merges cells that still touch.

Think of a maze drawn on graph paper. Every wall stops one neighbour connection, then the enclosed regions are the connected groups of cells.

Kruskal-style union costs nearly nothing per wall. Checking every pair of cuts instead costs quadratic work and still needs a region count. Takeaway: compress coordinates first, then count cell components.

## Why It Works

Four facts prove the count.

1. All endpoints lie on grid lines in `uniqueX` and `uniqueY`. A cut covers whole cell edges, never part of one.
2. One extra grid line below and above every cut keeps the outside region connected around each endpoint.
3. A cut at `uniqueX[i]` blocks the wall between columns `i - 1` and `i` over its `y` span. Horizontal cuts work the same way.
4. The outside is one component, so holes equal `componentCount - 1`.

The terms below come from the first sample block:

| Term | Meaning | Sample value |
|---|---|---|
| `uniqueX` | compressed x grid lines | -1, 0, 1, 2 |
| `uniqueY` | compressed y grid lines | -1, 0, 1, 2 |
| `columnCount` | cell columns | 3 |
| `blockedUp` | walls between rows | 4 walls |
| `blockedRight` | walls between columns | 4 walls |
| `componentCount` | merged cell groups | 2 |
| `componentCount - 1` | holes | 1 |

The four cuts surround the centre cell. That cell stays alone, and the eight outer cells stay joined through the border strip.

In the second sample block the two cuts cross. No wall forms a closed ring, so all cells remain in one component and the answer is zero.

## Code

**Input and data structures.**

```cpp
#include <cstdio>
#include <vector>
#include <map>
#include <string>
#include <iostream>
#include <algorithm>
#include <array>
using namespace std;

struct Grid {
  int width, height;
  vector<array<unsigned char, 4> > wall;
  vector<int> cover;
  Grid(int columns, int rows) : width(columns), height(rows),
    wall((size_t)(columns + 1) * (rows + 1)), cover((size_t)(columns + 1) * (rows + 1), 0) {
    for (size_t idx = 0; idx < wall.size(); ++idx) wall[idx] = {0, 0, 0, 0};
  }
  size_t at(int xCoord, int yCoord) const { return (size_t)xCoord * (height + 1) + yCoord; }
};

static const int deltaX[4] = {-1, 1, 0, 0};
static const int deltaY[4] = {0, 0, -1, 1};

static void drawLine(Grid &grid, int leftX, int leftY, int rightX, int rightY) {
  if (leftX == rightX) {
    int firstY = min(leftY, rightY), lastY = max(leftY, rightY);
    for (int row = firstY; row < lastY; ++row) {
      grid.wall[grid.at(leftX, row)][0] = 1;
      grid.wall[grid.at(leftX - 1, row)][1] = 1;
    }
  } else {
    int firstX = min(leftX, rightX), lastX = max(leftX, rightX);
    for (int column = firstX; column < lastX; ++column) {
      grid.wall[grid.at(column, leftY)][2] = 1;
      grid.wall[grid.at(column, leftY - 1)][3] = 1;
    }
  }
}

static void floodFill(Grid &grid, int xCoord, int yCoord, int label) {
  if (xCoord < 0 || yCoord < 0 || xCoord > grid.width || yCoord > grid.height) return;
  size_t cell = grid.at(xCoord, yCoord);
  if (grid.cover[cell] != 0) return;
  grid.cover[cell] = label;
  for (int direction = 0; direction < 4; ++direction) {
    if (grid.wall[cell][direction]) continue;
    floodFill(grid, xCoord + deltaX[direction], yCoord + deltaY[direction], label);
  }
}
```

Bulk input and flat tables keep the per-case cost low.

**Core computation.**

```cpp

struct DisjointSet {
  vector<int> parent, rankValue;
  explicit DisjointSet(int count) : parent(count + 1), rankValue(count + 1, 1) {
    for (int idx = 0; idx <= count; ++idx) parent[idx] = idx;
  }
  int find(int value) { return parent[value] == value ? value : parent[value] = find(parent[value]); }
  bool join(int first, int second) {
    first = find(first); second = find(second);
    if (first == second) return false;
    if (rankValue[first] > rankValue[second]) {
      parent[second] = first; rankValue[first] += rankValue[second];
    } else {
      parent[first] = second; rankValue[second] += rankValue[first];
    }
    return true;
  }
};

static int solveSegments(int segmentCount, int &scanPos, const string &inputData) {
  vector<array<long long, 4> > segments(segmentCount);
  map<long long, int> xIndex, yIndex;
  for (int seg = 0; seg < segmentCount; ++seg) {
    for (int part = 0; part < 4; ++part) {
      while (scanPos < (int)inputData.size() && (inputData[scanPos] < '0' || inputData[scanPos] > '9') && inputData[scanPos] != '-') ++scanPos;
      int sign = 1;
      if (inputData[scanPos] == '-') { sign = -1; ++scanPos; }
      long long value = 0;
      while (scanPos < (int)inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
        value = value * 10 + inputData[scanPos] - 48; ++scanPos;
      }
      segments[seg][part] = sign * value;
    }
    long long firstX = segments[seg][0], firstY = segments[seg][1];
    long long secondX = segments[seg][2], secondY = segments[seg][3];
    if (firstX == secondX) {
      if (firstY > secondY) swap(segments[seg][1], segments[seg][3]);
    } else {
      if (firstX > secondX) swap(segments[seg][0], segments[seg][2]);
    }
    xIndex[segments[seg][0]] = 0; xIndex[segments[seg][2]] = 0;
    yIndex[segments[seg][1]] = 0; yIndex[segments[seg][3]] = 0;
  }
  int nextX = 1, nextY = 1;
  for (map<long long, int>::iterator it = xIndex.begin(); it != xIndex.end(); ++it) it->second = nextX++;
  for (map<long long, int>::iterator it = yIndex.begin(); it != yIndex.end(); ++it) it->second = nextY++;
  Grid grid(nextX - 1, nextY - 1);
  for (int seg = 0; seg < segmentCount; ++seg) {
    drawLine(grid, xIndex[segments[seg][0]], yIndex[segments[seg][1]],
```

The main loop performs one quadratic pass per case.

**Output and driver.**

```cpp
             xIndex[segments[seg][2]], yIndex[segments[seg][3]]);
  }
  int componentCount = 0;
  floodFill(grid, 0, 0, ++componentCount);
  for (int xCoord = 0; xCoord <= grid.width; ++xCoord) {
    for (int yCoord = 0; yCoord <= grid.height; ++yCoord) {
      if (grid.cover[grid.at(xCoord, yCoord)] == 0) floodFill(grid, xCoord, yCoord, ++componentCount);
    }
  }
  int result = componentCount;
  DisjointSet sets(componentCount);
  for (int xCoord = 0; xCoord <= grid.width; ++xCoord) {
    for (int yCoord = 0; yCoord <= grid.height; ++yCoord) {
      if (grid.cover[grid.at(xCoord, yCoord)] == 1) continue;
      for (int direction = 0; direction < 4; ++direction) {
        int nextXCoord = xCoord + deltaX[direction], nextYCoord = yCoord + deltaY[direction];
        if (nextXCoord < 0 || nextYCoord < 0 || nextXCoord > grid.width || nextYCoord > grid.height) continue;
        if (grid.cover[grid.at(nextXCoord, nextYCoord)] == 1) continue;
        if (sets.join(grid.cover[grid.at(xCoord, yCoord)], grid.cover[grid.at(nextXCoord, nextYCoord)])) --result;
      }
    }
  }
  return result - 1;
}

int main() {
  string inputData;
  string line;
  while (true) {
    line.clear();
    if (!getline(std::cin, line)) break;
    inputData += line; inputData += '\n';
  }
  int scanPos = 0;
  string outputBuffer;
  while (true) {
    while (scanPos < (int)inputData.size() && inputData[scanPos] < '0' && inputData[scanPos] != '-') ++scanPos;
    if (scanPos >= (int)inputData.size()) break;
    int segmentCount = 0;
    if (inputData[scanPos] == '-') { ++scanPos; }
    while (scanPos < (int)inputData.size() && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
      segmentCount = segmentCount * 10 + inputData[scanPos] - 48; ++scanPos;
    }
    if (segmentCount == 0) break;
    int answer = solveSegments(segmentCount, scanPos, inputData);
    outputBuffer += to_string(answer); outputBuffer += '\n';
  }
  fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
  return 0;
}
```

One buffer holds all answers and flushes in blocks.

## Complexity

Each block uses at most 100 cuts, so at most 202 grid lines per axis.

| Phase | Time | Space |
|---|---|---|
| Read and normalize | O(segmentCount) | O(segmentCount) |
| Sort grid lines | O(n log n) | O(n) |
| Mark walls | O(segmentCount × n) | O(n²) |
| Union cells | O(n² α(n)) | O(n²) |
| Output | one write per block | 256 KiB |

The grid is under 40 000 cells, so the union phase stays small.

| Measure | Big O |
|---|---|
| Time | O(n log n + n²) per block |
| Space | O(n²) per block |

Testing every cut pair for crossings still leaves a separate region count to solve. The grid handles both tasks in one sweep.
