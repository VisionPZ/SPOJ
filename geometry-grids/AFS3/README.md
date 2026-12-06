# AFS3 — Amazing Factor Sequence (hard) (SPOJ)

<https://www.spoj.com/problems/AFS3/>

## Problem

For each integer `N < 2^63`, compute `S(N)`, the prefix sum of proper divisor sums from `1` to `N`. Read `T <= 10^5` queries and output each exact 128-bit sum on its own line.

| item | bound |
|---|---|
| queries T | 1 to 10^5 |
| value N | 1 to 2^63 - 1 |
| judge limit | 2000 ms to 10000 ms, 1536 MB |

The answer can exceed 64 bits and reaches roughly 2.74 * 10^37 at `N = 2^63 - 1`.

Sample input:

```
6
1
2
3
10
100
1000000000000000000
```

Sample output:

```
0
1
2
32
3249
322467033424113218863487627735401433
```

## Idea

Counting weighted divisors under `x * y <= N` is like measuring the area under a curved roof with straight rafters. Adding `N * (N + 1) / 2` turns proper divisor sums into `sum d * floor(N / d)` over `d = 1..N`, which weighs every lattice point `(x, y)` under `x * y <= N` by `x`. A sieve table answers `N <= 10^5` in O(1) time. For larger `N`, split the hyperbola at `u = floor(sqrt(N))` and `v = min(u, 4 * floor(N^(1/3)))`, sum `x <= v` and `y <= v` in one shared loop, and walk the remaining strip `v < x <= u` along the integer convex hull above `x * y = N` using a Stern-Brocot vector stack and Euclidean floor-sum recursion. Native `unsigned __int128` arithmetic keeps every intermediate sum exact.

## Why It Works

1. Adding `1 + 2 + ... + N` to `S(N)` gives `sum_{x*y <= N} x`.
2. For `x = 1..v`, one division `q = floor(N / x)` contributes both column `x` (`x * q`) and row `x` (`triangularSum(q)`). Subtracting `v * triangularSum(v)` removes the double-counted `v x v` square, and adding `(u - v) * (triangularSum(u) - triangularSum(v))` covers the rectangle `v < x <= u, v < y <= u`.
3. Only the strip `v < x <= u, u < y <= floor(N / x)` remains, where each lattice point `(x, y)` contributes `x` directly and `y` by symmetry.
4. A Stern-Brocot stack maintains tangent chord vectors `(leftDx, leftDy)` strictly above `x * y = N`. Each chord covers `segLen` columns whose boundary drops linearly with slope `-leftDy / leftDx`, reducing the strip sum to three linear floor sums evaluated by `floorSumTriple`.
5. Fast paths for `segLen == 1`, `leftDx == 1`, and 64-bit numerator division inside `floorSumTriple` eliminate redundant recursion and 128-bit divisions.

| term | meaning |
|---|---|
| `smallPrefix` | precomputed `S(1..100000)` prefix table |
| `hullStack` | Stern-Brocot stack of primitive chord vectors `(dx, dy)` |
| `floorSumTriple` | Euclidean recursion computing `sum q`, `sum i*q`, and `sum q^2` |
| `solveLarge` | O(N^(1/3) log N) hyperbola hull solver for `N > 10^5` |

For `N = 6`, proper divisor sums for `1..6` are `0, 1, 1, 3, 1, 6`, giving `S(6) = 12`. Adding `triangularSum(6) = 21` gives `33 = 1*6 + 2*3 + 3*2 + 4*1 + 5*1 + 6*1`.

## Code

**Euclidean triple floor sum.** Evaluates the three linear floor sums with a 64-bit fast path for the numerator division.

```cpp
static FloorSums floorSumTriple(uint64_t countVal, uint64_t slopeVal, uint64_t offsetVal, uint64_t denomVal) {
  if (countVal == 0ULL) {
    return {0, 0, 0};
  }
  if (countVal == 1ULL) {
    uint64_t quot0 = offsetVal / denomVal;
    return {quot0, 0, static_cast<Unsigned128>(quot0) * quot0};
  }
  if (countVal == 2ULL) {
    uint64_t quot0 = offsetVal / denomVal;
    uint64_t quot1 = (slopeVal + offsetVal) / denomVal;
    return {static_cast<Unsigned128>(quot0) + quot1, quot1,
            static_cast<Unsigned128>(quot0) * quot0 + static_cast<Unsigned128>(quot1) * quot1};
  }
  uint64_t quotA = slopeVal / denomVal;
  uint64_t remA = slopeVal % denomVal;
  uint64_t quotB = offsetVal / denomVal;
  uint64_t remB = offsetVal % denomVal;
  uint64_t linSum64 = (countVal * (countVal - 1ULL)) >> 1;
  Unsigned128 linSum = linSum64;
  uint64_t doubleMinusOne = 2ULL * countVal - 1ULL;
  Unsigned128 sqSum = (linSum64 % 3ULL == 0ULL) ? static_cast<Unsigned128>(linSum64 / 3ULL) * doubleMinusOne
                                               : static_cast<Unsigned128>(linSum64) * (doubleMinusOne / 3ULL);
  Unsigned128 partZero = 0;
  Unsigned128 partOne = 0;
  Unsigned128 partTwo = 0;
  if (remA != 0ULL) {
    Unsigned128 numer = static_cast<Unsigned128>(remA) * (countVal - 1ULL) + remB;
    uint64_t nextCount = (numer >> 64) == 0 ? static_cast<uint64_t>(numer) / denomVal
                                            : static_cast<uint64_t>(numer / denomVal);
    if (nextCount > 0ULL) {
      FloorSums sub = floorSumTriple(nextCount, denomVal, denomVal - remB - 1ULL, remA);
      Unsigned128 prodMN = static_cast<Unsigned128>(nextCount) * (countVal - 1ULL);
      partZero = prodMN - sub.sumZero;
      partTwo = prodMN * nextCount - (sub.sumOne << 1) - sub.sumZero;
      partOne = linSum * nextCount - ((sub.sumTwo + sub.sumZero) >> 1);
    }
  }
  Unsigned128 resZero = static_cast<Unsigned128>(quotA) * linSum64 + static_cast<Unsigned128>(quotB) * countVal + partZero;
  Unsigned128 resOne = sqSum * quotA + static_cast<Unsigned128>(quotB) * linSum64 + partOne;
  Unsigned128 resTwo = sqSum * (static_cast<Unsigned128>(quotA) * quotA) +
                       static_cast<Unsigned128>(quotB) * quotB * countVal +
                       ((static_cast<Unsigned128>(quotA) * quotB * linSum64) << 1) +
                       ((partOne * quotA + partZero * quotB) << 1) + partTwo;
  return {resZero, resOne, resTwo};
}
```

