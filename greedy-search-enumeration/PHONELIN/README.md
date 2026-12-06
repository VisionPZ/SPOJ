# PHONELIN — Phone Lines (SPOJ)

<https://www.spoj.com/problems/PHONELIN/>

## Problem

Cities and towers sit on one line. Making a tower connection-accepting costs money; a city then pays `D - distance` for every tower it reaches, following a fixed rule: start at the nearest tower on its left, and after each success skip three towers and try the fourth one further left. The first tower that is out of range or not accepting stops the city. Choose towers to maximize total payments minus setup costs.

Input holds several cases. Each case starts with `D`, `C`, `T`, followed by `C` city positions and `T` lines of tower location and cost. The line `-1 -1 -1` ends the input. Output has one profit per case.

| item | bound |
|---|---|
| cities `C` | up to 100 |
| towers `T` | up to 100 |
| points | no two share an x-coordinate |
| judge limit | 100 ms, 1536 MB |

The sample is reproduced below.

```
4 9 6
23
43
18
15
29
50
41
31
40
32 2
26 0
46 7
48 0
50 3
38 1
-1 -1 -1
```

```
5
```

## Idea

Model every payment as its own item, like a coupon that can be collected only after the previous coupon on the same city's route. Selecting a tower costs money, while a payment at that tower adds `D - distance`; the payment also requires the earlier tower on that city's chain. This is a maximum weight closure problem, solved by one minimum cut.

The program creates one node per tower and one node per city-chain step. A payment node points to its tower and to the previous payment node; both links have infinite capacity. Positive payment nodes connect from the source, and tower costs connect to the sink. The maximum profit is the total positive payment minus the minimum cut. Trying every subset of towers would take `2^T` choices, while the cut is polynomial.

The takeaway: make each city's dependency explicit instead of folding it into one tower weight.

## Why It Works

1. Sort towers by position; a city's route is the nearest tower to its left, then every fourth tower further left.
2. A payment at chain position `j` happens exactly when every tower at positions `0..j` is selected and inside range `D`.
3. Give each payment node weight `D - distance`; give each tower node weight minus its setup cost.
4. Add an infinite arc from a payment node to its tower and to the previous payment node.
5. A closed set of nodes then contains a payment only when all its prerequisites are present.
6. The maximum closed weight equals total positive weight minus the minimum cut.
7. Selecting nothing is legal, so the answer is never negative.

| term | meaning |
|---|---|
| `paymentTower` | tower used by one city-chain step |
| `paymentPrevious` | previous step of the same city, or `-1` |
| `paymentWeight` | `D - distance` earned by that step |
| `positiveTotal` | sum of all positive payment weights |
| `flowInfinity` | capacity larger than any possible total payment |

A script trace of the sample gives the chain payments below.

| tower | cost | city payments | node weight |
|---|---|---|---|
| 26 | 0 | city 29 gives 1 | +1 |
| 38 | 1 | cities 40 and 41 give 2 and 1 | +2 |
| 48 | 0 | city 50 gives 2 | +2 |

Selecting towers 26, 38, and 48 costs 1 and earns 6, so the profit is 5, matching the sample.

## Code

**Graph types and input.** One edge record stores the target, the next edge in the adjacency list, and the residual capacity.

```nim
type FlowEdge = object
  target: int
  nextEdge: int
  capacity: int64
```

`nextEdge` links edges that leave the same node.

Residual capacity is updated in place during the flow.

**Payment nodes.** Every city-chain step becomes a separate node with its own prerequisites.

```nim
proc bestProfit(rangeLimit: int, cityPositions: seq[int], towerLocations: seq[int],
                towerCosts: seq[int]): int64 =
  let towerCount = towerLocations.len
  var paymentTower = newSeq[int](0)
  var paymentPrevious = newSeq[int](0)
  var paymentWeight = newSeq[int64](0)
  for cityIndex in 0 .. cityPositions.len - 1:
    let cityX = cityPositions[cityIndex]
    var nearestIndex = -1
    for towerIndex in 0 .. towerCount - 1:
      if towerLocations[towerIndex] < cityX:
        nearestIndex = towerIndex
      else:
        break
    var chainIndex = nearestIndex
    var previousPayment = -1
    while chainIndex >= 0:
      let distance = cityX - towerLocations[chainIndex]
      if distance > rangeLimit:
        break
      paymentTower.add chainIndex
      paymentPrevious.add previousPayment
      paymentWeight.add int64(rangeLimit - distance)
      previousPayment = paymentTower.len - 1
      chainIndex -= 4
  let paymentCount = paymentTower.len
  let sourceNode = towerCount + paymentCount
  let sinkNode = sourceNode + 1
  let nodeCount = sinkNode + 1
```

