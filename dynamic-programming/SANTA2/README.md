# SANTA2 — Travelling Santa (SPOJ)

https://www.spoj.com/problems/SANTA2/

## Problem

Santa starts at house `1` in an undirected graph of `H` houses and `R` roads, carrying `M_S` male gifts and `F_S` female gifts. Each house `i` has `M_i` males and `F_i` females.

While Santa still has gifts, he picks an adjacent house `v` with weight `w_v = M_v * m + F_v * f`, where `m` and `f` are his remaining male and female gifts. If every adjacent house has weight `0`, he picks uniformly among all neighbors. After moving, he drops one male gift with probability `m / (m + f)` or one female gift with probability `f / (m + f)`.

Print `H` lines giving the probability that Santa finishes at each house, rounded to 6 decimal places.

Constraints and judge limits appear below.

| Item | Value |
| --- | --- |
| Houses `H` | `1 <= H <= 50` |
| Roads `R` | `1 <= R <= 10^4` (simple graph: at most `1225`) |
| Residents `M_i, F_i` | `0 <= M_i, F_i <= 10` |
| Gifts `M_S, F_S` | `0 <= M_S, F_S <= 50` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output are copied verbatim below.

Input:
```
4 3
1 2
2 1
1 1
4 0
1 2
2 4
3 1
1 1
```

Output:
```
0.760000
0.000000
0.000000
0.240000
```

## Idea

Track how Santa's probability mass flows layer by layer as total gifts drop from `M_S + F_S` down to `0`.

Instead of simulating random walks or branching over every sequence of choices, store one table of probabilities `dp[m][u]` for the current total gift count `s = m + f`. For each `(m, f)` pair, push every house's probability to its neighbors first into a temporary array `arrived[v]`, then split `arrived[v]` once per house into `(m - 1, f)` and `(m, f - 1)`.

Precomputing each house's neighbor resident sums `sumM[u]` and `sumF[u]` computes the total outgoing weight `sumM[u] * m + sumF[u] * f` in constant time, and an exact integer check catches the uniform fallback when all adjacent weights are zero.

## Why It Works

1. Every step removes exactly one gift, so the graph of `(m, f, u)` states is a directed acyclic graph layered by `s = m + f`.
2. At state `(m, f, u)`, the move choice depends only on `(m, f)` and the neighbors of `u`. The gift choice depends only on `m` and `f`, independent of which neighbor was chosen.
3. Because the two choices are independent, summing all incoming moves into `arrived[v]` before splitting by `m / (m + f)` and `f / (m + f)` yields the exact same next-layer probabilities while doing the split once per house instead of once per edge.
4. For any house `u`, the sum of neighbor weights equals `m * sum(M_v) + f * sum(F_v)`. Because `M_v, F_v, m, f` are non-negative integers up to `10` and `50`, this sum is exact in integer arithmetic and is at most `49 * 1000 = 49000`. Checking `totalWeight == 0` avoids floating-point tolerance bugs when choosing the uniform fallback.
5. Every transition multiplies and adds non-negative probabilities summing to `1`, so there is no subtractive cancellation across up to `100` steps.
6. When `M_S = F_S = 0`, the loop runs zero times and house `1` keeps probability `1.000000`.

The table below lists each term used in the dynamic program.

| Term | Meaning |
| --- | --- |
| `s` | Remaining total gifts `m + f`, decreasing from `M_S + F_S` to `0` |
| `dp[cur][m][u]` | Probability of being at house `u` with `m` male and `s - m` female gifts |
| `arrived[v]` | Probability of stepping into house `v` from the current `(m, f)` slice |
| `sumM[u], sumF[u]` | Sum of male and female residents across all neighbors of `u` |
| `invDeg[u]` | Precomputed `1 / deg(u)` used when `totalWeight == 0` |

Tracing the sample input confirms the transition order:

- Start at house `1` with `(m, f) = (1, 1)`.
- From house `1`, neighbor `2` has weight `2*1 + 1*1 = 3` and neighbor `3` has weight `1*1 + 1*1 = 2`, so `arrived[2] = 3/5` and `arrived[3] = 2/5`.
- Splitting equally (`1/2` each) puts `3/10` at `(2, 0, 1)`, `3/10` at `(2, 1, 0)`, `2/10` at `(3, 0, 1)`, and `2/10` at `(3, 1, 0)`.
- On the last gift, house `3` always returns to house `1` (`4/10`); house `2` with `(0, 1)` gives house `4` weight `0` and returns to `1` (`3/10`); house `2` with `(1, 0)` sends `4/5` to house `4` (`6/25 = 0.24`) and `1/5` to house `1` (`3/50 = 0.06`).
- Final probabilities are `0.760000`, `0.000000`, `0.000000`, and `0.240000`.

