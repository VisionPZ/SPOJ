# PK11I — Paths in a Tree (SPOJ)

<https://www.spoj.com/problems/PK11I/>

## Problem

A tree has one arrow on every edge. Add the fewest special paths so that every node can reach every other node. A special path walks tree edges against their arrows and never repeats a node or an edge inside one path; different special paths can share nodes and edges.

Input starts with the number of test cases. Each case gives the node count, then one directed edge per line as `u v`. Nodes are numbered from 0 to N-1. Output `Case i: answer`, one line per case.

| item | bound |
|---|---|
| test cases | up to 30 |
| nodes per case | 2 to 20000 |
| judge limit | 906 ms, 1536 MB |
| source limit | 50000 B |

Sample input:

```
2
4
0 1
1 2
1 3
5
0 1
1 2
1 3
0 4
```

Sample output:

```
Case 1: 2
Case 2: 3
```

## Idea

Picture a park where every path is a one-way street. A special path is a return route painted against the arrows. Every street needs a return route, and return routes can overlap.

The cheapest set of return routes is not the number of streets with more arrivals than departures. A busy junction can reuse one outgoing street for many return routes, so counting degree surpluses overcounts. The fan example below needs 2 routes while the surplus count says 3.

The right measure is a closed set of nodes. Give each node the weight (arrivals minus departures). A set is closed when every arrow that leaves a member ends inside the set. The answer is the largest total weight of a closed set. A two-state tree DP finds it in one pass: `dpIncluded` joins a node to the set and forces its out-neighbors in, while `dpExcluded` leaves it out and frees them.

The DP costs constant work per node and edge. The degree count also scans every edge, but it assumes each surplus arrival needs a private departure. Shared departures break that assumption. The best closed set is the true route count.

## Why It Works

1. To travel back across an edge, some special path must traverse that edge against its arrow, so every edge must be covered.
2. A special path never repeats a node, so it is a simple directed path in the reversed tree.
3. Take a set A closed under following arrows. A special path that leaves A can never return, because returning would use an arrow from A to outside in reverse, which closure forbids. So one path covers at most one edge that enters A.
4. The edges entering A are therefore a lower bound on the number of paths. The best A gives the strongest bound.
5. The bound is tight. Treat each path as one unit of flow on the reversed edges; every edge needs at least one unit. The fewest paths equals the smallest number of path starts, and min-cut duality turns that optimum into the closed-set maximum.
6. The DP evaluates every closed set once. Joining a node forces each out-neighbor in; leaving it out frees them. The root answer is the better of its two states.

| term | meaning |
|---|---|
| `weight` | arrivals minus departures at a node |
| closed set | every arrow leaving a member ends in the set |
| `dpIncluded` | best subtree weight when the subtree root joins the set |
| `dpExcluded` | best subtree weight when the subtree root stays out |
| `answer` | best total weight over every closed set |

The fan example has edges `2->0`, `3->0`, `0->1`, `1->4`, `1->5`. Its weights are `0:+1`, `1:-1`, `2:-1`, `3:-1`, `4:+1`, `5:+1`. The DP fills the six nodes from the leaves up.

| node | `dpExcluded` | `dpIncluded` |
|---|---|---|
| 2 | 0 | -1 |
| 3 | 0 | -1 |
| 4 | 0 | 1 |
| 5 | 0 | 1 |
| 1 | 2 | 1 |
| 0 | 2 | 2 |

The answer is 2. Two special paths cover all five reversed edges: `4->1->0->2` and `5->1->0->3`. They share the middle edge `1->0`, which is exactly the saving the degree count misses.

## Code

**Input buffer.** The whole stream is read once, and `scanPos` walks it.

```nim
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
```

`nextInt` skips separators and builds each value from its digits.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value
```

`appendOutput` flushes one large block at a time.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

**Adjacency and weights.** Each input edge adds a down entry and an up entry. The weight is arrivals minus departures.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let nodeCount = nextInt(inputData, scanPos)
  let edgeCount = nodeCount - 1
  var weight = newSeq[int](nodeCount)
  var head = newSeq[int](nodeCount)
  for nodeIndex in 0 .. nodeCount - 1:
    head[nodeIndex] = -1
  var edgeTo = newSeq[int](2 * edgeCount)
  var edgeNext = newSeq[int](2 * edgeCount)
  var edgeDown = newSeq[int](2 * edgeCount)
  var edgeCursor = 0
  for edgeIndex in 0 .. edgeCount - 1:
    let fromNode = nextInt(inputData, scanPos)
    let toNode = nextInt(inputData, scanPos)
    weight[fromNode] -= 1
    weight[toNode] += 1
    edgeTo[edgeCursor] = toNode
    edgeDown[edgeCursor] = 1
    edgeNext[edgeCursor] = head[fromNode]
    head[fromNode] = edgeCursor
    edgeCursor += 1
    edgeTo[edgeCursor] = fromNode
    edgeDown[edgeCursor] = 0
    edgeNext[edgeCursor] = head[toNode]
    head[toNode] = edgeCursor
    edgeCursor += 1
```

**Rooted order.** An iterative walk avoids recursion depth. `parentDown` records whether the parent arrow points down to the child.

```nim
  var parent = newSeq[int](nodeCount)
  var parentDown = newSeq[int](nodeCount)
  var order = newSeq[int](nodeCount)
  for nodeIndex in 0 .. nodeCount - 1:
    parent[nodeIndex] = -1
  parent[0] = 0
  order[0] = 0
  var orderCount = 1
  var scanIndex = 0
  while scanIndex < orderCount:
    let node = order[scanIndex]
    scanIndex += 1
    var edgeIndex = head[node]
    while edgeIndex >= 0:
      let other = edgeTo[edgeIndex]
      if parent[other] < 0:
        parent[other] = node
        parentDown[other] = edgeDown[edgeIndex]
        order[orderCount] = other
        orderCount += 1
      edgeIndex = edgeNext[edgeIndex]
```

**Closure DP.** A down arrow forces the child in when the parent is in. An up arrow forces the child out when the parent is out.

```nim
  var dpExcluded = newSeq[int](nodeCount)
  var dpIncluded = newSeq[int](nodeCount)
  for position in countdown(orderCount - 1, 0):
    let node = order[position]
    var excluded = 0
    var included = weight[node]
    var edgeIndex = head[node]
    while edgeIndex >= 0:
      let other = edgeTo[edgeIndex]
      if parent[other] == node:
        if edgeDown[edgeIndex] == 1:
          excluded += max(dpExcluded[other], dpIncluded[other])
          included += dpIncluded[other]
        else:
          excluded += dpExcluded[other]
          included += max(dpExcluded[other], dpIncluded[other])
      edgeIndex = edgeNext[edgeIndex]
    dpExcluded[node] = excluded
    dpIncluded[node] = included
```

**Answer.** The root answer is the better of its two states, and the final write empties the buffer.

```nim
  let answer = max(dpExcluded[0], dpIncluded[0])
  appendOutput("Case " & $caseIndex & ": " & $answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

## Complexity

Each phase touches every node and edge a constant number of times.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | input string |
| adjacency build | one update per edge | four edge arrays |
| rooted order | one visit per node and edge | parent and order arrays |
| closure DP | one visit per node and edge | two DP arrays |

| measure | Big O |
|---|---|
| time | O(N) per case |
| space | O(N) per case |

N is the node count. Searching all sets of special paths is exponential, while the closure DP settles the count in one linear pass.
