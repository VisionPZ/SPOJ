# UCV2013I - Tambourine (SPOJ)

<https://www.spoj.com/problems/UCV2013I/>

## Problem

A tambourine is a big circle of radius R holding N small circles of radius r. The small circles are centered on the midpoints of the even sides of a regular 2N-gon inscribed in the big circle, and every side of that polygon measures 2r. Given r and N, find R, printed to two decimals. Several test cases per file, ended by `0 0`.

| item | bound |
|---|---|
| r | 1 to 100 |
| N | 2 to 10000 |
| terminator | `0 0` |

Sample:

```
1 4
2 4
1 8
0 0
```

Output:

```
2.61
5.23
5.13
```

## Idea

One side of the regular 2N-gon is a chord of the big circle, so its half is the leg of a right triangle with hypotenuse R. That gives `r = R sin(pi/(2N))`, hence `R = r / sin(pi/(2N))`. Evaluate it per case with doubles and print `%.2f`.

## Why It Works

1. The 2N-gon is regular and inscribed in the circle of radius R, so each side subtends the central angle `2*pi/(2N) = pi/N`.
2. Dropping the perpendicular from the center onto a side bisects it: half a side is `r`, and the triangle with hypotenuse R has angle `pi/(2N)` at the center.
3. Therefore `sin(pi/(2N)) = r/R`, which rearranges to `R = r / sin(pi/(2N))`.
4. For N >= 2, `pi/(2N)` lies in `(0, pi/4]`, where sine is positive, so the division is always defined.
5. The statement says rounded up, but the sample shows 2.6131 printed as 2.61, so it is ordinary rounding and `%.2f` matches it.

| term | meaning |
|---|---|
| `r` | radius of a small circle, half a polygon side |
| `n` | number of small circles, half the polygon side count |
| `pi` | `acos(-1.0)`, the double nearest to pi |

## Code

```cpp
    if (std::scanf("%d %d", &r, &n) != 2) return 0;
    if (r == 0 && n == 0) break;
```

```cpp
    std::printf("%.2f\n", r / std::sin(pi / (2.0 * n)));
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