## Code

Each block below comes verbatim from [solution.nim](solution.nim).

Role: precompute neighbor lists, degrees, and summed resident counts for constant-time weight totals.

```nim
  for u in 0 ..< houseCount:
    var d = 0
    var sm = 0
    var sf = 0
    for v in 0 ..< houseCount:
      if adjMatrix[u][v]:
        neighbors[u][d] = v
        inc d
        sm += males[v]
        sf += females[v]
    deg[u] = d
    sumM[u] = sm
    sumF[u] = sf
    if d > 0:
      invDeg[u] = 1.0 / float64(d)
    else:
      invDeg[u] = 0.0
```

Using an adjacency matrix handles any edge count without duplicating parallel pairs, and `sumM`/`sumF` eliminate a second neighbor pass inside the DP.

Role: propagate one `(m, f)` slice to `arrived` using exact integer weight totals and uniform zero fallback.

```nim
      for u in 0 ..< houseCount:
        let prob = dp[curLayer][m][u]
        if prob == 0.0:
          continue
        let d = deg[u]
        if d == 0:
          continue
        let totalWeight = sumM[u] * m + sumF[u] * f
        if totalWeight == 0:
          let share = prob * invDeg[u]
          for idx in 0 ..< d:
            let v = neighbors[u][idx]
            arrived[v] += share
        else:
          let scale = prob / float64(totalWeight)
          for idx in 0 ..< d:
            let v = neighbors[u][idx]
            let w = males[v] * m + females[v] * f
            if w > 0:
              arrived[v] += scale * float64(w)
```

Skipping zero probability states avoids useless edge scans, and `totalWeight == 0` switches cleanly to uniform moves with exact integer math.

Role: split each house's arrived probability into male and female gift deliveries.

```nim
      if m > 0:
        let pMale = float64(m) / denomTotal
        for v in 0 ..< houseCount:
          dp[nxtLayer][m - 1][v] += arrived[v] * pMale
      if f > 0:
        let pFemale = float64(f) / denomTotal
        for v in 0 ..< houseCount:
          dp[nxtLayer][m][v] += arrived[v] * pFemale
```

Factoring the delivery split out of the neighbor loop reduces the split work from `O(R)` to `O(H)` per `(m, f)` pair.

Role: format each probability to 6 decimal places using buffered C `snprintf`.

```nim
proc appendProb(value: float64) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  var clamped = value
  if clamped < 0.0:
    clamped = 0.0
  elif clamped > 1.0:
    clamped = 1.0
  when declared(csize_t):
    let written = cSnprintf(cast[cstring](addr outputBuf[outputPos]), csize_t(32), "%.6f", clamped)
  else:
    let written = cSnprintf(cast[cstring](addr outputBuf[outputPos]), csize(32), "%.6f", clamped)
  if written > 0:
    outputPos += int(written)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

The `when declared(csize_t)` guard keeps the code compatible with both Nim `0.19.4` and Nim `2.4.2`, while matching standard C `%.6f` rounding.

## Complexity

Let `H` be the number of houses, `R` the number of simple undirected roads (at most `H * (H - 1) / 2`), and `M_S, F_S` the initial gift counts.

| Phase | Time | Space |
| --- | --- | --- |
| Read input and build graph | `O(H^2 + R)` | `O(H^2)` |
| Layered probability DP | `O((M_S + 1) * (F_S + 1) * (H + R))` | `O(M_S * H)` |
| Format and flush output | `O(H)` | `O(1)` |
| Total | `O(M_S * F_S * (H + R))` | `O(H^2 + M_S * H)` |

At the worst case (`H = 50`, `R = 1225`, `M_S = F_S = 50`), the inner loop executes at most about `6.4 * 10^6` iterations with two static `51 * 50` probability layers (about `40 KiB`), fitting comfortably inside CPU cache and finishing well within the `2 s` limit.
