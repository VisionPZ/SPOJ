# TCOUNT2 - Counting Triangles II (SPOJ)

<https://www.spoj.com/problems/TCOUNT2/>

## Problem

A level N triangle is a side-N triangle drawn on a triangular grid. Six of them join around a centre into the level N hexagon. Count every equilateral triangle, of any side length and either orientation, whose sides lie on the grid lines of that hexagon.

The first line holds the number of test cases T; each of the next T lines holds one level N. Print one count per line. Answers fit in an unsigned 64-bit integer.

| item | bound |
|---|---|
| cases T | no explicit limit; suite envelope 100000 |
| level N | up to 1740272 (largest N whose answer fits unsigned 64-bit) |
| answer | up to 18446738991588909368 |
| judge limit | 100 ms |
| source limit | 300 B |

Sample input:

```
1
1
```

Sample output:

```
6
```

## Idea

Put the hexagon on the triangular lattice with basis vectors a and b: it is the region `|x| <= N, |y| <= N, |x+y| <= N`. Every grid triangle has one extreme corner, so it is written exactly once as

- up: `(x,y), (x+s,y), (x,y+s)`, or
- down: `(x+s,y), (x,y+s), (x+s,y+s)`

for a side s and a lattice anchor `(x,y)`. Counting the legal anchors for each s and summing over s and both orientations gives the closed cubic

```
C(N) = (14*N^3 + 9*N^2 + 2*N) / 4
```

with integer division. For even N the numerator is a multiple of 4; for odd N it is 1 modulo 4, and integer division floors to the true count. Each case costs one arithmetic evaluation, so the program never enumerates triangles.

## Why It Works

1. The level N hexagon is exactly the six level N triangles around the origin, i.e. the lattice region `|x| <= N, |y| <= N, |x+y| <= N`.
2. An up triangle is determined by its anchor `(x,y)` and side s; a down triangle likewise by its top-right anchor. The two forms are disjoint, so no triangle is counted twice.
3. The 60-degree rotation maps the hexagon onto itself and swaps the two orientations, so up and down counts agree for every side s.
4. Summing the anchor counts over all s gives `2 * sum U(s) = (14N^3 + 9N^2 + 2N - r) / 4`, with `r = 0` for even N and `r = 1` for odd N.
5. Since the numerator is `r` modulo 4, plain integer division by 4 produces that value, so one expression covers both parities.
6. Brute-force enumeration for N = 0..8 gives 0, 6, 38, 116, 262, 496, 840, 1314, 1940, matching the cubic; N = 1000000 gives 3500002250000500000, confirmed on the problem page.

The expression is evaluated without overflow: `n/4*q + n%4*q/4` equals `n*q/4` because `n = 4*(n/4) + n%4`, and every partial product stays inside 64 bits whenever the answer does.

| term | meaning |
|---|---|
| `n` | level N of one case |
| `q` | `14*n*n + 9*n + 2` |
| `n/4*q` | the exact part of the division by 4 |
| `n%4*q/4` | the remainder part |

## Code

Reading one case at a time; every scan is checked, and the answer is printed as an unsigned 64-bit value:

```cpp
  while (t--) {
    U n;
    if (scanf("%llu", &n) - 1) return 0;
```

The closed form, split so that no intermediate exceeds the 64-bit answer range:

```cpp
    U q = 14 * n * n + 9 * n + 2;
    printf("%llu\n", n / 4 * q + n % 4 * q / 4);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all T cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
