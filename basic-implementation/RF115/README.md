# RF115 — CAOS GRADO 11 (SPOJ)

<https://www.spoj.com/problems/RF115/>

## Problem

Fill a square grid so that the cell in row `i` and column `j` holds `i + j - k`, then print the grid with its total, its largest value, and its smallest value.

The input holds exactly two integers: the side length `d` and the category number `k`. A negative `k` is allowed. For that pair, print `d` rows of `d` space-separated values. After the rows, print the total, the largest value, and the smallest value, each on its own line.

| item | bound |
|---|---|
| dimension `d` | stated as a side length; practical maximum covered here is 1500 |
| category `k` | any 32-bit integer, negative values allowed |
| output size | about `d × d` numbers |
| judge limit | 1000 ms, 1536 MB |
| source limit | 50000 bytes |

The dimension controls both the loop count and the printed size.

Sample input:

```text
5 1
```

Sample output:

```text
-1 0 1 2 3
0 1 2 3 4
1 2 3 4 5
2 3 4 5 6
3 4 5 6 7
75
7
-1
```

## Idea

Think of the grid as distances measured from a fixed corner: every step right or down adds one, and the category slides the whole grid by the same amount.

The program streams one row at a time, printing each cell and updating a running total, maximum, and minimum. Each cell costs constant time. Storing the grid would add a second pass and O(d²) memory for no benefit.

The formula is the whole algorithm; the work is already laid out by the row and column indices.

## Why It Works

1. Cell `(i, j)` equals `i + j - k` by the statement formula.
2. Row and column indices run from 0 through `d - 1`.
3. Adding every cell gives the matrix total.
4. The bottom-right cell is the largest, because both indices are largest there.
5. The top-left cell is the smallest, because both indices are zero there.
6. A negative category shifts every cell up; the same two corner facts still hold.

| term | meaning |
|---|---|
| `dimensionValue` | side length of the square matrix |
| `categoryValue` | value subtracted from every cell |
| `cellValue` | value computed for one row and column |
| `totalSum` | running sum of all cells |
| `largestValue` | largest cell seen so far |
| `smallestValue` | smallest cell seen so far |

A script trace from `gen.py --trace`:

```text
d=5 k=1 sum=75 max=7 min=-1
d=1 k=20 sum=-20 max=-20 min=-20
d=4 k=2 sum=16 max=4 min=-2
```

The trace matches all three statement examples.

## Code

**Whole-stream input and sign-aware scanner.** One buffer holds the two integers, and the scanner accepts a minus sign.

```cpp
static std::string readInputBytes() {
  std::string data;
  char chunk[65536];
  size_t got;
  while ((got = std::fread(chunk, 1, sizeof(chunk), stdin)) > 0) {
    data.append(chunk, got);
  }
  return data;
}

static bool nextInt64(const std::string &data, size_t &pos, long long &value) {
  while (pos < data.size() && data[pos] != '-' && (data[pos] < '0' || data[pos] > '9')) {
    pos++;
  }
  if (pos >= data.size()) {
    return false;
  }
  bool negative = false;
  if (data[pos] == '-') {
    negative = true;
    pos++;
  }
  unsigned long long acc = 0;
  while (pos < data.size() && data[pos] >= '0' && data[pos] <= '9') {
    acc = acc * 10ULL + static_cast<unsigned long long>(data[pos] - '0');
    pos++;
  }
  value = negative ? -static_cast<long long>(acc) : static_cast<long long>(acc);
  return true;
}
```

The whole stream is read once, so a line read does not repeat.
The minus branch is required because the category can be negative.
Accumulating in `unsigned long long` avoids signed overflow on extreme negative inputs.

**Buffered output.** One buffer holds text until 128 KiB, then writes it in a block.

```cpp
static void appendBytes(std::string &outputBuffer, const char *text, size_t len) {
  outputBuffer.append(text, len);
  if (static_cast<int>(outputBuffer.size()) >= flushBlockBytes) {
    std::fwrite(outputBuffer.data(), 1, outputBuffer.size(), stdout);
    outputBuffer.clear();
  }
}
```

The buffer is reused with `clear()` instead of allocating a new string.
Flushing at 128 KiB keeps memory bounded.
The final write after the driver sends the remainder.

**Matrix driver.** Two flat loops print each row and keep the three running values.

```cpp
  if (nextInt64(inputData, scanPos, dimensionValue) &&
      dimensionValue > 0 &&
      nextInt64(inputData, scanPos, categoryValue)) {
    int dimension = static_cast<int>(dimensionValue);
    long long totalSum = 0;
    long long largestValue = -1000000000000LL;
    long long smallestValue = 1000000000000LL;
    for (int rowIndex = 0; rowIndex < dimension; rowIndex++) {
      for (int columnIndex = 0; columnIndex < dimension; columnIndex++) {
        if (columnIndex != 0) {
          appendChar(outputBuffer, ' ');
        }
        long long cellValue = static_cast<long long>(rowIndex) +
                              static_cast<long long>(columnIndex) - categoryValue;
        appendLong(outputBuffer, cellValue);
        totalSum += cellValue;
        if (cellValue > largestValue) {
          largestValue = cellValue;
        }
        if (cellValue < smallestValue) {
          smallestValue = cellValue;
        }
      }
      appendChar(outputBuffer, '\n');
    }
    appendLong(outputBuffer, totalSum);
    appendChar(outputBuffer, '\n');
    appendLong(outputBuffer, largestValue);
    appendChar(outputBuffer, '\n');
    appendLong(outputBuffer, smallestValue);
    appendChar(outputBuffer, '\n');
  }
```

A leading space is written only for columns after the first.
Indices are cast to 64-bit values before subtraction, so a negative category cannot overflow.
The three trailing lines follow the matrix.

## Complexity

The cost splits into input, the matrix loop, and output.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | one input string |
| matrix loop | one visit per cell | three running values |
| output | one line per row plus three lines | 128 KiB block |

| measure | Big O |
|---|---|
| time | O(d²) |
| space | O(1) extra beyond the input and output buffers |

The naive method stores the grid, so it needs O(d²) memory and a second pass; the streaming loop needs neither.
