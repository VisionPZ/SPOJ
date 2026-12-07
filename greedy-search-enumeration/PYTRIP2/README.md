# PYTRIP2 — Pythagorean triples (medium) (SPOJ)

<https://www.spoj.com/problems/PYTRIP2/>

## Problem

Count the Pythagorean triples whose three sides all lie between N and M inclusive. Each query asks for one count, and a triple is a set, so the order of the sides never matters.

| item | bound |
|---|---|
| test cases T | 1 to 99 |
| query bounds | 0 < N < M |
| combined bound | T * M < 1.21e8 |
| judge limit | 1000 ms, 1536 MB |

Every integer solution of a² + b² = c² is a positive multiple of one primitive triple. Euclid's formula builds each primitive triple from two integers of opposite parity and coprime value, and scaling that primitive covers all of its multiples.

Sample input:

```
3
1 5
4 10
10 100
```

Sample output:

```
1
1
45
```

## Idea

List each primitive triangle once, then count the scales that fit a query while the triangle is still in hand. This is like cutting one set of master keys and trying each key in every lock during a single walk down the hallway.

Euclid's formula is the key. Two integers with `legParameter` > `otherParameter` ≥ 1, coprime and of opposite parity, give a primitive triangle with legs m²−n² and 2mn and hypotenuse m²+n². Scaling that triangle by a positive integer k gives every other triangle of the same shape, and every triangle arises this way exactly once.

For one query the scale k must satisfy k times the smallest side at least N and k times the hypotenuse at most M. Two integer divisions give the first and last legal scale, and the count is their difference plus one. The walk visits each parameter pair once and adds its contribution to every query that can still hold the triangle.

The naive scan tests every leg pair against every query, which costs about T·M²/2 checks. The walk costs one pass over the parameter pairs plus one or two divisions per primitive per active query.

## Why It Works

1. Euclid's formula gives every primitive triple once from m > n, gcd(m, n) = 1 and m − n odd.
2. Every non-primitive triple is one primitive triple times a positive integer k.
3. The smallest primitive side is the smaller of the two legs, so k·smallLeg ≥ N lifts every side to at least N.
4. The hypotenuse is the largest side, so k·hypotenuse ≤ M keeps every side at most M.
5. The first legal scale is floor((N−1) / smallLeg) + 1 and the last is floor(M / hypotenuse).
6. The number of legal scales is last − first + 1 when that value is positive, and zero otherwise.
7. If 2N² > M², no triple fits, because two sides of at least N already force a hypotenuse above M.

| term | meaning |
|---|---|
| `legParameter`, `otherParameter` | Euclid parameters m and n for one primitive triangle |
| `smallLeg` | smaller leg of the primitive triangle |
| `firstMultiple` | first scale that keeps every side at least N |
| `lastMultiple` | last scale that keeps every side at most M |

Coprimality is the expensive test, so the program factors m once and marks every multiple of each odd prime factor of m. A stamp counter makes the marks free to clear: a value stays blocked for the current m only while its stamp matches. Parity is handled by starting `otherParameter` opposite to m and stepping by two.

For the query 4 10, the primitive triangle 3 4 5 has `smallLeg` 3. The first scale is floor(3 / 3) + 1 = 2 and the last is floor(10 / 5) = 2, so exactly one triangle qualifies: 6 8 10.

| query | primitive shapes used | answer |
|---|---|---|
| 1 5 | 3 4 5 at scale 1 | 1 |
| 4 10 | 3 4 5 at scale 2 | 1 |
| 10 100 | every primitive shape scaled inside the window | 45 |

Queries are sorted by upper bound. The walk stops touching a query as soon as the hypotenuse passes that bound, and the exact test `2LL * lower * lower > upper * upper` removes hopeless queries before the walk starts.

## Code

**Input loader and scanner.** The loader reads the whole stream once, doubling its buffer, and the scanner walks that buffer by index.

