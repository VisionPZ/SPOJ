# AVDM — Adventure in Moving (SPOJ)

Problem URL: https://www.spoj.com/problems/AVDM/

## Problem

You rent a moving truck with a 200-litre tank that burns one litre per kilometre. The tank starts half full (100 litres) at Waterloo.

You receive the total distance $D \le 10000$ followed by up to 100 gas stations. Each station lists its distance and price per litre in tenths of a cent (at most 2000).

Print the minimum total gas cost to reach distance $D$ with at least 100 litres remaining. Print `Impossible` when no valid plan exists.

## Idea

Parse each non-empty line into integers so the solver handles both single-case and concatenated EOF inputs. A one-integer line starts a new route distance $D$, and multi-integer lines append station pairs.

Keep stations in $[0, D]$ and sort them by distance before running the DP. Track the minimum cost for each integer fuel level $f \in [0, 200]$, starting with `dp[100] = 0`.

Shift the fuel array down by the distance gap, then buy fuel in a forward sweep:

$$\text{dp}[f] = \min(\text{dp}[f], \text{dp}[f - 1] + p)$$

After the final station, check whether $D - \text{curPos} \le 100$. Take the minimum over `dp[100 + finalGap .. 200]` to guarantee at least 100 litres remain at arrival.

## Why It Works

Sorting stations ensures every distance gap is non-negative, preventing negative array indexing even on unordered inputs. The minimum cost after each station depends only on remaining fuel.

Shifting `dp[f] = dp[f + gap]` consumes exactly `gap` litres and discards empty states. Gaps above 200 litres clear every state and mark the route unreachable.

Buying $k$ litres at price $p$ equals buying one litre $k$ times. One ascending pass over $f = 1 \dots 200$ models any purchase amount up to tank capacity.

Duplicate distances produce `gap = 0`, which preserves `dp` before applying the new station price. The solver skips stations past $D$ because they lie beyond the destination.

## Code

Each station advances the fuel array by `distanceGap` and guards against gaps above tank capacity:

```nim
proc advanceFuel(
  dp: var array[TankCapacity + 1, int64];
  nextDp: var array[TankCapacity + 1, int64];
  distanceGap: int64
) =
  if distanceGap > int64(TankCapacity):
    for fuel in 0 .. TankCapacity:
      dp[fuel] = InfCost
    return
  let gap = int(distanceGap)
  let maxStartFuel = TankCapacity - gap
  for fuel in 0 .. maxStartFuel:
    nextDp[fuel] = dp[fuel + gap]
  for fuel in (maxStartFuel + 1) .. TankCapacity:
    nextDp[fuel] = InfCost
  for fuel in 0 .. TankCapacity:
    dp[fuel] = nextDp[fuel]
```

One ascending pass models buying any non-negative number of litres at the current station:

```nim
proc buyAtStation(
  dp: var array[TankCapacity + 1, int64];
  unitPrice: int64
) =
  for fuel in 1 .. TankCapacity:
    if dp[fuel - 1] < InfCost:
      let candidate = dp[fuel - 1] + unitPrice
      if candidate < dp[fuel]:
        dp[fuel] = candidate
```

## Complexity

The table lists time and space costs for $S$ gas stations and fixed tank capacity $C = 200$.

| Phase | Time | Space |
| --- | --- | --- |
| Station sort | $O(S^2)$ | $O(S)$ |
| Fuel shift and buy sweep | $O(S \cdot C)$ | $O(C)$ |
| Final destination check | $O(C)$ | $O(1)$ |

With $S \le 100$ and $C = 200$, each case runs roughly $40{,}000$ DP operations and uses under 4 KB of DP memory.
