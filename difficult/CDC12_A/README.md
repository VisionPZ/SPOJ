# CDC12_A — Another Traffic Problem (SPOJ)

Problem URL: https://www.spoj.com/problems/CDC12_A/

## Problem

A directed road network links `N` cities from `ronnys_work` to `ronnys_house`. Each city holds `Ii` intersections and `Ai` two-way avenues with integer capacities. Roads enter a city at intersection `1` and leave from intersection `Ii`. Authorities keep every avenue needed to maximize traffic flowing through each city from intersection `1` to intersection `Ii`. Compute the maximum number of vehicles that can travel from `ronnys_work` to `ronnys_house` at once.

Input starts with `T`, the number of scenarios. Each scenario gives `N` and `M`, followed by `N` city blocks (`Name`, `Ii`, `Ai`, then `Ai` lines of `X Y Cap`), followed by `M` directed roads (`S D C`). For scenario `i`, print `Scenario #i: answer` on its own line.

This table lists the stated limits and judge constraints.

| Parameter | Limit |
| :--- | :--- |
| Scenarios (`T`) | `1 <= T <= 10` |
| Cities (`N`) | `1 <= N <= 100` |
| Intersections per city (`Ii`) | `1 <= Ii <= 30` |
| City name length | `1 <= |S|, |D|, |Name| <= 20` |
| Road and avenue capacity | `1 <= C, Cap <= 10,000` |
| Time / Memory / Source | `1s` / `1536MB` / `50000B` |

All constraints keep each city graph small and capacities bounded by `10,000`.

Sample input:

```text
2
2 4
caracas 4 4
1 2 2
1 3 2
2 3 2
2 4 1
valencia 4 5
1 2 2
1 3 3
1 4 5
2 4 1
3 4 1
ronnys_work caracas 4
ronnys_work valencia 5
caracas ronnys_house 2
valencia ronnys_house 3
4 7
caracas 4 4
1 2 2
1 3 2
2 3 2
2 4 1
valencia 4 4
1 2 2
1 3 3
1 4 5
3 4 1
maracay 3 2
1 2 2
2 3 2
maracaibo 5 6
1 3 5
1 4 2
2 3 4
2 4 4
2 5 3
4 5 4
ronnys_work caracas 4
ronnys_work maracaibo 5
ronnys_work maracay 3
caracas valencia 2
maracay valencia 3
valencia ronnys_house 4
maracaibo ronnys_house 3
```

Sample output:

```text
Scenario #1: 4
Scenario #2: 6
```

## Idea

Treat each city like a pipe whose capacity equals the maximum flow from intersection `1` to intersection `Ii` inside that city. Compute each city's internal capacity first with Dinic maximum flow on its small undirected intersection graph. Then split every city into an entry node and an exit node linked by that capacity, and run Dinic maximum flow from `ronnys_work` to `ronnys_house`.

Solving each city separately reduces a full multi-level network into a graph of at most `2 * N + 2` nodes without losing any capacity. Keeping a single bottleneck path per city undercounts parallel avenues, while expanding every intersection globally inflates the outer flow graph. Per-city reduction stays both exact and fast.

## Why It Works

1. Every incoming road into city `c` reaches intersection `1`, and every outgoing road leaves intersection `Ii`. By the max-flow min-cut theorem, city `c` acts as one directed edge of capacity equal to its `1`-to-`Ii` maximum flow.
2. Parallel undirected avenues between the same pair of intersections carry independent flow, so adding `cap64` to both `aveCap[x][y]` and `aveCap[y][x]` is exact. Self-loops never help flow and can be ignored.
3. If a city has `Ii = 1`, its entry and exit are the same intersection, so it imposes no internal limit. Setting its split edge to `totalRoadCap` ensures it never restricts traffic.
4. Parallel roads between the same two cities sum into `edgeCap`, keeping at most `2 * N + 2` nodes in the outer graph regardless of `M`.
5. Splitting city `c` into `inNode` and `outNode` enforces that the sum of all routes passing through `c` stays within `cityCap[c]`.
6. Dinic builds breadth-first level graphs and saturates them with depth-first blocking flows using residual reverse edges, so flow always reroutes away from suboptimal choices.

These formulas map each city and road into the flow network.

| Term | Meaning |
| :--- | :--- |
| `cityCap[c]` | Maximum undirected flow from `1` to `Ii` inside city `c` |
| `cityInNode(c)` | Entry node `(c - 1) * 2` for city `c >= 2` |
| `cityOutNode(c)` | Exit node `(c - 1) * 2 + 1` for city `c >= 2` |
| `splitCap` | `totalRoadCap` if `Ii <= 1`, else `cityCap[c]` |
| `edgeCap[u][v]` | Summed residual capacity on directed pair `(u, v)` |

Every city reduces to one edge and every road sums directly into `edgeCap`.

Trace Sample #2 step by step:

