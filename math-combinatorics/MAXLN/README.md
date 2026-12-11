# MAXLN - Maximum Sum of Squares (SPOJ)

<https://www.spoj.com/problems/MAXLN/>

## Problem

A half-circle has radius r. For a point A on the arc, with diameter endpoints
B and C, maximize `AB^2 + AC` and print it with two decimals for each test.

| item | bound |
|---|---|
| test cases | 1 to 1000 |
| radius r | 1 to 1000000 |

Sample:

```
1
1
```

Output:

```
Case 1: 4.25
```

## Idea

The triangle ABC is right-angled at A, so `AC^2 = 4r^2 - AB^2`. Writing
`y = AC`, the sum to maximize is `4r^2 - y^2 + y`, a downward parabola whose
peak is at `y = 1/2`. The maximum is therefore exactly `4r^2 + 1/4`.

## Why It Works

1. Thales' theorem gives `AB^2 + AC^2 = (2r)^2` for every A on the arc.
2. Substituting `AB^2 = 4r^2 - y^2` turns the target into `4r^2 - y^2 + y`.
3. `-y^2 + y` is maximized at `y = 1/2`, giving `4r^2 + 1/4` independent of A.
4. For integer r up to 1e6, `4r^2` is at most 4e12, and both the integer part
   and 0.25 are exactly representable in a double, so `%.2f` prints the exact
   two-decimal answer.

| term | meaning |
|---|---|
| `r` | radius |
| `radius` | r as a double |

## Code

```cpp
        double radius = static_cast<double>(r);
```

```cpp
        printf("Case %d: %.2f\n", tc, 4.0 * radius * radius + 0.25);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | constant per test |
| space | constant |
