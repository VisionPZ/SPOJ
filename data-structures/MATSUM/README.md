# MATSUM — Matrix Summation (SPOJ)

<https://www.spoj.com/problems/MATSUM/>

## Problem

Keep an N × N matrix of numbers under two commands: set one cell to a value, and print the sum of every cell inside an axis-aligned rectangle.

Input starts with test count T. Each case gives N, then commands `SET x y num`, `SUM x1 y1 x2 y2` and `END`. Coordinates are 0-based. Output prints one integer per SUM command and a blank line after each test case.

| item | bound |
|---|---|
| matrix side N | 1 ≤ N ≤ 1024 |
| coordinates | 0 ≤ x, y < N |
| rectangle | x1 ≤ x2 and y1 ≤ y2 |
| each SUM answer | fits a signed 32-bit integer |
| test cases T | not specified |
| judge limits | 1.029 s, 1536 MB, 30000 B source |

A two-dimensional Fenwick tree updates a cell and reads a rectangle prefix in O(log² N) without revisiting every row.

Sample in, sample out:

```
1
4
SET 0 0 1
SUM 0 0 3 3
SET 2 2 12
SUM 2 2 2 2
SUM 2 2 3 3
SUM 0 0 2 2
END
```

```
1
12
12
13

```

## Idea

Track every cell's contribution through a grid of nested BITs, like marking a map cell and having every address book that covers it update its own total in 10 steps.

The algorithm uses a 2D Fenwick tree (Binary Indexed Tree): each row is a BIT, and each cell of the row BIT holds another BIT for columns. A SET computes the `delta` against the stored value, walks the row BIT (`O(log N)`), and for each row step walks the column BIT (`O(log N)`), for `O(log² N)` per operation. A SUM computes the rectangle via inclusion–exclusion on four prefix queries. Cell values and totals live in 64-bit integers, because one SET can jump between the two ends of the 32-bit range.

Looping over every cell in the rectangle for every SUM command costs `O(N²)` per query and times out at 1024² × Q steps.

## Why It Works

Four facts explain the 2D Fenwick tree.

1. A 1D Fenwick tree stores prefix sums in `log N` slots per index, walking up (update) or down (query) by `lowbit = i & -i`.
2. A 2D Fenwick tree nests one tree inside another: the outer BIT indexes rows, and each row slot holds a BIT that indexes columns.
3. `prefixSum(x, y)` returns the sum of `[1..x] × [1..y]` by walking row BIT down and, at each step, walking the column BIT down.
4. Rectangle `[(x1,y1),(x2,y2)]` is computed as `prefixSum(x2,y2) − prefixSum(x1−1,y2) − prefixSum(x2,y1−1) + prefixSum(x1−1,y1−1)`.

Check the sample after `SET 0 0 1` on a 4×4 matrix:

| row | col | tree    | prefix(3,3) |
|-----|-----|---------|-------------|
| 1   | 1   | +1      | 1           |
| 1   | 2   | +1      | 1           |
| 1   | 4   | +1      | 1           |
| 2   | 1   | +1      | 1           |
| 2   | 2   | +1      | 1           |
| 2   | 4   | +1      | 1           |
| 4   | 1   | +1      | 1           |
| 4   | 2   | +1      | 1           |
| 4   | 4   | +1      | 1           |

After `SET 2 2 12`, the tree adds 12 at `(3,3)`, and `prefixSum(3,3)` returns 1 + 12 = 13. Rectangle `(0,0)-(2,2)` = `prefixSum(3,3) − 0 − 0 + 0` = 13.

## Code

**Digit scanner.** Skips whitespace, handles an optional minus sign, then accumulates digits into a 64-bit value:

```cpp
long long nextInt(const char* inputData, int& scanPos) {
  long long value = 0;
  int sign = 1;
  while (inputData[scanPos] <= ' ' && inputData[scanPos] != '\0')
    scanPos = scanPos + 1;
  if (inputData[scanPos] == '-') {
    sign = -1;
    scanPos = scanPos + 1;
  }
  while (inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + inputData[scanPos] - 48;
    scanPos = scanPos + 1;
  }
  return value * sign;
}
```

One pass through the input buffer, no allocation per token.

**2D Fenwick update.** Walks row indices by `lowbit`, and for each row walks column indices by `lowbit`:

```cpp
void addTree(int x, int y, long long delta) {
  int ix = x;
  while (ix <= tableSize) {
    int iy = y;
    while (iy <= tableSize) {
      fenwickTree[ix][iy] = fenwickTree[ix][iy] + delta;
      iy = iy + (iy & -iy);
    }
    ix = ix + (ix & -ix);
  }
}
```

