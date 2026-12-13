# ODDDIV - Odd Divisors (SPOJ)

<https://www.spoj.com/problems/ODDDIV/>

## Problem

For each test case with an odd K, a lower bound low and an upper bound high, count the integers in [low, high] that have exactly K divisors.

| item | bound |
|---|---|
| cases C | 0 < C < 100000 |
| K | 1 < K < 10000, always odd |
| low, high | 0 < low <= high < 10^10 |

Sample:

```
3
3 2 49
9 1 100
5 55 235
```

Output:

```
4
2
1
```

## Idea

A number has an odd number of divisors exactly when it is a perfect square, so with K odd only squares n = m^2 can qualify, and n < 10^10 means m < 10^5. For m = p1^e1 * p2^e2 * ..., m^2 = p1^(2e1) * p2^(2e2) * ..., so the divisor count of m^2 is (2e1+1)(2e2+1)... A smallest-prime-factor sieve computes that count for every m below 10^5; m is then bucketed by its count, and each query is two binary searches in the bucket for K over the root range [ceil(sqrt(low)), floor(sqrt(high))].

## Why It Works

1. The divisor function is odd exactly for perfect squares, and K is odd, so every valid n is a square m^2.
2. Every n < 10^10 is m^2 with m <= 99999, so the precomputation over m < 10^5 covers every possible answer.
3. For m = prod p^e, m^2 = prod p^(2e), hence tau(m^2) = prod (2e+1), computed by factoring m with its smallest prime factor.
4. Buckets are filled with m in increasing order, so the number of roots in [first, last] is upper_bound(last) - lower_bound(first).
5. The root range is exact: first = isqrt(low - 1) + 1 is the smallest m with m^2 >= low, and last = isqrt(high) is the largest m with m^2 <= high.

| term | meaning |
|---|---|
| `m` | square root of a candidate number |
| `count` | tau(m^2), the divisor count of m^2 |
| `byDivisorCount[k]` | sorted roots m with tau(m^2) = k |

## Code

```cpp
      count *= 2 * exponent + 1;
```

```cpp
    long long first = IntegerSquareRoot(low - 1) + 1;
    long long last = IntegerSquareRoot(high);
```

```cpp
      answer = static_cast<int>(
          std::upper_bound(roots.begin(), roots.end(), static_cast<int>(last)) -
          std::lower_bound(roots.begin(), roots.end(), static_cast<int>(first)));
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve and factor every m < 10^5 | O(M log M), M = 10^5 | O(M) |
| one query | O(log M) | O(1) |

| measure | Big O |
|---|---|
| time | O(M log M + C log M) |
| space | O(M) |
