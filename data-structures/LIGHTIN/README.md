# LIGHTIN - Lightning Conductor (SPOJ)

<https://www.spoj.com/problems/LIGHTIN/>

## Problem

A row of n buildings has heights h. A lightning conductor of height p placed on building i protects building j when h[j] <= h[i] + p - sqrt(|i - j|). For every building i, print the smallest non-negative integer p[i] that protects all buildings.

Input: one integer n, then n lines with one height h[i] each.

Output: n lines, the i-th line holding p[i].

| item | bound |
|---|---|
| n | 1 to 500000 |
| h[i] | 1 to 1000000000 |
| time limit | 1 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
6
5
3
2
4
2
4
```

Output:

```
2
3
5
3
5
4
```

## Idea

For a conductor on building i, every building j demands `p >= h[j] - h[i] + sqrt(|i - j|)`, so `p[i] = max(0, max over j of (h[j] - h[i] + ceil(sqrt(|i - j|))))`. The square root grows slowly, so tall buildings dominate, but the nearest tall building is not always the best one: a slightly lower building a few steps away can win. The task is a maximum over one-dimensional distance with a slowly growing penalty.

For a fixed direction, let `f[j](x) = h[j] + sqrt(x - j)` for `j <= x`. For two candidates `a < b`, the gap `f[a](x) - f[b](x) = h[a] - h[b] + sqrt(x - a) - sqrt(x - b)` only shrinks as x grows, because the two square roots move closer together. So any pair crosses at most once: once b beats a, b keeps beating a forever. The optimal candidate therefore only moves forward as i increases, and a stack of candidates with the first index where each one takes over answers every i in amortized O(1).

A crossover is computed exactly with integers. Candidate b beats a when `sqrt(x - a) + sqrt(x - b) > (b - a) / (h[b] - h[a])`. Writing `D = b - a`, `H = h[b] - h[a]` and `y = x - b`, the equation `sqrt(y + D) + sqrt(y) = D / H` has the single solution `y = (D - H*H)^2 / (4*H*H)`, so the first integer win is one step past its floor. Two passes, left to right and right to left, cover the buildings on both sides, and the larger of the two maxima wins.

## Why It Works

1. The protection inequality is linear in p, so the minimum p is the maximum of the per-building demands, rounded up because p is an integer.
2. `h` is an integer, so `ceil(h + sqrt(d)) = h + ceil(sqrt(d))`; the whole computation stays in integers.
3. For `a < b` the difference `f[a](x) - f[b](x)` never increases in x, so b beats a on a suffix of the line and the candidate order is monotone.
4. A stack that stores each candidate with its takeover index discards a candidate exactly when a later one takes over before it, and the front is the best candidate for the current i.
5. Each index enters and leaves the stack once per pass, so a pass is O(n); running it on the reversed array covers the right side.

| term | meaning |
|---|---|
| `d` | distance `abs(i - j)` |
| `ceil(sqrt(d))` | smallest integer r with `r * r >= d` |
| `f[j](x)` | `h[j] + sqrt(x - j)`, the real-valued score |
| `best[i]` | `max over j of (h[j] + ceil(sqrt(abs(i - j))))` |
| `p[i]` | `max(0, best[i] - h[i])` |

Worked example from the sample, for i = 1 (height 5): building 6 gives `4 + ceil(sqrt(5)) = 4 + 3 = 7`, building 4 gives `4 + ceil(sqrt(3)) = 4 + 2 = 6`, building 1 gives `5 + 0 = 5`. The maximum is 7, so `p[1] = 7 - 5 = 2`.

## Code

Crossover position of a later candidate over an earlier one, solved with integer arithmetic:

```cpp
  long long surplus = distance - gap * gap;
  long long shift = surplus * surplus / (4 * gap * gap) + 1;
  return static_cast<long long>(later) + shift;
```

Query and insert loop of one direction pass:

```cpp
    while (tail - head >= 2 && start[head + 1] <= i) head++;
    int chosen = candidate[head];
    best[i] = height[chosen] + ceilRoot[i - chosen];
```

Combining both directions and clamping the answer:

```cpp
    long long top = std::max(left[i], right[n - 1 - i]);
    long long need = top - height[i];
    if (need < 0) need = 0;
    std::printf("%lld\n", need);
```

## Complexity

| phase | time | space |
|---|---|---|
| square root table | O(n) | O(n) |
| one stack pass | O(n) | O(n) |
| both passes | O(n) | O(n) |

| measure | Big O |
|---|---|
| time | O(n) |
| space | O(n) |

A naive scan over all pairs is O(n^2) and cannot finish for n = 500000; the two monotone passes replace it with linear work.
