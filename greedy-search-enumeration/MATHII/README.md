# MATHII — Yet Another Mathematical Problem (SPOJ)

<https://www.spoj.com/problems/MATHII/>

## Problem

For each limit N, count the ordered triples of positive whole numbers (a, b, c) with a·b·c ≤ N. The program prints one labeled count per input line.

Input holds one integer N per line and ends at EOF. Output holds one line per case in the form `Case X: Y`.

| item | bound |
|---|---|
| N | 1 to 100000000000 |
| answer | fits in a signed 64-bit integer |
| judge limit | 3000 ms, 1536 MB |

The upper bound rules out walking over triples, so the work must grow much slower than N.

Sample input:

```
1
3
6
10
15
21
28
```

Sample output:

```
Case 1: 1
Case 2: 7
Case 3: 25
Case 4: 53
Case 5: 95
Case 6: 161
Case 7: 246
```

## Idea

Sort the three entries before counting, like laying three sticks in order of length. One sorted shape stands for several ordered triples, so the overcount disappears before any addition.

For a fixed smallest entry, one division gives the product left for the other two entries. One square root bounds the middle entry. A short quotient sum then counts every sorted shape, and each shape adds its number of orderings: 6 when all entries differ, 3 when two agree, 1 when all agree.

A limit N has about N^(2/3) sorted pairs, so the count costs O(N^(2/3)) per distinct limit. A direct triple loop is O(N²) and cannot finish. Repeated limits come from a cache, so equal input lines cost nothing after the first one.

## Why It Works

1. Every ordered triple has exactly one sorted arrangement with a ≤ b ≤ c.
2. In a sorted triple with product at most N, the smallest entry is at most the cube root of N.
3. With the smallest entry fixed, the middle entry is at most the square root of floor(N / smallest).
4. Each sorted shape has a fixed number of orderings: 6 for a < b < c, 3 for either two-equal shape, and 1 for a = b = c.
5. Weight times count, summed over every sorted shape, is the number of ordered triples.

For each `smallest`, the program adds four terms.

| term | meaning |
|---|---|
| `smallestLimit` | integer cube root of the limit, the last possible smallest entry |
| `reducedValue` | floor(limit / smallest), the product left for the middle and largest entries |
| `middleBound` | integer square root of `reducedValue`, the last possible middle entry |
| `quotientSum` | sum of floor(`reducedValue` / middle) minus middle over the middle range |
| `fastQuotient` | exact floor division from a reciprocal estimate plus one repair step |
| `answerCache` | stored answer for each limit already seen |

| shape | orderings | count for one smallest |
|---|---|---|
| a = b = c | 1 | 1 |
| a = b < c | 3 | floor(`reducedValue` / smallest) − smallest |
| a < b = c | 3 | `middleBound` − smallest |
| a < b < c | 6 | `quotientSum` |

Roots come from integer binary search. Quotients come from a reciprocal table and an exact repair, so a rounding error cannot move a boundary.

A script trace for N = 10 shows every term:

```
limit 10
smallest 1: reducedValue 10, middleBound 3
  a = b = c        +1
  a = b < c        +3 * (10 / 1 - 1) = 27
  a < b = c        +3 * (3 - 1) = 6
  a < b < c        +6 * ((10/2 - 2) + (10/3 - 3)) = 6 * 3 = 18
  subtotal 52
smallest 2: reducedValue 5, middleBound 2
  a = b = c        +1
  other terms      0
  subtotal 1
answer 53
```

The same count for a few limits:

```
N  : triples
1  : 1
3  : 7
6  : 25
10 : 53
15 : 95
21 : 161
28 : 246
```

Each value counts ordered factorizations of every number up to N.

## Code

**Headers and reciprocal table.** The table holds one reciprocal per possible middle entry.

```cpp
#pragma GCC optimize("O3")
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <unordered_map>
#include <vector>
```

**Exact fast quotient.** A reciprocal estimate is repaired with one integer comparison. The middle entry never exceeds the square root of 10^11, so the table bound covers every case.

```cpp
const int inverseBound = 316300;
static double inverseTable[inverseBound + 1];

static void buildInverseTable() {
    for (int denominator = 1; denominator <= inverseBound; ++denominator) {
        inverseTable[denominator] = 1.0 / (double)denominator;
    }
}

static inline long long fastQuotient(long long numerator, long long denominator) {
    long long guess = (long long)((double)numerator * inverseTable[denominator]);
    long long product = guess * denominator;
    if (product > numerator) {
        --guess;
    } else if (product + denominator <= numerator) {
        ++guess;
    }
    return guess;
}
```

**Integer roots.** Binary search stays exact and avoids any floating-point square root. The square root search covers every value up to 10^11.

```cpp
static long long integerSquareRoot(long long value) {
    long long low = 0;
    long long high = 400000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}
```

The cube root uses the same pattern with a smaller upper bound.