Each recursive step reduces `(denomVal, remA)` just like Euclid's algorithm, finishing in O(log denomVal) steps.

**Shared direct strip and hull step.** One loop sums both `x <= splitV` and `y <= splitV`, then each hull chord accumulates its weighted lattice points.

```cpp
  Unsigned128 totalSum = 0;
  for (uint64_t curIdx = 1ULL; curIdx <= splitV; ++curIdx) {
    uint64_t quotVal = bigN / curIdx;
    totalSum += static_cast<Unsigned128>(curIdx) * quotVal + triangularSum(quotVal);
  }
  Unsigned128 triV = triangularSum(splitV);
  totalSum -= triV * splitV;
  totalSum += (triangularSum(rootN) - triV) * (rootN - splitV);
  if (splitV == rootN) {
    return totalSum - triangularSum(bigN);
  }
```

Merging the column and row loops halves the number of 64-bit divisions.

```cpp
    uint64_t segLen = std::min(repeatCount * leftDx, curX - splitV);
    if (segLen > 0ULL) {
      FloorSums sums;
      if (segLen == 1ULL) {
        sums = {0, 0, 0};
      } else if (leftDx == 1ULL) {
        uint64_t linSum = (segLen * (segLen - 1ULL)) >> 1;
        uint64_t doubleMinusOne = 2ULL * segLen - 1ULL;
        Unsigned128 sqSum = (linSum % 3ULL == 0ULL) ? static_cast<Unsigned128>(linSum / 3ULL) * doubleMinusOne
                                                    : static_cast<Unsigned128>(linSum) * (doubleMinusOne / 3ULL);
        sums = {static_cast<Unsigned128>(leftDy) * linSum, sqSum * leftDy,
                sqSum * (static_cast<Unsigned128>(leftDy) * leftDy)};
      } else {
        sums = floorSumTriple(segLen, leftDy, 0ULL, leftDx);
      }
      uint64_t linSeg = (segLen * (segLen - 1ULL)) >> 1;
      uint64_t hitCount = (segLen - 1ULL) / leftDx + 1ULL;
      uint64_t hitLin = (hitCount * (hitCount - 1ULL)) >> 1;
      Unsigned128 adjustX = static_cast<Unsigned128>(hitCount) * curX - static_cast<Unsigned128>(leftDx) * hitLin;
      Unsigned128 adjustTri = static_cast<Unsigned128>(hitCount) * curY + static_cast<Unsigned128>(leftDy) * hitLin;
      Unsigned128 sumY = static_cast<Unsigned128>(segLen) * curY + sums.sumZero;
      Unsigned128 sumXY = sumY * curX - (static_cast<Unsigned128>(curY) * linSeg + sums.sumOne) - adjustX;
      Unsigned128 sumY2 = static_cast<Unsigned128>(curY) * curY * segLen + ((sums.sumZero * curY) << 1) + sums.sumTwo;
      Unsigned128 sumTri = ((sumY2 + sumY) >> 1) - adjustTri;
      stripSum += sumXY + sumTri;
    }
```

Unit-step chords (`leftDx == 1`) evaluate in closed form without invoking `floorSumTriple`.

## Complexity

Small queries use a precomputed sieve table; large queries trace the hyperbola convex hull.

| phase | time | space |
|---|---|---|
| small sieve (`M = 10^5`) | O(M log M) | O(M) |
| small query (`N <= 10^5`) | O(1) | O(1) |
| large query (`N > 10^5`) | O(N^(1/3) log N) | O(N^(1/3)) stack (bounded < 65536) |

| measure | Big O |
|---|---|
| time | O(M log M + sum N^(1/3) log N) |
| space | O(M) |

A standard O(sqrt(N)) hyperbola split needs 3 * 10^9 divisions at `N = 2^63 - 1`, which times out. The convex hull cuts each large query to O(N^(1/3) log N).
