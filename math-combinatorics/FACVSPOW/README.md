# FACVSPOW - Factorial vs Power (SPOJ)

<https://www.spoj.com/problems/FACVSPOW/>

## Problem

For each a > 1 find the least positive n with n! > a^n.

| item | bound |
|---|---|
| test cases t | up to 100000 |
| a | 2 to 1000000 |

Sample:

```
3
2
3
4
```

Output:

```
4
7
9
```

## Idea

n! > a^n is the same as log(n!) > n log(a). For a fixed n the inequality holds for every a below the geometric mean (n!)^(1/n), and that mean grows with n, so the answers are non-decreasing in a. One sweep of n from 1 upward, with a pointer over a from 2 to 10^6, fills the whole answer table: when the current n satisfies the inequality for a, that n is the least one.

## Why It Works

1. Let f(n) = n!/a^n. Then f(n+1)/f(n) = (n+1)/a, so f falls while n < a-1 and rises afterwards, and f(1) = 1/a < 1: once f exceeds 1 it never returns below it.
2. For fixed n, n! > a^n is equivalent to a < (n!)^(1/n), and the geometric mean of 1..n increases with n, so the least valid n is non-decreasing in a.
3. The sweep tests a only against the current n and advances a exactly when the strict inequality holds, so `answer[a]` is set by the first n that works.
4. Logs are summed in long double with compensation, and the smallest decision margin over all a below 10^6 is 6.6e-7, far above the summation error.

| term | meaning |
|---|---|
| `logFactorial` | compensated sum of log(1)..log(n) |
| `answer[a]` | least n with n! > a^n |
| `limit` | largest a in the input |

## Code

```cpp
    long double term = std::log((long double)n) - compensation;
    long double updated = logFactorial + term;
    compensation = (updated - logFactorial) - term;
```

```cpp
    while (a <= limit && logFactorial > (long double)n * std::log((long double)a)) {
      answer[a] = (int)n;
      a++;
    }
```

```cpp
    output += std::to_string(answer[value]);
    output += '\n';
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(N + A) | O(A) |
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the largest answer plus the a range |
| space | O(10^6) |

N is the largest answer (2718274 for a = 10^6) and A = 10^6.
