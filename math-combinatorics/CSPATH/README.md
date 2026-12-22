# CSPATH — Cartesian Shortest Path (SPOJ)

https://www.spoj.com/problems/CSPATH/

## Problem

Count the shortest grid paths from `(0, 0)` to `A(x, y)` that avoid two forbidden points `B(x1, y1)` and `C(x2, y2)`. Every shortest path moves only right (`+1` in `x`) or up (`+1` in `y`).

The input starts with `T`, the number of test cases. Each test case has three lines containing `x y`, `x1 y1`, and `x2 y2`. Print one integer per test case on its own line.

This table lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10000` |
| Target `A(x, y)` | `1 <= x, y <= 10` |
| Forbidden `B(x1, y1)` | `0 <= x1 < x`, `1 <= y1 <= y` |
| Forbidden `C(x2, y2)` | `1 <= x2 <= x`, `0 <= y2 < y` |
| Time limit | `1.351 s` |
| Memory limit | `1536 MB` |
| Source limit | `450 B` (score is source length) |

Points `B` and `C` never land on `(0, 0)` or `A(x, y)`, yet they can share the same coordinates.

Sample input:

```text
2
4 5
3 4
2 2
3 3
2 1
1 2
```

Sample output:

```text
32
2
```

## Idea

Fill a small grid table from the origin to `A`, like counting ways to walk city blocks while skipping two closed intersections.

This method is bottom-up dynamic programming (DP, storing each subproblem count once). Each cell adds the cell below and the cell to its left, or writes `0` when blocked. It costs one addition per cell, while enumerating paths visits up to `184,756` paths.

Shifting every coordinate by `+1` adds a permanent zero border around the table and avoids per-case clearing.

## Why It Works

1. Every shortest path from `(0, 0)` to `(x, y)` takes `x+y` unit steps, right or up.
2. Only `(i - 1, j)` and `(i, j - 1)` feed `(i, j)`, so those two path sets stay disjoint.
3. Setting `g[0][1] = 1` with other border entries at `0` seeds `g[1][1] = 1` every case.
4. Neither `B` nor `C` can equal `(0, 0)` because `y1 >= 1` and `x2 >= 1`, so `g[1][1]` always equals `1`.
5. The blocked check sets a forbidden cell to `0` once, so `B == C` needs no special branch.
6. The largest possible answer is `C(20, 10) = 184756`, which fits safely inside a signed 32-bit `int`.

This table defines every term in the DP transition for cell `(i, j)`.

| Term | Meaning |
| --- | --- |
| `g[i+1][j+1]` | Number of valid shortest paths from `(0, 0)` to `(i, j)` |
| `g[0][1] = 1` | Permanent seed outside the grid that feeds `(0, 0)` |
| `g[i][j+1]` | Valid paths arriving from `(i - 1, j)` |
| `g[i+1][j]` | Valid paths arriving from `(i, j - 1)` |
| `0` | Count assigned when `(i, j)` matches `B` or `C` |

Each cell reads only values written earlier in the current test case or unchanged border zeros.

The script-generated table below traces sample case 1: `A=(4, 5)`, `B=(3, 4)`, `C=(2, 2)`.

| `i \ j` | `0` | `1` | `2` | `3` | `4` | `5` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `0` | `1` | `1` | `1` | `1` | `1` | `1` |
| `1` | `1` | `2` | `3` | `4` | `5` | `6` |
| `2` | `1` | `3` | `0` | `4` | `9` | `15` |
| `3` | `1` | `4` | `4` | `8` | `0` | `15` |
| `4` | `1` | `5` | `9` | `17` | `17` | `32` |

Both forbidden cells drop to `0`, and `g[5][6]` ends at `32` as required.

## Code

Header import for standard C input and output (`scanf` and `printf`).

```cpp
#include<stdio.h>
```

Global storage uses zero-initialization so row `0` and column `0` hold `0` except `g[0][1] = 1`.

```cpp
int t,x,y,a,b,c,d,i,j,g[12][12]={{0,1}};
```

Variables `x, y` store `A`, `a, b` store `B`, `c, d` store `C`, and `i, j` walk `0..x` and `0..y`.

Main loop reads each test case, fills the `(x + 1) * (y + 1)` grid, and prints `g[x+1][y+1]`.

```cpp
int main(){for(scanf("%d",&t);t--;printf("%d\n",g[x+1][y+1]))for(scanf("%d%d%d%d%d%d",&x,&y,&a,&b,&c,&d),i=0;i<=x;i++)for(j=0;j<=y;j++)g[i+1][j+1]=(i==a&&j==b)||(i==c&&j==d)?0:g[i][j+1]+g[i+1][j];}
```

The nested loops overwrite every entry read inside `1..x+1` and `1..y+1`, so prior cases leak no state. Total cost is `(x + 1)(y + 1) <= 121` cell updates per test case.

## Complexity

The table below gives time and space by phase and across the entire run.

| Phase | Time | Space |
| --- | --- | --- |
| Grid initialization (once) | `O(1)` | `O(xy)` (`12 x 12` ints) |
| One test case DP | `O(xy)` | `O(1)` extra |
| All `T` test cases | `O(T * x * y)` | `O(xy)` |

With `x, y <= 10` and `T <= 10000`, the program executes at most `1.21 * 10^6` constant-time cell updates. Backtracking over every shortest path takes `O(T * C(x + y, x))`, which grows exponentially with grid size.

This short DP keeps both time and source size far below the judge limits.
