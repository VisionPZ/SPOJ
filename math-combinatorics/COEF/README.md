# COEF - Coefficient (SPOJ)

<https://www.spoj.com/problems/COEF/>

## Problem

For each pair of lines, the first holds `n` and `k` and the second holds `n1 ... nk` with `n1+...+nk = n`. Output the coefficient of the monomial `x1^n1 ... xk^nk` in the expansion of `(x1+x2+...+xk)^n`, for every pair until EOF.

| item | bound |
|---|---|
| n | 1 to 12 |
| k | 1 to 12 |
| n_i | 0 to n |

Sample:

```
2 2
1 1
2 12
1 0 0 0 0 0 0 0 0 0 1 0
```

Output:

```
2
2
```

## Idea

Multinomial theorem: the coefficient is `n! / (n1! * ... * nk!)`. Because `n < 13`, precompute factorials `0!..12!` once, then start from `n!` and divide by each `ni!` in turn.

## Why It Works

1. Expanding `(x1+...+xk)^n` groups terms by monomial; the number of orderings of a word with `ni` copies of each `xi` is exactly the multinomial coefficient.
2. `12! = 479001600`, so every factorial and every intermediate quotient fits in a signed 64-bit integer.
3. Each prefix quotient `n!/(n1!...nj!)` equals a multinomial coefficient times `(n - n1 - ... - nj)!`, hence is an integer: sequential division is exact, no remainder is ever lost.
4. `scanf` skips any whitespace, so blank lines, tabs and CRLF between pairs are handled, and EOF terminates the loop.

| term | meaning |
|---|---|
| `factorial` | `i!` for `i` in `0..12` |
| `coefficient` | running quotient for the current monomial |

## Code

```cpp
  long long factorial[13];
  factorial[0] = 1;
  for (int value = 1; value <= 12; value++) {
    factorial[value] = factorial[value - 1] * value;
  }
```

```cpp
    long long coefficient = factorial[n];
    for (int index = 0; index < k; index++) {
      int count;
      if (std::scanf("%d", &count) != 1) return 0;
      coefficient /= factorial[count];
    }
    std::printf("%lld\n", coefficient);
```

## Complexity

| phase | time | space |
|---|---|---|
| table | O(12) | O(13) |
| one pair | O(k) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of `n_i` values read |
| space | O(1) |
