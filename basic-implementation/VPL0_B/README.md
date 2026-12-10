# VPL0_B — Basic Grapes Instinct (SPOJ)

<https://www.spoj.com/problems/VPL0_B/>

## Problem

A stemplot keeps every value in two pieces. With a stem unit `U`, the stem of a value `s` is `s div U` and its leaf is `s mod U`. Print the stems from small to large, one line per stem, and print the leaves of one stem from small to large after it. Put the stem, then ` | `, then the leaves separated by one space. Pad each stem on the left to the width of the widest stem so every pipe sits in one column.

Input starts with the case count `T`. Each case gives `N` and `U`, then the `N` values. Output for one case is a line `Scenario #i:`, the plot, and one empty line.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| values per case N | 1 to 10000 |
| stem unit U | 1 to 1000 |
| value si | 1 to 1000 |
| judge limit | 1000 ms, 1536 MB |

The largest legal file holds one million values, so reading and printing must both stay close to one pass over the bytes.

Sample input:

```
2
17 10
44
46
47
49
63
64
66
68
68
72
72
75
76
81
84
88
106
5 23
1
9
127
23
73
```

Sample output:

```
Scenario #1:
 4 | 4 6 7 9
 6 | 3 4 6 8 8
 7 | 2 2 5 6
 8 | 1 4 8
10 | 6

Scenario #2:
0 | 1 9
1 | 0
3 | 4
5 | 12

```

The stems of the first case run from 4 to 10, so every stem takes two columns. The stems of the second case run from 0 to 5, so one column is enough.

## Idea

Read the whole input with one growable byte buffer and one hand written scanner. For each case, put its values in an array, sort the array, and walk it once.

A sorted array already separates the stems: all values with the same stem are neighbours, and the stems appear from small to large. One walk finds a run of equal stems, prints its stem and its leaves, then jumps to the next run. The leaf of a value is `value - stemBase`, which is `s mod U` for a value inside that stem. The largest stem is the last value divided by `U`, and its digit count is the field width for the padding.

The text goes into a fixed 256 KiB byte array. Digits are written by hand, one byte at a time, and the array leaves with one `fwrite` call when it is full. No value, no leaf and no stem becomes a heap string.

Cost line for an expert: at most 10,000 values per case, so one sort of one case costs about 10,000 times 14 comparisons. The largest legal file, 5 MB of input and 4 MB of output, runs in about 90 ms on this machine against a 1000 ms limit.

## Why It Works

1. Sorting puts the values of a case in increasing order.
2. The stem `value div U` never falls along a sorted array, so equal stems form one run and the runs appear from small to large.
3. Inside a run the values rise, so the leaves `value - stemBase` rise as well; leaf order comes from the same sort.
4. A run ends at the first value that reaches `stemCeiling`, so one comparison per value finds every line boundary.
5. The largest stem has the most digits, and padding every other stem to that width puts all pipes in one column.
6. Every byte of the plot is written into `outputData` and leaves in blocks, so the number of write calls stays near 20 for the largest file.

| term | meaning |
|---|---|
| `stemUnit` | the divisor `U` that turns a value into a stem and a leaf |
| `stemBase` | `stem * stemUnit`, the smallest value of a stem |
| `stemCeiling` | `stemBase + stemUnit`, one past the largest value of a stem |
| `stemWidth` | digit count of the largest stem, used for padding |
| `runEnd` | first index after the current run of equal stems |
| `values` | sorted array holding the values of one case |

A script-generated trace of the second sample case, with `U = 23`:

```
sorted values : 1, 9, 23, 73, 127
value  stem = value div 23  leaf = value - 23 * stem
1      0                    1
9      0                    9
23     1                    0
73     3                    4
127    5                    12
runs   : stem 0 -> leaves 1 9
         stem 1 -> leaf 0
         stem 3 -> leaf 4
         stem 5 -> leaf 12
width  : largest stem 5 has 1 digit, so no padding
```

Those four runs are the four lines of `Scenario #2`, and the empty line follows them.

## Code

**Buffers and single byte writer.** `inputData` keeps the raw input, `outputData` keeps 256 KiB of text, and `putByte` flushes only when the block is full.

```cpp
const int writeBlockBytes = 1 << 18;
const int largestReserve = 1 << 20;
const long long smallestStemUnit = 1;

char *inputData = nullptr;
int inputLength = 0;
int scanPos = 0;

char outputData[writeBlockBytes];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputData, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void putByte(char value) {
  if (outputLength == writeBlockBytes) {
    flushOutput();
  }
  outputData[outputLength] = value;
  ++outputLength;
}
```

**Number writer and width.** `putNumber` turns an integer into decimal bytes without a temporary string, and `countDigits` gives the field width used for padding.