```cpp
void loadInput() {
  long capacity = 1 << 13;
  inputData = static_cast<char *>(std::malloc(static_cast<size_t>(capacity)));
  long filled = 0;
  while (true) {
    if (filled == capacity) {
      capacity <<= 1;
      inputData = static_cast<char *>(std::realloc(inputData, static_cast<size_t>(capacity)));
    }
    size_t got = std::fread(inputData + filled, 1, static_cast<size_t>(capacity - filled), stdin);
    if (got == 0) break;
    filled += static_cast<long>(got);
  }
  inputLength = filled;
}

long nextInteger() {
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if ((symbol >= '0' && symbol <= '9') || symbol == '-') break;
    ++scanPos;
  }
  bool negative = false;
  if (scanPos < inputLength && inputData[scanPos] == '-') {
    negative = true;
    ++scanPos;
  }
  long value = 0;
  while (scanPos < inputLength) {
    char symbol = inputData[scanPos];
    if (symbol < '0' || symbol > '9') break;
    value = value * 10 + (symbol - '0');
    ++scanPos;
  }
  return negative ? -value : value;
}
```

The scanner skips spaces, tabs and carriage returns, so CRLF input and blank lines read the same way. One pass over the stream replaces a read call per line.

**Query table and ordering.** Each query keeps its bounds and its accumulated answer in fixed slots.

```cpp
  int testCount = static_cast<int>(nextInteger());
  if (testCount < 0) testCount = 0;
  if (testCount > maximumQueries) testCount = maximumQueries;

  static int lowerMinusOneValues[maximumQueries];
  static int upperValues[maximumQueries];
  static long long answers[maximumQueries];
  static int activeQueries[maximumQueries];

  int activeCount = 0;
  long maxUpper = 0;
  for (int queryIndex = 0; queryIndex < testCount; ++queryIndex) {
    long lower = nextInteger();
    long upper = nextInteger();
    long lowerMinusOne = lower > 0 ? lower - 1 : 0;
    lowerMinusOneValues[queryIndex] = static_cast<int>(lowerMinusOne);
    upperValues[queryIndex] = static_cast<int>(upper);
    answers[queryIndex] = 0;
    if (2LL * lower * lower > upper * upper) continue;
    activeQueries[activeCount++] = queryIndex;
    if (upper > maxUpper) maxUpper = upper;
  }

  for (int orderIndex = 1; orderIndex < activeCount; ++orderIndex) {
    int currentQuery = activeQueries[orderIndex];
    int insertPos = orderIndex - 1;
    while (insertPos >= 0 && upperValues[activeQueries[insertPos]] > upperValues[currentQuery]) {
      activeQueries[insertPos + 1] = activeQueries[insertPos];
      --insertPos;
    }
    activeQueries[insertPos + 1] = currentQuery;
  }
```

Queries that fail the zero test stay at answer 0. The rest are sorted by upper bound with an insertion sort, which is cheap because T is at most 99.

**Integer square root.** The walk needs floor(√x) twice per parameter, and a binary search on integers keeps every value exact.

```cpp
int integerSqrt(long long value) {
  int low = 0;
  int high = 46341;
  while (low < high) {
    int middle = low + (high - low + 1) / 2;
    if (static_cast<long long>(middle) * middle <= value) {
      low = middle;
    } else {
      high = middle - 1;
    }
  }
  return low;
}
```

The upper end 46341 covers the square root of every 32-bit value, so the bound holds for the full parameter range.

**Factor sieve and primitive walk.** A smallest-factor table answers the factor question, then one walk over the Euclid parameters feeds every query at once.

