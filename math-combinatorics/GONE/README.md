# GONE - G-One Numbers (SPOJ)

<https://www.spoj.com/problems/GONE/>

## Problem

For each range [f, t] with t below 10^8, count numbers whose digit sum is prime.

| item | bound |
|---|---|
| ranges c | below 100 |
| f, t | below 10^8 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
10 19
1 9
20 29
```

Output:

```
4
4
5
```

## Idea

Digit DP: `countUpTo(N)` counts numbers from 0 to N with a prime digit sum by fixing the prefix and trying the next digit with a tight flag. The range answer is `countUpTo(t) - countUpTo(f - 1)`.

## Why It Works

1. Every number up to N is represented once by its decimal digits with leading zeros, and the digit sum ignores leading zeros.
2. The tight flag restricts the next digit to the bound of N only while the prefix equals N's prefix.
3. Memoizing (position, sum, tight) reuses the suffixes.
4. The prime test is a sieve up to the maximum sum 72.

| term | meaning |
|---|---|
| `digits` | decimal digits of the bound |
| `sum` | digit sum so far |
| `tight` | whether the prefix matches the bound |

## Code

```cpp
      const int bound = tight ? digits[position] : 9;
      long long total = 0;
      for (int digit = 0; digit <= bound; digit++) {
        total += solve(position + 1, sum + digit, tight && digit == bound);
      }
      return cached = total;
```

## Complexity

| phase | time | space |
|---|---|---|
| one bound | O(digits * sums * 2) | O(digits * sums * 2) |

| measure | Big O |
|---|---|
| time | O(log N * 72) per bound |
| space | O(log N * 72) |
