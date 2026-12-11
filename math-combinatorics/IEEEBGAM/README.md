# IEEEBGAM - The Ball Game (SPOJ)

<https://www.spoj.com/problems/IEEEBGAM/>

## Problem

N white balls, N black balls and N non-empty boxes. Arrange the balls so that picking a random box and then a random ball from it maximizes the probability of a white ball. Print that probability with 8 decimals.

| item | bound |
|---|---|
| cases T | up to 20 |
| N | up to 1000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
1
```

Output:

```
0.50000000
```

## Idea

Put one white ball alone in each of N-1 boxes and the last white with all N black balls in the final box. The probability is

`[(N-1) * 1 + 1/(N+1)] / N = N/(N+1)`.

## Why It Works

1. A box with only white balls gives probability 1, the best possible.
2. All black balls must go somewhere non-empty; concentrating them in the single remaining box with one white ball costs only `1/(N+1)`.
3. Spreading blacks over several boxes lowers the total because each black dilutes a white ball's box.
4. For N up to 3 an exhaustive search over all distributions confirms the formula.

| term | meaning |
|---|---|
| `n` | number of balls of each colour |
| answer | `n/(n+1)` |

## Code

```cpp
    std::printf("%.8f\n", static_cast<double>(n) / (n + 1));
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
