# WEIGHT - Weighted Sum (SPOJ)

<https://www.spoj.com/problems/WEIGHT/>

## Problem

Given N integers `A[1]..A[N]`, choose positive integer weights `W[i]` with `W[1] = 1` and `W[i]` in `[2, W[i-1] + 1]` for `i > 1`, maximizing the weighted sum `S = sum A[i] * W[i]`.

| item | bound |
|---|---|
| test cases | around 10 |
| N | up to 1000000 |
| A[i] | -1000000 to 1000000 |

Sample:

```
1
4
1
2
3
-4
```

Output:

```
6
```

The weights `1, 2, 3, 2` give `1 + 4 + 9 - 8 = 6`.

## Idea

Let `dp[i][w]` be the best prefix sum when `W[i] = w`. Then

```
dp[i][w] = A[i] * w + max over u >= w - 1 of dp[i-1][u]
```

and only the suffix maximum of the previous row is needed. Define `F_i(v) = max over u >= v of dp[i][u]`. Every `F_i` is concave and non-increasing: a linear term keeps concavity, and the suffix maximum clamps every slope above zero down to zero. The recurrence becomes

```
F_{i+1}(v) = A[i+1] + max over t >= v - 1 of (F_i(t) + A[i+1] * t)
```

so one step is: add the slope `A[i+1]` everywhere, clamp slopes at zero, shift the domain right by one, add `A[i+1]`.

Track `R_i = -F_i'`, a non-negative non-decreasing step function, as a deque of mass blocks. A negative `A` adds a block of mass `-A` at the left end, a positive `A` removes mass `A` from the left end, and the shift moves every block one position right. The leftmost block is always the newest, so the deque stays ordered by position. The peak of the inner maximization is the first position where the cumulative mass reaches `A`, and the value update needs the area under `R` up to that peak.

| term | meaning |
|---|---|
| `totalWeight` | total mass of all blocks |
| `totalMoment` | sum of `mass * position` over all blocks |
| `peak` | position `t*` where the slope crosses zero |
| `area` | integral of `R` from the left edge to `t*` |

## Why It Works

1. Each `F_i` is concave: `dp[i]` is built from a concave function by adding a linear term and taking a suffix maximum, and the suffix maximum of a concave function is concave.
2. The derivative of `F_i` is non-increasing, so `R_i = -F_i'` is a non-decreasing step function that is fully described by the multiset of blocks and their positions.
3. Adding `A*t` shifts every slope by `A`; clamping at zero is exactly `R := max(R - A, 0)`, which removes mass from the leftmost blocks. Since new blocks are inserted at the left, a deque holds the order.
4. Positions are implicit: a block created for `A[j]` sits at `2 + (i - j)` at time `i`, so the crossing position is `2 + i - j` and the area contribution of a newer block is `mass * (j - j_cross)`.
5. The maximum of the concave inner expression is `F_i(2) + A*t* - area` (or `F_i(1) + A` when `A <= 0`), which gives the value recurrence used in the code.

## Code

```cpp
            if (value > 0) {
                if (value > totalWeight) {
                    peak = time;
                    area = totalMoment - 2 * totalWeight;
```

```cpp
                    for (const Block &block : blocks) {
                        if (seenWeight + block.weight >= value) {
                            peak = 2 + time - block.pos;
                            area = seenMoment - block.pos * seenWeight;
                            break;
                        }
                        seenWeight += block.weight;
                        seenMoment += block.weight * block.pos;
                    }
```

```cpp
            best += value + value * peak - area;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N) amortized | O(N) |
| all test cases | O(sum N) | O(N) |

Each block is pushed once and popped once, so the deque work is linear; the answer fits in a signed 64-bit integer because `N * |A| * N` is at most `10^18`.