The chain index jumps by four, exactly as the statement says.

The loop stops at the first tower outside range `D`; farther towers are also outside.

**Network build.** Positive payments feed from the source, tower costs drain to the sink, and infinite arcs carry the dependencies.

```nim
  for towerIndex in 0 .. towerCount - 1:
    if towerCosts[towerIndex] > 0:
      addLink(towerIndex, sinkNode, int64(towerCosts[towerIndex]))
  for paymentIndex in 0 .. paymentCount - 1:
    let paymentNode = towerCount + paymentIndex
    addLink(paymentNode, paymentTower[paymentIndex], flowInfinity)
    if paymentPrevious[paymentIndex] >= 0:
      addLink(paymentNode, towerCount + paymentPrevious[paymentIndex], flowInfinity)
    if paymentWeight[paymentIndex] > 0:
      positiveTotal = positiveTotal + paymentWeight[paymentIndex]
      addLink(sourceNode, paymentNode, paymentWeight[paymentIndex])
```

A payment node cannot stay in the source side unless its tower and earlier payment are also there.

A zero-weight payment still exists so the next step has a prerequisite.

**Maximum flow.** Dinic sends blocking flows level by level.

```nim
  proc breadthFirst(): bool =
    for nodeIndex in 0 .. nodeCount - 1:
      level[nodeIndex] = -1
    var queueHead = 0
    var queueTail = 0
    level[sourceNode] = 0
    queue[queueTail] = sourceNode
    queueTail += 1
    while queueHead < queueTail:
      let currentNode = queue[queueHead]
      queueHead += 1
      var edgeIndex = edgeHead[currentNode]
      while edgeIndex != -1:
        let targetNode = edges[edgeIndex].target
        if edges[edgeIndex].capacity > 0 and level[targetNode] == -1:
          level[targetNode] = level[currentNode] + 1
          queue[queueTail] = targetNode
          queueTail += 1
        edgeIndex = edges[edgeIndex].nextEdge
    return level[sinkNode] != -1
  proc sendFlow(currentNode: int, pushed: int64): int64 =
    if currentNode == sinkNode:
      return pushed
    while iteratorEdge[currentNode] != -1:
      let edgeIndex = iteratorEdge[currentNode]
      let targetNode = edges[edgeIndex].target
      if edges[edgeIndex].capacity > 0 and level[targetNode] == level[currentNode] + 1:
        let accepted = sendFlow(targetNode, min(pushed, edges[edgeIndex].capacity))
        if accepted > 0:
          edges[edgeIndex].capacity = edges[edgeIndex].capacity - accepted
          edges[edgeIndex xor 1].capacity = edges[edgeIndex xor 1].capacity + accepted
          return accepted
      iteratorEdge[currentNode] = edges[edgeIndex].nextEdge
    return 0
```

The level graph is rebuilt after each blocking flow.

The reverse edge is the neighbor at `edgeIndex xor 1`.

**Answer.** The profit is the positive total minus the cut.

```nim
  var totalFlow: int64 = 0
  while breadthFirst():
    for nodeIndex in 0 .. nodeCount - 1:
      iteratorEdge[nodeIndex] = edgeHead[nodeIndex]
    while true:
      let pushed = sendFlow(sourceNode, flowInfinity)
      if pushed == 0:
        break
      totalFlow = totalFlow + pushed
  return positiveTotal - totalFlow
```

Every unit of cut capacity is either an abandoned payment or a paid tower cost.

The result is the best closed set, including the empty set.

## Complexity

The graph has one node per tower and one per city-chain step.

| phase | time | space |
|---|---|---|
| sorting towers | `O(T^2)` with insertion sort | tower arrays |
| payment building | `O(C * T)` positions checked | at most `C * ceil(T/4)` nodes |
| max flow | Dinic on at most 2600 nodes and 5000 edges | residual graph |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | polynomial in `C` and `T`, with at most about 2600 nodes |
| space | `O(C + T)` towers and payment nodes |

Trying all `2^T` tower subsets would be far slower for `T = 100`.
