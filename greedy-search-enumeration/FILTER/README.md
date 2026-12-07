# FILTER — Median Filter (SPOJ)

<https://www.spoj.com/problems/FILTER/>

## Problem

Each input picture is a *filtered* picture: every cell of it was produced by a majority vote over a `3x3` window of some hidden original picture. The window follows the border rule "repeat the nearest real cell", so the nine window slots always pick real cells, and a cell turns black when at least five slots are black.

For a filtered picture, collect every original picture that the filter maps onto it, look at the number of black cells in each of those originals, and print the largest count minus the smallest count. When no original picture can produce the filtered picture, print `Impossible`.

A case starts with `W H`, followed by `H` lines of `W` characters drawn from `#` and `.`. A line `0 0` ends the input, and answers are printed as `Case X: difference`.

| item | bound |
|---|---|
| width W | 1 to 8 |
| height H | 1 to 8 |
| cases | until the `0 0` line |
| judge limit | 3567 ms, 1536 MB |

Sample input:

```
5 5
#####
#####
#####
#####
#####
4 4
####
####
####
####
4 4
#...
....
....
...#
4 4
.#.#
#.#.
.#.#
#.#.
0 0
```

Sample output:

```
Case 1: 10
Case 2: 6
Case 3: 2
Case 4: Impossible
```

## Idea

Treat one row of the original picture as a bitmask and lay the picture down one row at a time. The filter output for a row is fixed by that row and its two neighbors, because the border rule only repeats rows 0 and `H-1`. A state therefore holds the last two rows, and the state count is at most `2^(2w)` for a working row width `w`.

The sum under one window column is the three-cell count of the upper row plus the three-cell count of the middle row plus the three-cell count of the lower row. For a fixed pair of rows the first two counts add up to a value from 0 to 6, so every column falls into one of five classes: at least five (no lower row can spoil it), exactly four (the lower row needs one black cell), three (needs two), two (needs three), or at most one (no lower row can fix it). Four 8-bit masks store those classes, one byte per class, and the four masks pack into a single 32-bit code.

Rows that share a pair code behave the same for every lower row, so the program numbers the codes once per width and stores, for each target filtered row and each code, the flat list of lower rows that produce that filtered row. Every case with the same width reuses those lists. Costs are added only for the lower row, so one 16-bit state word holds the cheapest and the most expensive black count that reach a row pair, and one row sweep updates both.

Wide pictures are transposed first. The filter is symmetric under transposition and the black count is unchanged, so the working row width becomes `min(W, H)`.

A script that enumerated all `2^16` originals behind the third sample picture found `59` of them. Their black counts run from `4` to `6`, and `6 - 4 = 2` is the printed difference.

## Why It Works

1. A filtered cell is black when at least five of its nine window cells are black.
2. Border repetition makes a window row depend on three nearby real rows only.
3. A row contributes a 3-bit count per column, so a column of the pair sum has five classes.
4. The class of a row pair fixes which lower rows keep the requested filtered cell.
5. Two stored rows are enough state: a third row is chosen, checked, and then becomes part of the next state.
6. Cheapest and most expensive counts travel on their own, because the future choices depend on the row pair, not on the cost so far.
7. The last row repeats itself downward, so the closing check treats the middle row as its own lower row, and a height of one repeats a single row three times.
8. Transposing a picture keeps the answer and shrinks the row width to `min(W, H)`.
9. A row pair that no original reaches is dropped, and an empty reachable set ends the case as `Impossible`.

| term | meaning |
|---|---|
| `WidthTable` | per-width tables shared by every case |
| `classOfPair` | 32-bit pair code of every row pair |
| `lowerInfo` | start and length of the lower-row list per target row and code |
| `lowerList` | flat lower-row lists, each entry a row plus its black count |
| `firstState` | row pairs that fix the first filtered row |
| `currentValues` | packed cheapest and most expensive count per row pair |
| `currentActive` | row pairs reached by the current sweep |

## Code

**Input and output.** The whole stream is read once, digits are scanned by hand, and answers go out through one 128 KiB block.

