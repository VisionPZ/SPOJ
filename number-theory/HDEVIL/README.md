# HDEVIL - Alia and Handsome Devil (SPOJ)

<https://www.spoj.com/problems/HDEVIL/>

## Problem

For each of t cases (n, m) decide whether n is "handsome": sum every proper divisor of n (1 always counts as a proper divisor), reduce the sum modulo m, and check that the number of proper divisors of the residue is a Fibonacci number (0, 1, 1, 2, 3, 5, ...).

| item | bound |
|---|---|
| cases t | up to 100 |
| n | 2 to 10^9 |
| m | 1 to 10^8 |

Sample:

```
2
6 5
100 45
```

Output:

```
Case #1 : YES.
Case #2 : YES.
```

## Idea

The divisor sum is built by pairing each divisor d with n/d while d*d <= n, so only d <= sqrt(n) is visited. After `sum % m` the residue is below 10^8, so its proper-divisor count is again a trial division up to sqrt(residue). The count starts at 1 because 1 is always a proper divisor. Fibonacci membership is decided by walking 0, 1, 1, 2, ... while the current term is below the count.

## Why It Works

1. Every proper divisor of n other than 1 is either d or n/d for exactly one d with 2 <= d <= sqrt(n), so the paired loop adds each proper divisor exactly once.
2. A perfect square root d*d == n is added once, not twice.
3. The same pairing counts the proper divisors of the residue, starting from the divisor 1.
4. The count of proper divisors never exceeds 767 for a residue below 10^8, while the Fibonacci walk runs to at least 987, so it always either equals the count or passes it.
5. m divides the sum exactly when the residue is 0; the walk on 0 returns true, matching the 1 proper divisor convention.

| term | meaning |
|---|---|
| `total` | sum of the proper divisors of n |
| `reduced` | `total % m` |
| `divisorCount` | number of proper divisors of `reduced` |

## Code

```cpp
  long long total = 1;
  for (long long divisor = 2; divisor * divisor <= value; ++divisor) {
    if (value % divisor == 0) {
      total += divisor;
      if (divisor * divisor != value) total += value / divisor;
    }
  }
```

```cpp
    long long reduced = properDivisorSum(value) % modulus;
    long long divisorCount = 1;
    for (long long divisor = 2; divisor * divisor <= reduced; ++divisor) {
      if (reduced % divisor == 0) {
        ++divisorCount;
        if (divisor * divisor != reduced) ++divisorCount;
      }
    }
```

```cpp
  long long current = 0;
  long long next = 1;
  while (current < value) {
    long long following = current + next;
    current = next;
    next = following;
  }
  return current == value;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(sqrt n + sqrt m) | O(1) |
| all t cases | O(t * (sqrt n + sqrt m)) | O(1) |

| measure | Big O |
|---|---|
| time | 4.2 * 10^6 trial divisions for t = 100 |
| space | O(1) |
