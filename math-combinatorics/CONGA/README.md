# CONGA - Conga (SPOJ)

<https://www.spoj.com/problems/CONGA/>

## Problem

People stand on distinct positive integer coordinates of a line. Each second at most one person moves one unit left or right into a free spot. What is the minimum time until the occupied coordinates are contiguous? Cases repeat until the sentinel `0`.

| item | bound |
|---|---|
| people n | 1 to 10^6 |
| coordinate x | 1 to 10^9, distinct, ascending |
| cases | until the terminating 0 |

Sample:

```
4
2 4 5 8
1
10
4
20 24 25 26
2
1 2
2
1 1000000000
0
```

Output:

```
3
0
3
0
999999998
```

## Idea

People can never pass each other, so the i-th person must finish at `p + i` for some block start `p`. The number of moves is then `sum |x[i] - (p + i)| = sum |(x[i] - i) - p|`, which the median of `y[i] = x[i] - i` minimizes. One move per second makes that total a lower bound, and moves can always be scheduled one at a time, so the minimum total is the answer.

## Why It Works

1. On a line with one person per point, a move into a free neighbor can never change the relative order, so person i ends at `p + i`.
2. For a fixed `p` the cost is `sum |y[i] - p|`, a convex piecewise-linear function minimized at any median of the `y[i]`.
3. Since `x[i] >= i + 1`, every `y[i] >= 1`, so the median block starts at a positive coordinate.
4. At most one person moves per second, so time is at least the total move count.
5. A greedy schedule reaches it: the rightmost person still needing to go right is never blocked (its right neighbor would then also need to go right), and symmetrically the leftmost person still needing to go left is never blocked. Moving such a person toward its target always makes progress.

## Code

```cpp
        std::nth_element(shifted.begin(), shifted.begin() + n / 2, shifted.end());
        const int median = shifted[n / 2];
```

```cpp
            const int value = shifted[i];
            total += value > median ? value - median : median - value;
```

```cpp
    int result = 0;
    while (current > ' ') {
        result = result * 10 + (current - '0');
        current = nextChar();
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n) expected | O(n) |

| measure | Big O |
|---|---|
| time | linear in the number of people |
| space | O(n) for the shifted coordinates |