```cpp
static void LoadInput() {
  size_t capacity = 1u << 20;
  size_t used = 0;
  char *block = static_cast<char *>(std::malloc(capacity));
  for (;;) {
    size_t got = std::fread(block + used, 1, capacity - used, stdin);
    used += got;
    if (used < capacity) break;
    capacity <<= 1;
    block = static_cast<char *>(std::realloc(block, capacity));
  }
  inputBlock = block;
  inputLength = used;
}

static int ReadInt() {
  size_t position = inputPosition;
  while (position < inputLength &&
         (inputBlock[position] < '0' || inputBlock[position] > '9')) {
    ++position;
  }
  int value = 0;
  while (position < inputLength && inputBlock[position] >= '0' &&
         inputBlock[position] <= '9') {
    value = value * 10 + (inputBlock[position] - '0');
    ++position;
  }
  inputPosition = position;
  return value;
}

static uint32_t ReadRow(int width) {
  size_t position = inputPosition;
  while (position < inputLength &&
         static_cast<unsigned char>(inputBlock[position]) <= 32) {
    ++position;
  }
  uint32_t rowMask = 0;
  for (int column = 0; column < width; ++column) {
    if (inputBlock[position] == '#') {
      rowMask |= 1u << column;
    }
    ++position;
  }
  inputPosition = position;
  return rowMask;
}
```

**Column masks.** Every row gets three masks that mark the columns whose 3-cell window reaches one, two, or three black cells.

```cpp
  std::vector<uint8_t> windowCount(static_cast<size_t>(rowCount) * width);
  for (int row = 0; row < rowCount; ++row) {
    int oneMask = 0;
    int twoMask = 0;
    int threeMask = 0;
    for (int column = 0; column < width; ++column) {
      const int left = column > 0 ? column - 1 : 0;
      const int right = column + 1 < width ? column + 1 : width - 1;
      const int total = ((row >> left) & 1) + ((row >> column) & 1) +
                        ((row >> right) & 1);
      windowCount[static_cast<size_t>(row) * width + column] =
          static_cast<uint8_t>(total);
      if (total >= 1) oneMask |= 1 << column;
      if (total >= 2) twoMask |= 1 << column;
      if (total >= 3) threeMask |= 1 << column;
    }
    table.atLeastOne[row] = static_cast<uint8_t>(oneMask);
    table.atLeastTwo[row] = static_cast<uint8_t>(twoMask);
    table.atLeastThree[row] = static_cast<uint8_t>(threeMask);
```

**Pair codes.** A row pair keeps one byte per column class, so a whole pair fits in one 32-bit code.

```cpp
  const size_t pairCount = static_cast<size_t>(rowCount) * rowCount;
  std::vector<uint32_t> pairCode(pairCount, 0);
  for (int upper = 0; upper < rowCount; ++upper) {
    const uint8_t *upperCounts =
        &windowCount[static_cast<size_t>(upper) * width];
    for (int middle = 0; middle < rowCount; ++middle) {
      const uint8_t *middleCounts =
          &windowCount[static_cast<size_t>(middle) * width];
      int fiveMask = 0;
      int fourMask = 0;
      int threeMask = 0;
      int twoMask = 0;
      for (int column = 0; column < width; ++column) {
        const int total =
            static_cast<int>(upperCounts[column]) + middleCounts[column];
        if (total >= 5) {
          fiveMask |= 1 << column;
        } else if (total == 4) {
          fourMask |= 1 << column;
        } else if (total == 3) {
          threeMask |= 1 << column;
        } else if (total == 2) {
          twoMask |= 1 << column;
        }
      }
      pairCode[static_cast<size_t>(upper) * rowCount + middle] =
          static_cast<uint32_t>(fiveMask) |
          (static_cast<uint32_t>(fourMask) << 8) |
          (static_cast<uint32_t>(threeMask) << 16) |
          (static_cast<uint32_t>(twoMask) << 24);
    }
  }
```

**Shared lower-row lists.** Equal codes collapse, and for every target filtered row each code stores the lower rows that produce it.

