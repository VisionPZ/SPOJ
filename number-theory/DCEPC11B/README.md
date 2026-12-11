# DCEPC11B - Boring Factorials (SPOJ)

<https://www.spoj.com/problems/DCEPC11B/>

## Problem

For T queries, each a prime P and an integer N with |N - P| <= 1000, print N! modulo P.

| item | bound |
|---|---|
| queries T | up to 1000 |
| prime P | 1 < P <= 2e9 |
| N | 1 <= N <= 2e9 |
| distance | abs(N - P) <= 1000 |
| judge limit | 1 s, 1536 MB |

Sample:

```
3
2 5
5 11
21 71
```

Output:

```
2
10
6
```

## Idea

When N >= P the factorial contains P, so the answer is 0. Otherwise N < P and Wilson's theorem gives (P-1)! = -1 modulo P. N! is therefore -1 times the inverse of the product of the terms from N+1 to P-1. That product has at most 1000 factors, and the inverse is one modular exponentiation by P-2.

## Why It Works

1. If N >= P, P divides N!, so N! = 0 modulo P.
2. Wilson: (P-1)! = -1 (mod P) for a prime P.
3. (P-1)! = N! * product(N+1 .. P-1), so N! = -1 * inverse(product).
4. Every factor is between 1 and P-1, so the product is invertible and Fermat gives inverse = product^(P-2).

| term | meaning |
|---|---|
| `product` | (N+1)(N+2)...(P-1) modulo P |
| `inverse` | product^(P-2) modulo P |
| `(p - inverse) % p` | minus the inverse, reduced |

## Code

```cpp
        if (n >= p) {
            std::printf("0\n");
            continue;
        }
```

```cpp
        long long product = 1;
        for (long long k = n + 1; k <= p - 1; ++k) {
            product = product * k % p;
        }
        const long long inverse = power(product, p - 2, p);
        std::printf("%lld\n", (p - inverse) % p);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O((P - N) + log P) | O(1) |
| all queries | O(T * (1000 + log P)) | O(1) |
