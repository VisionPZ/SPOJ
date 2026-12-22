# DISNEY — Disney Fastpass (SPOJ)

https://www.spoj.com/problems/DISNEY/

## Problem

You start and end at location `1` in a connected park of undirected roads and must visit `K` attractions in minimum total time. Each attraction `i` sits at `Pi` with wait `Ti`. A FastPass picked up at any listed station `Fi,j` cuts that wait to `FTi`.

Input starts with `T`, the number of test cases. Each case gives `N`, `M`, and `K`, then `M` roads `A B D`, then `K` attraction lines `Pi Ti FTi Ni Fi,1 ... Fi,Ni`. Multiple attractions can share a location, and grabbing a FastPass takes zero time.

Output one line per case in the form `Case #X: Y`, where `X` starts at `1` and `Y` is the minimum total time.

The table lists every statement bound and judge limit.

| Item | Bound |
| --- | --- |
| Test cases `T` | `1 <= T <= 25` |
| Locations `N` | `1 <= N <= 50` |
| Roads `M` | `0 <= M <= N(N-1)/2` |
| Attractions `K` | `0 <= K <= 8` |
| Road time `D` | `0 <= D <= 10^4` |
| Wait times `FTi, Ti` | `0 <= FTi <= Ti <= 10^4` |
| Time limit | `4.349 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

These tight bounds let `3^K` states fit easily inside cache and time limits.

Sample input:

```text
2
4 5 2
1 2 8
2 3 4
3 4 19
4 1 6
2 4 7
2 25 18 1 3
4 12 6 1 3
4 6 2
1 2 5
1 4 4
3 1 1
3 2 1
3 4 1
2 4 10
2 8 3 1 4
4 8 3 1 2
```

Sample output:

```text
Case #1: 53
Case #2: 14
```

## Idea

Think of each attraction like a stamp card with three boxes: untouched (`0`), ticket held (`1`), and ridden (`2`). Compute all-pairs shortest paths first and drop pure transit nodes, then run base-3 subset DP over `3^K` states in plain integer order. A naive search tries every visit order and blows up on revisits like Sample 2.

Shortest paths cost `O(N^3)` per case. The DP costs `O(3^K * N^2)` worst case in a flat `6561 * 50` table. Takeaway: base-3 digits fold visited and held tickets into one monotone state index.

## Why It Works

1. Picking up a FastPass costs zero time and `FTi <= Ti`, so holding extra tickets never hurts.
2. Once attraction `i` is ridden, its ticket no longer matters, reducing `4^K` pairs of bitmasks to `3^K` ternary states.
3. Every useful action moves at least one attraction digit upward (`0 -> 1`, `0 -> 2`, or `1 -> 2`), so looping `state` from `startState` to `3^K - 1` is already a valid topological order even with zero-weight roads.
4. Any node that is neither gate `1`, an attraction site, nor a FastPass station only serves as a transit stop covered by Floyd-Warshall distances.
5. Every FastPass gained at a target node turns `0` digits into `1` digits, so adding `baseThreeFromBit[gainMask]` computes the next state in `O(1)` time.
6. A fast greedy tour initializes `bestAnswer`, letting the DP skip any state whose `curCost + dist[node][0]` already reaches `bestAnswer`.

The table defines every term used in the DP transitions.

| Term | Meaning |
| --- | --- |
| `doneMask` | Bitmask of attractions with base-3 digit `2` |
| `heldMask` | Bitmask of attractions with base-3 digit `1` |
| `availMask` | Bitmask of attractions with base-3 digit `0` |
| `passMask[node]` | Bitmask of FastPasses available at `node` |
| `gainMask` | New tickets in `passMask[target] and availMask` |
| `baseThreeFromBit[mask]` | Sum of `3^i` for each set bit `i` in `mask` |

Each state transition uses only bitmasks and one table lookup.

On Sample 2, all shortest distances between locations `1`, `2`, and `4` are `2` via hub `3`. Attraction `0` sits at `2` (wait `8` or `3`, FastPass at `4`), and attraction `1` sits at `4` (wait `8` or `3`, FastPass at `2`).

The table traces the optimal path through Sample 2.

| Step | Move | State digits `(attr0, attr1)` | Time added | Total |
| --- | --- | --- | --- | --- |
| 0 | Start at gate `1` | `(0, 0)` | `0` | `0` |
| 1 | Walk `1 -> 4`, grab pass `0` | `(1, 0)` | `2` | `2` |
| 2 | Walk `4 -> 2`, grab pass `1`, ride `0` | `(2, 1)` | `2 + 3` | `7` |
| 3 | Walk `2 -> 4`, ride `1` | `(2, 2)` | `2 + 3` | `12` |
| 4 | Walk `4 -> 1` | `(2, 2)` | `2` | `14` |

Passing through `4` twice saves `8` minutes in waits for `2` extra minutes of walking. The direct route `1 -> 2 -> 4 -> 1` costs `22`.

## Code

Fast input scanner and block output setup.

```nim
proc nextInt(text: string, scanPos: var int): int =
  let totalLen = text.len
  while scanPos < totalLen and (text[scanPos] < '0' or text[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < totalLen:
    let digitCode = int(text[scanPos]) - firstDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    parsedValue = parsedValue * 10 + digitCode
    inc scanPos
  result = parsedValue
```

`nextInt` skips separators, blank lines, tabs, and carriage returns in one pass over `inputData`. All inputs are non-negative integers, so it avoids sign branching and allocates nothing per token. Cost is `O(input bytes)`.

Base-3 lookup tables hoisted outside the test-case loop.

```nim
var powThree: array[maxAttractions + 1, int]
powThree[0] = 1
for idx in 1 .. maxAttractions:
  powThree[idx] = powThree[idx - 1] * 3

var baseThreeFromBit: array[maxMaskCount, int]
for mask in 1 ..< maxMaskCount:
  var encoded = 0
  for idx in 0 ..< maxAttractions:
    if (mask and (1 shl idx)) != 0:
      encoded += powThree[idx]
  baseThreeFromBit[mask] = encoded
```

`powThree` holds `3^idx` for `idx` in `0..8`, and `baseThreeFromBit` converts any subset of `0` digits into its state increment. Precomputing both avoids repeated inner loops during DP transitions. Cost is `O(K * 2^K)` once per run.

Shortest paths and node compression.

```nim
    for mid in 0 ..< locationCount:
      let midRow = mid * maxLocations
      for row in 0 ..< locationCount:
        let viaMid = rawDist[row * maxLocations + mid]
        if viaMid < infTime:
          let rowBase = row * maxLocations
          for col in 0 ..< locationCount:
            let candidate = viaMid + rawDist[midRow + col]
            if candidate < rawDist[rowBase + col]:
              rawDist[rowBase + col] = candidate

    var nodeCount = 0
    for nodeIdx in 0 ..< locationCount:
      if nodeIdx == 0 or hasAttr[nodeIdx] or rawPassMask[nodeIdx] != 0:
        nodeMap[nodeIdx] = nodeCount
        keptOrig[nodeCount] = nodeIdx
        passMask[nodeCount] = rawPassMask[nodeIdx]
        inc nodeCount
      else:
        nodeMap[nodeIdx] = -1
```

Floyd-Warshall runs for `locationCount <= 50` and guards against adding `infTime` to `rawDist`. Compression keeps gate `1`, attraction sites, and FastPass stations inside `0..nodeCount-1` and drops pure transit nodes. Cost is `O(N^3)`.

Greedy upper bound before the DP loop.

```nim
    var greedyTime: int32 = 0
    var greedyNode = 0
    var greedyDone = 0
    var greedyHeld = passMask[0]
    for step in 0 ..< attractionCount:
      var pickIdx = -1
      var pickCost = infTime
      let nodeRow = greedyNode * nodeCount
      for attrIdx in 0 ..< attractionCount:
        let attrBit = 1 shl attrIdx
        if (greedyDone and attrBit) == 0:
          let site = attrNode[attrIdx]
          let hasPass = ((greedyHeld or passMask[site]) and attrBit) != 0
          let rideWait = if hasPass: attrFastWait[attrIdx] else: attrSlowWait[attrIdx]
          let moveCost = distTable[nodeRow + site] + rideWait
          if moveCost < pickCost:
            pickCost = moveCost
            pickIdx = attrIdx
      let nextSite = attrNode[pickIdx]
      greedyTime += pickCost
      greedyNode = nextSite
      greedyDone = greedyDone or (1 shl pickIdx)
      greedyHeld = (greedyHeld or passMask[nextSite]) and (not greedyDone)
    greedyTime += distTable[greedyNode * nodeCount]
    bestAnswer = greedyTime
```

The greedy pass builds one valid round trip so `bestAnswer` holds a true upper bound. Because all road lengths and wait times are non-negative, any partial state with `curCost + distTable[node][0] >= bestAnswer` cannot beat it. Cost is `O(K^2)`.

Main base-3 DP loop handling FastPass pickups and attraction rides.

```nim
    let finalState = stateCount - 1
    for state in startState ..< finalState:
      let rowBase = state * nodeCount
      var fromCount = 0
      for nodeIdx in 0 ..< nodeCount:
        let curCost = dpTable[rowBase + nodeIdx]
        if curCost < infTime and curCost + distTable[nodeIdx * nodeCount] < bestAnswer:
          fromNodes[fromCount] = nodeIdx
          fromCosts[fromCount] = curCost
          inc fromCount
      if fromCount == 0:
        continue

      let doneMask = doneMaskTable[state]
      let heldMask = heldMaskTable[state]
      let availMask = fullMask xor (doneMask or heldMask)

      if availMask != 0:
        for pickPos in 0 ..< pickupCount:
          let targetNode = pickupNodes[pickPos]
          let gainMask = passMask[targetNode] and availMask
          if gainMask != 0:
            let targetRow = targetNode * nodeCount
            let nextCell = (state + baseThreeFromBit[gainMask]) * nodeCount + targetNode
            var bestTarget = dpTable[nextCell]
            for fromIdx in 0 ..< fromCount:
              let candidate = fromCosts[fromIdx] + distTable[targetRow + fromNodes[fromIdx]]
              if candidate < bestTarget:
                bestTarget = candidate
            dpTable[nextCell] = bestTarget

      let remainingAttr = fullMask xor doneMask
      for attrIdx in 0 ..< attractionCount:
        let attrBit = 1 shl attrIdx
        if (remainingAttr and attrBit) != 0:
          let site = attrNode[attrIdx]
          let hasPass = ((heldMask or passMask[site]) and attrBit) != 0
          let rideWait = if hasPass: attrFastWait[attrIdx] else: attrSlowWait[attrIdx]
          let gainMask = passMask[site] and (availMask and (not attrBit))
          let stepDelta = (if (heldMask and attrBit) != 0: powThree[attrIdx] else: 2 * powThree[attrIdx]) + baseThreeFromBit[gainMask]
          let nextCell = (state + stepDelta) * nodeCount + site
          let siteRow = site * nodeCount
          var minArrive = infTime
          for fromIdx in 0 ..< fromCount:
            let candidate = fromCosts[fromIdx] + distTable[siteRow + fromNodes[fromIdx]]
            if candidate < minArrive:
              minArrive = candidate
          let nextCost = minArrive + rideWait
          if nextCost < dpTable[nextCell]:
            dpTable[nextCell] = nextCost
```

`fromNodes` and `fromCosts` pack reachable nodes so unreachable and pruned rows are skipped. Because `availMask` tracks only `0` digits, adding `baseThreeFromBit[gainMask]` never touches `1` or `2` digits. Riding `attrIdx` at `site` grabs `passMask[site]` first, and the block costs `O(3^K * N * (N + K))`.

Buffered output flush per case.

```nim
  outputBuffer.add "Case #"
  outputBuffer.add $caseNumber
  outputBuffer.add ": "
  outputBuffer.add $bestAnswer
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Outputs accumulate inside `outputBuffer` and flush in `256 KiB` blocks, with one final flush after the loop. Cost is `O(output bytes)`.

## Complexity

The table summarizes time and space across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Precompute base-3 tables | `O(K * 3^K)` | `O(3^K)` |
| Input scan and graph build | `O(T * (M + K * N))` | `O(N^2)` |
| All-pairs shortest paths | `O(T * N^3)` | `O(N^2)` |
| Base-3 subset DP | `O(T * 3^K * N * (N + K))` | `O(3^K * N)` |
| Total | `O(T * (N^3 + 3^K * N^2))` | `O(3^K * N + N^2)` |

Because `N <= 50` and `K <= 8`, the DP table holds at most `328050` `int32` values (`1.3 MB`). A naive search over attraction orders and FastPass revisits explores exponentially more paths than this `3^K` state space. Takeaway: one shared flat DP table keeps memory small and avoids per-case allocation.
