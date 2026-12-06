# HHAND — Hospital at Hands (SPOJ)

<https://www.spoj.com/problems/HHAND/>

## Problem

A country has towns linked by roads so that exactly one route joins any two towns, which makes the map a tree. Pick one continuous chain of towns and put a hospital in each of them. The chain may span at most `L` roads. Report the smallest possible sum of walking distances from every town to its nearest hospital.

Input starts with the number of test cases `T`. Each case gives the town count `N` and the road cap `L`, then `N - 1` road lines with 0-based town numbers. Print one minimum sum per case.

| item | bound |
|---|---|
| test cases `T` | at most 30 |
| towns `N` | at most 10000 |
| road cap `L` | 1 to 100 |
| judge limit | 1000 ms, 1536 MB, 50000 B source |

The cap on `L` is small, so a table with one column per road length fits.

Sample input:

```
2
3 1
0 1
1 2
4 1
0 1
1 2
2 3
```

Sample output:

```
1
2
```

## Idea

Think of the chosen chain as a ridge and the hospitals as lamps along it. Every extra lamp lights more towns, so a longer chain never hurts.

Root the tree at town 0. On any chosen chain, the town closest to the root is the peak. The two halves of the chain run down from the peak into two different child subtrees, so a peak is described by its two arms.

Growing an arm by one town pulls that town's whole hanging branch one road closer. The saving is the size of that branch. Branch sizes shrink as the arm goes deeper, so each arm is a non-increasing list of savings.

For one peak, keep `armBest[k]`, the best saving of a single arm that uses at most `k` roads. Visit the children one by one: pair the new child's arm with the best arm seen so far, then fold the new arm into `armBest`. Two arms from the same child can never meet, because the second arm comes from an earlier child.

Checking every chain would cost `O(N^2)`. The per-peak budget table answers all peaks in `O(NL)`.

## Why It Works

1. Rooting the tree turns every chain into a peak with two downward arms.
2. The total distance to a peak is `totalDistance`; adding an arm saves its gain.
3. An arm of `k` roads saves the gap between `childDistance` and the chain value for that length: the cost of walking to the peak minus the cost of walking to the deepest chain town.
4. Adding a town to an arm saves the size of the branch that hangs there, and those sizes only shrink, so a longer arm is never worse.
5. `armBest[k]` is the best single-arm saving with at most `k` roads; pairing a new child with it keeps the two arms in different subtrees.

| term | meaning |
|---|---|
| `totalDistance` | sum of distances from one town to all towns |
| `distanceSum` | sum of distances inside one subtree |
| `subtreeSize` | number of towns in one subtree |
| `chainBuffer` | best chain cost per town and per chain length |
| `armBest` | best single-arm saving for each road budget |

A worked trace uses this six-town tree with `L = 2`:

```
0-1, 0-2, 1-3, 1-4, 2-5
```

| value | number |
|---|---|
| `totalDistance[0]` | 8 |
| child 1: `subtreeSize` | 3 |
| child 1: `distanceSum` | 2 |
| child 1: `childDistance` | 5 |
| arm 0-1, saving | 5 - 2 = 3 |
| arm 0-1-3, saving | 5 - 1 = 4 |

The best chain is `0-1-3`, so the answer is `8 - 4 = 4`.

One budget table per peak turns a search over all chains into a linear scan.

## Code

**Input and buffered output.** All stdin is read once, tokens are scanned by hand, and output is flushed in blocks.

```nim
const flushBlockBytes = 1 shl 17
const largeCost = 1 shl 30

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var chainBuffer = newSeq[int32](0)
```

`flushBlockBytes` sets the block size. The scanner skips every non-digit byte. `largeCost` marks an impossible chain.

**Tree measures.** One breadth-first pass fixes parents and order; a reverse pass and a forward pass fill the subtree sums.

