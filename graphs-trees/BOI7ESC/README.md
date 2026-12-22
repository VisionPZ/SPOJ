# BOI7ESC — Escape (SPOJ)

<https://www.spoj.com/problems/BOI7ESC/>

## Problem

Prisoners cross a rectangular canyon from the left edge to the right edge while staying strictly more than 100 meters from every soldier. Each soldier watches a disk of radius 100, so the real question is how many soldiers must be removed to open a gap.

Input: one line `L W N` with the canyon length, width and soldier count. Then `N` lines `Xi Yi` give integer coordinates inside the rectangle. Output: the minimum number of soldiers to eliminate, or 0 when the crossing already exists.

| Item | Bound |
|---|---|
| Canyon length L | 1 to 50,000 |
| Canyon width W | 1 to 50,000 |
| Soldiers N | 1 to 250 |
| Judge limit | 1 s, 1536 MB, 50,000 B source |

The small soldier count is what allows a full flow graph, and the large coordinates only matter for exact distance comparisons.

The sample input:

```
130 340 5
10 50
130 130
70 170
0 180
60 260
```

The sample output:

```
1
```

## Idea

Picture the canyon as a river flowing left to right, with the soldiers' watch disks as round stones. A prisoner can swim past only when the stones never form a chain from the bottom bank to the top bank. One chain of touching disks that spans the river blocks every crossing.

The algorithm turns the disks into a graph. Each soldier is a node split in and out with capacity 1, two soldiers are joined when their centers are at most 200 meters apart, and the bottom and top banks are the source and sink. The answer is the minimum vertex cut, computed as a maximum flow with Dinic's algorithm. Building the graph costs `O(N^2)` edge checks, and the flow is fast at `N <= 250`.

The naive alternative tries every subset of soldiers to remove, which costs `2^N` subsets. The flow finds the smallest set in one pass over the graph.

The takeaway: a geometric gap question becomes a smallest cut question.

## Why It Works

1. A crossing path exists exactly when no connected chain of closed disks joins the bottom bank to the top bank. This is the planar separation fact for a rectangle.
2. Two disks touch when their center distance is at most 200, and a disk touches a bank when its center is at most 100 from it.
3. Eliminating a soldier deletes one vertex, so the smallest elimination set is the minimum vertex cut between the two banks.
4. With capacity 1 on every soldier vertex, max-flow min-cut says the cut equals the largest number of vertex-disjoint bank-to-bank chains.
5. Dinic's algorithm computes that maximum flow exactly.

The main terms:

| Term | Meaning |
|---|---|
| `pairReachSquared` | `(2 * 100)^2 = 40000`, compared with squared center distance |
| `wallReachSquared` | `100^2 = 10000`, compared with squared distance to a bank |
| `infiniteCapacity` | larger than any legal cut, so only soldier vertices limit flow |
| soldier capacity | 1 per soldier, so one eliminated soldier counts once |

The table shows that only the split soldier edges are tight.

A script trace for the sample:

```
L=130 W=340 N=5
  s0 (10,50) bottom (50 <= 100)
  s1 (130,130)
  s2 (70,170)
  s3 (0,180)
  s4 (60,260) top (80 <= 100)
touching pairs (center distance <= 200):
  s0-s1  144.2
  s0-s2  134.2
  s0-s3  130.4
  s1-s2   72.1
  s1-s3  139.3
  s1-s4  147.6
  s2-s3   70.7
  s2-s4   90.6
  s3-s4  100.0
bottom-top chains, fewest soldiers first:
  s0 - s3 - s4
  s0 - s2 - s4
  s0 - s2 - s3 - s4
bottom touches only s0, so at most 1 chain can be vertex-disjoint
max vertex-disjoint chains = 1 => answer = 1
```

The trace shows the chain s0 - s3 - s4 and the matching answer of one.

## Code

**Input scanner.** One bulk read, then a hand digit scanner over the buffer.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - digitBase)
    inc scanPos
  value
```

The scanner skips every non-digit, so spaces, tabs, CRLF and blank lines all parse. It costs one pass over the input bytes.

**Distance test.** Squared distances in 64-bit arithmetic avoid an overflow at the 50,000 coordinate bound.

```nim
proc withinReach(firstX, firstY, secondX, secondY: int): bool =
  let deltaX = int64(firstX) - int64(secondX)
  let deltaY = int64(firstY) - int64(secondY)
  return deltaX * deltaX + deltaY * deltaY <= pairReachSquared
```

A 50,000 difference squares to 2.5 billion, which already exceeds a 32-bit integer, so the cast to `int64` matters.

**Graph construction.** Soldier vertices, bank edges and overlap edges.

```nim
for index in 0..<soldierCount:
  addEdge(2 * index, 2 * index + 1, 1)
  let distanceToBottom = int64(soldierY[index])
  if distanceToBottom * distanceToBottom <= wallReachSquared:
    addEdge(sourceNode, 2 * index, infiniteCapacity)
  let distanceToTop = int64(canyonWidth - soldierY[index])
  if distanceToTop * distanceToTop <= wallReachSquared:
    addEdge(2 * index + 1, sinkNode, infiniteCapacity)

for first in 0..<soldierCount:
  for second in first + 1..<soldierCount:
    if withinReach(soldierX[first], soldierY[first], soldierX[second], soldierY[second]):
      addEdge(2 * first + 1, 2 * second, infiniteCapacity)
      addEdge(2 * second + 1, 2 * first, infiniteCapacity)
```

The split edge `2 * index` to `2 * index + 1` carries the capacity 1. Bank and overlap edges are unlimited, so a cut must cross soldier vertices.

**Blocking flow.** Depth-first search inside one level graph.

```nim
proc sendFlow(current, available: int): int =
  if current == sinkNode:
    return available
  while nextEdge[current] < graph[current].len:
    let edgeId = graph[current][nextEdge[current]]
    let target = edgeTarget[edgeId]
    if edgeCapacity[edgeId] > 0 and level[target] == level[current] + 1:
      let pushed = sendFlow(target, min(available, edgeCapacity[edgeId]))
      if pushed > 0:
        edgeCapacity[edgeId] -= pushed
        edgeCapacity[edgeId xor 1] += pushed
        return pushed
    inc nextEdge[current]
  return 0
```

The `xor 1` trick reaches the paired reverse edge, and `nextEdge` skips saturated edges so each edge is tried once per phase.

**Main loop.** Rebuild levels, then drain the blocking flow.

```nim
var totalFlow = 0
while buildLevels():
  for index in 0..<nodeTotal:
    nextEdge[index] = 0
  while true:
    let pushed = sendFlow(sourceNode, infiniteCapacity)
    if pushed == 0:
      break
    totalFlow += pushed
```

Each phase is one breadth-first search plus one blocking flow, and the loop stops when the sink is unreachable.

**Output.** One number and one newline.

```nim
stdout.write $totalFlow
stdout.write '\n'
```

The answer is a single integer, so no output buffer is needed.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and parse | `O(inputData.len)` | `O(inputData.len)` |
| Build graph | `O(N^2)` | `O(N^2)` |
| Max flow | `O(E * sqrt(V))` on unit vertex capacities | `O(N^2)` |
| Output | `O(1)` | `O(1)` |

The table shows the graph build and the flow dominate.

| Measure | Big O |
|---|---|
| Time | `O(N^2 * sqrt(N))` |
| Space | `O(N^2)` |

A general Dinic bound is `O(V^2 * E)`, and the unit vertex capacities give the tighter figure above. The subset approach costs `O(2^N)`, which is hopeless at `N = 250`.
