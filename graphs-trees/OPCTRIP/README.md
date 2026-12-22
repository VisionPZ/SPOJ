# OPCTRIP — The Trip (SPOJ)

https://www.spoj.com/problems/OPCTRIP/

## Problem

A group of `m` friends travels through `n` regions in sequence. Buses can be added or removed freely before each region, and at least one bus is required for every region. Each bus has unlimited capacity.

In region `i`, the base temperature is `ti`, the maximum tolerable temperature is `Ti`, the refreshment cost per person is `xi`, and each bus costs `Ci`. If a bus carries `k` people and `ti + k > Ti`, every person on that bus pays `xi`. Find the minimum total cost across all `n` regions for each test case.

| Parameter | Constraint |
| --- | --- |
| `n` | `1 <= n <= 10^5` |
| `m` | `1 <= m <= 10^6` |
| `ti, Ti, xi, Ci` | `1 <= ti, Ti, xi, Ci <= 10^6` |
| Output | Fits in signed 64-bit integer (up to about `10^17`) |
| Time / Memory / Source | `100 ms` / `1536 MB` / `50000 B` |

Sample input:

```text
2
2 10
30 35 1 100
20 35 10 10
3 100
10 30 1000 1
5 10 1000 3
10 40 1000 100000
```

Sample output:

```text
120
200065
```

## Idea

Because buses can be added and removed between regions, each region is completely independent. For one region with cool capacity `d = Ti - ti`, there are only two candidate plans that can ever be optimal: put everyone on one bus and pay refreshment for all `m` people, or use `ceil(m / d)` buses and pay zero refreshment.

## Why It Works

Let `d = Ti - ti` for a single region.

1. If `d <= 0`, any nonempty bus has temperature `ti + k > ti >= Ti`, so every person pays `xi`. Using one bus minimizes the bus fee at `Ci + m * xi`.
2. If `d >= 1`, avoiding refreshment completely requires at least `b_full = ceil(m / d)` buses, costing `b_full * Ci`.
3. Any assignment that still pays refreshment uses `1 <= b < b_full` buses. At most `b - 1` buses can stay cool (holding at most `d` people each), so the optimal split for that `b` fills `b - 1` buses with `d` people and puts the remaining `m - (b - 1) * d > d` people on one hot bus.
4. That cost, `g(b) = b * Ci + (m - (b - 1) * d) * xi`, is linear in `b` on `[1, b_full]`.
5. At the left endpoint, `g(1) = Ci + m * xi`. At the right endpoint, `g(b_full) = b_full * Ci + rem * xi >= b_full * Ci` because `rem = m - (b_full - 1) * d >= 1` and `xi >= 0`.
6. Therefore every `1 < b < b_full` satisfies `g(b) >= min(g(1), g(b_full)) >= min(Ci + m * xi, b_full * Ci)`. No intermediate bus count can beat both endpoints.

Notice that comparing `Ci` against `d * xi` alone is wrong: when `b_full = 2` and `d * xi < Ci < (d + rem) * xi`, the single extra bus saves refreshment for all `m` people rather than just `d`. Taking `min(Ci + m * xi, b_full * Ci)` directly handles this case cleanly.

| Case | `d = Ti - ti` | Minimum region cost |
| --- | --- | --- |
| Always hot | `d <= 0` | `Ci + m * xi` |
| Cool or one hot bus | `d >= 1` | `min(Ci + m * xi, ceil(m / d) * Ci)` |

## Code

The Nim 0.19.4 solution streams stdin in 256 KB chunks with `readBuffer`, parses integers with a hand-written byte scanner, accumulates the 64-bit answer per region without storing arrays, and buffers output in a 256 KB string before flushing.

```nim
proc minRegionCost(friends, regionTemp, maxTemp, refCost, busCost: int64): int64 {.inline.} =
  if friends <= 0'i64:
    return busCost
  let capacity = maxTemp - regionTemp
  let singleBusCost = busCost + friends * refCost
  if capacity <= 0'i64:
    return singleBusCost
  let coolBuses = (friends - 1'i64) div capacity + 1'i64
  let coolTotalCost = coolBuses * busCost
  if coolTotalCost < singleBusCost: coolTotalCost else: singleBusCost
```

## Complexity

- Time: `O(n)` per test case, with constant-time integer arithmetic per region and buffered I/O to clear the `100 ms` limit.
- Space: `O(1)` algorithmic memory (fixed 256 KB input and output buffers).