```nim
proc solveCase(townCount: int, reachLimit: int, scanPosition: var int): int64 =
  var edgeHead = newSeq[int](townCount)
  for townIndex in 0 .. townCount - 1:
    edgeHead[townIndex] = -1
  var roadCount = townCount - 1
  if roadCount < 0:
    roadCount = 0
  var edgeTo = newSeq[int](2 * roadCount)
  var edgeNext = newSeq[int](2 * roadCount)
  for edgeIndex in 0 .. roadCount - 1:
    let firstTown = nextInt(inputData, scanPosition)
    let secondTown = nextInt(inputData, scanPosition)
    let forwardIndex = 2 * edgeIndex
    let backwardIndex = forwardIndex + 1
    edgeTo[forwardIndex] = secondTown
    edgeTo[backwardIndex] = firstTown
    edgeNext[forwardIndex] = edgeHead[firstTown]
    edgeNext[backwardIndex] = edgeHead[secondTown]
    edgeHead[firstTown] = forwardIndex
    edgeHead[secondTown] = backwardIndex

  var parentTown = newSeq[int](townCount)
  for townIndex in 0 .. townCount - 1:
    parentTown[townIndex] = -1
  var breadthOrder = newSeq[int](townCount)
  breadthOrder[0] = 0
  var queueTail = 1
  parentTown[0] = 0
  var queueHead = 0
  while queueHead < queueTail:
    let currentTown = breadthOrder[queueHead]
    queueHead += 1
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let neighborTown = edgeTo[edgeIndex]
      if parentTown[neighborTown] < 0:
        parentTown[neighborTown] = currentTown
        breadthOrder[queueTail] = neighborTown
        queueTail += 1
      edgeIndex = edgeNext[edgeIndex]

  var subtreeSize = newSeq[int](townCount)
  var distanceSum = newSeq[int](townCount)
  var chainHeight = newSeq[int](townCount)
  var orderIndex = townCount - 1
  while orderIndex >= 0:
    let currentTown = breadthOrder[orderIndex]
    subtreeSize[currentTown] = 1
    distanceSum[currentTown] = 0
    var tallestChild = 0
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        subtreeSize[currentTown] = subtreeSize[currentTown] + subtreeSize[childTown]
        distanceSum[currentTown] = distanceSum[currentTown] + distanceSum[childTown] + subtreeSize[childTown]
        if chainHeight[childTown] > tallestChild:
          tallestChild = chainHeight[childTown]
      edgeIndex = edgeNext[edgeIndex]
    if tallestChild + 1 > reachLimit + 1:
      chainHeight[currentTown] = reachLimit + 1
    else:
      chainHeight[currentTown] = tallestChild + 1
    orderIndex -= 1

  var totalDistance = newSeq[int](townCount)
  totalDistance[0] = distanceSum[0]
  for forwardIndex in 0 .. townCount - 1:
    let currentTown = breadthOrder[forwardIndex]
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        totalDistance[childTown] = totalDistance[currentTown] + townCount - 2 * subtreeSize[childTown]
      edgeIndex = edgeNext[edgeIndex]
```

Subtree size and distance sums come from the reverse order. `totalDistance` follows the rerooting shift `N - 2 * subtreeSize[childTown]`. `chainHeight` caps at `reachLimit + 1`, which keeps every later comparison inside the table.

**Chain table.** `chainBuffer` stores the best cost of a chain of each length that starts at a town and runs down.

```nim
  let chainWidth = reachLimit + 1
  let neededCells = townCount * chainWidth
  if chainBuffer.len < neededCells:
    chainBuffer.setLen(neededCells)

  orderIndex = townCount - 1
  while orderIndex >= 0:
    let currentTown = breadthOrder[orderIndex]
    var reachableLength = chainHeight[currentTown]
    if reachableLength > reachLimit:
      reachableLength = reachLimit
    chainBuffer[currentTown * chainWidth + 1] = int32(distanceSum[currentTown])
    var childCount = 0
    var onlyChild = -1
    var edgeIndex = edgeHead[currentTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == currentTown:
        childCount += 1
        onlyChild = childTown
        if childCount > 1:
          break
      edgeIndex = edgeNext[edgeIndex]
    if childCount == 1:
      let childDistance = int32(distanceSum[onlyChild] + subtreeSize[onlyChild])
      let baseValue = int32(distanceSum[currentTown]) - childDistance
      for chainLength in 2 .. reachableLength:
        chainBuffer[currentTown * chainWidth + chainLength] = baseValue + chainBuffer[onlyChild * chainWidth + chainLength - 1]
    elif childCount > 1:
      for chainLength in 2 .. reachableLength:
        var bestBranch = int32(largeCost)
        var childEdge = edgeHead[currentTown]
        while childEdge >= 0:
          let childTown = edgeTo[childEdge]
          if parentTown[childTown] == currentTown and chainHeight[childTown] >= chainLength - 1:
            let candidate = chainBuffer[childTown * chainWidth + chainLength - 1] - int32(distanceSum[childTown] + subtreeSize[childTown])
            if candidate < bestBranch:
              bestBranch = candidate
          childEdge = edgeNext[childEdge]
        chainBuffer[currentTown * chainWidth + chainLength] = int32(distanceSum[currentTown]) + bestBranch
    orderIndex -= 1
```