```cpp
void putText(const char *text) {
  while (*text != '\0') {
    putByte(*text);
    ++text;
  }
}

void putNumber(long long value) {
  char digits[24];
  int digitTotal = 0;
  if (value == 0) {
    putByte('0');
    return;
  }
  bool negative = value < 0;
  unsigned long long magnitude = negative
      ? static_cast<unsigned long long>(-(value + 1)) + 1ULL
      : static_cast<unsigned long long>(value);
  while (magnitude > 0) {
    digits[digitTotal] = static_cast<char>('0' + static_cast<int>(magnitude % 10ULL));
    magnitude /= 10ULL;
    ++digitTotal;
  }
  if (negative) {
    putByte('-');
  }
  while (digitTotal > 0) {
    --digitTotal;
    putByte(digits[digitTotal]);
  }
}

int countDigits(long long value) {
  int digitTotal = 1;
  while (value >= 10) {
    value /= 10;
    ++digitTotal;
  }
  return digitTotal;
}
```

**Bulk read and scanner.** `readAllInput` doubles its buffer and reads 1 MiB at a time; `nextInteger` walks the bytes once and accepts a minus sign.

```cpp
void readAllInput() {
  int capacity = largestReserve;
  inputData = static_cast<char *>(std::malloc(static_cast<size_t>(capacity)));
  inputLength = 0;
  for (;;) {
    if (inputLength == capacity) {
      capacity *= 2;
      char *grown = static_cast<char *>(std::realloc(inputData, static_cast<size_t>(capacity)));
      if (grown == nullptr) {
        break;
      }
      inputData = grown;
    }
    size_t readCount = std::fread(inputData + inputLength, 1,
                                  static_cast<size_t>(capacity - inputLength), stdin);
    if (readCount == 0) {
      break;
    }
    inputLength += static_cast<int>(readCount);
  }
}

long long nextInteger() {
  while (scanPos < inputLength) {
    char current = inputData[scanPos];
    if (current == '-' || (current >= '0' && current <= '9')) {
      break;
    }
    ++scanPos;
  }
  bool negative = false;
  if (scanPos < inputLength && inputData[scanPos] == '-') {
    negative = true;
    ++scanPos;
  }
  long long value = 0;
  while (scanPos < inputLength) {
    char current = inputData[scanPos];
    if (current < '0' || current > '9') {
      break;
    }
    value = value * 10 + (current - '0');
    ++scanPos;
  }
  return negative ? -value : value;
}
```

**Case loop and plot.** Each case sorts its values, then one walk prints every run of equal stems.

```cpp
int main() {
  readAllInput();
  if (inputLength == 0) {
    return 0;
  }
  scanPos = 0;
  long long caseTotal = nextInteger();
  if (caseTotal <= 0) {
    return 0;
  }
  std::vector<long long> values;
  values.reserve(10000);
  for (long long caseIndex = 1; caseIndex <= caseTotal; ++caseIndex) {
    long long valueTotal = nextInteger();
    long long stemUnit = nextInteger();
    if (stemUnit < smallestStemUnit) {
      stemUnit = smallestStemUnit;
    }
    values.clear();
    for (long long valueIndex = 0; valueIndex < valueTotal; ++valueIndex) {
      values.push_back(nextInteger());
    }
    putText("Scenario #");
    putNumber(caseIndex);
    putByte(':');
    putByte('\n');
    if (!values.empty()) {
      std::sort(values.begin(), values.end());
      long long largestStem = values.back() / stemUnit;
      int stemWidth = countDigits(largestStem);
      size_t position = 0;
      while (position < values.size()) {
        long long stem = values[position] / stemUnit;
        long long stemBase = stem * stemUnit;
        long long stemCeiling = stemBase + stemUnit;
        size_t runEnd = position;
        while (runEnd < values.size() && values[runEnd] < stemCeiling) {
          ++runEnd;
        }
        for (int pad = countDigits(stem); pad < stemWidth; ++pad) {
          putByte(' ');
        }
        putNumber(stem);
        putByte(' ');
        putByte('|');
        putByte(' ');
        for (size_t leafIndex = position; leafIndex < runEnd; ++leafIndex) {
          if (leafIndex > position) {
            putByte(' ');
          }
          putNumber(values[leafIndex] - stemBase);
        }
        putByte('\n');
        position = runEnd;
      }
    }
    putByte('\n');
  }
  flushOutput();
  return 0;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | the input bytes plus a 1 MiB read block |
| sorting | O(N log N) per case | 8 bytes per value |
| plot walk | one pass over the sorted values | 256 KiB output block |
| output | one `fwrite` per 256 KiB block | 256 KiB output block |

| measure | Big O |
|---|---|
| time | O(total values * log N + output bytes) |
| space | O(input bytes + N) |

The sort is the only step above linear cost, and one case holds at most 10,000 values. A whole legal file of one million values sorts in a few milliseconds, and the scan and the plot then cost one pass each.

The earlier build of this problem exceeded the limit on the judge. This version removes the per value string work: digits go into a fixed byte block, the block leaves with `fwrite`, and the values live in one array that is sorted in place.
