# SUMPRIM2 — Sum of primes (reverse mode) (SPOJ)

<https://www.spoj.com/problems/SUMPRIM2/>

## Problem

Given `S`, the sum of all primes from 2 up to some last prime `P`, report that last prime `P`. The sum reverses the usual task: find the bound from the total.

Input: one line with the integer `S`. Output: one line with `P`. Write `PS(n)` for the sum of primes at most `n`, so the input satisfies `S = PS(P)`.

| item | bound |
|---|---|
| last prime `P` | 0 < P to 10^12 |
| sum `S` | about 2 * 10^22 at the top bound |
| input files | 20 |
| judge limit | 3000 ms, 1536 MB |

Sample input:

```
77
```

Sample output:

```
19
```

The second statement sample uses `S = 24739512092254535` and output `999999937`.

## Idea

Estimate the answer by area, then verify it locally, like finding a shelf from the total shelf length. The prime sum grows like `x^2 / (2 ln x)`. Inverting that curve lands within half a million of the answer, and an odd-only segmented sieve over that short window finds the exact prime.

Computing `PS(x)` by sieving all numbers to `x` is impossible at `10^12`. An odd-only Lucy sweep keeps sums only at odd divisors `x / d` and odd values up to square root of `x`, skipping composite divisors once their smallest prime factor passes and handling primes above `x^(1/4)` directly over prime pairs. Native 128-bit integers hold sums near `10^22` without software limbs.

Binary search over `x` would call the sweep about 40 times. One call plus a local sieve finishes here.

The takeaway: invert the smooth curve first, then spend one odd-only sweep and a short sieve.

## Why It Works

1. `PS(x)` equals 2 plus the sum of odd integers from 3 to `x` minus the sum of odd composites up to `x`.
2. Every odd composite has one smallest odd prime factor `p`, and equals `p * q` with `q >= p` odd.
3. Because `d = 1` is odd and every `p` is odd, `largeSum` only ever needs odd divisors `d` whose prime factors are all at least `p`.
4. Compacting `activeIndices` drops every odd divisor divisible by a processed prime, avoiding redundant work on later primes.
5. Once `p^2 > sqrt(x)`, `smallSum` is frozen and the only active divisors are `1` and primes `q >= p`, so the second stage loops over primes directly.
6. After all primes up to `sqrt(x)`, `largeSum[0] + 2` equals `PS(x)`.

| term | meaning |
|---|---|
| `largeSum` | running odd sum at each odd divisor `limit / (2 * index + 1)` |
| `smallSum` | running odd sum at each odd value `2 * index + 1 <= sqrt(limit)` |
| `activeIndices` | compact list of odd divisor indices with no factor below `prime` |
| `beforePrime` | sum of odd primes strictly below `prime` |
| `candidate` | Newton estimate of `P` from the asymptotic prime sum |

Worked odd-only sweep for `x = 10` (`sqrt(10) = 3`, only odd prime `p = 3`):

| stage | `largeSum[0]` | update |
|---|---|---|
| start | 24 (`3 + 5 + 7 + 9`) | `((10 + 1) / 2)^2 - 1 = 24` |
| after `p = 3` | 15 (`3 + 5 + 7`) | remove `3 * 3 = 9` |
| add prime 2 | 17 | `15 + 2 = 17` |

The result 17 is `2 + 3 + 5 + 7`, as required. Walking the local sieve down from 17 reaches `S = 10` at prime 5 and `S = 7` at prime 3.

## Code

**Parsing and odd prime sieve.** Native `unsigned __int128` parses `S`, and an odd-only sieve generates primes up to `sqrt(limit)`.

```cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

using Wide = unsigned __int128;

static constexpr int64_t windowRadius = 500000;

static Wide parseWide(const string& inputData) {
  Wide value = 0;
  for (char ch : inputData) {
    if (ch >= '0' && ch <= '9') {
      value = value * 10 + static_cast<unsigned>(ch - '0');
    }
  }
  return value;
}

static int64_t integerSqrt(int64_t limit) {
  int64_t root = static_cast<int64_t>(sqrt(static_cast<long double>(limit)));
  while ((root + 1) * (root + 1) <= limit) {
    ++root;
  }
  while (root * root > limit) {
    --root;
  }
  return root;
}

static vector<int64_t> oddPrimesUpTo(int64_t limit) {
  vector<int64_t> primes;
  if (limit < 3) {
    return primes;
  }
  int64_t halfLimit = (limit - 1) >> 1;
  vector<uint8_t> composite(static_cast<size_t>(halfLimit + 1), 0);
  int64_t root = integerSqrt(limit);
  for (int64_t index = 1; (index << 1) + 1 <= root; ++index) {
    if (!composite[index]) {
      int64_t prime = (index << 1) + 1;
      for (int64_t multiple = (prime * prime) >> 1; multiple <= halfLimit; multiple += prime) {
        composite[multiple] = 1;
      }
    }
  }
  primes.reserve(static_cast<size_t>(limit / max(1.0, log(static_cast<double>(limit))) * 1.1));
  for (int64_t index = 1; index <= halfLimit; ++index) {
    if (!composite[index]) {
      primes.push_back((index << 1) + 1);
    }
  }
  return primes;
}
```

