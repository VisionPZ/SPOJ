# G11_4 — Digits Count (SPOJ)

<https://www.spoj.com/problems/G11_4/>

## Problem

Diana writes every integer from the smaller endpoint through the larger endpoint
in base 10 without leading zeros. Count how many times each digit appears across
that whole list.

Each test case is one line with two integers. The problem header allows values
from 1 through 100000000, and the judge can present the two endpoints in either
order, so the code orders them first. A line with two zeros ends the input.
Print ten counts on one line, for digits 0 through 9 in order.

| Item | Bound |
|---|---|
| Endpoints | 1 to 100000000 |
| Test cases | until the 0 0 line |
| Judge limit | 1000 ms |
| Judge language | C++ is enabled on the judge; Nim is not |

Counting every written integer cannot work near the upper endpoint.

Sample input:

```
1 9
12 321
5987 6123
12345678 12345679
0 0
```

Sample output:

```
0 1 1 1 1 1 1 1 1 1
61 169 163 83 61 61 61 61 61 61
134 58 28 24 23 36 147 24 27 47
0 2 2 2 2 2 2 2 1 1
```

## Idea

Think of house numbers on a long street, where each digit position has a rhythm.

Fix a position and count how often a chosen digit fills it.
Smaller leading digits leave all lower positions free.
Equal leading digits leave a bounded suffix.
The count from the smaller endpoint through the larger endpoint is the count
through the larger endpoint minus the count through one less than the smaller.

Position counting replaces millions of written integers with a few arithmetic steps.

## Why It Works

1. The count from the smaller endpoint through the larger endpoint equals the
   count through the larger endpoint minus the count through one less than the
   smaller endpoint.
2. Shorter numbers contribute fixed counts based on their digit length.
3. A smaller leading digit frees all remaining positions, giving 10 raised to
   that remainder.
4. An equal leading digit leaves only the numeric suffix available.

| Term | Meaning |
|---|---|
| `countThrough` | returns ten counts for the range 1 through a limit |
| `remainingPositions` | positions still free after the current digit |
| `suffixValue` | numeric value of digits after the current one |

Every position contributes an exact block of counts, so the sum is exact.

Script-generated example:

```
9 0 1 1 1 1 1 1 1 1 1
99 9 20 20 20 20 20 20 20 20 20
100 11 21 20 20 20 20 20 20 20 20
```

Each line starts with a limit, then lists the ten counts for 1 through that
limit. For limit 9 the digit 0 is absent and each digit 1 through 9 appears once.
For limit 99 the digit 0 appears nine times and each other digit appears twenty
times. For limit 100 the extra number adds two zeros and one one, so zero rises
to eleven and one rises to twenty-one.

## Code

**Setup and scanner.** This block declares the shared tables and reads one
non-negative integer at a time.

```cpp
#include <cstddef>
#include <cstdio>
#include <string>

static const std::size_t inputChunkBytes = 65536;
static const std::size_t flushBlockBytes = 1 << 17;
static const int digitZeroCode = 48;

static long long powersOfTen[19];
static char outputBuffer[1 << 17];
static std::size_t outputLength = 0;

bool readNextValue(const std::string &inputData, std::size_t &scanPos, long long &value) {
  while (scanPos < inputData.size() &&
         (inputData[scanPos] < '0' || inputData[scanPos] > '9')) {
    ++scanPos;
  }
  if (scanPos >= inputData.size()) {
    return false;
  }
  value = 0;
  while (scanPos < inputData.size() &&
         inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + static_cast<long long>(inputData[scanPos] - '0');
    ++scanPos;
  }
  return true;
}
```

`readNextValue` skips non-digits and builds a 64-bit value.
`powersOfTen` holds 10 raised to exponents up to 18.

**Counting function.** This block counts digits from one up to a given limit.

