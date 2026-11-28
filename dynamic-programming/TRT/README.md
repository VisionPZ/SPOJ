# TRT — Treats for the Cows (SPOJ)

<https://www.spoj.com/problems/TRT/>

## Problem

Given a row of `N` treat values, sell one treat per day from either end of the row where a treat sold on day `a` earns `a * value`, and find the maximum total revenue.

Input starts with `N`, followed by `N` lines each giving one integer treat value `v(i)`. Output prints one integer holding the maximum revenue.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| treats `N` | `1 <= N <= 2000` |
| treat value `v(i)` | `1 <= v(i) <= 1000` |
| maximum revenue | `< 2.1 * 10^9` |
| judge limits | 1 s, 1536 MB |

One rolling 1D dynamic program computes the best total across all intervals.

Sample in, sample out:

```
5
1
3
1
5
2
```

```
43
```

## Idea

Solve shorter remaining subarrays first and grow them one treat at a time, like folding a row of price tags inward while the day counter ticks down.

The algorithm is bottom-up interval dynamic programming compressed into a single 1D array. Each interval length transition updates `N - span + 1` states in constant time each.

Trying every left-or-right choice across `N` days explores `2^N` sequences instead of `N^2 / 2` distinct subintervals.

## Why It Works

Two facts carry the recurrence.

1. When `span` treats remain (`[leftIdx .. rightIdx]`), `N - span` treats have already been sold, so today's multiplier is `age = N - span + 1`.
2. Selling `leftIdx` leaves `[leftIdx + 1 .. rightIdx]` (whose previous-step best sits in `bestRevenue[leftIdx + 1]`), and selling `rightIdx` leaves `[leftIdx .. rightIdx - 1]` (sitting in `bestRevenue[leftIdx]`).

This table names the terms in the update.

| term | meaning |
|---|---|
| `age` | day multiplier `treatCount - span + 1` when `span` treats remain |
| `bestRevenue[leftIdx + 1]` | best revenue from selling `[leftIdx + 1 .. rightIdx]` |
| `bestRevenue[leftIdx]` | best revenue from selling `[leftIdx .. rightIdx - 1]` |

Watch the sample `[1, 3, 1, 5, 2]` fill the rolling array from length 1 to 5:

```
span=1 (age=5): [ 5, 15,  5, 25, 10]
span=2 (age=4): [19, 17, 29, 33]
span=3 (age=3): [21, 38, 35]
span=4 (age=2): [40, 40]
span=5 (age=1): [43]
```

Updating `leftIdx` from `0` up to `treatCount - span` reads `bestRevenue[leftIdx + 1]` before overwriting it, so one 1D array replaces the full 2D table.

## Code

**Base intervals.** When one treat remains, it sells on day `N`.

```nim
var bestRevenue = newSeq[int](treatCount)
for idx in 0 ..< treatCount:
  bestRevenue[idx] = treatCount * values[idx]
```

Every length-1 interval starts at its exact final-day revenue.

**Rolling interval DP.** Longer spans fold left-to-right over the single array.

```nim
for span in 2 .. treatCount:
  let age = treatCount - span + 1
  for leftIdx in 0 .. treatCount - span:
    let rightIdx = leftIdx + span - 1
    let takeLeft = age * values[leftIdx] + bestRevenue[leftIdx + 1]
    let takeRight = age * values[rightIdx] + bestRevenue[leftIdx]
    bestRevenue[leftIdx] = if takeLeft > takeRight: takeLeft else: takeRight

stdout.write $bestRevenue[0] & "\n"
```

Because `leftIdx` strictly increases, `bestRevenue[leftIdx + 1]` still holds the `span - 1` answer when read.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | `O(N)` values |
| base row | `N` multiplications | `O(N)` rolling array |
| interval sweep | `N * (N - 1) / 2` transitions | constant extra |
| total | `O(N^2)` operations | `O(N + input bytes)` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(N^2)` |
| space | `O(N + input bytes)` |

Recursive choice branching costs `O(2^N)` time, while interval dynamic programming collapses identical remaining segments into `O(N^2)` states.