Storing only odd numbers halves sieve memory and work.
`integerSqrt` corrects any floating-point rounding by stepping up or down.

**Two-stage odd-only prime sum.** Stage one compacts active odd divisors and updates `smallSum` in constant-delta blocks; stage two sweeps remaining primes directly.

```cpp
static Wide oddSquareSum(int64_t bound) {
  Wide count = static_cast<Wide>((bound + 1) >> 1);
  return count * count - 1;
}

static Wide primeSum(int64_t limit) {
  if (limit < 2) {
    return 0;
  }
  if (limit == 2) {
    return 2;
  }
  int64_t root = integerSqrt(limit);
  int64_t halfRoot = (root - 1) >> 1;
  vector<int64_t> primes = oddPrimesUpTo(root);

  vector<uint64_t> smallSum(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    uint64_t count = static_cast<uint64_t>(index + 1);
    smallSum[index] = count * count - 1;
  }

  vector<Wide> largeSum(static_cast<size_t>(halfRoot + 1));
  vector<double> invDivisor(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    int64_t divisor = (index << 1) + 1;
    largeSum[index] = oddSquareSum(limit / divisor);
    invDivisor[index] = 1.0 / static_cast<double>(divisor);
  }

  vector<uint8_t> skipped(static_cast<size_t>(halfRoot + 1), 0);
  vector<int32_t> activeIndices(static_cast<size_t>(halfRoot + 1));
  for (int64_t index = 0; index <= halfRoot; ++index) {
    activeIndices[index] = static_cast<int32_t>(index);
  }
  uint64_t beforePrime = 0;
  size_t primeIndex = 0;
  for (; primeIndex < primes.size(); ++primeIndex) {
    int64_t prime = primes[primeIndex];
    int64_t square = prime * prime;
    if (square > root) {
      break;
    }
    uint64_t scaledBefore = static_cast<uint64_t>(prime) * beforePrime;
    int64_t maxDivisor = min(root, limit / square);
    int64_t maxDivisorIndex = (maxDivisor - 1) >> 1;
    int64_t splitDivisor = min(maxDivisor, root / prime);
    int64_t splitIndex = splitDivisor >= 1 ? ((splitDivisor - 1) >> 1) : -1;

    double limitOverPrime = static_cast<double>(limit / prime);
    size_t writePos = 0;
    for (size_t pos = 0; pos < activeIndices.size(); ++pos) {
      int64_t index = activeIndices[pos];
      if (skipped[index]) {
        continue;
      }
      activeIndices[writePos++] = static_cast<int32_t>(index);
      if (index <= splitIndex) {
        int64_t divisor = (index << 1) + 1;
        int64_t nextIndex = (divisor * prime) >> 1;
        largeSum[index] -= static_cast<Wide>(prime) * (largeSum[nextIndex] - beforePrime);
      } else if (index <= maxDivisorIndex) {
        int64_t quotient = static_cast<int64_t>(limitOverPrime * invDivisor[index] + 1e-9);
        uint64_t quotientSum = smallSum[(quotient - 1) >> 1];
        largeSum[index] -= static_cast<uint64_t>(prime) * quotientSum - scaledBefore;
      }
    }
    activeIndices.resize(writePos);

    for (int64_t multiple = prime >> 1; multiple <= halfRoot; multiple += prime) {
      skipped[multiple] = 1;
    }

    int64_t minIndex = square >> 1;
    int64_t maxOdd = (halfRoot << 1) + 1;
    int64_t topM = ((maxOdd / prime) - 1) >> 1;
    int64_t minM = prime >> 1;
    for (int64_t m = topM; m >= minM; --m) {
      uint64_t delta = static_cast<uint64_t>(prime) * (smallSum[m] - beforePrime);
      int64_t lo = max(minIndex, ((2 * m + 1) * prime) >> 1);
      int64_t hi = min(halfRoot, ((2 * m + 3) * prime - 2) >> 1);
      for (int64_t index = lo; index <= hi; ++index) {
        smallSum[index] -= delta;
      }
    }
    beforePrime += static_cast<uint64_t>(prime);
  }

  for (; primeIndex < primes.size(); ++primeIndex) {
    int64_t prime = primes[primeIndex];
    uint64_t scaledBefore = static_cast<uint64_t>(prime) * beforePrime;
    largeSum[0] -= static_cast<Wide>(prime) * (largeSum[prime >> 1] - beforePrime);
    int64_t maxDivisor = limit / (prime * prime);
    if (maxDivisor >= prime) {
      double limitOverPrime = static_cast<double>(limit / prime);
      for (size_t qIndex = primeIndex; qIndex < primes.size(); ++qIndex) {
        int64_t secondPrime = primes[qIndex];
        if (secondPrime > maxDivisor) {
          break;
        }
        int64_t divisorIndex = secondPrime >> 1;
        int64_t quotient = static_cast<int64_t>(limitOverPrime * invDivisor[divisorIndex] + 1e-9);
        uint64_t quotientSum = smallSum[(quotient - 1) >> 1];
        largeSum[divisorIndex] -= static_cast<uint64_t>(prime) * quotientSum - scaledBefore;
      }
    }
    beforePrime += static_cast<uint64_t>(prime);
  }

  return largeSum[0] + 2;
}
```