```cpp
void countThrough(long long limit, long long counts[10]) {
  for (int digit = 0; digit < 10; ++digit) {
    counts[digit] = 0;
  }
  if (limit < 1) {
    return;
  }
  int boundDigits[20];
  int digitCount = 0;
  long long remaining = limit;
  while (remaining > 0) {
    boundDigits[digitCount] = static_cast<int>(remaining % 10);
    ++digitCount;
    remaining /= 10;
  }
  for (int length = 1; length < digitCount; ++length) {
    for (int digit = 1; digit <= 9; ++digit) {
      counts[digit] += powersOfTen[length - 1];
    }
    if (length >= 2) {
      long long extra = static_cast<long long>(length - 1) * 9LL * powersOfTen[length - 2];
      for (int digit = 0; digit <= 9; ++digit) {
        counts[digit] += extra;
      }
    }
  }
  for (int position = 0; position < digitCount; ++position) {
    int remainingPositions = digitCount - position - 1;
    int currentDigit = boundDigits[digitCount - 1 - position];
    int smallestDigit = (position == 0) ? 1 : 0;
    for (int smallerDigit = smallestDigit; smallerDigit < currentDigit; ++smallerDigit) {
      counts[smallerDigit] += powersOfTen[remainingPositions];
      if (remainingPositions >= 1) {
        long long extra = static_cast<long long>(remainingPositions) *
                          powersOfTen[remainingPositions - 1];
        for (int digit = 0; digit <= 9; ++digit) {
          counts[digit] += extra;
        }
      }
    }
    long long suffixValue = limit % powersOfTen[remainingPositions];
    counts[currentDigit] += suffixValue + 1;
  }
}
```

The first loop handles all shorter digit lengths.
The second loop splits each position into smaller and equal leading digits.
All arithmetic stays in 64-bit integers.

**Output.** This block writes bytes into a fixed buffer and has no string
allocation per number.

```cpp
void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, outputLength, stdout);
    outputLength = 0;
  }
}

void appendByte(char character) {
  if (flushBlockBytes - outputLength < 32) {
    flushOutput();
  }
  outputBuffer[outputLength] = character;
  ++outputLength;
}

void appendNumber(long long value) {
  if (value == 0) {
    appendByte('0');
    return;
  }
  char digitBuffer[24];
  int digitCount = 0;
  long long remaining = value;
  while (remaining > 0) {
    digitBuffer[digitCount] = static_cast<char>(digitZeroCode + static_cast<int>(remaining % 10));
    ++digitCount;
    remaining /= 10;
  }
  while (digitCount > 0) {
    --digitCount;
    appendByte(digitBuffer[digitCount]);
  }
}
```

`appendNumber` converts one count into decimal digits in place.
`flushOutput` writes the block only when it is nearly full.

**Main loop.** This block reads all input into one string, prepares powers of
ten, and answers each pair.

```cpp
int main() {
  std::string inputData;
  static char inputChunk[65536];
  while (true) {
    std::size_t readCount = std::fread(inputChunk, 1, inputChunkBytes, stdin);
    if (readCount == 0) {
      break;
    }
    inputData.append(inputChunk, readCount);
  }
  powersOfTen[0] = 1;
  for (int exponent = 1; exponent < 19; ++exponent) {
    powersOfTen[exponent] = powersOfTen[exponent - 1] * 10LL;
  }
  std::size_t scanPos = 0;
  long long lowerBound = 0;
  long long upperBound = 0;
  while (readNextValue(inputData, scanPos, lowerBound)) {
    if (!readNextValue(inputData, scanPos, upperBound)) {
      break;
    }
    if (lowerBound == 0 && upperBound == 0) {
      break;
    }
    long long firstEndpoint = lowerBound;
    long long secondEndpoint = upperBound;
    if (firstEndpoint > secondEndpoint) {
      long long swapValue = firstEndpoint;
      firstEndpoint = secondEndpoint;
      secondEndpoint = swapValue;
    }
    long long beforeFirst[10];
    long long throughSecond[10];
    countThrough(firstEndpoint - 1, beforeFirst);
    countThrough(secondEndpoint, throughSecond);
    for (int digit = 0; digit < 10; ++digit) {
      if (digit > 0) {
        appendByte(' ');
      }
      appendNumber(throughSecond[digit] - beforeFirst[digit]);
    }
    appendByte('\n');
  }
  flushOutput();
  return 0;
}
```

`beforeFirst` counts through one less than the smaller endpoint, and
`throughSecond` counts through the larger endpoint.
Spaces appear between counts but not after the last one.

## Complexity

Cost: constant work per test case, so O(T) time and O(I) space, where T is the
number of test cases and I is the input size in bytes.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Counting | nine positions times ten digits | one count array |
| Output | one write per 128 KiB block | block buffer |

Work per case does not grow with the numeric endpoints.

| Measure | Big O |
|---|---|
| Time | O(T) |
| Space | O(I) |

Writing and scanning every integer costs O(B - A + 1) per case instead.
