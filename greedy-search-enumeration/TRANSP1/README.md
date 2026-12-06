# TRANSP1 — Transportation (SPOJ)

<https://www.spoj.com/problems/TRANSP1/>

## Problem

Raise the safety of base nexus 1 as much as possible by redirecting at most M transport links. Each other nexus sends its resources to one parent nexus. The safety of a nexus is its own value plus k times the safety of every nexus that sends resources to it. Nexus 1's own link cannot change.

| item | bound |
|---|---|
| nexuses N | 1 to 60 |
| changes M | 0 to N |
| factor k | 0.3 to less than 1 |
| cost Ci | positive real |
| test cases | ten with a blank line between |
| judge limit | 2000 ms, 1536 MB |

Output one line per case with the best safety rounded to two decimals.

Sample input:

```
4 1 0.5
2 3 1 3
10.0 10.0 10.0 10.0
```

Sample output:

```
30.00
```

## Idea

Each redirect moves a whole branch closer to the base, like moving a subtree of a family tree to the top row. A redirect targets the base because no other parent is shallower. Every move lowers depths, and a lower depth multiplies that nexus's cost by a larger power of k.

The links form one cycle through the base with trees hanging off it. The base's safety equals a weighted sum over every nexus: its cost times k raised to its depth. A cycle of length L contributes a geometric gain of 1 / (1 - k^L). Cutting the first cycle link shortens the cycle, and the outer part becomes a chain that hangs from the base.

Try every possible first cycle cut. For each one, the rest is a forest. A dynamic program over (nexus, budget, depth) chooses the remaining cuts. Keeping a nexus means its children sit one level deeper. Cutting it costs one change and puts its children at depth two.

Takeaway: try each cycle cut, then run a small depth-aware knapsack on the remaining forest.

## Why It Works

1. Following links from any reachable nexus reaches the base, so its safety is `sum(Ci * k^depth)`.
2. A redirect always targets the base, because the base is the shallowest parent.
3. The cycle through the base stays a cycle; cutting its node at position j shortens it to length j + 1.
4. An uncut cycle contributes `1 / (1 - k^L)` times its own weighted sum.
5. After a first cycle cut, the remaining cycle nodes go into the numerator at their cycle depths, and the outer segment becomes a chain from the base.
6. For the forest, `keep[v][d][b]` is the best value of the subtree at v when v sits at depth d with b cuts.
7. `cut[v][b]` is the best value when v is redirected; it costs one change and places v's children at depth two.
8. The root merge combines the cycle numerator with every hanging subtree, and the final value divides by `1 - k^cycleLength`.

| term | meaning |
|---|---|
| `cycleNodes` | nexuses on the cycle that contains the base |
| `cutPosition` | first cycle node redirected to the base |
| `keepTable` | best subtree value by depth and budget when the root stays |
| `cutTable` | best subtree value by budget when the root is redirected |
| `convolve` | budget knapsack merge of two value tables |
| `depthPower` | k raised to each possible depth |

The depth table and the cycle gain together give the final safety.

A worked example for the sample case with one allowed change:

```
cycle through base: 1 -> 2 -> 3 -> 1, length 3
no change: base safety 160/7 = 22.8571
redirect nexus 2 to the base: cycle length 2, gain 1 / (1 - 0.25) = 4/3
weighted sum 10 + 5 + 5 + 2.5 = 22.5, safety 22.5 * 4/3 = 30
```

The trace returns the sample answer.

## Code

**Input and output.** The reader loads the whole stream, and one buffer carries all output.

