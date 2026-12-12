# MAIN74 - Euclids algorithm revisited (SPOJ)

<https://www.spoj.com/problems/MAIN74/>

## Problem

The Euclid loop `while (b != 0) { temp = a; a = b; b = temp % b; }` runs once per remainder step. Given N, find the smallest sum a+b of non-negative integers a >= b such that the loop runs exactly N times, modulo 1000000007.

| item | bound |
|---|---|
| cases T | 1 to 50 |
| N | 0 to 10^18 |
| modulus | 1000000007 |

Sample:

```
1
1
```

Output:

```
2
```

## Idea

The step count of (a, b) is the length of its Euclidean quotient chain. For N >= 2 the smallest pair is the consecutive Fibonacci pair (F(N+2), F(N+1)), so the answer is F(N+3). The two base cases break the pattern: N = 0 is (0, 0) with sum 0, and N = 1 is (1, 1) with sum 2. Fast doubling evaluates F(k) modulo 1000000007 in O(log k).

## Why It Works

1. For N >= 2, a = b is impossible: it ends in one step, so a > b and the remainder a % b is strictly below b.
2. After one step the pair (b, a % b) needs N-1 steps, and a >= b + (a % b).
3. By induction the smallest first coordinate for n steps is F(n+2) and the smallest second is F(n+1), so the smallest sum is F(n+3) = F(n+2) + F(n+1).
4. N = 0 admits (0, 0) with sum 0, and N = 1 admits (1, 1) with sum 2, both smaller than the Fibonacci pair.
5. Fast doubling uses F(2k) = F(k) * (2F(k+1) - F(k)) and F(2k+1) = F(k)^2 + F(k+1)^2, so the results stay exact modulo 1000000007.

| term | meaning |
|---|---|
| `a % b` | next remainder in the loop |
| `F(k)` | k-th Fibonacci number |
| `MOD` | 1000000007 |

## Code

```cpp
  unsigned long long even = a * ((2ULL * b + MOD - a) % MOD) % MOD;
  unsigned long long odd = (a * a % MOD + b * b % MOD) % MOD;
```

```cpp
    if (n < 2) {
      std::printf("%llu\n", 2ULL * n);
    } else {
      std::printf("%llu\n", fibonacci(n + 3ULL).current);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) | O(log N) stack |
| all cases | O(T log N) | O(log N) |

| measure | Big O |
|---|---|
| time | logarithmic in N |
| space | logarithmic recursion depth |
