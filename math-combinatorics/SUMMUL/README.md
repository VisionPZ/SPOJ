# SUMMUL - Sum of products (SPOJ)

<https://www.spoj.com/problems/SUMMUL/>

## Problem

For every ordered composition of n into two or more positive parts, replace the plus signs with multiplication, then add all the products. Print the total modulo 1000000007.

| item | bound |
|---|---|
| cases T | up to 1000 |
| n | 1 to 10^9 |
| modulus | 1000000007 |

Sample:

```
3
1
2
3
```

Output:

```
0
1
5
```

## Idea

Let `g(n)` be the same sum over all compositions of n, including the one-part composition `[n]`. Then the answer is `g(n) - n`. Grouping compositions by their last part gives

`g(n) = sum over m of m * g(n-m)`, with `g(0) = 1`,

so the generating function satisfies `G = 1 + x/(1-x)^2 * G`, hence `G = (1-x)^2 / (1-3x+x^2)`. The sequence is `g(n) = F(2n)`, so `answer(n) = F(2n) - n`, and `F(2n)` is computed with fast doubling in O(log n) per test.

## Why It Works

1. A composition of n either is the single part `[n]`, or it ends in a part m after a composition of `n-m`; the product splits into m times the prefix product.
2. Summing over all prefixes gives `g(n) = sum over m of m * g(n-m)`, which is the convolution behind `G = 1 + x/(1-x)^2 * G`.
3. Rearranging yields `G = (1-x)^2 / (1-3x+x^2)`, so `g(n) = 3g(n-1) - g(n-2)` with `g(0) = 1`, `g(1) = 1`.
4. That recurrence produces `1, 3, 8, 21, 55, ...`, exactly `F(2n)` for the Fibonacci numbers `F(0)=0, F(1)=1`.
5. The single composition `[n]` contributes product n, so subtracting n removes it; the result is reduced modulo 1000000007.

| term | meaning |
|---|---|
| `g(n)` | sum of products over all compositions of n |
| `F(k)` | k-th Fibonacci number |
| `MOD` | 1000000007 |

## Code

```cpp
    fibonacci(n >> 1, a, b);
    long long even = a * ((2 * b % MOD - a + MOD) % MOD) % MOD;
    long long odd = (a * a % MOD + b * b % MOD) % MOD;
```

```cpp
        fibonacci(2 * n, value, following);
        printf("%lld\n", (value - n % MOD + MOD) % MOD);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test | O(log n) | O(log n) stack |
| all tests | O(T log n) | O(log n) |

| measure | Big O |
|---|---|
| time | O(T log n) |
| space | O(log n) |