```cpp
  std::vector<uint32_t> codes(pairCode);
  std::sort(codes.begin(), codes.end());
  codes.erase(std::unique(codes.begin(), codes.end()), codes.end());
  const int classCount = static_cast<int>(codes.size());
  table.classCount = classCount;
  table.classCode = codes;
  table.classOfPair.resize(pairCount);
  for (size_t index = 0; index < pairCount; ++index) {
    table.classOfPair[index] = static_cast<uint16_t>(
        std::lower_bound(codes.begin(), codes.end(), pairCode[index]) -
        codes.begin());
  }
  std::vector<uint32_t> classCounts(static_cast<size_t>(256) * classCount, 0);
  std::vector<int> totals(256, 0);
  for (int classId = 0; classId < classCount; ++classId) {
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      ++classCounts[static_cast<size_t>(filtered) * classCount + classId];
    }
  }
  for (int filtered = 0; filtered < 256; ++filtered) {
    int total = 0;
    for (int classId = 0; classId < classCount; ++classId) {
      total += static_cast<int>(
          classCounts[static_cast<size_t>(filtered) * classCount + classId]);
    }
    totals[filtered] = total;
  }
  std::vector<uint32_t> sliceStart(257, 0);
  for (int filtered = 0; filtered < 256; ++filtered) {
    sliceStart[filtered + 1] = sliceStart[filtered] + totals[filtered];
  }
  table.lowerInfo.assign(static_cast<size_t>(256) * classCount, 0);
  for (int filtered = 0; filtered < 256; ++filtered) {
    uint32_t start = sliceStart[filtered];
    for (int classId = 0; classId < classCount; ++classId) {
      const uint32_t count =
          classCounts[static_cast<size_t>(filtered) * classCount + classId];
      table.lowerInfo[static_cast<size_t>(filtered) * classCount + classId] =
          (start << 9) | count;
      start += count;
    }
  }
  table.lowerList.resize(sliceStart[256], 0);
  std::vector<uint32_t> cursors(table.lowerInfo.size(), 0);
  for (size_t index = 0; index < cursors.size(); ++index) {
    cursors[index] = table.lowerInfo[index] >> 9;
  }
  for (int classId = 0; classId < classCount; ++classId) {
    const uint32_t code = codes[classId];
    const uint32_t fiveMask = code & 255u;
    const uint32_t fourMask = (code >> 8) & 255u;
    const uint32_t threeMask = (code >> 16) & 255u;
    const uint32_t twoMask = (code >> 24) & 255u;
    for (int lower = 0; lower < rowCount; ++lower) {
      const int filtered = static_cast<int>(
          fiveMask | (fourMask & table.atLeastOne[lower]) |
          (threeMask & table.atLeastTwo[lower]) |
          (twoMask & table.atLeastThree[lower]));
      uint32_t &cursor =
          cursors[static_cast<size_t>(filtered) * classCount + classId];
      table.lowerList[cursor] =
          static_cast<uint16_t>(lower | (bitCounts[lower] << 8));
      ++cursor;
    }
  }
```

**Row sweep.** Each reachable row pair walks the lower rows of one target row and packs the new cheapest and dearest counts.

```cpp
  for (int rowIndex = 1; rowIndex <= height - 2; ++rowIndex) {
    const uint32_t target = filteredRows[rowIndex];
    const uint32_t *infoRow =
        table.lowerInfo.data() + static_cast<size_t>(target) * classCount;
    const uint16_t *listBase = table.lowerList.data();
    int nextCount = 0;
    for (int index = 0; index < currentCount; ++index) {
      const int state = currentActive[index];
      const int packed = currentValues[state];
      const int classId = classOfPair[state];
      const uint32_t info = infoRow[classId];
      const uint16_t *lowerPtr = listBase + (info >> 9);
      const int lowerCount = static_cast<int>(info & 511u);
      const int nextBase = (state & rowMask) << width;
      uint16_t *slotBase = nextValues + nextBase;
      const int low = packed & 255;
      const int high = packed >> 8;
      for (int step = 0; step < lowerCount; ++step) {
        const int packedLower = lowerPtr[step];
        const int lower = packedLower & 255;
        const int cost = packedLower >> 8;
        uint16_t *slot = slotBase + lower;
        const int value = *slot;
        const int slotLow = value & 255;
        const int slotHigh = value >> 8;
        const int candidateLow = low + cost;
        const int candidateHigh = high + cost;
        *slot = static_cast<uint16_t>(
            (candidateLow < slotLow ? candidateLow : slotLow) |
            ((candidateHigh > slotHigh ? candidateHigh : slotHigh) << 8));
        if (value == unreachableValue) {
          nextActive[nextCount++] = nextBase + lower;
        }
      }
    }
    for (int index = 0; index < currentCount; ++index) {
      currentValues[currentActive[index]] =
          static_cast<uint16_t>(unreachableValue);
    }
    if (nextCount == 0) return -1;
    uint16_t *valueSwap = currentValues;
    currentValues = nextValues;
    nextValues = valueSwap;
    int *activeSwap = currentActive;
    currentActive = nextActive;
    nextActive = activeSwap;
    currentCount = nextCount;
```