Each call touches at most `log₂(1024)² = 100` tree slots.

**2D Fenwick prefix sum.** Walks row and column indices downward:

```cpp
long long prefixSum(int x, int y) {
  long long total = 0;
  int ix = x;
  while (ix > 0) {
    int iy = y;
    while (iy > 0) {
      total = total + fenwickTree[ix][iy];
      iy = iy - (iy & -iy);
    }
    ix = ix - (ix & -ix);
  }
  return total;
}
```

**Rectangle sum via inclusion–exclusion.** Four prefix reads answer any rectangle:

```cpp
long long rangeSum(int x1, int y1, int x2, int y2) {
  return prefixSum(x2, y2) - prefixSum(x1 - 1, y2) - prefixSum(x2, y1 - 1) + prefixSum(x1 - 1, y1 - 1);
}
```

**Whole-input reader.** Reads stdin in 64 KiB blocks into a growing byte vector, so a legal input larger than one fixed buffer is never cut short. The final zero byte terminates every scan:

```cpp
  std::vector<char> inputBytes;
  inputBytes.reserve(1 << 20);
  char readBlock[readBlockBytes];
  size_t got = 0;
  while ((got = fread(readBlock, 1, sizeof(readBlock), stdin)) > 0)
    inputBytes.insert(inputBytes.end(), readBlock, readBlock + got);
  inputBytes.push_back('\0');
  const char* inputData = inputBytes.data();
  int inputLength = (int)inputBytes.size() - 1;
```

**Case reset.** Each case clears the used square of both grids row by row:

```cpp
    tableSize = (int)nextInt(inputData, scanPos);
    for (int row = 0; row <= tableSize; row = row + 1) {
      memset(fenwickTree[row], 0, sizeof(long long) * (tableSize + 1));
      memset(currentMatrix[row], 0, sizeof(long long) * (tableSize + 1));
    }
```

**Command dispatch.** The first letter selects SET, SUM or END; `SE` is SET and `SU` is SUM, so one check separates them:

```cpp
    while (scanPos < inputLength) {
      char command = inputData[scanPos];
      if (command == 'S') {
        if (inputData[scanPos + 1] == 'E') {
          scanPos = scanPos + 3;
          int x = (int)nextInt(inputData, scanPos) + 1;
          int y = (int)nextInt(inputData, scanPos) + 1;
          long long value = nextInt(inputData, scanPos);
          long long delta = value - currentMatrix[x][y];
          currentMatrix[x][y] = value;
          addTree(x, y, delta);
        } else {
          scanPos = scanPos + 3;
          int x1 = (int)nextInt(inputData, scanPos) + 1;
          int y1 = (int)nextInt(inputData, scanPos) + 1;
          int x2 = (int)nextInt(inputData, scanPos) + 1;
          int y2 = (int)nextInt(inputData, scanPos) + 1;
          appendNumber(rangeSum(x1, y1, x2, y2));
        }
      } else if (command == 'E') {
        scanPos = scanPos + 3;
        appendNewline();
        break;
      } else {
        scanPos = scanPos + 1;
      }
    }
```

**Block output writer.** Flushes before a line would cross the 128 KiB block, so no write lands outside the buffer:

```cpp
void appendNumber(long long value) {
  if (outputPos + maxNumberBytes > flushBlockBytes)
    flushOutput();
  if (value < 0) {
    outputBuffer[outputPos] = '-';
    outputPos = outputPos + 1;
    value = -value;
  }
  char digits[20];
  int digitCount = 0;
  if (value == 0) {
    digits[digitCount] = '0';
    digitCount = digitCount + 1;
  } else {
    while (value > 0) {
      digits[digitCount] = (char)(value % 10) + 48;
      digitCount = digitCount + 1;
      value = value / 10;
    }
  }
  while (digitCount > 0) {
    digitCount = digitCount - 1;
    outputBuffer[outputPos] = digits[digitCount];
    outputPos = outputPos + 1;
  }
  outputBuffer[outputPos] = '\n';
  outputPos = outputPos + 1;
}
```

`appendNewline()` flushes on the same rule, so the blank line after each test case costs one byte.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| case setup | O(N²) array clear | 2 × (N+1)² 8-byte entries |
| SET command | O(log² N) nested BIT walks | constant |
| SUM command | O(log² N) nested BIT walks, 4 calls | constant |
| output write | one write per 128 KiB block | 128 KiB |

| measure | Big O |
|---|---|
| time | O(T × (N² + Q × log² N)) |
| space | O(N²) for the two flat grids, about 16 MB at N = 1024 |

A naive scan of every cell in the rectangle per query costs O(N²) per SUM, while the 2D Fenwick tree settles every update and query in O(log² N).