A row keeps only lengths up to `chainHeight`, so no sentinel fill is needed. A town with one child copies the child row with a fixed shift. A town with several children takes the cheapest child branch. `int32` is wide enough because every cost is at most `N * N`.

**Peak scan.** Each peak pairs one child arm with the best earlier arm.

```nim
  var armBest = newSeq[int32](chainWidth)
  var bestCost = int64(largeCost)
  for apexTown in 0 .. townCount - 1:
    var childCount = 0
    var onlyChild = -1
    var edgeIndex = edgeHead[apexTown]
    while edgeIndex >= 0:
      let childTown = edgeTo[edgeIndex]
      if parentTown[childTown] == apexTown:
        childCount += 1
        onlyChild = childTown
        if childCount > 1:
          break
      edgeIndex = edgeNext[edgeIndex]
    if childCount == 0:
      let candidateCost = int64(totalDistance[apexTown])
      if candidateCost < bestCost:
        bestCost = candidateCost
    elif childCount == 1:
      var childReach = chainHeight[onlyChild]
      if childReach > reachLimit:
        childReach = reachLimit
      let childDistance = int32(distanceSum[onlyChild] + subtreeSize[onlyChild])
      let bestGain = childDistance - chainBuffer[onlyChild * chainWidth + childReach]
      let candidateCost = int64(totalDistance[apexTown] - int(bestGain))
      if candidateCost < bestCost:
        bestCost = candidateCost
    else:
      for budget in 0 .. reachLimit:
        armBest[budget] = 0
      var bestPair = int32(0)
      edgeIndex = edgeHead[apexTown]
      while edgeIndex >= 0:
        let childTown = edgeTo[edgeIndex]
        if parentTown[childTown] == apexTown:
          let childDistance = int32(distanceSum[childTown] + subtreeSize[childTown])
          var childReach = chainHeight[childTown]
          if childReach > reachLimit:
            childReach = reachLimit
          for armLength in 1 .. childReach:
            let gain = childDistance - chainBuffer[childTown * chainWidth + armLength]
            let candidate = gain + armBest[reachLimit - armLength]
            if candidate > bestPair:
              bestPair = candidate
          var budget = 1
          while budget <= childReach:
            let gain = childDistance - chainBuffer[childTown * chainWidth + budget]
            if gain > armBest[budget]:
              armBest[budget] = gain
            budget += 1
          let constantGain = childDistance - chainBuffer[childTown * chainWidth + childReach]
          while budget <= reachLimit:
            if constantGain > armBest[budget]:
              armBest[budget] = constantGain
              budget += 1
            else:
              break
        edgeIndex = edgeNext[edgeIndex]
      let candidateCost = int64(totalDistance[apexTown] - int(bestPair))
      if candidateCost < bestCost:
        bestCost = candidateCost

  return bestCost
```

`armBest` is reset per peak. A leaf answers with `totalDistance`. A single-child peak takes its longest arm at once. For several children the pair loop tests every split, then the update loop folds the child into `armBest`. The constant-gain loop stops early because `armBest` never decreases.

**Case loop.** Each case prints one answer.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let townCount = nextInt(inputData, scanPos)
  let reachLimit = nextInt(inputData, scanPos)
  appendOutput($solveCase(townCount, reachLimit, scanPos))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The scan position walks the whole input. The final flush ends the output.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | input string |
| tree measures | `O(N)` | three `O(N)` arrays |
| chain table | `O(NL)` | `O(NL)` cells |
| peak scan | `O(NL)` | `O(L)` budget array |
| output | one buffered write per block | block buffer |

| measure | Big O |
|---|---|
| time per case | `O(NL)` |
| space per case | `O(NL)` |
| all cases | `O(TNL)` |

Checking every chain separately costs `O(N^2)` per case and ignores the small cap on `L`. The chain table replaces that search with `O(NL)` work.
