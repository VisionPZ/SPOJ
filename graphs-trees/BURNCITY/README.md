# BURNCITY — The Burning City (SPOJ)

https://www.spoj.com/problems/BURNCITY/

## Problem

A square city grid contains buildings, grass, water, and burning squares. A helicopter moves one step or drops dynamite each minute to flood squares and block fire until rain arrives.

The task asks for an action plan per city that saves as many building squares as possible.

Input starts with `t`, the number of cities. Each city gives five integers `n c h sx sy` followed by `n` lines of `n` characters (`b`, `g`, `w`, or `f`). Here `sx` is the column from the west edge, and `sy` is the row from the north edge, both starting at 1.

Output prints `city i Y` followed by `h` action characters (`N`, `S`, `W`, `E`, `+`, or `-`). To skip a city, print `city i N`.

Each `+` floods the helicopter square at the end of that minute and destroys anything on it. Total score equals the count of surviving `b` squares across all cities.

The table lists the statement bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Cities `t` | `t <= 500` |
| Grid side `n` | `1 <= n <= 50` |
| Bombs and minutes `c, h` | `0 <= c <= h <= 5 * n` |
| Start square `sx, sy` | `1 <= sx, sy <= n` |
| Judge time limit | 17 s |
| Judge source cap | 50000 B |

Every city fits inside a fixed 52-by-52 padded grid with at most 250 bombs.

Sample input and output follow verbatim.

```text
5
3 2 9 1 1
bgg
bbg
bbf
4 2 8 3 1
bbbb
bgwg
fwgg
gbbb
4 3 15 2 1
bbbb
bbbb
bbbb
fbbb
4 3 15 2 1
bbbf
bbbb
bbbb
fbbb
4 3 15 2 1
bbbf
bbbb
bbbb
fbbb
```

```text
city 1 Y
S+E---N+-
city 2 Y
W+SSS+--
city 3 Y
ESE+SW+S+------
city 4 Y
+EES+W+--------
city 5 Y
+ES+-E+--------
```

The sample output scores 1, 4, 2, 2, and 0 buildings for the five cities.

## Idea

Think of fire as a tide moving outward in discrete ripples, and the helicopter as a builder placing sandbags before a ripple hits.

Because fire advances once every two minutes, we collapse time into waves `k = floor((m - 1) / 2)`. A bomb dropped at minute `t` blocks fire from wave `floor((t + 1) / 2)` onward. Thus an ordered list of targets fixes optimal arrival times.

A deterministic evaluation budget drives a portfolio of fast strategies per city. It mixes Dinic vertex cuts, straight and diagonal walls, spiral wrapping, wave rings, greedy builders, and local search.

A naive search over six actions across 250 minutes explores `6^250` strings and misses connected firebreaks. Compressing actions to bomb targets and breaking plateaus with fire-delay scores finds strong firebreaks quickly and deterministically.

## Why It Works

1. Wave compression is exact. Fire starts at wave `0` (minute 1) and spreads only at odd minutes `2k + 1`. Rain falls after minute `h`, so the last active wave is `maxWave = floor((h - 1) / 2)`.
2. A bomb dropped at the end of minute `t` blocks both incoming and outgoing fire at every wave `k >= floor((t + 1) / 2)`. Dropping a bomb earlier never weakens containment, so shortest Manhattan travel between targets is optimal for any fixed bomb order.
3. Any building with `baseWave[u] > maxWave` survives without bombs. Any cell with `baseWave[u] >= maxWave` or unreachable in time cannot block fire before rain and leaves the candidate set.
4. A vertex-splitting Dinic cut on cells reachable before they spread finds exact minimum water-to-water walls when cut size stays at or below `c`.
5. Straight row, column, and diagonal walls isolate entire sides of open grids because fire only spreads orthogonally, never diagonally.
6. Local search maximizes exact saved buildings first and total fire delay second. Delaying fire across unbombed buildings rewards partial walls that do not yet seal a region.

The table summarizes each formula used by the solver.

| Quantity | Formula |
| --- | --- |
| Last active wave | `maxWave = (h - 1) div 2` |
| Bomb blocking wave | `bombWave = (arriveTime + 1) div 2` |
| Earliest stop condition | `(startDist + 2) div 2 <= baseWave + 1` |
| Fitness score | `saved * 10^9 + delaySum * 10^3 + grassDelay` |

Each term uses exact 64-bit integers and avoids floating-point rounding.

The table traces the solver output `SSE+N+---` on sample city 1 (`n=3, c=2, h=9, sx=1, sy=1`).

