# NWERC11J — Train delays (SPOJ)

https://www.spoj.com/problems/NWERC11J/

## Problem

Judges want to travel from an origin city to a destination city as fast as possible.
Each train repeats every hour at minute `m`, takes `t` minutes, and faces a delay with probability `p%`.
A delayed train arrives uniformly between 1 and `d` minutes late.

Switching trains takes zero time, and travelers learn each delay only after boarding.
The judges choose their initial departure minute and adapt after every arrival.
Print the minimum expected total duration to within `1e-6` relative or absolute error, or `IMPOSSIBLE`.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | 1 to 100 |
| Connections `n` | 1 to 1000 per case |
| City name length | 1 to 20 ASCII letters |
| Departure minute `m` | 0 to 59 |
| Standard time `t` | 1 to 300 minutes |
| Delay probability `p` | 0 to 100 percent |
| Max delay `d` | 1 to 120 minutes |
| Time limit | 2161 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
Hamburg Bremen
3
Hamburg Bremen 15 68 10 5
Hamburg Bremen 46 55 50 60
Bremen Frankfurt 14 226 10 120
Amsterdam Rotterdam
1
Amsterdam Utrecht 10 22 5 10
BremenVegesack Utrecht
9
BremenVegesack BremenHbf 15 10 0 1
BremenVegesack BremenHbf 45 10 0 1
BremenVegesack Leer 23 140 10 15
BremenHbf Osnabruck 44 51 60 70
Osnabruck Amersfoort 55 147 38 40
Amersfoort Utrecht 24 15 30 15
Amersfoort Utrecht 54 15 10 35
Leer Groningen 45 140 5 10
Groningen Amersfoort 46 96 10 20
```

Sample output:

```
68.3
IMPOSSIBLE
305.0532857
```

## Idea

The timetable repeats every 60 minutes, so a traveler state is a city and a minute modulo 60.
Each action is either waiting one minute or boarding one train departing at the current minute.
Every action takes positive expected time, so delays can create cycles where looping beats waiting.

Standard Dijkstra fails on cycles because a delayed arrival can cost more than the start state.
Instead, reverse Dijkstra computes a finite upper bound per city and removes unreachable cities.
Tarjan's algorithm splits the remaining graph into strongly connected components, solved from the destination outward.

## Why It Works

1. Any train repeats every hour, so a city reaches the destination with probability 1 if any directed path exists.
   Removing cities unreachable from the destination keeps every remaining expected time finite.
2. Assigning every train weight `59 + baseCost` in reverse Dijkstra gives a valid upper bound `upperBound[u]`.
   Starting from minute `m`, waiting at most 59 minutes catches the chosen train and enters the next city within `upperBound[v]`.
3. The Bellman update operator is monotone, so value iteration starting from `upperBound` decreases toward the unique optimal values.
4. For any train `(u, v, m, t, p, d)`, the expected delay contribution splits into `baseCost` plus averaged destination values.
   Its base cost is `t + (p / 100) * (d + 1) / 2`.
5. Each city only changes slope at its distinct outgoing departure minutes.
   Cities with at most 6 departure minutes evaluate delay ranges by walking segments with arithmetic series sums.
   Cities with more than 6 departure minutes build a 120-element doubled prefix sum for constant-time range queries.
6. Every city inside a strongly connected component of size 1 depends only on solved components, so one pass finishes it.
   Larger components run a FIFO queue over member cities until every change is at most `1e-12 * (1 + oldVal)`.
7. If an optimal cycle loops back to city `v` instead of waiting at most 59 minutes, the loop cannot add over 59 minutes.
   That limits contraction ratios inside tight optimal cycles, so queue-based value iteration converges quickly.

This table defines each key term in the solver.

| Term | Meaning |
| --- | --- |
| `upperBound[u]` | Finite upper bound from reverse Dijkstra with weight `59 + baseCost` |
| `baseCost` | Expected duration `t + (p / 100) * (d + 1) / 2` for one train |
| `depMins[u]` | Sorted distinct departure minutes leaving city `u` |
| `depVals[u]` | Best expected remaining time at each departure minute of city `u` |
| `cycleTotal` | Sum of expected remaining times over all 60 minutes of a city |
| `denseTables` | Minute DP and doubled prefix sums for cities with over 6 departures |
| `tolFactor` | Relative stop tolerance `1e-12` for cyclic SCC relaxation |

On sample case 1, Hamburg has two trains to Bremen.
The first gives `68 + 0.10 * (5 + 1) / 2 = 68.3` minutes.
The second gives `55 + 0.50 * (60 + 1) / 2 = 70.25` minutes, so `68.3` wins.

On sample case 2, Rotterdam has no incoming path from Amsterdam, so reverse Dijkstra leaves it at infinity.
The solver prints `IMPOSSIBLE`.

On sample case 3, the optimal plan routes through BremenHbf, Osnabruck, and Amersfoort.
Choosing the departure minute that minimizes the combined downstream expectation yields `305.053285714`.

## Code

Derived minute tables and constant-time range evaluation for both sparse and dense cities:

```nim
proc rebuildCityDerived(cityState: var CityState; denseTables: var seq[DenseTable]) =
  let depCount = cityState.depCount
  if depCount > denseDepThreshold:
    let dIdx = int(cityState.denseIdx)
    var bestAtMin: array[minutePeriod, float64]
    for m in 0 ..< minutePeriod:
      bestAtMin[m] = infCost
    for idx in 0 ..< depCount:
      bestAtMin[int(cityState.depMins[idx])] = cityState.depVals[idx]
    for m in 0 ..< minutePeriod:
      denseTables[dIdx].minuteDp[m] = bestAtMin[m]
    for passIndex in 0 .. 1:
      for m in countdown(minutePeriod - 1, 0):
        let nextMin = if m + 1 < minutePeriod: m + 1 else: 0
        let waitCand = denseTables[dIdx].minuteDp[nextMin] + 1.0
        if waitCand < denseTables[dIdx].minuteDp[m]:
          denseTables[dIdx].minuteDp[m] = waitCand
    var running = 0.0
    denseTables[dIdx].prefixSum[0] = 0.0
    for idx in 0 ..< (minutePeriod * 2):
      let m = if idx < minutePeriod: idx else: idx - minutePeriod
      running += denseTables[dIdx].minuteDp[m]
      denseTables[dIdx].prefixSum[idx + 1] = running
    cityState.cycleTotal = denseTables[dIdx].prefixSum[minutePeriod]
  else:
    var cycleTotal = 0.0
    for idx in 0 ..< depCount:
      let prevIdx = if idx == 0: depCount - 1 else: idx - 1
      let gap = if depCount == 1: minutePeriod else: (int(cityState.depMins[idx]) - int(cityState.depMins[prevIdx]) + minutePeriod) mod minutePeriod
      let distSum = (gap * (gap - 1)) div 2
      cycleTotal += float64(gap) * cityState.depVals[idx] + float64(distSum)
    cityState.cycleTotal = cycleTotal

