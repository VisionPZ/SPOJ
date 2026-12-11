# LENGFACT - Length of Factorial (SPOJ)

<https://www.spoj.com/problems/LENGFACT/>

## Problem

For each of t values n up to 5*10^9, print the number of decimal digits of n!.

| item | bound |
|---|---|
| cases t | below 10001 |
| n | 0 to 5*10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
1
10
100
```

Output:

```
1
7
158
```

## Idea

The digit count is `floor(log10(n!)) + 1`, and Stirling's estimate gives

`log10(n!) = n*log10(n/e) + log10(2*pi*n)/2 + 1/(12n ln 10) - ...`

so the answer is `floor(n*log10(n/e) + 0.5*log10(2*pi*n)) + 1`, computed in long double.

## Why It Works

1. A positive integer with d digits satisfies `10^(d-1) <= x < 10^d`, so `d = floor(log10 x) + 1`.
2. Stirling's series approximates `log(n!)` with an error far below one digit for n up to 5*10^9 in long double.
3. The small cases 0 and 1 are handled separately since 0! = 1! = 1.

| term | meaning |
|---|---|
| `pi`, `e` | mathematical constants in long double |
| `value` | the digit count estimate |

## Code

```cpp
    const long double value = n * std::log10(n / e)
        + 0.5L * std::log10(2 * pi * n) + 1.0L;
    std::printf("%lld\n", static_cast<long long>(std::floor(value)));
```

## Complexity

| phase | time | space |
|---|---|---|
| one value | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(t) |
| space | O(1) |
