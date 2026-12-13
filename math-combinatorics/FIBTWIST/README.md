# FIBTWIST - Fibonacci Twist (SPOJ)

<https://www.spoj.com/problems/FIBTWIST/>

## Problem

The series is defined by `ft(n) = ft(n-1) + ft(n-2) + (n-1)` with `ft(0) = 0` and `ft(1) = 1`. For each of `t` test cases, given `n` and `M`, print `ft(n) mod M`.

| item | bound |
|---|---|
| cases t | 10 to 100 |
| n | 0 to 10^9 |
| M | 100 to 10^9 |

Sample:

```
3
5 20
10 77
15 111
```

Output:

```
19
45
69
```

## Idea

The recurrence is linear with a polynomial forcing term `n-1`, so it has a particular solution of the form `a n + b`. Substituting `-n - 2` gives `a = -1`, `b = -2`, and the homogeneous part is the Fibonacci recurrence. Matching `ft(0) = 0` and `ft(1) = 1` fixes the coefficients, leaving the closed form `ft(n) = 2 F(n+2) - n - 2`, where `F` is the ordinary Fibonacci sequence. The answer is that expression modulo `M`, with `F(n+2) mod M` computed by fast doubling in `O(log n)`.

## Why It Works

1. Write `ft(n) = h(n) + p(n)` with `p(n) = -n - 2`. Then `p(n) - p(n-1) - p(n-2) = (-n-2) - (-n-1) - (-n) = n-1`, so `p` satisfies the full recurrence.
2. The remainder `h` satisfies `h(n) = h(n-1) + h(n-2)`, so `h(n) = c1 F(n) + c2 F(n+1)`.
3. The initial values give `c2 = 2` from `h(0) = 2` and `c1 = 0` from `h(1) = 2`, hence `ft(n) = 2 F(n+2) - n - 2`.
4. Fast doubling keeps the pair `(F(k), F(k+1))`: `F(2k) = F(k) (2 F(k+1) - F(k))` and `F(2k+1) = F(k)^2 + F(k+1)^2`. Reading the bits of `n+2` from high to low builds the pair in `O(log n)` steps.
5. Every operand stays below `10^9`, so each product is below `10^18`, inside a signed 64-bit integer; the final subtraction is normalized back into `[0, M)`.

| term | meaning |
|---|---|
| `fibonacci(index, modulus)` | `F(index) mod modulus` by fast doubling |
| `term` | `F(n+2) mod M` |
| `result` | `(2 term - n - 2) mod M` |

## Code

```cpp
static long long fibonacci(long long index, long long modulus) {
  long long current = 0;
  long long next = 1 % modulus;
```

```cpp
    long long doubled = current * ((2 * next - current + modulus) % modulus) % modulus;
    long long shifted = (current * current + next * next) % modulus;
```

```cpp
    long long term = fibonacci(n + 2, modulus);
    long long result = (2 * term - n % modulus - 2) % modulus;
    if (result < 0) result += modulus;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |
| all cases | O(t log n) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in n per case |
| space | constant |