proc evalCityPoint(cityState: CityState; denseTables: seq[DenseTable]; minutePos: int): float64 {.inline.} =
  if cityState.depCount > denseDepThreshold:
    return denseTables[int(cityState.denseIdx)].minuteDp[minutePos]
  let depCount = cityState.depCount
  var slot = 0
  while slot < depCount and int(cityState.depMins[slot]) < minutePos:
    inc slot
  if slot == depCount:
    slot = 0
  let waitGap = (int(cityState.depMins[slot]) - minutePos + minutePeriod) mod minutePeriod
  result = cityState.depVals[slot] + float64(waitGap)

proc evalCityRange(cityState: CityState; denseTables: seq[DenseTable]; startPos: int; length: int): float64 {.inline.} =
  var total = 0.0
  var remLen = length
  if remLen >= minutePeriod:
    let fullCycles = remLen div minutePeriod
    total += float64(fullCycles) * cityState.cycleTotal
    remLen = remLen - fullCycles * minutePeriod
  if remLen == 0:
    return total
  if cityState.depCount > denseDepThreshold:
    let dIdx = int(cityState.denseIdx)
    return total + (denseTables[dIdx].prefixSum[startPos + remLen] - denseTables[dIdx].prefixSum[startPos])
  let depCount = cityState.depCount
  var slot = 0
  while slot < depCount and int(cityState.depMins[slot]) < startPos:
    inc slot
  if slot == depCount:
    slot = 0
  var curPos = startPos
  while remLen > 0:
    let dist = (int(cityState.depMins[slot]) - curPos + minutePeriod) mod minutePeriod
    let take = if remLen < dist + 1: remLen else: dist + 1
    let distSum = take * dist - ((take * (take - 1)) shr 1)
    total += float64(take) * cityState.depVals[slot] + float64(distSum)
    curPos += take
    if curPos >= minutePeriod:
      curPos -= minutePeriod
    remLen -= take
    if take == dist + 1:
      inc slot
      if slot == depCount:
        slot = 0
  result = total
