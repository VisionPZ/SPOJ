# ROADTRIP — Road trip (SPOJ)

Problem URL: https://www.spoj.com/problems/ROADTRIP/

## Problem

You receive $T$ test cases ($T \le 10$). Each test case gives $N$ ($N \le 50000$) and tank capacity $C$ ($C \le 10^8$).

The next $N$ lines give increasing distances from $A_0$ to $A_1, \dots, A_N$, each at most $10^8$. The final $N$ lines give unit fuel costs at stations $A_0, \dots, A_{N-1}$, each at most $10^8$.

Print the minimum total fuel cost to travel from $A_0$ to $A_N$. The input guarantees a feasible journey with capacity $C$.

## Idea

For each station $i$, find the first later station `nextCheaper[i]` with a strictly lower fuel cost. If none exists, set `nextCheaper[i]` to the destination index $N$.

Compute all `nextCheaper` indices in one pass with a monotonic increasing stack. Then scan stations from left to right and track the fuel currently in the tank.

At station $i$, set `targetFuel` to the minimum of $C$ and the distance to `nextCheaper[i]`. Buy enough fuel to reach `targetFuel` if the tank holds less, then subtract the distance to station $i + 1$.

## Why It Works

Suppose `nextCheaper[i]` lies within distance $C$ of station $i$. Any fuel bought at $i$ beyond that distance costs more than buying the same fuel at `nextCheaper[i]`.

Suppose instead that `nextCheaper[i]` (or $A_N$) lies farther than $C$ away. Every reachable station in $(d_i, d_i + C]$ charges at least as much as station $i$.

If an optimal plan leaves $i$ with less than $C$ units, it must buy fuel at some first later station $k$ within reach. Shifting one unit of purchase from $k$ to $i$ preserves tank feasibility and never raises the total cost.

When the car arrives at $i$ with more fuel than `targetFuel`, every unit already in the tank came from an earlier full fill. That fill stopped before any cheaper station than $i$, so keeping the carryover fuel never increases the cost.

Every distance and cost fits in $10^8$, so total cost is at most $10^{16}$. Signed 64-bit integers store all sums and products without overflow or rounding error.

## Code

The solver stores distances, costs, next-cheaper indices, and the stack in flat arrays that grow only when needed:

```nim
  var stackTop = 0
  for idx in 0 ..< stationCount:
    let curCost = fuelCost[idx]
    while stackTop > 0 and fuelCost[monotoneStack[stackTop - 1]] > curCost:
      dec stackTop
      nextCheaper[monotoneStack[stackTop]] = idx
    monotoneStack[stackTop] = idx
    inc stackTop
  while stackTop > 0:
    dec stackTop
    nextCheaper[monotoneStack[stackTop]] = stationCount
```

The greedy pass handles all four reachability cases with one `targetFuel` expression:

```nim
  var tankFuel: int64 = 0'i64
  var totalCost: int64 = 0'i64
  for idx in 0 ..< stationCount:
    let targetIdx = nextCheaper[idx]
    let span = dist[targetIdx] - dist[idx]
    let targetFuel = if span < capacity: span else: capacity
    if tankFuel < targetFuel:
      totalCost += (targetFuel - tankFuel) * fuelCost[idx]
      tankFuel = targetFuel
    tankFuel -= dist[idx + 1] - dist[idx]
  return totalCost
```

## Complexity

The table below lists time and memory costs per test case and across the whole run.

| Metric | Bound |
| :--- | :--- |
| Time per test case | $O(N)$ |
| Total time | $O(T \cdot N)$ |
| Auxiliary memory | $O(N)$ |

Each station index enters and leaves the stack at most once, keeping runtime linear in the input size.
