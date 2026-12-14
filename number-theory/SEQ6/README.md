# SEQ6 - Consecutive sequence (SPOJ)

<https://www.spoj.com/problems/SEQ6/>

## Problem

Count the consecutive integer sequences `{n, n+1, ..., n+m}` with `m >= 0` and any integer `n` whose sum equals `N`, for every `N` given on input until a terminating `0`.

| item | bound |
|---|---|
| N | 1 <= N <= 10^7 |
| lines per file | about 10^3 in the first data set, 10^5 in the second |
| source limit | 50000 B |

Sample:

```
500
0
```

Output:

```
8
```

## Idea

A run of length `L = m+1` starting at `n` sums to `L*n + L*(L-1)/2`, so `2N = L*(2n+L-1)`. The two factors have opposite parity because their sum `2n+2L-1` is odd, and every factorization `2N = a*b` with `a`, `b` of opposite parity gives back an integer start `n = (b-a+1)/2`. Write `N = 2^k * o` with `o` odd: the odd factor must be a divisor `d` of `o`, the even factor is then `2^(k+1) * o/d`, and the odd factor may sit on either side of the product. Each divisor of `o` therefore yields exactly two sequences, so the answer is `2 * tau(o)`.

## Why It Works

1. `L*(2n+L-1) = 2N` and exactly one of the two factors is odd, since their sum is odd.
2. Odd divisors of `2N` are exactly the divisors of the odd part `o`, and each divisor `d` of `o` gives the two opposite-parity factorizations `(d, 2^(k+1)*o/d)` and `(2^(k+1)*o/d, d)`.
3. Both factorizations are legal: `L` is the first factor and `n = (second - first + 1)/2` is an integer, positive or negative, always with `m = L-1 >= 0`.
4. No other factorization exists, because an opposite-parity factorization has its odd side equal to some divisor of `o`.
5. A sieve over odd divisors counts `tau(o)` for every odd number: for each odd `d`, every odd multiple of `d` gets one increment.

| term | meaning |
|---|---|
| `o` | odd part of `N` |
| `tau(o)` | number of divisors of `o` |
| `oddDivisorCount` | sieve table of `tau` for odd values, indexed by `value/2` |

## Code

```cpp
  std::vector<std::uint16_t> oddDivisorCount(limit / 2 + 1, 0);
  for (int divisor = 1; divisor <= limit; divisor += 2) {
    for (int multiple = divisor; multiple <= limit; multiple += 2 * divisor) {
      oddDivisorCount[multiple / 2]++;
```

```cpp
    int oddPart = query;
    while (oddPart % 2 == 0) {
      oddPart /= 2;
    }
    std::printf("%d\n", 2 * oddDivisorCount[oddPart / 2]);
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve up to M = max N | O(M log M) | O(M) 16-bit counters |
| one query | O(log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(M log M + Q log M) |
| space | O(M) |

For M = 10^7 the table holds 5*10^6 + 1 counters, about 10 MB.