| Minute | Action | Helicopter | Bomb Effect | Burning Cells |
| ---: | :---: | :---: | :--- | :--- |
| 1 | `S` | (1,2) | none | `[(3, 3)]` |
| 2 | `S` | (1,3) | none | `[(3, 3)]` |
| 3 | `E` | (2,3) | none | `[(2, 3), (3, 2), (3, 3)]` |
| 4 | `+` | (2,3) | flood (2,3) | `[(3, 2), (3, 3)]` |
| 5 | `N` | (2,2) | none | `[(2, 2), (3, 1), (3, 2), (3, 3)]` |
| 6 | `+` | (2,2) | flood (2,2) | `[(3, 1), (3, 2), (3, 3)]` |
| 7 | `-` | (2,2) | none | `[(2, 1), (3, 1), (3, 2), (3, 3)]` |
| 8 | `-` | (2,2) | none | `[(2, 1), (3, 1), (3, 2), (3, 3)]` |
| 9 | `-` | (2,2) | none | `[(1, 1), (2, 1), (3, 1), (3, 2), (3, 3)]` |

Bombing `(2,3)` at minute 4 and `(2,2)` at minute 6 stops fire from entering column 1, saving buildings `(1,2)` and `(1,3)`.

## Code

Wave-based evaluation computes exact saved buildings and delay fitness without clearing the full grid.

```nim
  while qHead < qTail:
    let cur = int(queueBuf[qHead])
    inc qHead
    let curWave = int(burnWaveArr[cur])
    if curWave >= horizonWave:
      continue
    let nxtWave = curWave + 1
    if nxtWave >= int(bombWave[cur]):
      continue
    for i in 0 ..< 4:
      let nb = cur + dirOffset[i]
      if terrain[nb] == terrainWater:
        continue
      if visitStamp[nb] == stamp:
        continue
      if nxtWave >= int(bombWave[nb]):
        continue
      visitStamp[nb] = stamp
      burnWaveArr[nb] = int16(nxtWave)
      queueBuf[qTail] = int16(nb)
      inc qTail
```

Each visited cell is stamped with `curVisitStamp` in a flat queue. The guard `nxtWave >= int(bombWave[cur])` stops a bombed cell from spreading on the next wave.

The cut builder restricts unit-capacity vertices to cells Johnny can reach before they spread.

```nim
      let inNode = cellIdx
      let outNode = strideSq + cellIdx
      let earliestWave = (int(startDist[cellIdx]) + 2) div 2
      let vCap = if isReachable[cellIdx] != 0 and earliestWave <= int(baseWave[cellIdx]) + 1: 1 else: flowInf
      dinicAddEdge(inNode, outNode, vCap)
```

Splitting each grid cell into `inNode` and `outNode` models vertex cuts directly. Flow aborts as soon as it exceeds `bombLimit`, keeping failed cuts fast.

The city driver runs the deterministic strategy portfolio and allocates remaining budget to local search.

```nim
  runCutStrategy(1, 0)
  let halfWave = max(1, maxWave div 2)
  if halfWave > 1:
    runCutStrategy(halfWave, 1)
  runCutStrategy(1, 2)
  runWallLineAndDiagonalStrategy()
  runSpiralWrapStrategy()
  runDiamondRingStrategy()
  let savedTotalBudget = evalBudget
  evalBudget = (savedTotalBudget * 55) div 100
  let poolStep = if cityCount >= 250: 10 elif cityCount >= 100: 16 else: 28
  runGreedyStrategy(0, maxWave, poolStep)
  runGreedyStrategy(1, maxWave, poolStep)
  if maxWave >= 3:
    runGreedyStrategy(2, max(2, (maxWave * 2) div 3), poolStep)
  runFrontChaseStrategy(true)
  runFrontChaseStrategy(false)
  evalBudget = savedTotalBudget
  runLocalSearch()
  emitCityOutput(cityIdx)
```

Every city initializes a fixed `xorshift64` seed from its index and size. That keeps output identical across repeated runs on the same input.

## Complexity

The solver uses fixed global arrays sized for `n = 50` and runs zero per-city heap allocations.

The table breaks down time and space across each phase for one city with `N = n^2` cells and evaluation budget `B`.

| Phase | Time | Space |
| --- | --- | --- |
| Grid load and baseline BFS | `O(N)` | `O(N)` |
| Bounded Dinic vertex cuts | `O(c * N)` | `O(N)` |
| Line, diagonal, and spiral walls | `O(N)` | `O(N)` |
| Greedy and local search evaluations | `O(B * N)` | `O(N)` |
| Action path emission | `O(h)` | `O(h)` |
| Total per city | `O((B + c) * N)` | `O(N)` |

Because `B * N` is capped globally across all `t` cities, total runtime scales smoothly with `t`.

A brute-force search over all length-`h` action sequences costs `O(6^h * N)` per city and explodes far beyond feasible limits. Capping deterministic wave evaluations inside fixed arrays keeps both runtime and memory predictable.
