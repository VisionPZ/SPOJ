# HARSHAD - Devlali primes (SPOJ)

<https://www.spoj.com/problems/HARSHAD/>

## Problem

Every positive number r claims exactly one number: r plus the sum of r's digits. Numbers that nobody claims are called Devlali. Count the Devlali numbers that are also prime inside each query range [A, B].

Input: one integer Q, then Q lines with A and B. Output: Q lines, one count per query, with both ends included.

| item | bound |
|---|---|
| queries Q | up to 100000 |
| A, B | 0 to 1000000, A <= B |
| time limit | 2.175 s |
| source limit | 5000 B |
| memory limit | 1536 MB |

Sample:

```
3
1 3
0 10
5 8
```

Output:

```
1
3
2
```

## Idea

Picture a guest list: each number r writes one name, r plus its digit sum. A name is taken when some r wrote it, so unclaimed numbers are Devlali. The trick is one pass up to the largest allowed value 10^6: mark every claimed number, sieve primes at the same time, and keep a running count. Each query then costs one subtraction. Scanning [A, B] per query and retesting primality would cost O(Q * 10^6), far too slow for 10^5 queries.

## Why It Works

1. d(r) = r + digitSum(r) is always greater than r, so a number m <= 10^6 can only be claimed by some r < m. One pass over r = 1..10^6 marks every claimed number.
2. m is Devlali exactly when no r marked it.
3. The sieve marks exactly the composites, so a number that is prime and unmarked is a Devlali prime.
4. `devlaliPrimePrefix[v]` counts Devlali primes in [0, v], so the count in [A, B] is `devlaliPrimePrefix[B] - devlaliPrimePrefix[A-1]`, and the A = 0 case drops the second term.

| term | meaning |
|---|---|
| `d(r)` | r plus the sum of its digits |
| `isGenerated[m]` | some r claimed m |
| `devlaliPrimePrefix[v]` | Devlali primes in [0, v] |
| answer for [A, B] | `devlaliPrimePrefix[B] - devlaliPrimePrefix[A-1]` |

A script enumerates the claims for small values. Even numbers below 10 are claimed by half of themselves, while 3, 5 and 7 stay unclaimed.

| m | claimed by |
|---|---|
| 2 | d(1) = 2 |
| 11 | d(10) = 11 |
| 29 | d(19) = 29 |
| 3 | nobody, Devlali prime |
| 20 | nobody, Devlali but not prime |

The same script counts Devlali primes below 200: 3, 5, 7, 31, 53, 97. The next table shows the counts it reports for whole ranges, and the sample rows match.

| range | count |
|---|---|
| [1, 3] | 1 |
| [0, 10] | 3 |
| [5, 8] | 2 |
| [0, 30] | 3 |
| [0, 100] | 6 |
| [29, 29] | 0 |
| [30, 1000] | 18 |

## Code

Mark every claimed number in one pass; the digit sum is peeled off with `% 10` and `/ 10`.

```cpp
  for (int root = 1; root <= kMaxValue; root++) {
    int generated = root + digitSum(root);
    if (generated <= kMaxValue) isGenerated[generated] = true;
  }
```

Fold primes and unclaimed numbers into one prefix array so each range is a difference of two entries.

```cpp
  devlaliPrimePrefix[0] = 0;
  for (int value = 1; value <= kMaxValue; value++) {
    bool devlaliPrime = isPrime[value] && !isGenerated[value];
    devlaliPrimePrefix[value] = devlaliPrimePrefix[value - 1] + (devlaliPrime ? 1 : 0);
  }
```

Answer each query in constant time; A = 0 reads as an empty prefix.

```cpp
    int before = lower > 0 ? devlaliPrimePrefix[lower - 1] : 0;
    std::printf("%d\n", devlaliPrimePrefix[upper] - before);
```

## Complexity

With L = 10^6 as the largest value:

| phase | time | space |
|---|---|---|
| prime sieve | O(L log log L) | O(L) |
| claim marking | O(L) | O(L) |
| prefix count | O(L) | O(L) |
| each query | O(1) | O(1) |
| total | O(L log log L + Q) | O(L) |

| measure | Big O |
|---|---|
| time | O(L log log L + Q) |
| space | O(L) |

The tables hold two byte arrays and one integer array, about 6 MB against the 1536 MB limit. A per-query scan with trial division is O(Q * L * sqrt(L)), so precomputation pays off after a few queries.