- `caracas` (`4` intersections): max flow `1 -> 4` is `1` (single edge `2 -> 4` cuts `4` off).
- `valencia` (`4` intersections): max flow `1 -> 4` is `6` (`1 -> 4` carries `5` and `1 -> 3 -> 4` carries `1`).
- `maracay` (`3` intersections): max flow `1 -> 3` is `2` (`1 -> 2 -> 3` carries `2`).
- `maracaibo` (`5` intersections): max flow `1 -> 5` is `5` (`1 -> 3 -> 2 -> 5` carries `3` and `1 -> 4 -> 5` carries `2`).
- Branch `ronnys_work -> maracaibo -> ronnys_house` carries `min(5, 5, 3) = 3`.
- Branches through `caracas` and `maracay` push `1` and `2` into `valencia`, totaling `3`.
- `valencia` (`6`) forwards `min(3, 6, 4) = 3` to `ronnys_house`.
- Total maximum flow equals `3 + 3 = 6`.

## Code

City names are mapped to integer IDs with a fixed open-addressing FNV-1a hash table over a flat character pool, avoiding heap allocations per lookup.

```nim
proc lookupCityId(tokenLen: int): int =
  let keyHash = computeTokenHash(tokenLen)
  var slot = int(keyHash and uint64(HashMask))
  while hashUsed[slot]:
    if hashValue[slot] == keyHash:
      let candidateId = hashCityId[slot]
      if tokenEqualsCity(tokenLen, candidateId):
        return candidateId
    slot = (slot + 1) and HashMask
  result = -1
```

The `while hashUsed[slot]` loop probes linearly inside the 1024-slot table and verifies exact byte equality so collisions never produce false matches. With at most `102` stated city names, each lookup stays `O(1)` average and bounded under collisions.

Token scanning accepts printable ASCII characters so stray non-breaking spaces never merge a city name with the following integer.

```nim
proc readNextToken(tokenLen: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ' and ch < '\x7f':
      break

  tokenLen = 0
  while ch > ' ' and ch < '\x7f':
    if tokenLen < MaxTokenLen:
      tokenBuf[tokenLen] = ch
      inc tokenLen
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  result = tokenLen > 0
```

Each city reduces its undirected avenue graph to one maximum-flow capacity using Dinic on a deduplicated adjacency list.

```nim
proc computeCityMaxFlow(interCount: int; aveCount: int): int64 =
  for row in 1 .. interCount:
    aveDeg[row] = 0
    for col in 1 .. interCount:
      aveCap[row][col] = 0'i64
      aveHasNbr[row][col] = false

  var flowBound = 0'i64
  for aveIdx in 0 ..< aveCount:
    var fromInter = 0
    var toInter = 0
    var capVal = 0
    if not readNextInt(fromInter):
      break
    if not readNextInt(toInter):
      break
    if not readNextInt(capVal):
      break
    if fromInter != toInter and capVal > 0:
      let cap64 = int64(capVal)
      flowBound += cap64
      aveCap[fromInter][toInter] += cap64
      aveCap[toInter][fromInter] += cap64
      if not aveHasNbr[fromInter][toInter]:
        aveHasNbr[fromInter][toInter] = true
        aveHasNbr[toInter][fromInter] = true
        aveNbr[fromInter][aveDeg[fromInter]] = int16(toInter)
        inc aveDeg[fromInter]
        aveNbr[toInter][aveDeg[toInter]] = int16(fromInter)
        inc aveDeg[toInter]

  if interCount <= 1 or flowBound == 0'i64:
    return 0'i64

  var totalFlow = 0'i64
  while buildCityLevelGraph(interCount):
    for idx in 1 .. interCount:
      aveArc[idx] = 0
    while true:
      let pushed = pushCityBlockingFlow(1, interCount, flowBound)
      if pushed == 0'i64:
        break
      totalFlow += pushed
  result = totalFlow
```

Parallel avenues merge into both directions of `aveCap`, and self-loops are skipped. The outer Dinic pass uses the same level-graph and current-arc structure over `edgeCap`.

```nim
proc pushBlockingFlow(curNode: int; flowLimit: int64): int64 =
  if curNode == SinkFlowNode or flowLimit == 0'i64:
    return flowLimit
  let deg = neighborCount[curNode]
  let neededLevel = nodeLevel[curNode] + 1
  while curArc[curNode] < deg:
    let adjNode = int(neighbors[curNode][curArc[curNode]])
    let residual = edgeCap[curNode][adjNode]
    if residual > 0'i64 and nodeLevel[adjNode] == neededLevel:
      let nextLimit = (if flowLimit < residual: flowLimit else: residual)
      let pushed = pushBlockingFlow(adjNode, nextLimit)
      if pushed > 0'i64:
        edgeCap[curNode][adjNode] -= pushed
        edgeCap[adjNode][curNode] += pushed
        return pushed
    inc curArc[curNode]
  result = 0'i64
```

Output is written into a `256 KB` buffer with a single final flush after all scenarios complete.

## Complexity

This table breaks down time and space cost per scenario.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan and name hashing | `O(M + sum(Ai))` | `O(N * maxName)` |
| City max-flow reductions | `O(sum(Ii^2 * min(Ai, Ii^2)))` | `O(max(Ii)^2)` |
| Graph reset and construction | `O(N^2 + M)` | `O(N^2)` |
| Outer Dinic (`V = 2N + 2`) | `O(V^2 * E)` worst case | `O(V^2)` |
| Total per scenario | `O(sum(Ai + Ii^2 * Ei) + M + V^2 * E)` | `O(N^2)` |

Static arrays keep memory around `5 MB`, far below the `1536MB` limit. Expanding every city intersection directly into one global flow graph multiplies node count up to `3,000`, whereas per-city reduction keeps the outer graph compact at `202` nodes for `N = 100`.
