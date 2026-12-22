# MAFBOI08 — Mafia (SPOJ)

<https://www.spoj.com/problems/MAFBOI08/>

## Problem

You receive an undirected graph of toll stations with positive monitoring costs and two special stations, the harbour and the warehouse. Find a subset of stations of minimum total cost such that every path from the harbour to the warehouse contains at least one chosen station.

The input gives `n` stations, `m` undirected segments, start station `a`, and target station `b`. Next come `n` positive integer costs, followed by `m` pairs `x y` naming distinct connected stations.

The sample uses `a = 5` and `b = 3`, so the program handles `a > b` and `a == b`. Print the chosen station numbers in strictly increasing order, separated by single spaces.

The bounds from the statement:

| Item | Bound |
|---|---|
| Stations (`n`) | `2 <= n <= 200` |
| Segments (`m`) | `1 <= m <= 20000` |
| Station cost | `1 <= cost <= 10000000` |
| Judge limit | `1000 ms`, `50000 B` source cap |

The small station count lets a max-flow network with 400 nodes run well under the time limit.

The sample case:

```
5 6
5 3
2
4
8
3
10
1 5
1 2
2 4
4 5
2 3
3 4
```

```
1 4
```

## Idea

Think of each toll station as a bridge toll booth with a single narrow gate whose width equals its monitoring cost. Highway segments become wide roads that never clog, so the cheapest way to block traffic equals the maximum flow through the gates.

Splitting each station into an entry node and an exit node converts the minimum vertex cut into a standard minimum `s-t` edge cut. Dinic's algorithm computes the maximum flow from `in(a)` to `out(b)` using breadth-first level graphs and blocking flows with current-arc pointers. Trying all subsets directly checks `2^n` combinations, while Dinic runs in polynomial time on at most 400 nodes and 80400 directed edges.

A final breadth-first search over positive residual edges extracts a minimum-cost blocking set in increasing station order.

## Why It Works

Four facts guarantee correctness.

1. Every station `v` becomes two nodes, `v` (entry) and `v + n` (exit), joined by one directed edge of capacity `cost[v]`.
2. Every undirected highway `(x, y)` adds two directed edges, `out(x) -> in(y)` and `out(y) -> in(x)`, with capacity `10^15`.
3. Total flow cannot reach `10^15` because `200 * 10^7 = 2 * 10^9`, so no highway edge is ever saturated in a minimum cut.
4. After max flow finishes, marking nodes reachable from `in(a)` via positive residual edges isolates exactly those stations where `in(v)` is reachable and `out(v)` is not.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `sourceNode` | Entry node `harbourStation` (`0`-indexed) |
| `sinkNode` | Exit node `warehouseStation + stationCount` |
| `infiniteCapacity` | `10^15`, larger than the sum of all station costs |
| `nodeLevel` | Shortest hop distance from `sourceNode` in the residual graph |
| `nextArc` | First unexplored outgoing edge index for each node |

Every saturated edge crossing from reachable to unreachable nodes must be a station edge, and its total cost equals the max flow.

A script-traced worked example from `gen.py`:

```
Sample graph (n=5, m=6, harbour=5, warehouse=3):
  station costs: [2, 4, 8, 3, 10]
  split nodes: 1..5 are in-nodes, 6..10 are out-nodes
  source = in(5) = 5, sink = out(3) = 8
  augmenting paths in split network:
    in(5)->out(5)->in(1)->out(1)->in(2)->out(2)->in(3)->out(3), flow +2 (saturates 1->6)
    in(5)->out(5)->in(4)->out(4)->in(3)->out(3), flow +3 (saturates 4->9)
  maximum flow = 5
  reachable from in(5) in residual graph: {1, 4, 5, 10}
  stations with in(v) reachable and out(v) unreachable: [1, 4]
  total cost = 5
  output: 1 4
```

The trace matches the sample answer `1 4` with total cost `2 + 3 = 5`.

## Code

**Fast input and output.** Reads all standard input into one string, parses integers by index, and flushes output in `256 KiB` blocks.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

