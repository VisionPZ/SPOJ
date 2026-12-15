# INTEGER1 - Power of Integer (SPOJ)

<https://www.spoj.com/problems/INTEGER1/>

## Problem

For an integer y > 1, its power is the largest k such that y = x^k for some integer x. Sum the power over every y in [a, b], for test cases read until a line `0 0`.

| item | bound |
|---|---|
| a, b | 2 to 10^18 |
| test cases | until `0 0` |

Sample:

```
2 10
248832 248832
0 0
```

Output:

```
13
5
```

## Idea

Factor y = p1^e1 * p2^e2 * ...; y is a k-th power exactly when k divides every ei, so power(y) is the gcd of the exponents. Let A_k(n) count perfect k-th powers in [2, n], which is `floor(n^(1/k)) - 1`. Summing over the exponents with a Möbius inversion gives

`S(n) = sum over k >= 1 of phi(k) * A_k(n)`

and the answer for [a, b] is `S(b) - S(a-1)`. Since b <= 10^18 < 2^60, only k <= 59 contribute. Every k-th root is computed exactly by binary search with overflow-capped exponentiation, so no floating point rounding can be wrong.

## Why It Works

1. If y has exponent gcd g, then y = (base)^g where base uses each prime once per gcd block, and y is a k-th power exactly for the divisors k of g; the largest such k is g.
2. A_k(n) = floor(n^(1/k)) - 1 because every x >= 2 gives a distinct x^k <= n, and x = 1 is excluded.
3. Writing E_g for the count of y with power exactly g gives A_k = sum over multiples m of k of E_m, and Möbius inversion turns sum g*E_g into sum phi(k)*A_k.
4. The k = 1 term contributes n - 1; terms with 2^k > n have A_k = 0, so the loop can stop at the first root below 2.

| term | meaning |
|---|---|
| `phiTable[k]` | Euler phi of k |
| `integerRoot(n, k)` | floor(n^(1/k)) |
| `prefixSum(n)` | S(n), the power sum over [2, n] |

## Code

```cpp
    unsigned long long result = 1;
    for (int step = 0; step < exponent; ++step) {
        if (result > cap / base) {
            return cap + 1;
        }
        result *= base;
    }
    return result;
```

```cpp
    unsigned long long total = 0;
    for (int exponent = 1; exponent <= MAX_EXPONENT; ++exponent) {
        unsigned long long root = integerRoot(limit, exponent);
        if (root < 2) {
            break;
        }
        total += phiTable[exponent] * (root - 1);
    }
    return total;
```

## Complexity

With K = 60 exponents:

| phase | time | space |
|---|---|---|
| phi table | O(K log K) once | O(K) |
| one k-th root | O(k log n) | O(1) |
| one test case | O(K^2) | O(K) |
