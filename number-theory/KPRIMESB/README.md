# KPRIMESB - Almost Prime Numbers Again (SPOJ)

<https://www.spoj.com/problems/KPRIMESB/>

## Problem

A number is Almost Prime when it is composite and not divisible by any of K given primes. For each of T test cases with N and K primes (all below 50), count the Almost Prime numbers not greater than N.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | 0 to 1000000 |
| K | 1 to 10 |
| primes | below 50 |

Sample:

```
2
1000 3
2 3 5
49 3
2 3 5
```

Output:

```
Case 1: 100
Case 2: 1
```

## Idea

Sieve the primes up to 10^6 once and keep a prefix count `primeCount[n]`, so the composites up to n are `(n - 1) - primeCount[n]`. From that, subtract the composites divisible by at least one given prime using inclusion-exclusion over the subsets of the K primes: for a subset with product d, exactly `n / d` numbers up to n are multiples of d, and one of them is prime (d itself) only when d is prime. Odd-size subsets are removed, even-size subsets added back.

## Why It Works

1. Every integer up to n is 1, a prime, or a composite, so composites = `(n - 1) - primeCount[n]` for n >= 4.
2. Among multiples of d <= n, the primes are exactly d itself when d is prime, hence `n / d - 1` composites for prime d and `n / d` otherwise.
3. Inclusion-exclusion over subsets of the given primes counts each composite divisible by at least one of them exactly once.
4. Subtracting that union from all composites leaves exactly the composites divisible by none of the primes.
5. Products above n contribute nothing and are skipped, so no term overflows.

| term | meaning |
|---|---|
| `primeCount[n]` | primes up to n |
| `product` | product of a prime subset |
| `bits` | subset size |

## Code

```cpp
  for (int value = 2; value * value <= limit; value++) {
    if (!isPrime[value]) continue;
    for (int multiple = value * value; multiple <= limit; multiple += value) {
      isPrime[multiple] = false;
    }
  }
```

```cpp
    if (n >= 4) {
      answer = (n - 1) - primeCount[n];
```

```cpp
        long long term = n / product;
        if (bits == 1) term--;
        if (bits % 2 == 1) {
          answer -= static_cast<int>(term);
        } else {
          answer += static_cast<int>(term);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(10^6 log log 10^6) | O(10^6) |
| one case | O(2^K · K) | O(1) |

| measure | Big O |
|---|---|
| time | O(10^6 log log 10^6 + T · 2^K · K) |
| space | O(10^6) |
