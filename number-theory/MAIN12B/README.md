# MAIN12B - Prime divisors of lcm (SPOJ)

<https://www.spoj.com/problems/MAIN12B/>

## Problem

For each test case, given n integers, print the number of distinct prime divisors of their least common multiple and then the divisors themselves in non-decreasing order.

| item | bound |
|---|---|
| cases T | up to 100 |
| N per case | up to 100 |
| values ai | 1 to 10^12 |

Sample:

```
1
8
1 2 3 4 5 6 7 8
```

Output:

```
Case #1: 4
2
3
5
7
```

## Idea

A prime p divides lcm(a1..an) exactly when it divides at least one ai, so the answer is the union of the prime factor sets of the values. Every value is factored and its primes are appended to a vector; sorting and deduplicating the vector yields the required order. Values reach 10^12, so trial division up to sqrt is too slow in the worst case: the code uses deterministic Miller-Rabin to recognize primes and Pollard rho to split composite values.

## Why It Works

1. A prime divides lcm(a1..an) iff it divides some ai, since the lcm carries the maximum exponent of each prime.
2. Miller-Rabin with bases {2, 325, 9375, 28178, 450775, 9780504, 1795265022} is a proven deterministic test for all 64-bit integers, so no prime is ever rejected.
3. Pollard rho returns a non-trivial divisor d of a composite n with gcd(d, n) = d and 1 < d < n; recursing on d and n/d factors n completely.
4. Every factor emitted by the recursion is prime, so the vector holds exactly the prime divisors; sort plus unique turns it into the distinct sorted list the statement asks for.

| term | meaning |
|---|---|
| `multiplyMod` | 128-bit product reduced modulo n |
| `isPrime` | deterministic Miller-Rabin for 64-bit values |
| `pollard` | one non-trivial divisor of a composite value |
| `collect` | recursive factorization appending primes |

## Code

```cpp
  static const U64 bases[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
```

```cpp
      U64 difference = slow > fast ? slow - fast : fast - slow;
      divisor = gcdValue(difference, value);
```

```cpp
    std::sort(primes.begin(), primes.end());
    primes.erase(std::unique(primes.begin(), primes.end()), primes.end());
    std::printf("Case #%d: %d\n", caseIndex, static_cast<int>(primes.size()));
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(log^3 ai) Miller-Rabin, expected O(ai^(1/4)) Pollard rho | O(1) |
| one case | O(N log^3 A) plus sorting O(M log M) | O(M) |
| all cases | O(T (N log^3 A + M log M)) | O(M) |

| measure | Big O |
|---|---|
| time | dominated by factorization, sub-linear in each ai |
| space | linear in the number of distinct primes M |
