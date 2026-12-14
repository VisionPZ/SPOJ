# PROBLEM4 - Introduction to Primitive Roots (SPOJ)

<https://www.spoj.com/problems/PROBLEM4/>

## Problem

Each test case gives one integer `n`. If `n` is prime, print the case number, a colon, and the product of all primitive roots of `n` modulo `n`. If `n` is not prime, print the case number, a colon, and `NOTPRIME`.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| n | 3 to 10000 |

Sample:

```
3
6
7
9
```

Output:

```
1:NOTPRIME
2:1
3:NOTPRIME
```

## Idea

For a prime `p`, the nonzero residues form a cyclic group of order `m = p - 1`. If `g` is one primitive root, every primitive root is `g^k` with `1 <= k <= m` and `gcd(k, m) = 1`, so the product of all primitive roots is `g^S` where `S` is the sum of the integers coprime to `m`. The units pair up as `k` and `m - k`, which gives `S = m * phi(m) / 2` for `m > 2`, and `S = 1` for `m = 2`. Hence `g^S = (g^m)^(phi(m)/2) = 1 (mod p)` for every prime `p > 3`, while `p = 3` has the single primitive root `2`. Primality itself is decided by trial division up to `sqrt(n)`.

## Why It Works

1. `g^m = 1 (mod p)` by Fermat's theorem, so `g^S = (g^m)^(phi(m)/2) = 1` whenever `phi(m)` is even.
2. `m = p - 1` is even and greater than `2` for `p > 3`, so `phi(m)` is even and the exponent `S = m * phi(m) / 2` is a multiple of `m`.
3. For `p = 3` the only primitive root is `2`, and its product is `2 (mod 3)`.
4. The product is therefore `1` for every prime `p > 3` and `2` for `p = 3`, with no big multiplication needed.
5. A composite `n` has no primitive roots in the required sense, so it prints `NOTPRIME`; since `n <= 10000`, trial division to `sqrt(n) <= 100` is exact.
6. Every `n >= 2` is either divisible by some `d <= sqrt(n)` or prime, so the trial division loop never misclassifies.

## Code

```cpp
static bool isPrime(int value) {
    if (value < 2) return false;
    for (int divisor = 2; divisor * divisor <= value; ++divisor) {
        if (value % divisor == 0) return false;
    }
    return true;
}
```

```cpp
        if (!isPrime(n)) {
            printf("%d:NOTPRIME\n", index);
        } else if (n == 3) {
            printf("%d:2\n", index);
        } else {
            printf("%d:1\n", index);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| primality of one n | O(sqrt n) | O(1) |
| all test cases | O(T * sqrt n) | O(1) |
