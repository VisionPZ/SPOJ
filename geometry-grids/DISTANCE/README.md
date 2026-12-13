# DISTANCE - Farthest pair under L1 (SPOJ)

<https://www.spoj.com/problems/DISTANCE/>

## Problem

Given N points in d-dimensional space, find the largest L1 distance between any two of them.

| item | bound |
|---|---|
| N | 2 to 100000 |
| d | 1 to 6 |
| coordinates | -1000000 to 1000000 |

Sample:

```
3 2
0 0
-5 0
1 1
```

Output:

```
7
```

## Idea

For any sign vector s in {-1,+1}^d, the signed sum s·x is at most the L1 distance from x to y, and some sign vector attains it exactly:

L1(x, y) = max over s of s·(x - y).

So the farthest pair is, for each of the 2^d sign vectors, the spread between the largest and the smallest signed projection over all points, and the answer is the largest spread.

## Why It Works

1. Each coordinate difference contributes |x_i - y_i| = max(s_i (x_i - y_i)) over s_i in {-1,+1}, independently per axis.
2. Taking the maximum over all 2^d sign vectors of s·(x - y) therefore equals the L1 distance.
3. For a fixed s, max over pairs of s·(x - y) is (max over x of s·x) - (min over x of s·x).
4. Exchanging the two maxima is legal because they range over the same finite set of pairs, so the final maximum over s is the exact answer.

| term | meaning |
|---|---|
| `mask` | one sign vector, bit i selects + or - on axis i |
| `highest[mask]` | max signed projection for that sign vector |
| `lowest[mask]` | min signed projection for that sign vector |

## Code

```cpp
        value += ((mask >> axis) & 1) ? coords[axis] : -coords[axis];
```

```cpp
    best = std::max(best, highest[mask] - lowest[mask]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one point | O(2^d * d) | O(2^d) |
| whole input | O(N * 2^d * d) | O(2^d) |

| measure | Big O |
|---|---|
| time | O(N * 2^d * d), at most O(384 N) |
| space | O(2^d), at most 128 integers |
