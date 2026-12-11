# PRISMSA - Triangular Prism (SPOJ)

<https://www.spoj.com/problems/PRISMSA/>

## Problem

A can is a triangular prism with an equilateral-triangle base. For a given integer volume V up to 100000, find the minimum surface area.

The statement gives `V = a^2 sin(60) h / 2` and `S = a^2 sin(60) + 3 a h`.

| item | bound |
|---|---|
| cases t | several |
| V | 1 to 100000 |
| tolerance | absolute or relative 10^-2 |

Sample:

```
5
10
5
100
245
5421
```

Output:

```
30.3872837089
19.1427891970
141.0452767471
256.3318686611
2020.2796324002
```

## Idea

Solve the volume for `h = 4V/(sqrt(3) a^2)` and substitute:

`S(a) = sqrt(3) a^2 / 2 + 4 sqrt(3) V / a`.

Its derivative `sqrt(3) a - 4 sqrt(3) V / a^2` vanishes at `a = (4V)^(1/3)`, giving

`S = (3 sqrt(3) / 2) (4V)^(2/3)`.

## Why It Works

1. The volume constraint fixes h for every base side a, so S becomes a function of one variable.
2. S tends to infinity at both ends of the positive range, so the stationary point is the global minimum.
3. The second derivative is positive there, confirming a minimum.
4. The formula is evaluated in double, far inside the judge tolerance.

| term | meaning |
|---|---|
| `side` | a = (4V)^(1/3) |
| `surface` | S at that side |

## Code

```cpp
    const double side = std::cbrt(4.0 * static_cast<double>(volume));
    const double surface = std::sqrt(3.0) * side * side / 2.0
        + 4.0 * std::sqrt(3.0) * static_cast<double>(volume) / side;
    std::printf("%.10f\n", surface);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(t) |
| space | O(1) |
