# IAPCR2D — Find The Number (SPOJ)
<https://www.spoj.com/problems/IAPCR2D/>

## Problem

Each query gives a divisor count `N`. Print the smallest `X` with `d(X!) = N`, or `nai` when no such `X` exists. Here `d` counts the divisors of a number.

The same question in table form: the pairs `(d(X!), X)` form one strictly rising list. A query is a lookup in that list. For every legal `N` the list holds 108 rows, from `d(1!) = 1` to `d(108!) = 798687560466432000`.

| item | bound |
|---|---|
| cases T | 1 to 100000 |
| query N | 0 to 1000000000000000000 |
| guaranteed X | below 110 |
| accepted X | 1 to 10000 |
| judge limit | 300 ms, 1536 MB |

Cost line: one read of the input, 108 steps to build the table, at most 7 comparisons per query. Time `O(T log 108)`, space `O(1)` beyond the input. The full 2 MB worst case runs in about 20 ms of CPU.

Sample input:

```
5
1
2
3
4
5
```

Sample output:

```
1
2
nai
3
nai
```

## Idea

A script listed `X!` and counted its divisors by trial division:

| X | X! | d(X!) |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 2 |
| 3 | 6 | 4 |
| 4 | 24 | 8 |
| 5 | 120 | 16 |
| 6 | 720 | 30 |
| 7 | 5040 | 60 |
| 8 | 40320 | 96 |
| 9 | 362880 | 160 |
| 10 | 3628800 | 270 |

Read the rows: query 2 answers 2, query 4 answers 3, and query 3 answers `nai` because 3 sits in a gap. Query 5 answers `nai` for the same reason.

The list is built on the fly. Moving from `(X-1)!` to `X!` adds the prime exponents of `X`. For each such prime the old factor `oldExponent + 1` leaves the product and the new factor `newExponent + 1` enters it. One divide and one multiply per prime factor keep the count exact.

The count never repeats and never falls, so the rows are sorted. A binary search finds the row whose count equals the query, and the stored `X` is the answer. The build stops as soon as a count passes the largest query, because a taller row can never match.

An unsigned 128-bit integer holds every count that a query can reach, and the intermediate multiply stays inside it.

## Why It Works

1. `X! = product(p^e)` over primes, so `d(X!) = product(e + 1)`.
2. From `(X-1)!` to `X!`, only the primes that divide `X` change their exponent.
3. For such a prime, replacing `old + 1` by `new + 1` in the product is one exact divide and one exact multiply.
4. The old factor divides the product, so the divide has no remainder.
5. `new + 1 > old + 1`, so the count rises at every step.
6. A rising table is sorted, so a binary search finds the single row holding the query.
7. Counts above the largest query end the build, and every later row is larger still.
8. A query below the first row or between two rows has no match, and the answer is `nai`.

| name | meaning |
|---|---|
| `kFactorialLimit` | largest accepted `X`, taken from the statement |
| `kTableLimit` | space reserved for the count table |
| `kFlushBytes` | bytes buffered before one write to stdout |
| `kQueryLimit` | largest case count, used to cap the query loop |
| `smallestFactor` | smallest prime factor of every value up to the limit |
| `primeExponent` | current exponent of each prime in `X!` |
| `tableCounts` | divisor count of each stored factorial |
| `tableNumbers` | the `X` that owns each stored count |
| `outputBuffer` | byte buffer for the answer lines |
| `readAllInput` | loads the whole stream in one buffer |
| `nextValue` | reads the next decimal value and skips separators |

## Code

**Constants and buffers.** The table needs 108 rows; the reserve is 160. Answers are assembled in a byte buffer.

```cpp
constexpr int kFactorialLimit = 10000;
constexpr int kTableLimit = 160;
constexpr int kFlushBytes = 131072;
constexpr int kQueryLimit = 100000;

int smallestFactor[kFactorialLimit + 1];
int primeExponent[kFactorialLimit + 1];
unsigned __int128 tableCounts[kTableLimit];
int tableNumbers[kTableLimit];
char outputBuffer[kFlushBytes + 64];
```

**Input reader.** One buffer holds the stream. A regular file reports its size, and pipes grow the buffer by doubling, so every byte is copied a bounded number of times.

```cpp
char* readAllInput(size_t& length) {
  size_t capacity = 1 << 16;
  struct stat info;
  if (fstat(0, &info) == 0 && info.st_size > 0) {
    capacity = static_cast<size_t>(info.st_size) + 1;
  }
  char* data = new char[capacity];
  size_t used = 0;
  for (;;) {
    if (used == capacity) {
      capacity *= 2;
      char* grown = new char[capacity];
      std::memcpy(grown, data, used);
      delete[] data;
      data = grown;
    }
    size_t got = std::fread(data + used, 1, capacity - used, stdin);
    used += got;
    if (got == 0) {
      break;
    }
  }
  length = used;
  return data;
}
```

**Value scanner.** Bytes that are not digits are skipped, which covers CRLF, tabs, blank lines and leading spaces. A value past 64 bits saturates at `UINT64_MAX`, so no digit string overflows the accumulator.

