# VOCV — Con-Junctions (SPOJ)

<https://www.spoj.com/problems/VOCV/>

## Problem

Given a tree of junctions, choose the fewest junctions so that every street touches a chosen junction. Count the choices of that size.

Input starts with t ≤ 20. Each case gives n and then n − 1 street pairs. Output two integers per case: the least number of lights, then that count modulo 10007.

| Item | Bound |
|---|---|
| Test cases t | at most 20 |
| Junctions n | at most 100 010 |
| Streets | exactly n − 1, forming a tree |
| Judge limit | 5 s, 1536 MB |

Tree size drives the design; the count never uses its unreduced value.

The sample case:

```
2
4
1 2
2 3
3 4
3
1 2
1 3
```

```
2 3
1 1
```

## Idea

A junction either holds a light or depends on every neighbor holding one. Like a foreman checking a family tree bottom-up, the program settles children before parents.

Use tree dynamic programming for minimum vertex cover. Each node stores a pair: size and count modulo `lightingModulus`, for both states. Each edge costs O(1). Enumerating all subsets costs 2^n, which is impossible for large trees.

Two states per node and one postorder pass solve each tree.

## Why It Works

1. A node without a light forces a light on every child.
2. A node with a light lets each child choose its cheaper state; ties add counts.
3. Child choices are independent, so their counts multiply modulo 10007.
4. Postorder guarantees final child states before the parent uses them.

The two state formulas:

| Term | Meaning |
|---|---|
| `absentSize` | sum of `sizeWhenPresent` over children |
| `absentWays` | product of `waysWhenPresent` over children |
| `presentSize` | 1 plus the sum of min child sizes |
| `presentWays` | product of best-child ways, ties added |

Products stay small because each step reduces modulo `lightingModulus`.

A worked example:

```
path 1-2-3-4, rooted at 1
node 4: absent (0, 1 ways)   present (1, 1 way)
node 3: absent (1, 1 way)    present (1, 1 way)
node 2: absent (1, 1 way)    present (2, 2 ways)
node 1: absent (2, 2 ways)   present (2, 1 way)
root states tie at size 2: 2 + 1 = 3 ways

```

The trace explains the sample's first line, 2 lights and 3 ways.

## Code

**Adjacency arrays.** Each street becomes two entries in flat arrays.

```nim
  var firstEdge = repeat(-1, nodeCount + 1)
  var edgeTarget = newSeq[int](2 * (nodeCount - 1))
  var edgeNext = newSeq[int](2 * (nodeCount - 1))
  var edgeCount = 0
  for edgeIndex in 0 ..< (nodeCount - 1):
    let streetFrom = nextInt(inputData, scanPos)
    let streetTo = nextInt(inputData, scanPos)
    edgeTarget[edgeCount] = streetTo
    edgeNext[edgeCount] = firstEdge[streetFrom]
    firstEdge[streetFrom] = edgeCount
    edgeCount += 1
    edgeTarget[edgeCount] = streetFrom
    edgeNext[edgeCount] = firstEdge[streetTo]
    firstEdge[streetTo] = edgeCount
    edgeCount += 1
```

Both arrays hold 2(n − 1) entries. `firstEdge` stores the head of each linked list. No per-node list is allocated.

**Iterative traversal.** A stack visits nodes and records a postorder-friendly sequence.

```nim
  var parentNode = repeat(0, nodeCount + 1)
  var traversalOrder = newSeq[int](nodeCount)
  var nodeStack = newSeq[int](nodeCount)
  var stackTop = 0
  nodeStack[stackTop] = 1
  stackTop += 1
  parentNode[1] = -1
  var orderCount = 0
  while stackTop > 0:
    stackTop -= 1
    let currentNode = nodeStack[stackTop]
    traversalOrder[orderCount] = currentNode
    orderCount += 1
    var edgeIndex = firstEdge[currentNode]
    while edgeIndex != -1:
      let neighborNode = edgeTarget[edgeIndex]
      if neighborNode != parentNode[currentNode]:
        parentNode[neighborNode] = currentNode
        nodeStack[stackTop] = neighborNode
        stackTop += 1
      edgeIndex = edgeNext[edgeIndex]
```

`parentNode` prevents walking back along an edge. The stack holds at most n nodes. Reversing `traversalOrder` gives the DP order.

**Tree DP.** Each node combines its children's two states.

```nim
  var sizeWhenAbsent = repeat(0, nodeCount + 1)
  var sizeWhenPresent = repeat(0, nodeCount + 1)
  var waysWhenAbsent = repeat(1, nodeCount + 1)
  var waysWhenPresent = repeat(1, nodeCount + 1)
  for stepIndex in 0 ..< orderCount:
    let currentNode = traversalOrder[orderCount - 1 - stepIndex]
    var absentSize = 0
    var absentWays = 1
    var presentSize = 1
    var presentWays = 1
    var edgeIndex = firstEdge[currentNode]
    while edgeIndex != -1:
      let childNode = edgeTarget[edgeIndex]
      if childNode != parentNode[currentNode]:
        absentSize += sizeWhenPresent[childNode]
        absentWays = (absentWays * waysWhenPresent[childNode]) mod lightingModulus
        if sizeWhenAbsent[childNode] < sizeWhenPresent[childNode]:
          presentSize += sizeWhenAbsent[childNode]
          presentWays = (presentWays * waysWhenAbsent[childNode]) mod lightingModulus
        elif sizeWhenAbsent[childNode] > sizeWhenPresent[childNode]:
          presentSize += sizeWhenPresent[childNode]
          presentWays = (presentWays * waysWhenPresent[childNode]) mod lightingModulus
        else:
          presentSize += sizeWhenAbsent[childNode]
          let tiedWays = (waysWhenAbsent[childNode] + waysWhenPresent[childNode]) mod lightingModulus
          presentWays = (presentWays * tiedWays) mod lightingModulus
      edgeIndex = edgeNext[edgeIndex]
    sizeWhenAbsent[currentNode] = absentSize
    sizeWhenPresent[currentNode] = presentSize
    waysWhenAbsent[currentNode] = absentWays
    waysWhenPresent[currentNode] = presentWays
```

`sizeWhenAbsent` and `sizeWhenPresent` hold the best sizes. The tied branch adds both child counts. Every multiplication reduces with `lightingModulus`.

**Root answer.** The program picks the smaller root state and sums ties.

```nim
  var bestSize = sizeWhenAbsent[1]
  var bestWays = waysWhenAbsent[1]
  if sizeWhenPresent[1] < bestSize:
    bestSize = sizeWhenPresent[1]
    bestWays = waysWhenPresent[1]
  elif sizeWhenPresent[1] == bestSize:
    bestWays = (bestWays + waysWhenPresent[1]) mod lightingModulus
  appendOutput($bestSize)
  outputBuffer.add ' '
  appendOutput($bestWays)
  outputBuffer.add '\n'
```

The first output number is not reduced. The second is already a residue. `appendOutput` writes both with one buffer.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Adjacency build | O(n) | 2(n − 1) entries |
| Traversal | O(n) | n stack slots |
| Tree DP | O(n) | four arrays of n values |
| Output | one write per block | 256 KiB |

Every edge is visited a constant number of times.

| Measure | Big O |
|---|---|
| Time per case | O(n) |
| Space per case | O(n) |

Checking all 2^n light sets would fail long before n reaches 100 010.
