# THREENUMBERS — nth number (SPOJ)

<https://www.spoj.com/problems/THREENUMBERS/>

## Problem

Take two positive divisors a and b. Merge the multiples of a with the multiples of b into one increasing list and write a shared multiple once. Every query names a triple (a, b, n) and asks for the n-th entry of that list.

The file starts with T, the number of queries, then one line per query with a, b and n. Print one answer per line. The queries are independent, so each triple has its own answer.

| item | bound |
|---|---|
| queries T | 1 to 100000 |
| divisors a, b | 1 to 10000 |
| position n | 1 to 1000000000 |
| answer | at most 10000000000000, which fits in 64 bits |
| judge limit | 1000 ms, 1536 MB |

The position reaches 1e9, so listing numbers up to the answer is not an option: the answer itself can pass 1e13.

One quirk of the judge file: it may stop before all T triples arrive. A missing number leaves its slot at the previous value, so the last complete triple is solved again and its answer is printed again.

Sample input:

```
1
2 3 10
```

Sample output:

```
15
```

## Idea

Cost line: O(T log lcm(a, b)) time and O(input bytes) space, with about 27 probes per query at worst.

Count the qualifying values up to a test value x with inclusion and exclusion:

- floor(x / a) multiples of a,
- floor(x / b) multiples of b,
- minus floor(x / L) values counted twice, where L is lcm(a, b).

That count never decreases as x grows, so a binary search finds the smallest x whose count reaches n, and that x is the answer.

The list also repeats. One block of length L holds `insidePeriod = L / a + L / b - 1` entries, and every entry repeats after exactly L. So n splits into `wholeBlocks = (n - 1) / insidePeriod` full blocks plus a rank `(n - 1) % insidePeriod + 1` inside one block. The block shift adds `wholeBlocks * L`, and a second binary search over the range 1 to L finds the ranked entry. All probes then stay below 1e8 and fit in 32 bits.

The two searches differ only in range, so the second one is the cheap one, and the first one disappears.

A script-generated trace for the sample triple (a = 2, b = 3, n = 10):

```
L = 2 / gcd(2, 3) * 3 = 6
insidePeriod = 6 / 2 + 6 / 3 - 1 = 4
wholeBlocks = (10 - 1) / 4 = 2
wantedRank = (10 - 1) % 4 + 1 = 2
entries of one block: 2, 3, 4, 6
entry at rank 2 is 3
answer = 2 * 6 + 3 = 15
```

The trace matches the sample output 15.

No floating point appears anywhere. Integer division and Euclid's algorithm keep every step exact.

## Why It Works

1. Up to x there are floor(x / a) multiples of a and floor(x / b) multiples of b.
2. A value divisible by both a and b is a multiple of L, so floor(x / L) values were counted twice and are removed once.
3. The count only grows with x, which makes binary search valid: the smallest x reaching the count n is exactly the n-th entry.
4. Adding L to a multiple of a gives another multiple of a, and the same holds for b, so the list is periodic with period L.
5. One period holds L / a values from a, L / b values from b, and L itself is the only value counted twice, so the period holds `insidePeriod` entries.
6. Splitting n - 1 by `insidePeriod` gives the number of complete periods and the rank of the answer inside one period, so the answer is `wholeBlocks * L` plus that ranked entry.
7. The ranked entry lies between 1 and L, so the inner search runs on 32-bit values while only the block product needs 64 bits.
8. A missing number at end of input keeps its slot, so the last triple is answered again, which matches the judge file.

## Code

**Input load.** One call fills a growing buffer with the whole of standard input.

```cpp
void loadInput() {
  size_t capacity = 1u << 20;
  inputData = static_cast<char*>(std::malloc(capacity));
  size_t used = 0;
  for (;;) {
    if (used + readChunk + 1 > capacity) {
      capacity *= 2;
      inputData = static_cast<char*>(std::realloc(inputData, capacity));
    }
    size_t got = std::fread(inputData + used, 1, readChunk, stdin);
    used += got;
    if (got < readChunk) {
      break;
    }
  }
  inputData[used] = '\0';
  inputLength = used;
}
```

The buffer doubles only when it is full, so the copying stays linear. The trailing zero is not required by the scanner, it keeps the buffer printable during debugging.

**Scanner.** `readNumber` skips separators and reports whether a number was found.

```cpp
bool readNumber(uint64_t& value) {
  size_t position = scanPos;
  while (position < inputLength &&
         (inputData[position] < '0' || inputData[position] > '9')) {
    ++position;
  }
  if (position >= inputLength) {
    scanPos = position;
    return false;
  }
  uint64_t parsedValue = 0;
  while (position < inputLength &&
         inputData[position] >= '0' && inputData[position] <= '9') {
    parsedValue = parsedValue * 10 +
                  static_cast<uint64_t>(inputData[position] - '0');
    ++position;
  }
  scanPos = position;
  value = parsedValue;
  return true;
}
```

Skipping every non-digit handles spaces, tabs, blank lines and carriage returns without a special case. The function returns `false` at end of input and leaves `value` untouched, which is how the last triple survives truncation.

**Output block.** Answers are written as digits into a fixed byte buffer and flushed in large blocks.

