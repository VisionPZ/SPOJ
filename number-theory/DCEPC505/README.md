# DCEPC505 - Bazinga! (SPOJ)

<https://www.spoj.com/problems/DCEPC505/>

## Problem

The series lists every number that is the product of exactly two distinct primes, in increasing order (6, 10, 14, 15, 21, ...). For T queries, each with K, print the K-th element of the series.

| item | bound |
|---|---|
| cases T | up to 1000 |
| K | up to 2000000 |

Sample:

```
4
2
3
5
7
```

Output:

```
10
14
21
26
```

## Idea

Sieve the count of distinct prime factors into one byte array. A number qualifies exactly when that count is 2 and the number is squarefree, so multiples of `p*p` are invalidated during the same sieve. The qualifying numbers in increasing order form the series, and every query is a lookup by K.

## Why It Works

1. `omega[n]` counts the distinct primes dividing `n`, because each prime `p` increments every multiple once.
2. `p*p` multiples are overwritten as invalid, so a surviving `omega[n] == 2` means `n = p*q` with `p != q` both prime.
3. Every product of two distinct primes is counted exactly once, so the collected numbers are exactly the series.
4. Collecting in increasing `n` order makes the K-th collected number the K-th series element.
5. The limit grows until at least `maxK` numbers are collected, so every legal K is covered.

| term | meaning |
|---|---|
| `omega` | distinct prime factor count, 255 marks a non-squarefree number |
| `limit` | sieve bound, started from `6 * maxK` and doubled when needed |

## Code

```cpp
        for (int m = p; m <= limit; m += p) {
          if (omega[m] != 255) omega[m]++;
        }
        long long square = 1LL * p * p;
        for (long long m = square; m <= limit; m += square) {
          omega[static_cast<size_t>(m)] = 255;
        }
```

```cpp
      for (int n = 2; n <= limit && static_cast<int>(answers.size()) < maxK; n++) {
        if (omega[n] == 2) answers.push_back(n);
      }
```

```cpp
  for (int i = 0; i < caseCount; i++) {
    std::printf("%d\n", answers[queries[i] - 1]);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(L log log L) | O(L) |
| collection | O(L) | O(K) |
| queries | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(L log log L + T), L the sieve limit |
| space | O(L + K) |