```

Expected edge cost evaluation using the sparse and dense helpers:

```nim
proc evalEdgeCost(edge: TrainEdge; destCity: int32; states: seq[CityState]; denseTables: seq[DenseTable]): float64 {.inline.} =
  if edge.toCity == destCity:
    return edge.baseCost
  let targetState = states[int(edge.toCity)]
  var expected = edge.baseCost
  let arrMin = int(edge.arrMin)
  if edge.probCode < 100'i32:
    expected += edge.probOnTime * evalCityPoint(targetState, denseTables, arrMin)
  if edge.probCode > 0'i32:
    let delayStart = if arrMin + 1 >= minutePeriod: 0 else: arrMin + 1
    let delayLen = int(edge.delayLen)
    if delayLen == 1:
      expected += edge.probPerDelay * evalCityPoint(targetState, denseTables, delayStart)
    else:
      expected += edge.probPerDelay * evalCityRange(targetState, denseTables, delayStart, delayLen)
  result = expected
```

Queue-based Gauss-Seidel relaxation inside each cyclic strongly connected component:

```nim
    while qHead != qTail:
      let u = ringQueue[qHead]
      inc qHead
      if qHead == qCap:
        qHead = 0
      let cityIdx = int(u)
      inQueue[cityIdx] = false
      let depCount = states[cityIdx].depCount
      for slot in 0 ..< depCount:
        nextVals[slot] = states[cityIdx].depVals[slot]
      let lo = int(outStart[cityIdx])
      let hi = int(outStart[cityIdx + 1])
      for ptrIdx in lo ..< hi:
        let e = filtered[int(outEdges[ptrIdx])]
        let cand = evalEdgeCost(e, destCity, states, denseTables)
        let slot = int(e.depSlot)
        if cand < nextVals[slot]:
          nextVals[slot] = cand
      for passIndex in 0 .. 1:
        for slot in countdown(depCount - 1, 0):
          let nxt = if slot + 1 < depCount: slot + 1 else: 0
          let gap = if depCount == 1: minutePeriod else: (int(states[cityIdx].depMins[nxt]) - int(states[cityIdx].depMins[slot]) + minutePeriod) mod minutePeriod
          let cand = nextVals[nxt] + float64(gap)
          if cand < nextVals[slot]:
            nextVals[slot] = cand
      var changed = false
      var improved = false
      for slot in 0 ..< depCount:
        let oldVal = states[cityIdx].depVals[slot]
        let newVal = nextVals[slot]
        if newVal < oldVal:
          changed = true
          if oldVal - newVal > tolFactor * (1.0 + oldVal):
            improved = true
          states[cityIdx].depVals[slot] = newVal
      if changed:
        rebuildCityDerived(states[cityIdx], denseTables)
      if improved:
        let inLo = int(inStart[cityIdx])
        let inHi = int(inStart[cityIdx + 1])
        for ptrIdx in inLo ..< inHi:
          let pred = filtered[int(inEdges[ptrIdx])].fromCity
          let predIdx = int(pred)
          if sccId[predIdx] == groupId and not inQueue[predIdx]:
            inQueue[predIdx] = true
            ringQueue[qTail] = pred
            inc qTail
            if qTail == qCap:
              qTail = 0
```

## Complexity

Let `V <= 2n + 2` be the city count and `n <= 1000` be the train count per test case.
Parsing and open-addressing name lookup take `O(L)` total time, where `L` is the input length.
Reverse Dijkstra runs in `O((V + n) log V)` time, and iterative Tarjan runs in `O(V + n)` time.

Each edge evaluation runs in `O(1)` time for both sparse (`<= 6` departures) and dense cities.
Updating all dense city prefix sums takes at most `O(60 * (n / 7)) = O(n)` work per sweep.
So one full relaxation pass takes `O(n)` time, and acyclic components settle in one pass.

Memory usage is `O(V + n + 60 * D)`, where `D <= n / 7` is the number of dense cities.
That stays well under 1 MB per case.
On the 5.7 MB max-input suite (`T = 100, n = 1000`), Nim 0.19.4 finishes in about 42 ms against a 2161 ms limit.