**Closing check.** The last filtered row is tested with the middle row repeated downward, and the cheapest and most expensive survivors give the answer.

```cpp
  int bestLow = 1000;
  int bestHigh = -1;
  const uint32_t target = filteredRows[height - 1];
  for (int index = 0; index < currentCount; ++index) {
    const int state = currentActive[index];
    const uint32_t code = classCode[classOfPair[state]];
    const int lower = state & rowMask;
    const int filtered = static_cast<int>(
        (code & 255u) | ((code >> 8) & 255u & atLeastOne[lower]) |
        ((code >> 16) & 255u & atLeastTwo[lower]) |
        ((code >> 24) & 255u & atLeastThree[lower]));
    if (static_cast<uint32_t>(filtered) != target) continue;
    const int packed = currentValues[state];
    const int low = packed & 255;
    const int high = packed >> 8;
    if (low < bestLow) bestLow = low;
    if (high > bestHigh) bestHigh = high;
  }
  for (int index = 0; index < currentCount; ++index) {
    currentValues[currentActive[index]] =
        static_cast<uint16_t>(unreachableValue);
  }
```

**Case driver.** The driver transposes wide pictures, builds a width table on first use, and prints one line per case.

```cpp
  for (;;) {
    const int width = ReadInt();
    const int height = ReadInt();
    if (width == 0 && height == 0) break;
    for (int row = 0; row < height; ++row) {
      filteredRows[row] = ReadRow(width);
    }
    int sweepWidth = width;
    int sweepHeight = height;
    if (width > height) {
      uint32_t transposed[8];
      for (int column = 0; column < width; ++column) {
        uint32_t mask = 0;
        for (int row = 0; row < height; ++row) {
          if ((filteredRows[row] >> column) & 1u) mask |= 1u << row;
        }
        transposed[column] = mask;
      }
      for (int column = 0; column < width; ++column) {
        filteredRows[column] = transposed[column];
      }
      sweepWidth = height;
      sweepHeight = width;
    }
    WidthTable &table = widthTables[sweepWidth];
    if (!table.ready) BuildTable(table, sweepWidth);
    const int result = SolveCase(table, sweepHeight, filteredRows);
    char line[32];
    std::memcpy(line, "Case ", 5);
    int length = 5 + WriteNumber(line + 5, caseNumber);
    line[length++] = ':';
    line[length++] = ' ';
    if (result < 0) {
      std::memcpy(line + length, "Impossible\n", 11);
      length += 11;
    } else {
      length += WriteNumber(line + length, result);
      line[length++] = '\n';
    }
```

## Complexity

Let `w = min(W, H)`, let `R = 2^w`, and let K be the number of distinct row-pair codes for that width. Width eight gives `R = 256` and `K = 5777`.

| phase | time | space |
|---|---|---|
| table build | `O(R^2 * w + K * R)` | `O(K * R)` |
| first row | one pass over the row pairs of the first filtered row | `O(R^2)` |
| one row sweep | one pass over the reachable pairs and their lower rows | `O(R^2)` |
| case | `H` row sweeps | four state buffers of `2^16` words |
| output | one buffered line per case | 128 KiB block |

| measure | Big O |
|---|---|
| time per width | `O(2^(2w) * w + K * 2^w)` |
| time per case | `O(H * E)` where E counts reachable pair and lower-row matches, at most `2^(3w)` |
| space | `O(K * 2^w)` for the lists plus `O(2^(2w))` for the state buffers |

Width eight stores `1,478,912` lower-row entries. The widest single target row walks about `850,000` matches, and the common rows walk far fewer.
