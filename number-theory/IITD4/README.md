# IITD4 - Divisor power sums (SPOJ)

<https://www.spoj.com/problems/IITD4/>

## Problem

Define `F(n, k)` as the sum of the k-th powers of all divisors of n, and `G(a, b, k)` as the sum of `F(j, k)` for j from a to b. For T test cases with triples a, b, k, print `G(a, b, k) mod 10^9+7`.

| item | bound |
|---|---|
| cases T | up to 20 |
| a, b | 1 <= a <= b <= 100000 |
| k | 1 <= k <= 100000 |

Sample:

```
2
2 2 1
1 3 2
```

Output:

```
3
16
```

## Idea

Expand the definition: every divisor d of some j in [a, b] contributes d^k once per multiple of d inside the interval. The number of multiples of d in [a, b] is `b/d - (a-1)/d`, so

```
G(a, b, k) = sum over d = 1..b of d^k * (b/d - (a-1)/d)   (mod 1e9+7)
```

Each term needs `d^k mod p`, computed by binary exponentiation, and the quotient counts by integer division.

## Why It Works

1. `F(j, k)` sums `d^k` over the divisors d of j, so summing over j in [a, b] sums `d^k` once for every pair (d, j) with d | j and a <= j <= b.
2. The multiples of d in [a, b] are exactly `floor(b/d) - floor((a-1)/d)` many, independent of any other divisor.
3. Collecting equal d terms gives the single loop above, with no double counting.
4. All operations are modular additions and multiplications, so the result is `G(a, b, k) mod 10^9+7` exactly.

## Code

```cpp
static long long Power(long long base, long long exponent) {
    long long result = 1;
    base %= kMod;
    while (exponent > 0) {
        if ((exponent & 1) != 0) {
            result = result * base % kMod;
        }
        base = base * base % kMod;
        exponent >>= 1;
    }
    return result;
}
```

```cpp
        long long answer = 0;
        for (int divisor = 1; divisor <= high; ++divisor) {
            const long long multiples = high / divisor - (low - 1) / divisor;
            const long long term = Power(divisor, exponent);
            answer = (answer + term * multiples) % kMod;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(b log k) | O(1) |
| whole input | O(T * b * log k) | O(1) |

| measure | Big O |
|---|---|
| time | O(T * b * log k), at most 20 * 100000 * 17 modular steps |
| space | O(1) |
