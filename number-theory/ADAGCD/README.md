# ADAGCD - Ada and GCD (SPOJ)

<https://www.spoj.com/problems/ADAGCD/>

## Problem

N numbers are given as products of their factors. Print the gcd of the N numbers modulo 10^9+7.

| item | bound |
|---|---|
| N | 2 to 10^6 |
| Mi (factors per number) | 1 to 10^6-1 |
| Aj (each factor) | 1 to 10^7 |
| sum of Mi | up to 10^6 |

Sample:

```
3
4 1 2 3 4
1 36
2 6 5
```

Output:

```
6
```

## Idea

The gcd is `product over primes p of p^(min exponent of p among the N numbers)`. A smallest-prime-factor sieve up to the largest factor that appears splits every Aj into primes. Within one number the exponents of each prime are added, across numbers the minimum is kept, and a count records in how many numbers each prime appeared. A prime enters the answer only when that count equals N, because a prime missing from one number has minimum exponent zero.

## Why It Works

1. Every number is the product of its factors, so its prime exponents are the sums of the exponents of those factors.
2. The exponent of p in the gcd is the minimum of its exponents over the N numbers, and an absent prime counts as exponent 0.
3. Keeping the per-prime minimum together with the occurrence count makes exactly the primes present in all N numbers contribute.
4. `p^e mod 10^9+7` is computed by binary exponentiation with 64-bit products, so the huge gcd never has to be materialized.

| term | meaning |
|---|---|
| `spf` | smallest prime factor of each value up to the largest Aj |
| `numberExp` | exponent of a prime inside the number being processed |
| `minExp` | smallest exponent seen so far for that prime |
| `occurrences` | in how many numbers that prime has appeared |

## Code

```cpp
            while (a > 1) {
                int p = spf[(size_t)a];
                int e = 0;
                do {
                    a /= p;
                    e++;
                } while (a % p == 0);
```

```cpp
            if (occurrences[(size_t)p] == 0) {
                primes.push_back(p);
                minExp[(size_t)p] = numberExp[(size_t)p];
            } else if (numberExp[(size_t)p] < minExp[(size_t)p]) {
                minExp[(size_t)p] = numberExp[(size_t)p];
            }
            occurrences[(size_t)p]++;
```

```cpp
        if (occurrences[(size_t)p] == n) {
            answer = answer * power(p, minExp[(size_t)p]) % MOD;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(A log log A) | O(A) |
| factorization | O(sum Mi log A) | O(A) |
| final product | O(pi(A) log E) | O(A) |

A is the largest factor, at most 10^7.

| measure | Big O |
|---|---|
| time | O(A log log A + sum Mi log A) |
| space | O(A) |
