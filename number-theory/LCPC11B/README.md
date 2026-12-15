# LCPC11B - Co-Prime (SPOJ)

<https://www.spoj.com/problems/LCPC11B/>

## Problem

For each test case `A B N`, count the integers in `[A, B]` that are relatively prime to `N`, i.e. whose greatest common divisor with `N` is 1. Output them as `Case #k: count`.

| item | bound |
|---|---|
| cases T | up to 100 |
| A, B | 1 to 10^15, A <= B |
| N | 1 to 10^9 |

Sample:

```
2
1 10 2
3 15 5
```

Output:

```
Case #1: 5
Case #2: 10
```

## Idea

Factor `N` into its distinct primes (at most 9 of them). Let `f(X)` be the count of integers in `[1, X]` divisible by none of those primes. Inclusion-exclusion over the subsets of primes gives `f(X) = sum over S of (-1)^|S| * floor(X / product(S))`, because the multiples of a subset's product in `[1, X]` are exactly `floor(X / product(S))`. The answer for a range is `f(B) - f(A - 1)`.

## Why It Works

1. An integer shares a common divisor above 1 with `N` exactly when it is divisible by at least one distinct prime factor of `N`, so being coprime means avoiding all of them.
2. For a fixed subset `S`, the integers divisible by every prime in `S` are the multiples of `product(S)`, and there are `floor(X / product(S))` of them up to `X`.
3. The alternating sum over all subsets is the standard inclusion-exclusion count of integers divisible by none of the primes, hence `f(X)`.
4. Every integer in `[A, B]` is in `[1, B]` but not in `[1, A - 1]`, so `f(B) - f(A - 1)` counts exactly the coprime ones in the range.
5. `2*3*5*7*11*13*17*19*23 < 10^9 < 2*3*5*7*11*13*17*19*23*29`, so there are at most 9 primes and at most 512 subsets; each product divides `N <= 10^9`, and `X <= 10^15`, so all values fit in 64-bit integers.

| term | meaning |
|---|---|
| `primes[k]` | distinct prime factor of N |
| `product` | product of the primes in one subset |
| `bits` | subset size, which decides the sign |
| `count_coprime(limit)` | f(limit) |

## Code

```cpp
    for (u64 factor = 2; factor <= value / factor; ++factor) {
        if (value % factor != 0) {
            continue;
        }
        primes[count++] = factor;
        while (value % factor == 0) {
            value /= factor;
        }
    }
```

```cpp
        i64 multiples = static_cast<i64>(limit / product);
        if ((bits & 1) == 1) {
            total -= multiples;
        } else {
            total += multiples;
        }
```

```cpp
        i64 answer = count_coprime(b, primes, primeCount)
                     - count_coprime(a - 1, primes, primeCount);
        std::printf("Case #%d: %lld\n", caseIndex, answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(sqrt N + 2^k * k) | O(1) |
| whole input | O(T * (sqrt N + 2^k * k)) | O(1) |

| measure | Big O |
|---|---|
| time | linear in T, k <= 9 distinct primes |
| space | O(1) |