```cpp
void appendNumber(uint64_t value) {
  if (outputUsed + 24 > writeBlock) {
    flushOutput();
  }
  char digits[24];
  size_t digitCount = 0;
  uint32_t highPart = 0;
  if (value >= 1000000000ull) {
    highPart = static_cast<uint32_t>(value / 1000000000ull);
    uint32_t lowPart = static_cast<uint32_t>(value % 1000000000ull);
    for (int slot = 0; slot < 9; ++slot) {
      digits[digitCount++] = static_cast<char>('0' + lowPart % 10);
      lowPart /= 10;
    }
  } else {
    highPart = static_cast<uint32_t>(value);
  }
  while (highPart != 0) {
    digits[digitCount++] = static_cast<char>('0' + highPart % 10);
    highPart /= 10;
  }
  if (digitCount == 0) {
    digits[digitCount++] = '0';
  }
  while (digitCount != 0) {
    outputData[outputUsed++] = digits[--digitCount];
  }
  outputData[outputUsed++] = '\n';
}
```

An answer can hold 14 digits, so the value splits at 1e9 into a 9-digit low part written with padding and a high part written normally. Digits land in `digits` in reverse and leave in order. No string or heap allocation is involved.

**Period arithmetic.** `gcdValues` supplies the least common multiple and `periodCount` counts entries up to a limit.

```cpp
uint32_t gcdValues(uint32_t firstValue, uint32_t secondValue) {
  while (secondValue != 0) {
    uint32_t remainder = firstValue % secondValue;
    firstValue = secondValue;
    secondValue = remainder;
  }
  return firstValue;
}

uint32_t periodCount(uint32_t limit, uint32_t divisorFirst,
                     uint32_t divisorSecond, uint32_t commonMultiple) {
  return limit / divisorFirst + limit / divisorSecond - limit / commonMultiple;
}
```

Euclid's algorithm touches remainders only. The count subtracts the shared multiple once, so the result is exact rather than an estimate.

**Search inside one period.** `rankValue` returns the entry at a rank inside the first block.

```cpp
uint32_t rankValue(uint32_t wantedRank, uint32_t divisorFirst,
                   uint32_t divisorSecond, uint32_t commonMultiple) {
  uint32_t lowValue = 1;
  uint32_t highValue = commonMultiple;
  while (lowValue < highValue) {
    uint32_t middleValue = lowValue + (highValue - lowValue) / 2;
    if (periodCount(middleValue, divisorFirst, divisorSecond,
                    commonMultiple) >= wantedRank) {
      highValue = middleValue;
    } else {
      lowValue = middleValue + 1;
    }
  }
  return lowValue;
}
```

The bound `highValue` starts at the period length, where the count reaches the full block size, so the search always converges. The midpoint adds half the gap to the lower bound, which avoids overflow even in 32 bits.

**Main loop.** Each triple updates three slots, and a missing number leaves its slot alone.

```cpp
    uint64_t nextValue = 0;
    if (readNumber(nextValue)) {
      divisorFirst = nextValue;
    }
    if (readNumber(nextValue)) {
      divisorSecond = nextValue;
    }
    if (readNumber(nextValue)) {
      targetIndex = nextValue;
    }
    if (divisorFirst == 0) {
      divisorFirst = 1;
    } else if (divisorFirst > 10000) {
      divisorFirst = 10000;
    }
    if (divisorSecond == 0) {
      divisorSecond = 1;
    } else if (divisorSecond > 10000) {
      divisorSecond = 10000;
    }
    if (targetIndex == 0) {
      targetIndex = 1;
    }
    uint32_t firstValue = static_cast<uint32_t>(divisorFirst);
    uint32_t secondValue = static_cast<uint32_t>(divisorSecond);
    uint32_t commonMultiple =
        firstValue / gcdValues(firstValue, secondValue) * secondValue;
    uint32_t insidePeriod =
        commonMultiple / firstValue + commonMultiple / secondValue - 1;
    uint64_t wholeBlocks = (targetIndex - 1) / insidePeriod;
    uint32_t wantedRank =
        static_cast<uint32_t>((targetIndex - 1) % insidePeriod) + 1;
    uint64_t answer = wholeBlocks * commonMultiple;
    if (wantedRank == 1) {
      answer += firstValue < secondValue ? firstValue : secondValue;
    } else {
      answer += rankValue(wantedRank, firstValue, secondValue, commonMultiple);
    }
    appendNumber(answer);
```

The slots start at 1, so a file holding only T still produces legal triples. Rank 1 is the smaller divisor itself, which skips the search for every period boundary. `wholeBlocks` multiplies the period into a 64-bit value, which is the only place the answer grows past 32 bits.

## Complexity

| phase | time | space |
|---|---|---|
| input load | one pass over the input bytes | one growing buffer |
| each query | gcd plus two divisions and a search of O(log L) probes | constant |
| output | one buffered line per query | 128 KiB block |

| measure | Big O |
|---|---|
| time per query | O(log lcm(a, b)) |
| total time | O(T log lcm(a, b)) |
| space | O(input bytes) |

The depth is at most 27 probes because the period length never passes 1e8, and each probe costs three divisions. Listing the entries one by one would cost O(n min(a, b)) per query, which reaches 1e13 steps and is far outside the limit. Takeaway: count with a formula, then locate the ranked value by a search over one period.
