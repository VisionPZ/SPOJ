# IITKWPCF - Feluda and Numbers (SPOJ)

<https://www.spoj.com/problems/IITKWPCF/>

## Problem

For a fixed n, the equation is x² + y² + n = (x + y)². We want every positive x that pairs with a positive y, keeping only the x values that are not prime, sorted. The answer is a compact restatement: list the non-prime divisors of n/2.

Input: T cases, then one n per line. Output: for each case, the count of such x values followed by the values, or a single 0 when none exist.

| item | bound |
|---|---|
| cases T | up to 100 |
| n | up to 10^12 |
| time limit | 1 s |
| memory | 1536 MB |

Sample:

```
3
4
24
100
```

Output:

```
1 1
4 1 4 6 12
4 1 10 25 50
```

## Idea

The equation collapses: (x + y)² is x² + 2xy + y², so n = 2xy. Every solution is a divisor pair of m = n/2, and the x values are the divisors of m. A divisor of m is prime exactly when it is one of the distinct prime factors of m, so factor m once, generate all divisors, drop the prime factors, and sort. Scanning every x up to n is far slower than enumerating the divisors.

## Why It Works

1. Expanding the right side cancels x² and y², leaving n = 2xy.
2. Positive solutions of xy = m are the pairs (d, m/d) for every divisor d of m.
3. If a divisor d of m is prime, then d divides m, so d is a prime factor of m.
4. An odd n has no solution, because 2xy is even.

| term | meaning |
|---|---|
| `m` | n / 2 |
| `divisors` | every d that divides m |
| `factorPrime` | distinct primes of m |

Worked example for n = 24: m = 12 = 2² · 3, divisors 1, 2, 3, 4, 6, 12, prime factors 2 and 3, kept values 1, 4, 6, 12, printed as `4 1 4 6 12`.

## Code

The leftover after trial division is prime and joins the factor list:

```cpp
    if (remaining > 1) {
      factorPrime[factorCount] = remaining;
      factorExponent[factorCount] = 1;
      factorCount++;
    }
```

Divisors are built from the factors, one prime power at a time:

```cpp
        power *= factorPrime[index];
        for (int position = 0; position < previousCount; position++) {
          divisors[divisorCount++] = divisors[position] * power;
        }
```

A divisor is dropped when it matches one of the distinct prime factors:

```cpp
      for (int factor = 0; factor < factorCount; factor++) {
        if (factorPrime[factor] == divisors[index]) {
          isPrime = true;
          break;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve once | O(√maxN log log maxN) | O(√maxN) |
| factor m | O(π(√m)) | O(1) |
| generate divisors | O(d(m)) | O(d(m)) |
| sort and filter | O(d(m) log d(m)) | O(d(m)) |

| measure | Big O |
|---|---|
| time per case | O(√m + d(m) log d(m)) |
| space | O(d(m)) |

Here d(m) is the divisor count of m, at most a few thousand. The naive scan over all x up to n costs O(n) per case, while this method costs about O(√n) plus the divisor work.
