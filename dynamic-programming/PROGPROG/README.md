# PROGPROG — Progressive progressions (SPOJ)

Source: https://www.spoj.com/problems/PROGPROG/

## Problem

Given `T` (`T ≤ 100`) integers `N` (`1 < N ≤ 1,000,000`), count progressive progressions from `1` to `N` modulo `100,000,007`.

A progressive progression chains arithmetic progressions `A₁, A₂, ..., Aₖ` with `k ≥ 1` and at least two terms each. Each progression starts where the previous one ends, beginning at `a₁,₁ = 1` and ending at `aₖ,ₙₖ = N`.

Each common difference `cᵢ` divides its starting term `aᵢ,₁`. The differences strictly increase (`c₁ < c₂ < ... < cₖ`).

HTML rendering in the original statement dropped `<` and printed `cii+1` instead of `cᵢ < cᵢ₊₁`.

## Idea

Since `a₁,₁ = 1`, the first common difference equals `c₁ = 1`. Every progression with difference `c` starts at a multiple of `c` and steps by a positive multiple of `c`.

Every transition point `x` where `cᵢ` switches to `cᵢ₊₁` is divisible by both `cᵢ` and `cᵢ₊₁`. A progression reaches `x` with difference `c` from any earlier multiple `y < x` where difference `c` started.

Process candidate differences `c` in increasing order from `2` to `⌊maxN / 2⌋`. Initialize `prefixWays[x] = 1` for `x ≥ 2` to represent `c₁ = 1`.

At each `c ≥ 2`, sweep multiples `x = 2c, 3c, ... ≤ maxN` starting with `runningVal = prefixWays[c]`. The table summarizes both quantities tracked during this sweep.

| Variable | Meaning after processing `c` |
| --- | --- |
| `prefixWays[x]` | Ways to arrive at `x` with ending difference `≤ c` |
| `runningVal` | Ways to start difference `c` at multiples `≤ x` |

When `c` finishes at `⌊maxN / 2⌋`, `prefixWays[N]` holds the final answer for every `N ≤ maxN`.

## Why It Works

Increasing `c` order enforces `cᵢ < cᵢ₊₁` without storing the last difference as a second dimension. Before processing `c`, `prefixWays[x]` counts valid chains ending at `x` with last difference `< c`.

At each multiple `x` of `c`, `runningVal` equals the sum of starts of difference `c` at multiples `y < x`. Adding `runningVal` to `prefixWays[x]` counts all chains ending at `x` with difference `c`.

At that same `x`, a new progression with difference `c` can start from any chain ending with difference `< c`. Adding the old `prefixWays[x]` to `runningVal` records those starts for later multiples of `c`.

Both updates compute the same sum modulo `100,000,007`, so one addition updates both variables. Any `c > ⌊maxN / 2⌋` has no multiple `2c ≤ maxN` and never contributes.

For `c > ⌊maxN / 3⌋`, only `x = c` and `x = 2c` fit inside `maxN`. A second loop applies that single addition directly.

## Code

The DP executes inside `solve` after reading all queries and computing `maxTarget`.

```nim
  var prefixWays = newSeq[int32](maxTarget + 1)
  if maxTarget >= 2:
    for index in 2 .. maxTarget:
      prefixWays[index] = 1
    let thirdLimit = maxTarget div 3
    let halfLimit = maxTarget div 2
    for divisor in 2 .. thirdLimit:
      var runningVal = prefixWays[divisor]
      var multiple = divisor + divisor
      while multiple <= maxTarget:
        var combined = prefixWays[multiple] + runningVal
        if combined >= ModValue:
          combined -= ModValue
        prefixWays[multiple] = combined
        runningVal = combined
        multiple += divisor
    var pairStart = thirdLimit + 1
    if pairStart < 2:
      pairStart = 2
    for divisor in pairStart .. halfLimit:
      let doubled = divisor + divisor
      var combined = prefixWays[doubled] + prefixWays[divisor]
      if combined >= ModValue:
        combined -= ModValue
      prefixWays[doubled] = combined
```

Each query writes `prefixWays[queries[index]]` through the buffered output array.

## Complexity

Let `M = max N` over all `T` queries in the input.

- Time: `O(M log M + T)`. The loop visits `⌊M / c⌋` multiples for each `c` from `2` to `⌊M / 2⌋`.
- Space: `O(M + T)`. One `int32` array of length `M + 1` stores `prefixWays`, about `4 MB` at `M = 1,000,000`.