```cpp
    int parameterBound = integerSqrt(maxUpper) + 2;
    std::vector<int> smallestFactor(parameterBound + 1, 0);
    for (int value = 2; value <= parameterBound; ++value) {
      if (smallestFactor[value] != 0) continue;
      smallestFactor[value] = value;
      for (int multiple = value * value; multiple <= parameterBound; multiple += value) {
        if (smallestFactor[multiple] == 0) smallestFactor[multiple] = value;
      }
    }

    std::vector<int> blockedAt(parameterBound + 1, 0);
    int currentStamp = 0;
    for (int legParameter = 2; 1LL * legParameter * legParameter + 1 <= maxUpper; ++legParameter) {
      int squareLeg = legParameter * legParameter;
      int otherLimit = integerSqrt(maxUpper - squareLeg);
      if (otherLimit > legParameter - 1) otherLimit = legParameter - 1;
      if (otherLimit < 1) continue;
      ++currentStamp;
      int factorValue = legParameter;
      while (factorValue > 1) {
        int prime = smallestFactor[factorValue];
        if (prime > 2) {
          for (int multiple = prime; multiple <= otherLimit; multiple += prime) {
            blockedAt[multiple] = currentStamp;
          }
        }
        while (factorValue % prime == 0) factorValue /= prime;
      }
      int otherParameter = 1 + (legParameter & 1);
      for (; otherParameter <= otherLimit; otherParameter += 2) {
        if (blockedAt[otherParameter] == currentStamp) continue;
        int hypotenuse = squareLeg + otherParameter * otherParameter;
        int firstLeg = squareLeg - otherParameter * otherParameter;
        int secondLeg = 2 * legParameter * otherParameter;
        int smallLeg = firstLeg < secondLeg ? firstLeg : secondLeg;
        for (int orderIndex = activeCount - 1; orderIndex >= 0; --orderIndex) {
          int queryIndex = activeQueries[orderIndex];
          if (hypotenuse > upperValues[queryIndex]) break;
          int firstMultiple = 1;
          if (lowerMinusOneValues[queryIndex] >= smallLeg) {
            firstMultiple = lowerMinusOneValues[queryIndex] / smallLeg + 1;
          }
          int lastMultiple = upperValues[queryIndex] / hypotenuse;
          if (lastMultiple >= firstMultiple) {
            answers[queryIndex] += lastMultiple - firstMultiple + 1;
          }
        }
      }
    }
```

The outer bound is m² + 1 at most maxUpper, since the smallest hypotenuse for a given m uses n = 1. The inner limit is floor(√(maxUpper − m²)), capped at m − 1. Each surviving pair costs one or two divisions per active query, and the loop over queries stops at the first upper bound below the hypotenuse.

**Output buffer.** Answers collect in one buffer and leave in 128 KiB blocks.

```cpp
char outputBuffer[flushBlockBytes];
int outputLength = 0;

void flushOutput() {
  if (outputLength > 0) {
    std::fwrite(outputBuffer, 1, static_cast<size_t>(outputLength), stdout);
    outputLength = 0;
  }
}

void appendInteger(long long value) {
  char digits[24];
  int length = 0;
  if (value == 0) {
    digits[length++] = '0';
  } else {
    while (value > 0) {
      digits[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
      value /= 10;
    }
  }
  while (length > 0) {
    outputBuffer[outputLength++] = digits[--length];
    if (outputLength == flushBlockBytes) flushOutput();
  }
  outputBuffer[outputLength++] = '\n';
  if (outputLength == flushBlockBytes) flushOutput();
}
```

The buffer is reused for the whole run, so the final flush costs one write.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over T queries | one byte buffer and four arrays of 100 slots |
| factor sieve | O(√maxM log log maxM) | one table of √maxM entries |
| primitive walk | one visit per parameter pair with m² + n² at most maxM | one mark array of √maxM entries |
| counting | one or two divisions per primitive per active query | one accumulator per query |

| measure | Big O |
|---|---|
| parameter pairs visited | O(maxM) |
| primitive triangles P | about 0.159 * maxM |
| counting | O(T * P) |
| space | O(√maxM + T) |

The naive form tests M² leg pairs per query. One shared primitive walk answers all queries together, and the memory stays at the square root of the largest bound.