Skipping every non-digit handles tabs, spare spaces, carriage returns, blank lines, and leading zeros safely.

**Split-vertex graph.** Stores forward and reverse residual edges in flat parallel sequences so `edgeIdx xor 1` jumps straight to the partner edge.

```nim
proc addDirectedEdge(fromNode: int, toNode: int, capacity: int64) =
  edgeTo[edgeCount] = toNode
  edgeNext[edgeCount] = headEdge[fromNode]
  edgeCap[edgeCount] = capacity
  headEdge[fromNode] = edgeCount
  edgeCount += 1
  edgeTo[edgeCount] = fromNode
  edgeNext[edgeCount] = headEdge[toNode]
  edgeCap[edgeCount] = 0'i64
  headEdge[toNode] = edgeCount
  edgeCount += 1

for stationIdx in 0..<stationCount:
  addDirectedEdge(stationIdx, stationIdx + stationCount, stationCost[stationIdx])

for segmentIdx in 0..<segmentCount:
  let firstStation = nextInt(inputData, scanPos) - 1
  let secondStation = nextInt(inputData, scanPos) - 1
  addDirectedEdge(firstStation + stationCount, secondStation, infiniteCapacity)
  addDirectedEdge(secondStation + stationCount, firstStation, infiniteCapacity)
```

Using `int64` capacities prevents overflow when `infiniteCapacity` is compared against accumulated sums near `2 * 10^9`.

**Level graph and blocking flow.** Builds shortest residual layers with `buildLevelGraph`, then pushes flow along layered paths using `nextArc` and dead-end pruning.

```nim
proc pushBlockingFlow(currentNode: int, flowLimit: int64): int64 =
  if currentNode == sinkNode:
    return flowLimit
  var edgeIdx = nextArc[currentNode]
  while edgeIdx != -1:
    nextArc[currentNode] = edgeIdx
    let targetNode = edgeTo[edgeIdx]
    if edgeCap[edgeIdx] > 0'i64 and nodeLevel[targetNode] == nodeLevel[currentNode] + 1:
      let branchLimit = if flowLimit < edgeCap[edgeIdx]: flowLimit else: edgeCap[edgeIdx]
      let pushedFlow = pushBlockingFlow(targetNode, branchLimit)
      if pushedFlow > 0'i64:
        edgeCap[edgeIdx] -= pushedFlow
        edgeCap[edgeIdx xor 1] += pushedFlow
        return pushedFlow
    edgeIdx = edgeNext[edgeIdx]
  nextArc[currentNode] = -1
  nodeLevel[currentNode] = -1
  return 0'i64
```

Clearing `nodeLevel[currentNode]` when no flow escapes keeps dead ends out of later searches in the same phase.

**Minimum cut extraction.** Marks every node reachable from `sourceNode` over positive residual edges and prints stations split across the boundary.

```nim
var firstPrinted = true
for stationIdx in 0..<stationCount:
  if reachable[stationIdx] and not reachable[stationIdx + stationCount]:
    if not firstPrinted:
      outputBuffer.add ' '
    firstPrinted = false
    appendOutput($(stationIdx + 1))

outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Iterating `stationIdx` from `0` to `stationCount - 1` guarantees strictly increasing station numbers without a sort step.

## Complexity

The phase breakdown for `n` stations and `m` highway segments (`V = 2n`, `E = 2n + 4m`):

| Phase | Time | Space |
|---|---|---|
| Input read and parse | `O(input bytes)` | `O(input bytes)` |
| Graph construction | `O(n + m)` | `O(n + m)` |
| Dinic max flow | `O(V^2 E)` worst case | `O(V + E)` |
| Cut extraction and output | `O(V + E)` | `O(V)` plus output buffer |

Graph memory stays flat in contiguous arrays with zero per-edge heap allocations.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(n^2 m)` worst case (fast in practice for `n <= 200`) |
| Space | `O(n + m)` |

Brute-force subset search takes `O(2^n (n + m))` time, whereas vertex splitting with Dinic solves the full constraint quickly.