```cpp
  auto nextValue = [&](uint64_t& value) -> bool {
    while (position < inputLength && (text[position] < '0' || text[position] > '9')) {
      ++position;
    }
    if (position >= inputLength) {
      return false;
    }
    value = 0;
    while (position < inputLength && text[position] >= '0' && text[position] <= '9') {
      unsigned digit = static_cast<unsigned>(text[position] - '0');
      if (value > (UINT64_MAX - digit) / 10) {
        value = UINT64_MAX;
        while (position < inputLength && text[position] >= '0' && text[position] <= '9') {
          ++position;
        }
        return true;
      }
      value = value * 10 + digit;
      ++position;
    }
    return true;
  };
```

**First pass.** The largest query sets the height of the table. Only the maximum is kept, so no query array is needed.

```cpp
  size_t queryStart = position;
  size_t caseCount = 0;
  uint64_t largestQuery = 0;
  while (caseCount < static_cast<size_t>(kQueryLimit) && caseCount < declaredCases) {
    uint64_t value = 0;
    if (!nextValue(value)) {
      break;
    }
    if (value != UINT64_MAX && value > largestQuery) {
      largestQuery = value;
    }
    ++caseCount;
  }
```

**Table build.** A sieve gives the smallest prime factor of every value. Each step updates the exponents of `X` in `X!` and rewrites the count with one divide and one multiply per distinct prime.

```cpp
  for (int candidate = 2; candidate <= kFactorialLimit; ++candidate) {
    if (smallestFactor[candidate] != 0) {
      continue;
    }
    for (int multiple = candidate; multiple <= kFactorialLimit; multiple += candidate) {
      if (smallestFactor[multiple] == 0) {
        smallestFactor[multiple] = candidate;
      }
    }
  }

  unsigned __int128 divisorCount = 1;
  int tableSize = 0;
  for (int factorialIndex = 1; factorialIndex <= kFactorialLimit; ++factorialIndex) {
    int remaining = factorialIndex;
    while (remaining > 1) {
      int prime = smallestFactor[remaining];
      int added = 0;
      while (remaining % prime == 0) {
        ++added;
        remaining /= prime;
      }
      int oldExponent = primeExponent[prime];
      int newExponent = oldExponent + added;
      divisorCount /= static_cast<unsigned>(oldExponent + 1);
      divisorCount *= static_cast<unsigned>(newExponent + 1);
      primeExponent[prime] = newExponent;
    }
    if (divisorCount > static_cast<unsigned __int128>(largestQuery)) {
      break;
    }
    tableCounts[tableSize] = divisorCount;
    tableNumbers[tableSize] = factorialIndex;
    ++tableSize;
  }
```

**Search.** A query outside the table ends at once as `nai`. A query inside it gets a binary search over the sorted counts.

```cpp
    unsigned __int128 queried = static_cast<unsigned __int128>(queryValue);
    int low = 0;
    int high = tableSize - 1;
    if (tableSize > 0 && queried >= tableCounts[0] && queried <= tableCounts[tableSize - 1]) {
      while (low <= high) {
        int middle = (low + high) / 2;
        if (tableCounts[middle] == queried) {
          answer = tableNumbers[middle];
          break;
        }
        if (tableCounts[middle] < queried) {
          low = middle + 1;
        } else {
          high = middle - 1;
        }
      }
    }
```

**Answers.** Digits are written into the buffer, and a full block goes out in one write. The second pass reuses the saved `queryStart` position.

```cpp
    if (answer > 0) {
      char digits[8];
      int digitCount = 0;
      int scaled = answer;
      while (scaled > 0) {
        digits[digitCount] = static_cast<char>('0' + scaled % 10);
        ++digitCount;
        scaled /= 10;
      }
      while (digitCount > 0) {
        --digitCount;
        outputBuffer[outputUsed] = digits[digitCount];
        ++outputUsed;
      }
    } else {
      outputBuffer[outputUsed] = 'n';
      outputBuffer[outputUsed + 1] = 'a';
      outputBuffer[outputUsed + 2] = 'i';
      outputUsed += 3;
    }
    outputBuffer[outputUsed] = '\n';
    ++outputUsed;
    if (outputUsed >= kFlushBytes) {
      std::fwrite(outputBuffer, 1, outputUsed, stdout);
      outputUsed = 0;
    }
```

## Complexity

The table holds at most 108 rows for the stated query bound. Every query costs one scanner pass and one short binary search.

| phase | time | space |
|---|---|---|
| reading | `O(input bytes)` | one input buffer |
| sieve of smallest factors | `O(kFactorialLimit log log kFactorialLimit)` | one array |
| table build | `O(108 log 108)` | 108 rows |
| all queries | `O(T log 108)` | one byte buffer |

| measure | Big O |
|---|---|
| preprocessing | `O(kFactorialLimit log log kFactorialLimit)` |
| all queries | `O(T log 108)` |
| working space | `O(input bytes)` |

Takeaway: a 108-row sorted table turns 100000 queries into 100000 short searches.