```cpp
static long long integerCubeRoot(long long value) {
    long long low = 0;
    long long high = 100000;
    long long root = 0;
    while (low <= high) {
        long long middle = (low + high) >> 1;
        if (middle * middle * middle <= value) {
            root = middle;
            low = middle + 1;
        } else {
            high = middle - 1;
        }
    }
    return root;
}
```

**Count for one limit.** The outer loop stops at the cube root. Each inner step sums the largest-entry counts for one middle entry.

```cpp
static long long countOrderedTriples(long long limit) {
    long long smallestLimit = integerCubeRoot(limit);
    long long total = 0;
    for (long long smallest = 1; smallest <= smallestLimit; ++smallest) {
        long long reducedValue = limit / smallest;
        long long middleBound = integerSquareRoot(reducedValue);
        long long quotientSum = 0;
        for (long long middle = smallest + 1; middle <= middleBound; ++middle) {
            quotientSum += fastQuotient(reducedValue, middle) - middle;
        }
        total += 1;
        total += 3 * (fastQuotient(reducedValue, smallest) - smallest);
        total += 3 * (middleBound - smallest);
        total += 6 * quotientSum;
    }
    return total;
}
```

**Bulk input.** The reader grows a heap buffer by doubling and reads the whole stream in blocks. It never reads one line at a time.

```cpp
static char *readAllInput(size_t &length) {
    size_t capacity = 1u << 20;
    char *data = (char *)std::malloc(capacity);
    length = 0;
    while (true) {
        if (length + (1u << 16) > capacity) {
            capacity <<= 1;
            data = (char *)std::realloc(data, capacity);
        }
        size_t received = std::fread(data + length, 1, capacity - length, stdin);
        length += received;
        if (received == 0) {
            break;
        }
    }
    return data;
}
```

**Hand scanner.** All non-digit bytes separate tokens. A leading minus sign is accepted, so the scanner cannot misread a signed token.

```cpp
static long long nextInteger(const char *data, size_t length, size_t &position) {
    while (position < length && (data[position] < '0' || data[position] > '9')
           && data[position] != '-') {
        ++position;
    }
    bool negative = false;
    if (position < length && data[position] == '-') {
        negative = true;
        ++position;
    }
    long long value = 0;
    while (position < length && data[position] >= '0' && data[position] <= '9') {
        value = value * 10 + (data[position] - '0');
        ++position;
    }
    return negative ? -value : value;
}
```

**Buffered output.** Digits are written straight into a byte buffer, and the buffer flushes in 128 KiB blocks.

```cpp
static void appendNumber(std::vector<char> &buffer, long long value) {
    char digits[24];
    int count = 0;
    if (value == 0) {
        digits[count++] = '0';
    }
    while (value > 0) {
        digits[count++] = (char)('0' + value % 10);
        value /= 10;
    }
    while (count > 0) {
        buffer.push_back(digits[--count]);
    }
}

static void flushOutput(std::vector<char> &buffer) {
    if (!buffer.empty()) {
        std::fwrite(buffer.data(), 1, buffer.size(), stdout);
        buffer.clear();
    }
}
```

**Main loop.** Each positive limit gets one label and one cached answer. A non-positive token adds no case.

```cpp
int main() {
    buildInverseTable();
    size_t length = 0;
    char *data = readAllInput(length);
    size_t position = 0;
    long long caseIndex = 0;
    std::vector<char> outputBuffer;
    outputBuffer.reserve(1u << 18);
    std::unordered_map<long long, long long> answerCache;
    answerCache.reserve(1u << 16);
    answerCache.max_load_factor(0.7f);
    while (position < length) {
        long long limit = nextInteger(data, length, position);
        if (limit < 1) {
            continue;
        }
        ++caseIndex;
        long long answer;
        auto found = answerCache.find(limit);
        if (found != answerCache.end()) {
            answer = found->second;
        } else {
            answer = countOrderedTriples(limit);
            answerCache.emplace(limit, answer);
        }
        const char *label = "Case ";
        while (*label) {
            outputBuffer.push_back(*label++);
        }
        appendNumber(outputBuffer, caseIndex);
        outputBuffer.push_back(':');
        outputBuffer.push_back(' ');
        appendNumber(outputBuffer, answer);
        outputBuffer.push_back('\n');
        if (outputBuffer.size() >= (1u << 17)) {
            flushOutput(outputBuffer);
        }
    }
    flushOutput(outputBuffer);
    std::free(data);
    return 0;
}
```

## Complexity

The sorted-pair loop sets the cost.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | the input bytes |
| outer loop | cube root of N steps | a few integers |
| inner loops | square root terms per step | a few integers |
| output | one buffered line per case | a 128 KiB buffer plus cached answers |

Each outer step pays about the square root of N divided by that step. The sum is about N^(2/3).

| measure | Big O |
|---|---|
| time | O(N^(2/3)) per distinct limit |
| space | O(D) for D distinct limits, plus the input bytes |

A triple loop would take O(N²) per limit. Takeaway: sorting removes the overcount, and one exact division per sorted pair keeps a limit near 10^11 well inside the judge limit.
