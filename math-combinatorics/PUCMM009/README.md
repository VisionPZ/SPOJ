# PUCMM009 - David and his Obsession (SPOJ)

<https://www.spoj.com/problems/PUCMM009/>

## Problem

Five slips are drawn without replacement from the digits 0 to 9 and laid out in
the order drawn, forming a 5-digit string (a leading zero is allowed, so 01234
counts). Print the probability that the resulting number is divisible by 495, as
a fraction in lowest terms.

There is no input. The output is the fixed fraction `1/420`.

| item | value |
|---|---|
| digits | 0 to 9, drawn without replacement |
| draws | 5, order matters |
| divisor | 495 = 5 · 9 · 11 |
| time limit | 1 s |
| source limit | 50000 B |

## Idea

Enumerate every ordered draw of five distinct digits, form the number
`a·10000 + b·1000 + c·100 + d·10 + e`, and count how many are multiples of 495.
Divide the count and the total by their gcd to print the reduced fraction.

## Why It Works

1. The sample space is all 10·9·8·7·6 = 30240 ordered draws, each equally likely.
2. A number is divisible by 495 exactly when it is divisible by 5, 9 and 11,
   because 495 = 5 · 9 · 11 and the three factors are pairwise coprime.
3. Exhaustive enumeration counts exactly 72 multiples of 495 among the 30240
   draws, including those with a leading zero.
4. gcd(72, 30240) = 72, so 72/30240 reduces to 1/420.

## Code

```cpp
                        const long long value =
                            a * 10000LL + b * 1000LL + c * 100LL + d * 10LL + e;
                        ++total;
                        if (value % 495 == 0) ++divisible;
```

```cpp
    const long long divisor = std::gcd(divisible, total);
    std::printf("%lld/%lld\n", divisible / divisor, total / divisor);
```

## Complexity

| phase | time | space |
|---|---|---|
| enumeration | O(10^5) draws | O(1) |

Every draw is five nested loops over at most ten digits, so the program performs
at most 30240 divisibility tests and keeps two counters.