```nim
import math
import strutils

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const negativeInfinity = -1e300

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

proc nextReal(data: string, pos: var int): float64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var wholePart = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    wholePart = wholePart * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  var fractionalPart = 0
  var fractionalDigits = 0
  if pos < data.len and data[pos] == '.':
    pos += 1
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      fractionalPart = fractionalPart * 10 + int(data[pos]) - firstDigitValue
      fractionalDigits += 1
      pos += 1
  var scale = 1.0
  if fractionalDigits > 0:
    for digitIndex in 0 .. fractionalDigits - 1:
      scale = scale * 10.0
  return float64(wholePart) + float64(fractionalPart) / scale

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner reads costs with decimals directly, so no string allocation happens per value.

**Tables and the subtree builder.** `convolve` merges two budget tables, and `buildForest` fills the keep and cut tables bottom-up.

```nim
var nodeCount = 0
var budgetLimit = 0
var keepFactor = 0.0
var nodeCosts: seq[float64]
var parents: seq[int]
var childrenOf: seq[seq[int]]
var reachable: seq[bool]
var traversalOrder: seq[int]
var cycleNodes: seq[int]
var cyclePosition: seq[int]
var maxDepth = 0
var depthPower: seq[float64]
var keepTable: seq[seq[seq[float64]]]
var cutTable: seq[seq[float64]]

proc convolve(left, right: seq[float64], limit: int): seq[float64] =
  result = newSeq[float64](limit + 1)
  for used in 0 .. limit:
    var best = negativeInfinity
    for take in 0 .. used:
      let firstValue = left[used - take]
      let secondValue = right[take]
      if firstValue > negativeInfinity / 2 and secondValue > negativeInfinity / 2 and
          firstValue + secondValue > best:
        best = firstValue + secondValue
    result[used] = best

proc buildForest(excluded: seq[bool], budget: int) =
  keepTable = newSeq[seq[seq[float64]]](nodeCount)
  cutTable = newSeq[seq[float64]](nodeCount)
  for node in 0 .. nodeCount - 1:
    keepTable[node] = newSeq[seq[float64]](maxDepth + 1)
    cutTable[node] = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      cutTable[node][used] = negativeInfinity
  for orderIndex in countdown(traversalOrder.len - 1, 0):
    let node = traversalOrder[orderIndex]
    if excluded[node]:
      continue
    for depth in 1 .. maxDepth:
      var accumulated = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        accumulated[used] = negativeInfinity
      accumulated[0] = depthPower[depth] * nodeCosts[node]
      for child in childrenOf[node]:
        if excluded[child]:
          continue
        var options = newSeq[float64](budget + 1)
        for used in 0 .. budget:
          var value = cutTable[child][used]
          if depth + 1 <= maxDepth and keepTable[child][depth + 1][used] > value:
            value = keepTable[child][depth + 1][used]
          options[used] = value
        accumulated = convolve(accumulated, options, budget)
      keepTable[node][depth] = accumulated
    var accumulated = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      accumulated[used] = negativeInfinity
    accumulated[0] = keepFactor * nodeCosts[node]
    for child in childrenOf[node]:
      if excluded[child]:
        continue
      var options = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        var value = cutTable[child][used]
        if keepTable[child][2][used] > value:
          value = keepTable[child][2][used]
        options[used] = value
      accumulated = convolve(accumulated, options, budget)
    for used in 1 .. budget:
      cutTable[node][used] = accumulated[used - 1]
```

The reverse traversal order processes every child before its parent. The keep table is filled for all depths up to `maxDepth`, because a hanging subtree can start at any cycle depth.

**Cycle cuts and the root merge.** Each candidate first cut builds the forest once.

```nim
proc solveCase(): float64 =
  var best = -1.0
  let cycleLength = cycleNodes.len
  for cutPosition in 0 .. cycleLength - 1:
    var excluded = newSeq[bool](nodeCount)
    excluded[0] = true
    if cutPosition == 0:
      for index in 1 .. cycleLength - 1:
        excluded[cycleNodes[index]] = true
    else:
      for index in 1 .. cutPosition:
        excluded[cycleNodes[index]] = true
    var budget = budgetLimit - (if cutPosition > 0: 1 else: 0)
    if budget < 0:
      continue
    let activeCycleLength = if cutPosition > 0: cutPosition + 1 else: cycleLength
    var numerator = nodeCosts[0]
    if cutPosition == 0:
      for index in 1 .. cycleLength - 1:
        numerator += depthPower[cycleLength - index] * nodeCosts[cycleNodes[index]]
    else:
      for index in 1 .. cutPosition:
        numerator += depthPower[cutPosition + 1 - index] * nodeCosts[cycleNodes[index]]
    buildForest(excluded, budget)
    var combined = newSeq[float64](budget + 1)
    for used in 0 .. budget:
      combined[used] = negativeInfinity
    combined[0] = numerator
    for node in 1 .. nodeCount - 1:
      if excluded[node] or not reachable[node]:
        continue
      let parent = parents[node]
      var startDepth = 0
      if parent == 0:
        startDepth = 1
      elif cyclePosition[parent] >= 0 and (cutPosition == 0 or cyclePosition[parent] <= cutPosition):
        let exponent = if cutPosition == 0: cycleLength - cyclePosition[parent]
                       else: cutPosition + 1 - cyclePosition[parent]
        startDepth = exponent + 1
      else:
        continue
      var options = newSeq[float64](budget + 1)
      for used in 0 .. budget:
        var value = cutTable[node][used]
        if keepTable[node][startDepth][used] > value:
          value = keepTable[node][startDepth][used]
        options[used] = value
      combined = convolve(combined, options, budget)
    let denominator = 1.0 - pow(keepFactor, float64(activeCycleLength))
    for used in 0 .. budget:
      if combined[used] < negativeInfinity / 2:
        continue
      let safetyValue = combined[used] / denominator
      if safetyValue > best:
        best = safetyValue
  return best