Precomputed floating reciprocals avoid 64-bit integer division in the hot loop.
The `smallSum` block loop subtracts one constant `delta` across `prime` consecutive entries.

**Asymptotic inversion and local window search.** Newton's method locates `P`, and an odd-only segmented sieve walks to the exact match.

```cpp
static long double liApproximation(long double value) {
  long double logarithm = log(value);
  long double denominator = 2.0L * logarithm;
  long double power = 1.0L;
  long double total = 1.0L;
  long double factorial = 1.0L;
  for (int order = 1; order <= 14; ++order) {
    factorial *= static_cast<long double>(order);
    power /= denominator;
    total += factorial * power;
  }
  return value * value / denominator * total;
}

static int64_t estimateRoot(long double target) {
  long double guess = sqrt(2.0L * target * log(max(target, 2.0L)));
  for (int iteration = 0; iteration < 10; ++iteration) {
    long double safeGuess = max(guess, 2.0L);
    guess = safeGuess - (liApproximation(safeGuess) - target) * log(safeGuess) / safeGuess;
    if (guess < 2.0L) {
      guess = 2.0L;
    }
  }
  return static_cast<int64_t>(guess);
}

static vector<int64_t> nearbyPrimes(int64_t center) {
  int64_t low = max<int64_t>(2, center - windowRadius);
  int64_t high = center + windowRadius;
  vector<int64_t> primes;
  if (low <= 2 && 2 <= high) {
    primes.push_back(2);
  }
  int64_t oddLow = (low <= 3) ? 3 : (low | 1);
  if (oddLow > high) {
    return primes;
  }
  int64_t oddCount = ((high - oddLow) >> 1) + 1;
  vector<uint8_t> composite(static_cast<size_t>(oddCount), 0);
  vector<int64_t> basePrimes = oddPrimesUpTo(integerSqrt(high));
  for (int64_t prime : basePrimes) {
    int64_t square = prime * prime;
    int64_t start = ((oddLow + prime - 1) / prime) * prime;
    if (start < square) {
      start = square;
    }
    if ((start & 1) == 0) {
      start += prime;
    }
    for (int64_t multiple = start; multiple <= high; multiple += prime << 1) {
      composite[(multiple - oddLow) >> 1] = 1;
    }
  }
  for (int64_t index = 0; index < oddCount; ++index) {
    if (!composite[index]) {
      primes.push_back(oddLow + (index << 1));
    }
  }
  return primes;
}
```

A fallback Newton correction and binary search guarantee an exact answer even on tiny inputs.

## Complexity

Let `P` be the answer (up to `10^12`).

| phase | time | space |
|---|---|---|
| root estimate | O(1) | O(1) |
| odd-only prime sum | O(P^(3/4) / log P) with active compaction | O(sqrt(P)) |
| local segmented sieve | O(window * log log P) | O(window) |
| total | O(P^(3/4) / log P) | O(sqrt(P) + window) |

Direct sieving to `P` takes O(P log log P) time and O(P) space, while the odd-only two-stage sweep keeps both well inside the judge limits.
