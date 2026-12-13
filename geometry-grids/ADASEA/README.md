# ADASEA - Ada and Island (SPOJ)

<https://www.spoj.com/problems/ADASEA/>

## Problem

A grid of N rows and M columns holds islands (`#`) and sea (`~`); an island is a
maximal set of `#` cells connected by shared sides. A cicada falls on a uniformly
random cell. What is the expected size of the island it lands on (0 when it lands
in the sea), as a reduced fraction p / q, or as an integer when q = 1?

| item | bound |
|---|---|
| cases T | not bounded by the statement |
| N, M | 1 to 1000 |

Sample:

```
5
3 4
~~~~
~~~~
~~~~
3 3
#~~
##~
~~~
4 5
#~##~
#~~~#
~~~~#
####~
1 1
#
4 4
~~~~
##~~
~##~
##~~
```

Output:

```
0
1
7 / 5
1
9 / 4
```

## Idea

Every cell is equally likely, so a component of size s contributes s cells that
each answer s, and the expected value is `sum(s * s) / (N * M)` over all
components. Flood fill each unvisited `#` cell to get its component size, sum the
squares, then reduce with `gcd`.

## Why It Works

1. A uniform cell draws each of the `N * M` cells with probability `1 / (N * M)`.
2. A cell in a component of size s has island size s, so its contribution to the
   expectation is `s / (N * M)`; the component contributes `s * s / (N * M)`.
3. Sea cells have island size 0 and add nothing.
4. Dividing numerator and denominator by their gcd gives the unique reduced
   fraction, and `q = 1` is exactly the integer case.

| term | meaning |
|---|---|
| `numerator` | sum of squared component sizes |
| `denominator` | N * M |

## Code

Flood fill marks cells as sea when queued, so every cell enters the stack once:

```cpp
                if (r > 0 && grid[cur - cols] == '#') {
                    grid[cur - cols] = '~';
                    pending[top++] = cur - cols;
                }
                if (r + 1 < rows && grid[cur + cols] == '#') {
                    grid[cur + cols] = '~';
                    pending[top++] = cur + cols;
                }
```

The expectation is reduced and printed as an integer only when the denominator
disappears:

```cpp
        long long denominator = (long long)rows * cols;
        long long divisor = gcd64(numerator, denominator);
        numerator /= divisor;
        denominator /= divisor;
        if (denominator == 1) {
            std::printf("%lld\n", numerator);
        } else {
            std::printf("%lld / %lld\n", numerator, denominator);
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N * M) | O(N * M) |

| measure | Big O |
|---|---|
| time | linear in the number of cells |
| space | one byte per cell plus one stack slot per cell |