```

A root is a reachable node directly below the base or a remaining cycle node. Its start depth comes from the cycle position, and the rest of the subtree fills the keep table.

**Case driver.** The cycle and the reachable set are rebuilt for every case.

```nim
while true:
  nodeCount = nextInt(inputData, scanPos)
  if nodeCount == 0:
    break
  budgetLimit = nextInt(inputData, scanPos)
  keepFactor = nextReal(inputData, scanPos)
  parents = newSeq[int](nodeCount)
  for node in 0 .. nodeCount - 1:
    parents[node] = nextInt(inputData, scanPos) - 1
  nodeCosts = newSeq[float64](nodeCount)
  for node in 0 .. nodeCount - 1:
    nodeCosts[node] = nextReal(inputData, scanPos)

  cycleNodes = newSeq[int](0)
  cyclePosition = newSeq[int](nodeCount)
  for node in 0 .. nodeCount - 1:
    cyclePosition[node] = -1
  cycleNodes.add 0
  while true:
    let nextNode = parents[cycleNodes[cycleNodes.len - 1]]
    if nextNode == 0:
      break
    cycleNodes.add nextNode
  for index in 0 .. cycleNodes.len - 1:
    cyclePosition[cycleNodes[index]] = index

  childrenOf = newSeq[seq[int]](nodeCount)
  for node in 1 .. nodeCount - 1:
    childrenOf[parents[node]].add node
  reachable = newSeq[bool](nodeCount)
  traversalOrder = newSeq[int](0)
  reachable[0] = true
  traversalOrder.add 0
  var queueHead = 0
  while queueHead < traversalOrder.len:
    let node = traversalOrder[queueHead]
    queueHead += 1
    for child in childrenOf[node]:
      if not reachable[child]:
        reachable[child] = true
        traversalOrder.add child

  maxDepth = 2 * nodeCount + 2
  depthPower = newSeq[float64](maxDepth + 2)
  depthPower[0] = 1.0
  for depth in 1 .. maxDepth + 1:
    depthPower[depth] = depthPower[depth - 1] * keepFactor

  let bestSafety = solveCase()
  appendOutput(formatFloat(bestSafety, ffDecimal, 2))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The traversal starts at the base and ignores the base's outgoing link, so the cycle becomes a path in the children graph. Nodes outside that reachable set never affect base safety.

## Complexity

Every candidate cycle cut runs one forest pass.

| phase | time | space |
|---|---|---|
| read a case | O(N) | O(N) |
| cycle and reachability | O(N) | O(N) |
| forest tables | O(N * D * M^2) per cut | O(N * D * M) |
| root merge | O(N * M^2) | O(M) |
| output | O(1) per case | block buffer |

| measure | Big O |
|---|---|
| time | O(L * N * D * M^2) |
| space | O(N * D * M) |

Here N is the nexus count, L is the cycle length, D is the largest depth, and M is the change budget. With N at most 60 the tables stay small, and the depth dimension replaces an exponential search over change sets.

Takeaway: one depth-aware knapsack per candidate cycle cut covers every change budget exactly.
