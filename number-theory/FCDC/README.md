# FCDC - Factorial Divisible? (SPOJ)

<https://www.spoj.com/problems/FCDC/>

## Problem

Given two integers a and b, count the non-negative integers i such that i! is divisible by a but not by b. An i whose factorial is divisible by both is not counted.

| item | bound |
|---|---|
| a, b | 1 ≤ a ≤ b ≤ 10^7 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2 3
```

Output:

```
1
```

## Idea

For a value x let f(x) be the smallest i with x | i!. Then x | i! exactly when i ≥ f(x), because every larger factorial keeps all earlier prime factors. So the i divisible by a but not by b are precisely the interval [f(a), f(b)), and the answer is max(0, f(b) - f(a)).

To get f(x), factor x = p1^e1 · p2^e2 · …, find for each prime p the smallest n with v_p(n!) ≥ e, and take the maximum, since n! must contain every prime power at once. Legendre's formula v_p(n!) = ⌊n/p⌋ + ⌊n/p²⌋ + … is monotone in n, so each n is found by binary search on [0, p·e].

## Why It Works

1. i! is divisible by x exactly when i is at least the threshold f(x), so the counted set is the half-open interval [f(a), f(b)).
2. A leftover factor above √x is prime, and its threshold is the prime itself, since p appears once in p!.
3. For a prime power p^e, v_p(n!) is non-decreasing, so binary search finds the exact minimal n; the maximum over all prime powers is the minimal n for the whole x.
4. When f(a) > f(b) the interval is empty and the answer is 0.

| term | meaning |
|---|---|
| `firstFactorialMultiple` | f(x), the smallest i with x \| i! |
| `valuation` | v_p(middle!) from Legendre's formula |
| `exponent` | e in p^e \|\| x |

## Code

```cpp
    int low = 0;
    int high = prime * exponent;
    while (low < high) {
      const int middle = low + (high - low) / 2;
      int valuation = 0;
      for (int power = middle / prime; power > 0; power /= prime) {
        valuation += power;
      }
      if (valuation >= exponent) {
        high = middle;
      } else {
        low = middle + 1;
      }
    }
```

```cpp
    const int fromFirst = firstFactorialMultiple(first);
    const int fromSecond = firstFactorialMultiple(second);
    std::printf("%d\n", fromSecond > fromFirst ? fromSecond - fromFirst : 0);
```

## Complexity

| phase | time | space |
|---|---|---|
| factor x ≤ 10^7 | O(√x) trial divisions | O(1) |
| one prime power | O(log(p·e) · log_p n) | O(1) |
| one pair (a, b) | O(√b) | O(1) |

| measure | Big O |
|---|---|
| time | O(√b) per pair |
| space | O(1) |
