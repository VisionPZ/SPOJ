# PG1118 — Cuadrado Magico Grado 11 (SPOJ)
<https://www.spoj.com/problems/PG1118/>

## Problem

Given an odd order n, print the magic square made by the stated placing rule and its magic constant.
Start with 1 in the middle row of the last column. Place each next number up and right, wrapping around the edges. When that cell is taken, place the number to the left of the current cell.
Print the constant M = n(n² + 1)/2 first, then n rows with n space-separated numbers each.

| Item | Bound |
|---|---|
| Order | odd natural number |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory | 1536 MB |

The output has n² numbers, so one output buffer keeps the writes rare.

The first example in the statement is exact.

```
3
```

```
15
2 7 6
9 5 1
4 3 8
```

The statement also shows order five.

```
5
```

```
65
9 3 22 16 15
2 21 20 14 8
25 19 13 7 1
18 12 6 5 24
11 10 4 23 17
```

The statement also shows order seven.

```
7
```

```
175
20 12 4 45 37 29 28
11 3 44 36 35 27 19
2 43 42 34 26 18 10
49 41 33 25 17 9 1
40 32 24 16 8 7 48
31 23 15 14 6 47 39
22 21 13 5 46 38 30
```

## Idea

Filling the square is like walking a circular staircase: step up and right, and step sideways when the next landing is taken.
The program keeps one grid of n² cells, all initially empty.
It writes each value in the current cell, then finds the next cell.
The next cell is one row up and one column right, with both edges wrapping.
If that cell already holds a value, the program moves one column left instead.
After all values are placed, it prints the grid row by row.
A direct placement avoids trying every permutation of the numbers.

One pass over n² cells builds the square, and one pass prints it.

## Why It Works

1. The grid starts empty, so a zero marks a cell with no value.
2. Value 1 goes in the middle row of the last column, as required.
3. Wrapping rows and columns keeps every step inside the grid.
4. Moving left when the target is occupied matches the stated rule.
5. Every row, column, and diagonal then sums to n(n² + 1)/2.

The main terms follow.

| Term | Meaning |
|---|---|
| `order` | number of rows and columns |
| `cells` | flat grid holding one value per cell |
| `currentRow` | row of the latest placement |
| `currentCol` | column of the latest placement |
| `magicConstant` | common sum of every line |

The flat grid uses `currentRow * order + currentCol` as a cell address.

A trace from `gen.py --trace` for order three:

```
place 1 at row 1 col 2
place 2 at row 0 col 0
place 3 at row 2 col 1
  next step sideways to col 0
place 4 at row 2 col 0
place 5 at row 1 col 1
place 6 at row 0 col 2
  next step sideways to col 1
place 7 at row 0 col 1
place 8 at row 2 col 2
place 9 at row 1 col 0
```

The trace reproduces the first sample square exactly.

## Code

**Constants and integer scanner.** This block fixes the digit code, the flush size, and the order parser.

```cpp
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

static const int firstDigitValue = 48;
static const std::size_t flushBlockBytes = 1u << 17;

static long long nextInteger(const std::string &data, std::size_t &pos) {
  while (pos < data.size() && (data[pos] < '0' || data[pos] > '9')) {
    ++pos;
  }
  long long value = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    value = value * 10 + (data[pos] - firstDigitValue);
    ++pos;
  }
  return value;
}
```

The scan loop skips every byte that is not a digit.
The digit value comes from the character code.
The read in `main` copies the whole stream before this scanner runs.

**Output buffer.** This block stores answer text and flushes it in blocks.

```cpp
static std::string outputBuffer;

static void flushOutput() {
  if (!outputBuffer.empty()) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}

static void appendNumber(long long value) {
  char digits[24];
  int count = 0;
  if (value == 0) {
    outputBuffer.push_back('0');
    return;
  }
  if (value < 0) {
    outputBuffer.push_back('-');
    value = -value;
  }
  while (value > 0) {
    digits[count] = static_cast<char>('0' + static_cast<int>(value % 10));
    ++count;
    value /= 10;
  }
  while (count > 0) {
    --count;
    outputBuffer.push_back(digits[count]);
  }
}
```

The buffer leaves after reaching 131072 bytes.
`appendNumber` writes one value in decimal; `flushOutput` sends the block.
The last partial block is written after the loops.

**Input read and placement loop.** This block reads the order and fills the flat grid one value at a time.

```cpp
int main() {
  std::string inputData;
  char chunk[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }

  std::size_t scanPos = 0;
  long long order = nextInteger(inputData, scanPos);
  if (order < 0) {
    order = 0;
  }

  long long magicConstant = order * (order * order + 1) / 2;
  appendNumber(magicConstant);
  outputBuffer.push_back('\n');

  long long totalCells = order * order;
  std::vector<long long> cells(static_cast<std::size_t>(totalCells), 0);

  long long currentRow = order / 2;
  long long currentCol = order - 1;
  for (long long placedValue = 1; placedValue <= totalCells; ++placedValue) {
    cells[static_cast<std::size_t>(currentRow * order + currentCol)] = placedValue;

    long long nextRow = currentRow - 1;
    if (nextRow < 0) {
      nextRow = order - 1;
    }
    long long nextCol = currentCol + 1;
    if (nextCol == order) {
      nextCol = 0;
    }

    if (cells[static_cast<std::size_t>(nextRow * order + nextCol)] != 0) {
      currentCol = currentCol - 1;
      if (currentCol < 0) {
        currentCol = order - 1;
      }
    } else {
      currentRow = nextRow;
      currentCol = nextCol;
    }
  }
```

The constant uses integer division, so it stays exact.
A zero cell means the target is still free.
Both wraparounds use the order, never a fixed size.

**Row printing and final write.** This block writes one space-separated row at a time.

```cpp
  for (long long rowIndex = 0; rowIndex < order; ++rowIndex) {
    for (long long colIndex = 0; colIndex < order; ++colIndex) {
      if (colIndex > 0) {
        outputBuffer.push_back(' ');
      }
      appendNumber(cells[static_cast<std::size_t>(rowIndex * order + colIndex)]);
      if (outputBuffer.size() >= flushBlockBytes) {
        flushOutput();
      }
    }
    outputBuffer.push_back('\n');
  }
  flushOutput();
  return 0;
}
```

A space precedes every value except the first in a row.
Each row ends with one newline.
The final `flushOutput` sends the last partial block.

## Complexity

Cost follows the number of cells and printed digits.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Placement | one step per cell | n² cells |
| Output | one write per 128 KiB block | block buffer |

Both loops visit each cell exactly once.

| Measure | Big O |
|---|---|
| Time | O(n²) |
| Space | O(n²) |

Trying every ordering of the numbers would cost O(n²!) time.
The stated placing rule gives the square directly.
