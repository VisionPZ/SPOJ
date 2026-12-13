# PSYCHON - Psycho Number (SPOJ)

<https://www.spoj.com/problems/PSYCHON/>

## Problem

Factorize N into primes with powers, count how many exponents are even and how many are odd; N is a "Psycho Number" when the even count is strictly greater than the odd count, otherwise an "Ordinary Number".

| item | bound |
|---|---|
| cases T | up to 1000000 |
| N | 1 to 10000000 |
| time limit | 0.5 s |
| source limit | 6000 B |

For example 67500 = 2^2 x 3^3 x 5^4 has two even powers (2, 4) and one odd power (3), so it is a Psycho Number. 0 and 1 are not Psycho Numbers.

Sample:

```
2
3
4
```

Output:

```
Ordinary Number
Psycho Number
```

## Idea

A linear sieve visits every number once. For each value it keeps the exponent of its smallest prime factor and a running balance `even - odd`. When `v = i * p` and `p` divides `i`, the exponent of `p` grows by one, so its parity flips and the balance changes by `+2` or `-2`. When `p` is a new prime factor, its exponent is one and the balance drops by one. A number is Psycho exactly when its balance is positive.

The sieve runs only up to the largest N in the input. Values outside the statement range (0, 1, negatives, or N above the limit) still produce a defined answer: 0 and 1 are Ordinary, and larger values are factored by trial division with primes up to sqrt(2^31). Some judge files end before T values; the last value is then repeated, which is what an unchecked `scanf` loop produces for the expected outputs.

## Why It Works

1. Every composite `v` is generated exactly once as `v = i * p` with `p = spf(v)`, which is the linear sieve invariant.
2. For `p` equal to `spf(i)`, the exponent of `p` in `v` is `exponent[i] + 1`; the old parity contributed `+1` or `-1` and the new one contributes the opposite, so the balance shifts by `+2` when the new exponent is even and `-2` when it is odd.
3. For `p` below `spf(i)`, `p` is a fresh prime factor of `v` with exponent 1, which contributes `-1`.
4. The balance is the sum of `+1` per even exponent and `-1` per odd exponent, hence positive exactly when the even count is strictly greater.

| term | meaning |
|---|---|
| `exponent` | exponent of the smallest prime factor of a value |
| `balance` | even exponent count minus odd exponent count |

## Code

```cpp
            if (i % prime == 0) {
                exponent[composite] = static_cast<unsigned char>(exponent[i] + 1);
                balance[composite] = static_cast<signed char>(
                    balance[i] + ((exponent[composite] & 1) ? -2 : 2));
                break;
            }
```

```cpp
        if (number <= 1) return false;
        if (number <= limit) return balance[number] > 0;
```

```cpp
            std::memcpy(write, "Psycho Number\n", 14);
            write += 14;
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve up to L | O(L) | O(L) |
| each in-range query | O(1) | O(1) |
| out-of-range query | O(sqrt(N) / log N) | O(1) |

| measure | Big O |
|---|---|
| time | O(L + T) |
| space | O(L) |

L is the largest N in the input, at most 10000000.
