# PAGAIN - Prime Again (SPOJ)

<https://www.spoj.com/problems/PAGAIN/>

## Problem

For each N, output the largest prime strictly smaller than N.

| item | bound |
|---|---|
| cases T | up to 10000 |
| N | 3 to 2^32 |

Sample:

```
3
5
10
17
```

Output:

```
3
7
13
```

## Idea

N is at most 2^32, so any prime below N has a factor test only up to sqrt(2^32) = 65536. Sieve the 6542 primes up to 65536 once, then walk down from N-1 through odd candidates and test each by trial division against that prime list. The first candidate with no divisor is the answer.

## Why It Works

1. A composite number at most 2^32 has a prime factor at most 65536, so dividing only by the sieved primes decides primality exactly.
2. The walk visits every odd value below N-1 (N-1 is made odd first), so the first prime it meets is the nearest one.
3. 2 is prime and every walk stops at 3 at the latest, so the answer always exists for N >= 3.

| term | meaning |
|---|---|
| `candidate` | current odd value being tested |
| `primes` | all primes up to 65536 |
| `composite` | sieve flags up to 65536 |

## Code

Sieve of the base primes:

```cpp
      primes[primeCount++] = value;
      for (long long multiple = 1LL * value * value; multiple <= 65536; multiple += value) {
        composite[multiple] = true;
      }
```

Trial division of one candidate:

```cpp
      for (int index = 0; index < primeCount; index++) {
        long long divisor = primes[index];
        if (divisor * divisor > (long long)candidate) break;
        if (candidate % divisor == 0) {
          isPrime = false;
          break;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve once | O(65536 log log 65536) | O(65536) |
| one query | O(gap * pi(65536)) worst case | O(1) |

| measure | Big O |
|---|---|
| time | O(65536 log log 65536 + T * gap * 6542) |
| space | O(65536) |
