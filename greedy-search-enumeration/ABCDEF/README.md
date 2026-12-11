# ABCDEF - ABCDEF (SPOJ)

<https://www.spoj.com/problems/ABCDEF/>

## Problem

Given a set S of N distinct integers, count the sextuples
(a, b, c, d, e, f) from S with d != 0 satisfying
`a*b + c = d*(e + f)`.

| item | bound |
|---|---|
| N | 1 to 100 |
| values | -30000 to 30000 |

Sample:

```
2
2
3
```

Output:

```
4
```

## Idea

Meet in the middle. Materialize every value of `a*b + c` in one array and
every value of `d*(e+f)` with `d != 0` in another, sort both, and count equal
values with a two-pointer sweep that multiplies the multiplicity of each side.

## Why It Works

1. Every sextuple maps to one left value and one right value, and the equation
   holds exactly when they are equal.
2. Sorting groups equal values together, so a run of `L` equal left values and
   a run of `R` equal right values contribute exactly `L * R` sextuples.
3. The sweep advances the smaller side, so no matching pair is skipped and
   every match is counted once.
4. Excluding `d = 0` from the right array enforces the only restriction.

| term | meaning |
|---|---|
| `left` | all `a*b + c` |
| `right` | all `d*(e + f)` with `d != 0` |

## Code

```cpp
    for (long long d : values) {
        if (d == 0) {
            continue;
        }
```

```cpp
            answer += static_cast<long long>(i2 - i) * static_cast<long long>(j2 - j);
            i = i2;
            j = j2;
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N^3) | O(N^3) |
| sort and sweep | O(N^3 log N) | O(N^3) |

| measure | Big O |
|---|---|
| time | sorting two arrays of N^3 values |
| space | two arrays of N^3 values |
