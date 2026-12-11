# FACT0 — Factoring Large Numbers (SPOJ)

<https://www.spoj.com/problems/FACT0/>

## Problem

Factor each integer (up to 15 digits) into primes and print `p^e` terms in increasing order, separated by spaces, until a line with 0.

| item | bound |
|---|---|
| numbers | about 10, up to 15 digits |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3111989
13091989
77145199750673
0
```

Output:

```
317^1 9817^1
17^2 89^1 509^1
328439^1 234884407^1
```

## Idea

Miller-Rabin decides primality for 64-bit values, and Pollard's rho finds a nontrivial divisor of a composite. A recursion splits the number until every part is prime, then the primes are sorted and run-length compressed into `p^e`.

## Why It Works

1. Miller-Rabin with the first twelve prime bases is deterministic below 2^64, so no composite is ever misclassified.
2. Pollard's rho cycles `x^2 + c` and takes differences against the doubled step; a gcd above 1 reveals a factor.
3. Recursively splitting both parts ends at primes, which is a complete factorization by unique factorization.
4. Sorting groups equal primes, and counting runs gives the exponents.

| term | meaning |
|---|---|
| `isPrime` | Miller-Rabin test |
| `pollard` | rho factor finder |
| `factorInto` | recursive split into primes |

## Code

```cpp
    while (divisor == 1) {
      x = (multiplyMod(x, x, value) + constant) % value;
      y = (multiplyMod(y, y, value) + constant) % value;
      y = (multiplyMod(y, y, value) + constant) % value;
      divisor = greatestCommonDivisor(x > y ? x - y : y - x, value);
    }
    if (divisor != value) return divisor;
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(n^(1/4)) expected | O(log n) |

| measure | Big O |
|---|---|
| time | O(n^(1/4)) expected per number |
| space | O(log n) for the factor list |
