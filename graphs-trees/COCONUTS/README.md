# COCONUTS — Coconuts (SPOJ)

<https://www.spoj.com/problems/COCONUTS/>

## Problem

Guards vote yes or no, and each guard pays one penalty for voting against a personal belief. Each friendship adds one penalty when its two guards vote differently. Find the smallest total penalty.

Input holds several test cases. A case starts with the guard count and friendship count, then one belief per guard, then one line per friendship. A line with two zeros ends the input. Output holds one minimum penalty per case.

| item | bound |
|---|---|
| guards | 2 to 300 |
| friendships | up to n(n-1)/2 |
| belief value | 0 or 1 |
| judge limit | 0.100 s, 1536 MB |

Friendships never repeat and list two distinct guards.

Sample input:

```
3 3
1 0 0
1 2
1 3
3 2
6 6
1 1 1 0 0 0
1 2
2 3
4 2
3 5
4 5
5 6
0 0
```

Sample output:

```
1
2
```

## Idea

Think of each guard as a light switch wired to a power source and a drain. Flipping a switch across the cut costs a coin, and each friendship is a spring that charges one coin when its ends land on opposite sides. This is a minimum s-t cut, so a maximum-flow routine gives the answer. Dinic's algorithm sends blocking flows in layers and stays fast on these unit capacities. Trying every voting pattern would grow as two to the power of the guard count.

## Why It Works

1. Put a guard on the source side when the vote is yes, and on the sink side when the vote is no.
2. A guard who believes yes has a unit edge from the source, so a no vote cuts it.
3. A guard who believes no has a unit edge to the sink, so a yes vote cuts it.
4. Each friendship gets one unit edge in each direction, so opposite votes cut exactly one of them.
5. The minimum cut cost equals the maximum flow value by the max-flow min-cut theorem.

| term | meaning |
|---|---|
| `addEdge` | adds a forward arc and its zero-capacity reverse arc |
| `buildLevels` | finds the next layered network by breadth-first search |
| `sendFlow` | pushes flow along one admissible layered path |
| `nodeLevel` | distance from the source in the current layer graph |
| `minimumCost` | total flow, equal to the cheapest penalty |

A script check of the first sample case uses three guards with beliefs 1, 0, 0 and friendships (1,2) and (1,3). If all guards vote no, the cut crosses only the source edge of guard one, giving 1. If the first guard votes yes, both friendship edges cross the cut, giving 2. The minimum is 1.

All capacities are integers, so the flow stays integral and the cut cost is an integer. No rounding step enters the computation.

## Code

**Input and buffering.** The bulk reader loads stdin before any graph work starts.

```nim
const flushBlockBytes = 1 shl 17
const maxNodes = 305
const maxArcs = 91000

var inputData = ""
var readChunk = newString(1 shl 17)
while true:
  let got = readBuffer(stdin, addr readChunk[0], readChunk.len)
  if got <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + got)
  copyMem(addr inputData[oldLen], addr readChunk[0], got)

var scanPos = 0

proc nextInt(data: string, pos: var int): int32 {.inline.} =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int32 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int32(ord(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Each integer is parsed from the shared input string.
Results leave through one buffered output path.

**Network storage.** Arcs live in fixed-size static 32-bit arrays, with one symmetric pair per friendship.

```nim
var headArc: array[0 .. maxNodes, int32]
var targetNode: array[0 .. maxArcs, int32]
var nextArc: array[0 .. maxArcs, int32]
var arcCapacity: array[0 .. maxArcs, int32]
var nodeLevel: array[0 .. maxNodes, int32]
var currentArc: array[0 .. maxNodes, int32]
var queueNodes: array[0 .. maxNodes, int32]
var arcCount: int32 = 0
var nodeCount: int32 = 0
var sourceNode: int32 = 0
var sinkNode: int32 = 0

proc addEdge(startNode, endNode, forwardCap, reverseCap: int32) {.inline.} =
  let fwd = arcCount
  targetNode[fwd] = endNode
  arcCapacity[fwd] = forwardCap
  nextArc[fwd] = headArc[startNode]
  headArc[startNode] = fwd
  let rev = fwd + 1
  targetNode[rev] = startNode
  arcCapacity[rev] = reverseCap
  nextArc[rev] = headArc[endNode]
  headArc[endNode] = rev
  arcCount = rev + 1

