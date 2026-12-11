# ABA12D - K-numbers (SPOJ)

<https://www.spoj.com/problems/ABA12D/>

## Problem

A K-number has a prime sum of divisors. For each of up to 10000 ranges [A, B] with B at most 10^6, count the K-numbers inside.

| item | bound |
|---|---|
| cases T | up to 10000 |
| A, B | 1 to 10^6 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
1 5
9 10
```

Output:

```
2
1
```

## Idea

Sieve the divisor sum sigma for all values up to 10^6, mark primes up to the largest sigma, and build a prefix count of values whose sigma is prime. Queries are then a subtraction.

## Why It Works

1. Adding each divisor to all of its multiples gives the exact divisor sum.
2. Testing that sum for primality uses a sieve up to the maximum sum, which stays below five million.
3. A prefix count answers any range by `prefix[B] - prefix[A-1]`.
4. The value 1 has sigma 1, which is not prime, so it is correctly excluded.

| term | meaning |
|---|---|
| `sigma` | sum of divisors |
| `composite` | primality sieve |
| `prefix` | K-number counts |

## Code

```cpp
  for (int divisor = 1; divisor <= limit; divisor++) {
    for (int multiple = divisor; multiple <= limit; multiple += divisor) {
      sigma[multiple] += divisor;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sigma sieve | O(limit log limit) | O(limit) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(limit log limit + T) |
| space | O(limit + max sigma) |
