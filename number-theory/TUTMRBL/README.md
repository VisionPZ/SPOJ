# TUTMRBL - Playing with Marbles (SPOJ)

<https://www.spoj.com/problems/TUTMRBL/>

## Problem

For each n (2 <= n <= 10^7, terminated by 0) print the prime factorization of n as a product of non-rectangular numbers, then the number of distinct rectangles that can be built from n marbles. Rectangles are counted up to rotation, so they are the divisor pairs d * (n/d) with d <= n/d.

| item | bound |
|---|---|
| test cases | several per file, terminated by 0 |
| n | 2 to 10^7 (judge data is documented as reaching 10004569) |
| time limit | 1.943 s |
| source limit | 4096 B |

Sample:

```
24
23
0
```

Output:

```
24 = 2 * 2 * 2 * 3
With 24 marbles, 4 different rectangles can be constructed.
23 = 23
With 23 marbles, 1 different rectangles can be constructed.
```

## Idea

A number with a divisor pair 1 < d <= n/d is rectangular, so the non-rectangular numbers are exactly the primes, and the required product is the ordinary prime factorization. The rectangle count is the number of divisors up to sqrt(n), which equals ceil(tau(n)/2) for the divisor count tau(n). A smallest-prime-factor sieve up to the maximum n answers both parts per case.

## Why It Works

1. Every rectangle is a pair (d, n/d) with d <= n/d, and every such pair is a rectangle, so rectangles are counted by divisors d <= sqrt(n).
2. Divisor pairs pair up as d and n/d, and only d = n/d is self-paired, which happens exactly for perfect squares; hence ceil(tau/2) = (tau+1)/2.
3. Any composite n has a pair with 1 < d <= n/d, so only primes are non-rectangular, and the prime factorization is a valid product of non-rectangular numbers.
4. The sieve stores the smallest prime factor, so factors come out non-decreasing, and the multiplicity of each factor gives tau = product of (exponent+1).

## Code

```cpp
  for (int i = 2; (long long)i * i <= LIMIT; ++i)
    if (spf[i] == 0)
      for (long long j = (long long)i * i; j <= LIMIT; j += i)
        if (spf[j] == 0) spf[j] = (uint16_t)i;
```

```cpp
    int tau = 1;
    x = n;
    while (x > 1) {
      int p = spf[x] ? spf[x] : x;
      int exponent = 0;
      while (x % p == 0) {
        x /= p;
        ++exponent;
      }
      tau *= exponent + 1;
    }
```

```cpp
    putInt((tau + 1) / 2);
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve | O(LIMIT log log LIMIT) | O(LIMIT) |
| per case | O(log n) | O(1) |

| measure | Big O |
|---|---|
| time | O(LIMIT log log LIMIT + cases * log n) |
| space | O(LIMIT) |