proc buildLevels(): bool =
  for i in 0 ..< nodeCount:
    nodeLevel[i] = -1
  nodeLevel[sourceNode] = 0
  queueNodes[0] = sourceNode
  var frontIdx: int32 = 0
  var backIdx: int32 = 1
  while frontIdx < backIdx:
    let node = queueNodes[frontIdx]
    frontIdx += 1
    let nextLvl = nodeLevel[node] + 1
    if nodeLevel[sinkNode] != -1 and nextLvl > nodeLevel[sinkNode]:
      break
    var arc = headArc[node]
    while arc != -1:
      let reached = targetNode[arc]
      if arcCapacity[arc] > 0 and nodeLevel[reached] == -1:
        nodeLevel[reached] = nextLvl
        queueNodes[backIdx] = reached
        backIdx += 1
      arc = nextArc[arc]
  return nodeLevel[sinkNode] != -1
```

Undirected friendships use a single pair of unit-capacity arcs instead of four.
Breadth-first search stops expanding once the sink's layer is reached.

**Flow and driver.** Multi-path blocking flows push until the sink becomes unreachable.

```nim
proc sendFlow(node, flowLimit: int32): int32 =
  if node == sinkNode:
    return flowLimit
  var totalPushed: int32 = 0
  var remaining = flowLimit
  var arc = currentArc[node]
  while arc != -1:
    currentArc[node] = arc
    let reached = targetNode[arc]
    if arcCapacity[arc] > 0 and nodeLevel[reached] == nodeLevel[node] + 1:
      let cap = arcCapacity[arc]
      let pushed = sendFlow(reached, if remaining < cap: remaining else: cap)
      if pushed > 0:
        arcCapacity[arc] -= pushed
        arcCapacity[arc xor 1] += pushed
        totalPushed += pushed
        remaining -= pushed
        if remaining == 0:
          return totalPushed
    arc = nextArc[arc]
  currentArc[node] = -1
  if totalPushed == 0:
    nodeLevel[node] = -1
  return totalPushed

proc minimumCost(): int32 =
  var totalFlow: int32 = 0
  while buildLevels():
    for i in 0 ..< nodeCount:
      currentArc[i] = headArc[i]
    while true:
      let pushed = sendFlow(sourceNode, 1000000'i32)
      if pushed == 0:
        break
      totalFlow += pushed
  return totalFlow

while scanPos < inputData.len:
  let guardCount = nextInt(inputData, scanPos)
  let friendCount = nextInt(inputData, scanPos)
  if guardCount == 0 and friendCount == 0:
    break
  nodeCount = guardCount + 2
  sourceNode = 0
  sinkNode = guardCount + 1
  arcCount = 0
  for i in 0 ..< nodeCount:
    headArc[i] = -1
  for i in 1 .. guardCount:
    let belief = nextInt(inputData, scanPos)
    if belief == 1:
      addEdge(sourceNode, i, 1, 0)
    else:
      addEdge(i, sinkNode, 1, 0)
  for i in 0 ..< friendCount:
    let u = nextInt(inputData, scanPos)
    let v = nextInt(inputData, scanPos)
    addEdge(u, v, 1, 1)
  appendOutput($minimumCost())
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The current-arc array skips exhausted arcs, and dead-end nodes are pruned during search.
The driver resets `arcCount` in place with zero heap allocation per case.

## Complexity

| phase | time | space |
|---|---|---|
| graph build | one pass over friendships | two arcs per entry |
| layered search | one breadth-first scan per phase | queue and level array |
| blocking flow | one depth-first scan per pushed path | current-arc array |

| measure | Big O |
|---|---|
| time per case | O(E * sqrt(V)) on this unit-capacity network |
| space | O(V + E) |

Enumerating every voting pattern would need two to the power of 300 checks for the largest cases.

The layered search keeps repeated augmentations local, so the largest cases finish quickly.
