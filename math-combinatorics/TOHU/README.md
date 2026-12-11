# TOHU - Tohu and the exam (SPOJ)

<https://www.spoj.com/problems/TOHU/>

## Problem

The sequence a satisfies `a1 + 2a2 + ... + k ak = (k+1)/(k+2)` for every k. For each n up to 10^9 print `S_n = a1 + ... + an` with 11 decimals.

| item | bound |
|---|---|
| cases T | up to 20000 |
| n | 1 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
2
5
```

Output:

```
0.70833333333
0.73809523810
```

## Idea

Subtracting consecutive equations gives `k ak = (k+1)/(k+2) - k/(k+1) = 1/((k+1)(k+2))` for k at least 2, while `a1 = 2/3`. Then

`S_n = 3/4 - 1/(2(n+1)(n+2))`.

## Why It Works

1. The difference of the two sums isolates `k ak`.
2. `1/(k(k+1)(k+2))` splits as `(1/2)(1/(k(k+1)) - 1/((k+1)(k+2)))`, which telescopes.
3. Summing from 2 to n gives `1/12 - 1/(2(n+1)(n+2))`, and adding `a1 = 2/3` gives the closed form.
4. For large n the value approaches 3/4, and double precision is far below the 11 printed decimals.

| term | meaning |
|---|---|
| `n` | number of terms |
| `value` | the closed form |

## Code

```cpp
    const double value = 0.75 - 1.0 / (2.0 * static_cast<double>(n + 1) * static_cast<double>(n + 2));
    std::printf("%.11f\n", value);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
