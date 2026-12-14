# GCDS — Smallest Coprime Number (SPOJ)

<https://www.spoj.com/problems/GCDS/>

## Problem

You get n numbers and must output the smallest integer x > 1 that is coprime to all of them.

Input: T test cases. Each case is n on one line and n numbers on the next line. Output: one x per case.

| item | bound |
|---|---|
| test cases T | 1 to 10 |
| numbers per case n | 1 to 100000 |
| each number a_i | 1 to 10000000 |
| time limit | 0.4 s to 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample input:

```
3
3
5 7 25
4
1 2 3 4
1
2
```

Sample output:

```
2
5
3
```

## Idea

Treat the primes as names on a list: every prime that divides some a_i gets crossed off, and the answer is the first name left.

Only primes matter. If x is composite, one of its prime factors is smaller and still coprime to all a_i, so the minimum x > 1 is always a prime.

The program sieves the smallest prime factor of every odd number up to 10^7, factors each a_i by repeated division, marks every prime it meets, and scans the primes in increasing order for the first unmarked one. Factoring one value costs O(log a_i).

The naive way tries x = 2, 3, 4, ... and runs gcd(x, a_i) for every i, which costs answer × n gcd calls.

## Why It Works

1. gcd(x, a) = 1 exactly when no prime divides both x and a.
2. After the marking pass, `forbiddenPrime` is set exactly for primes that divide at least one a_i.
3. The first unmarked prime p shares no factor with any a_i, so p is a legal x.
4. Every number x with 1 < x < p has a prime factor below p, and every prime below p is marked, so no smaller x works.

| term | meaning |
|---|---|
| `forbiddenPrime` | flag per prime: it divides some a_i |
| `smallestOddFactor` | smallest prime factor of each odd number |
| `primeList` | all odd primes up to 10^7, increasing |

Worked example:

```
a = 5 7 25          marked {5, 7}                        answer 2
a = 1 2 3 4         marked {2, 3}                        answer 5
a = 2               marked {2}                           answer 3
a = 9699690         marked {2,3,5,7,11,13,17,19}         answer 23
```

Each row crosses off the prime factors of the values and keeps the smallest prime that survives.

## Code

Sieve core: each odd composite is stamped once with its smallest prime factor.

```cpp
        for (int index = 0; index < primeCount; ++index) {
            int prime = primeList[index];
            long long composite = static_cast<long long>(prime) * value;
            if (composite > maxValue) {
                break;
            }
            smallestOddFactor[composite >> 1] = static_cast<std::uint16_t>(prime);
```

Factoring one value: strip 2, then divide out each smallest factor until the value reaches 1.

```cpp
    while (value > 1) {
        int factor = smallestOddFactor[value >> 1];
        if (factor == 0) {
            factor = value;
        }
        markFactor(factor);
        while (value % factor == 0) {
            value /= factor;
        }
    }
```

A zero smallest factor means the remaining value is itself prime, so it is marked directly.

Answer scan: check 2, then walk the odd primes for the first unmarked one.

```cpp
        int answer = 0;
        if (!forbiddenPrime[2]) {
            answer = 2;
        } else {
            for (int index = 0; index < primeCount; ++index) {
                int prime = primeList[index];
                if (!forbiddenPrime[prime]) {
                    answer = prime;
                    break;
                }
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve to 10^7 | O(V) | O(V) |
| factoring all values | O(n log A) | O(V) |
| answer scan | O(pi(A)) worst | O(1) |

| measure | Big O |
|---|---|
| time | O(V + n log A) |
| space | O(V) |

V = 10^7 and A = 10^7, so the sieve dominates at about 10^7 steps per run. The naive gcd loop costs O(answer × n) gcd calls, which grows with the answer instead of with the value range.
