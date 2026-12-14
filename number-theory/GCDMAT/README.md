# GCDMAT - GCD of matrix (SPOJ)

<https://www.spoj.com/problems/GCDMAT/>

## Problem

An n×m matrix has `A[i][j] = gcd(i, j)`. Given T rectangle queries `i1 j1 i2 j2`, print the sum of `A` over rows `i1..i2` and columns `j1..j2`, modulo 10^9+7.

| item | bound |
|---|---|
| queries T | up to 500 |
| n, m | up to 50000 |

Sample:

```
2
3 2
1 1 2 2
2 1 3 2
```

Output:

```
5
5
```

## Idea

Use `gcd(i, j) = sum of phi(d) over the divisors d of gcd(i, j)`. Swapping the sums turns a rectangle query into `sum of phi(d) * countRows(d) * countCols(d)`, where `countRows(d)` is the number of multiples of d in `[i1..i2]`. Define the 2D prefix `F(x, y) = sum over i<=x, j<=y of gcd(i, j) = sum of phi(d) * floor(x/d) * floor(y/d)`, and answer each query by inclusion-exclusion. Both floors are constant on a block of divisors, so each `F` runs over O(sqrt(x) + sqrt(y)) blocks using prefix sums of `phi`.

## Why It Works

1. For every pair `(i, j)`, `sum of phi(d) over d | gcd(i, j)` equals `gcd(i, j)`, because the divisors of the gcd are exactly the common divisors.
2. Exchanging the sum over pairs with the sum over divisors, each d contributes `phi(d)` once per pair where d divides both coordinates, i.e. `phi(d)` times the product of the two multiple counts.
3. `F` is a 2D prefix sum of the matrix, so the rectangle equals `F(i2, j2) - F(i1-1, j2) - F(i2, j1-1) + F(i1-1, j1-1)`.
4. On the interval starting at d, `floor(x/d)` and `floor(y/d)` keep the same value up to `min(x / floor(x/d), y / floor(y/d))`, so one block adds `phiPrefix * floor(x/d) * floor(y/d)` exactly.
5. Every intermediate product is below `2^63` and is reduced modulo 10^9+7, so the answer is exact.

| term | meaning |
|---|---|
| `phi` | Euler totient from a linear sieve |
| `phiSum` | prefix sums of `phi` modulo 10^9+7 |
| `prefixSum(x, y)` | sum of gcd over the `x × y` upper-left rectangle |

## Code

```cpp
    int last = std::min(rows / rowQuotient, cols / colQuotient);
    long long window = phiSum[last] - phiSum[divisor - 1];
    if (window < 0) window += MOD;
    total = (total + window * rowQuotient % MOD * colQuotient) % MOD;
```

```cpp
    long long answer = prefixSum(rowHigh, colHigh) - prefixSum(rowLow - 1, colHigh) -
                       prefixSum(rowHigh, colLow - 1) + prefixSum(rowLow - 1, colLow - 1);
    answer %= MOD;
    if (answer < 0) answer += MOD;
```

## Complexity

| phase | time | space |
|---|---|---|
| totient sieve | O(M) | O(M) |
| one query | O(sqrt(n) + sqrt(m)) | O(1) |

| measure | Big O |
|---|---|
| time | O(M + T * (sqrt(n) + sqrt(m))) |
| space | O(M) |

M is `max(n, m)`, at most 50000.
