# PG1118 — Cuadrado Magico Grado 11 (SPOJ)
<https://www.spoj.com/problems/PG1118/>

## Problem

An odd order n builds a magic square by a fixed walk of the grid.
Put 1 in the middle row of the last column.
Each next value moves one row up and one column right, and both edges wrap.
When the landing cell already holds a value, the value goes one column left of the current cell instead.
Print the magic constant M = n(n² + 1)/2 on the first line, then n rows of n values.

| Item | Bound |
|---|---|
| Order | odd natural number |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory | 1536 MB |

The program reads orders from standard input and prints one block per order.
A file with a single order gives a single block, and a file with several orders gives one block each.
The scan stops at the first value that is not positive.

The statement samples are exact.

```
3
```

```
15
2 7 6
9 5 1
4 3 8
```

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

Order three is the case traced below, and each of its lines sums to 15.

## Idea

Follow the walk directly, one value at a time.
Keep one grid of n² cells, all set to zero.
Write the current value, then look at the cell one row up and one column right.
Rows wrap from the first row to the last, and columns wrap from the last column to the first.
If that cell is taken, step one column left from the current cell instead.
After the last value, print the grid row by row.

A trace of the walk for order three:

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

The landing rule alone decides every position, so no search over orders is needed.
One pass places all values and one pass prints them, which costs O(n²) cell work.

## Why It Works

1. A zero cell marks a free landing, so the occupancy test needs no second structure.
2. Value 1 starts at the middle row and the last column, as the rule asks.
3. The two wrap steps keep each landing inside the grid.
4. The left step fires only when the up-and-right landing is occupied, which is the stated rule.
5. The walk fills all n² cells, so each value from 1 to n² appears once.

The main terms follow.

| Term | Meaning |
|---|---|
| `order` | number of rows and columns |
| `cells` | flat grid holding one value per cell |
| `currentRow` | row of the latest placement |
| `currentCol` | column of the latest placement |
| `magicConstant` | common sum of every line |

The flat grid uses `currentRow * order + currentCol` as a cell address.
This construction is the classical Siamese method, whose rows, columns, and diagonals carry one common sum.
The total of all values is n²(n² + 1)/2, and the square has n equal lines, so each line sums to n(n² + 1)/2.

## Code

**Reading and the integer scan.** The includes, the buffer size, and the parser for one value.

```cpp
#include <cstdio>
#include <string>
#include <vector>

static const std::size_t flushBlockBytes = 1u << 17;

static bool readNextInteger(const std::string &data, std::size_t &position,
                            long long &value) {
  while (position < data.size() &&
         !(data[position] == '-' ||
           (data[position] >= '0' && data[position] <= '9'))) {
    ++position;
  }
  if (position >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[position] == '-') {
    negative = true;
    ++position;
  }
  value = 0;
  while (position < data.size() && data[position] >= '0' &&
         data[position] <= '9') {
    value = value * 10 + (data[position] - '0');
    ++position;
  }
  if (negative) {
    value = -value;
  }
  return true;
}
```

`readNextInteger` skips every byte that is not a digit or a minus sign, then reads one value.
It returns false at the end of the data, which ends the loop in `main`.

**Writing bytes.** One fixed block, a length, and the two append helpers.

```cpp
static char outputChunk[1u << 17];
static std::size_t chunkLength = 0;

static void flushOutput() {
  if (chunkLength > 0) {
    std::fwrite(outputChunk, 1, chunkLength, stdout);
    chunkLength = 0;
  }
}

static void appendCharacter(char character) {
  if (chunkLength == flushBlockBytes) {
    flushOutput();
  }
  outputChunk[chunkLength] = character;
  ++chunkLength;
}

static void appendNumber(long long value) {
  if (flushBlockBytes - chunkLength < 32) {
    flushOutput();
  }
  if (value == 0) {
    outputChunk[chunkLength] = '0';
    ++chunkLength;
    return;
  }
  bool negative = value < 0;
  if (negative) {
    value = -value;
  }
  char digits[24];
  int count = 0;
  while (value > 0) {
    digits[count] = static_cast<char>('0' + static_cast<int>(value % 10));
    ++count;
    value /= 10;
  }
  if (negative) {
    outputChunk[chunkLength] = '-';
    ++chunkLength;
  }
  while (count > 0) {
    --count;
    outputChunk[chunkLength] = digits[count];
    ++chunkLength;
  }
}
```

`appendNumber` writes the digits in reverse into a small local array, then copies them forward.
One check per value leaves room for every digit and one separator, so the inner loop stays short.
`flushOutput` writes the block and resets the length.

**Building the square.** The constant and the placement loop.

```cpp
static void appendSquare(long long order) {
  long long magicConstant = order * (order * order + 1) / 2;
  appendNumber(magicConstant);
  appendCharacter('\n');

  long long totalCells = order * order;
  std::vector<long long> cells(static_cast<std::size_t>(totalCells), 0);

  long long currentRow = order / 2;
  long long currentCol = order - 1;
  for (long long placedValue = 1; placedValue <= totalCells; ++placedValue) {
    cells[static_cast<std::size_t>(currentRow * order + currentCol)] =
        placedValue;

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

`order` is a 64-bit value, so the constant stays exact for every order that fits in memory.
A zero cell means the landing is free, and both wrap tests use the current order.

**Printing the rows and the entry point.** One row per line, then the final flush.

```cpp
  for (long long rowIndex = 0; rowIndex < order; ++rowIndex) {
    for (long long colIndex = 0; colIndex < order; ++colIndex) {
      if (colIndex > 0) {
        appendCharacter(' ');
      }
      appendNumber(cells[static_cast<std::size_t>(rowIndex * order + colIndex)]);
    }
    appendCharacter('\n');
  }
}

int main() {
  std::string inputData;
  char chunk[1 << 16];
  std::size_t got = 0;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    inputData.append(chunk, got);
  }

  std::size_t scanPosition = 0;
  long long order = 0;
  while (readNextInteger(inputData, scanPosition, order)) {
    if (order <= 0) {
      break;
    }
    appendSquare(order);
  }

  flushOutput();
  return 0;
}
```

A space precedes every value except the first in a row, and each row ends with one newline.
The whole input arrives in one read, so the scan never touches the file again.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over the input bytes | input bytes |
| Placement | one step per cell | n² cells |
| Output | one write per 128 KiB block | one fixed block |

| Measure | Big O |
|---|---|
| Placement | O(n²) |
| Printed digits | O(n² log n) |
| Space | O(n²) |

The placement loop touches each cell once.
Trying every ordering of the numbers would cost O(n²!) time, while the stated walk gives the square at once.
