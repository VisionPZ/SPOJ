# FRND — FRIENDSHIP!!! (SPOJ)

<https://www.spoj.com/problems/FRND/>

## Problem

Every pair of residents has a friendship value equal to the XOR of their two names. Report the sum of those values over all pairs.

Rewritten as a counting task: given N names, add up `name[i] XOR name[j]` for every pair with `i < j`.

Input gives resident count N, then N names, one per line. Output one integer on one line. A single resident outputs that resident's own name.

| item | bound |
|---|---|
| residents N | 1 to 1000000 |
| each name | positive, below 1000000 |
| number of bits | 20 |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
2
19
10
```

Sample output:

```
25
```

## Idea

Count how many names have each bit set, then turn those counts into pair counts.

There are 20 bit columns. A pair adds a column's place value exactly when the two names differ in that column, so one column can be summed without looking at any pair. If `onesCount` of the `residentCount` names have the column set, then `residentCount - onesCount` names have it clear, and those two groups form `onesCount * (residentCount - onesCount)` differing pairs.

Cost line: O(20N) time, which is O(N) with 20 fixed columns. Testing all pairs would cost O(N²) and fail at one million residents.

A script summed the sample by hand: `19 XOR 10 = 25`. Columns 0, 3, and 4 differ and add `1 + 8 + 16`; columns 1 and 2 match and add zero.

## Why It Works

1. Aligning two names and marking differing columns is exactly XOR.
2. For one column, a pair contributes that column's place value when one name has the bit set and the other has it clear.
3. With `onesCount` names set, exactly `onesCount` times `(residentCount - onesCount)` pairs differ in that column.
4. Multiplying that pair count by the place value `1 << bit` gives the column's whole contribution.
5. Summing the 20 columns gives the planet's answer, because each pair is counted once per differing column.
6. The total fits in 64 bits: at most about 5e11 pairs times at most 1048575 per pair stays below 2^63.

| name | meaning |
|---|---|
| `residentCount` | number of names read from the input |
| `setBitCounts` | how many names have each of the 20 bits set |
| `onesCount` | `setBitCounts` for one column |
| `planetValue` | running total of all pairwise XOR values |

With one resident there is no pair, and the statement asks for that resident's name.

## Code

**One bulk read.** The input is pulled into a fixed buffer with repeated `fread` calls, so the 7 MB maximum arrives in a few system calls.

```cpp
static char inputBuffer[1 << 25];
static size_t inputLength = 0;

static void readAllInput() {
  while (inputLength < sizeof(inputBuffer)) {
    size_t gained = fread(inputBuffer + inputLength, 1,
                          sizeof(inputBuffer) - inputLength, stdin);
    if (gained == 0) {
      break;
    }
    inputLength += gained;
  }
}
```

**Hand scanner.** `TokenScanner` walks the buffer with two pointers and skips every byte that is not a digit, which absorbs spaces, tabs, CRLF line endings, blank lines, and a missing final newline.

```cpp
struct TokenScanner {
  const char* cursor;
  const char* stop;

  uint32_t nextInteger() {
    while (cursor < stop && (*cursor < '0' || *cursor > '9')) {
      ++cursor;
    }
    uint32_t value = 0;
    while (cursor < stop && *cursor >= '0' && *cursor <= '9') {
      value = value * 10 + static_cast<uint32_t>(*cursor - '0');
      ++cursor;
    }
    return value;
  }
};
```

**Output writer.** `writeUnsigned` builds the digits in a small stack buffer, reverses them, appends one newline, and issues a single `fwrite`.

```cpp
static void writeUnsigned(unsigned long long number) {
  char digits[24];
  int length = 0;
  do {
    digits[length] = static_cast<char>('0' + number % 10);
    ++length;
    number /= 10;
  } while (number != 0);
  for (int low = 0, high = length - 1; low < high; ++low, --high) {
    char saved = digits[low];
    digits[low] = digits[high];
    digits[high] = saved;
  }
  digits[length] = '\n';
  ++length;
  fwrite(digits, 1, static_cast<size_t>(length), stdout);
}
```

**Single resident.** The statement makes this its own case, so the name is printed and the program stops.

```cpp
  if (residentCount == 1) {
    writeUnsigned(scanner.nextInteger());
    return 0;
  }
```

**Bit tally and total.** Each name adds one flag per column, then one loop over the 20 columns builds `planetValue`.

```cpp
  static uint32_t setBitCounts[20];
  for (uint32_t residentIndex = 0; residentIndex < residentCount;
       ++residentIndex) {
    uint32_t nameValue = scanner.nextInteger();
    for (int bit = 0; bit < 20; ++bit) {
      setBitCounts[bit] += (nameValue >> bit) & 1u;
    }
  }
  unsigned long long planetValue = 0;
  for (int bit = 0; bit < 20; ++bit) {
    unsigned long long onesCount = setBitCounts[bit];
    planetValue += onesCount *
                   (static_cast<unsigned long long>(residentCount) - onesCount) *
                   (1ULL << bit);
  }
  writeUnsigned(planetValue);
```

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over N names | one fixed 32 MiB buffer |
| bit tally | 20 checks per name | 20 counters |
| summation | 20 multiplies | one total |
| output | one number | 24 stack bytes |

| measure | Big O |
|---|---|
| time | O(20N), that is O(N) |
| space | O(1) beyond the read buffer |

All-pairs comparison would cost O(N²) time instead, which is why the bit columns are counted.

Read once, tally 20 columns, multiply by differing pairs, print one number.
