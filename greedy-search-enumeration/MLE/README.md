# MLE — Memory Limit Exceeded (SPOJ)

<https://www.spoj.com/problems/MLE/>

## Problem

Report the squared distance from every point to its nearest neighbor. Coordinates are integers, and no two points in a case coincide.

Input starts with T, then each case gives n and n coordinate pairs.

Output n lines per case, in input order. Line i holds the squared Euclidean distance from point i to the closest other point.

| item | bound |
|---|---|
| test cases T | up to 15 |
| points n | 2 to 100000 |
| coordinates | integers, may be negative |
| judge limit | 5000 ms, 1536 MB |

The point count forces a subquadratic search.

Sample input:

```
2
10
17 41
0 34
24 19
8 28
14 12
45 5
27 31
41 11
42 45
36 27
15
0 0
1 2
2 3
3 2
4 0
8 4
7 4
6 3
6 1
8 0
11 0
12 2
13 1
14 2
15 0
```

Sample output:

```
200
100
149
100
149
52
97
52
360
97
5
2
2
2
5
1
1
2
4
5
5
2
2
2
5
```

## Idea

Split the points like a deck of cards cut along its longer edge, then cut each half the same way. The result is a kd-tree: a binary tree that stores one point per node and separates each subtree with a line.

A query walks down to the region that holds the point. On the way back it visits the other side only when the distance to the split line can still beat the best distance found so far. Building uses a median quickselect, so each level costs linear time. A query visits O(log n) nodes on typical data.

Comparing every pair costs O(n²), which is hopeless at 100000 points. The split-line bound throws away whole subtrees before any point inside them is touched.

Takeaway: a balanced tree plus one cheap lower bound turns a quadratic scan into a short walk.

## Why It Works

1. Every point in a subtree lies on one side of the split line stored at the subtree root.
2. The distance from the query to that line is a lower bound for every point in the far subtree.
3. The near child is visited first, so the best distance shrinks before the far side is tested.
4. A far subtree is skipped when its line bound is at least the current best distance.
5. The median split balances the tree, and the wider axis keeps the boxes square.
6. The original index skips the query point itself, so a point never answers with distance zero.

The answer uses squared distance, so no square root appears.

| term | meaning |
|---|---|
| `pointX`, `pointY` | coordinates in input order |
| `order` | point indices being partitioned by the current subtree |
| `nodeAxis` | 0 for an x split, 1 for a y split |
| `splitDelta` | signed distance from the query to the split line |
| `best` | smallest squared distance found during a query |
| `stackBound` | split-line bound stored with a pending subtree |

The table names the values that drive the build and the query.

A trace of the first sample point, at (17, 41), shows the candidates that can improve the answer:

```
candidate (27,31)   200    best = 200
candidate (8,28)    250    keep 200
candidate (0,34)    338    keep 200
candidate (24,19)   533    keep 200
answer              200
```

The trace matches the first line of the sample output.

Squared differences stay inside 64-bit integers even for large coordinates, and each coordinate fits a 32-bit integer.

## Code

**Input and scanner.** All stdin is read once, with signs allowed.

```nim
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var negative = false
  if pos < data.len and data[pos] == '-':
    negative = true
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - 48)
    pos += 1
  if negative:
    return -value
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner handles minus signs. Coordinates are narrowed to 32 bits, and distances use 64-bit values. The buffer flushes in blocks.

**Point storage and order.** Flat arrays keep the hot data small.

```nim
var pointX = newSeq[int32]()
var pointY = newSeq[int32]()
var order = newSeq[int]()
var nodeX = newSeq[int32]()
var nodeY = newSeq[int32]()
var nodeOriginal = newSeq[int32]()
var nodeAxis = newSeq[int8]()
var nodeLeft = newSeq[int32]()
var nodeRight = newSeq[int32]()

proc lessByX(leftIndex, rightIndex: int): bool {.inline.} =
  if pointX[leftIndex] != pointX[rightIndex]:
    return pointX[leftIndex] < pointX[rightIndex]
  if pointY[leftIndex] != pointY[rightIndex]:
    return pointY[leftIndex] < pointY[rightIndex]
  return leftIndex < rightIndex

proc lessByY(leftIndex, rightIndex: int): bool {.inline.} =
  if pointY[leftIndex] != pointY[rightIndex]:
    return pointY[leftIndex] < pointY[rightIndex]
  if pointX[leftIndex] != pointX[rightIndex]:
    return pointX[leftIndex] < pointX[rightIndex]
  return leftIndex < rightIndex
```

The y coordinate breaks x ties, and the index breaks the last tie, so the order is total. One comparator pair serves the whole build.

**Median selection.** Quickselect puts the median at its final position in linear time.

```nim
proc selectByX(lo, hi, kth: int) =
  var left = lo
  var right = hi
  while left < right:
    let middle = (left + right) shr 1
    let first = order[left]
    let second = order[middle]
    let third = order[right]
    var pivot = second
    if lessByX(first, second):
      if lessByX(second, third):
        pivot = second
      elif lessByX(first, third):
        pivot = third
      else:
        pivot = first
    else:
      if lessByX(first, third):
        pivot = first
      elif lessByX(second, third):
        pivot = third
      else:
        pivot = second
    var i = left
    var j = right
    while i <= j:
      while lessByX(order[i], pivot): i += 1
      while lessByX(pivot, order[j]): j -= 1
      if i <= j:
        let temp = order[i]
        order[i] = order[j]
        order[j] = temp
        i += 1
        j -= 1
    if kth <= j:
      right = j
    elif kth >= i:
      left = i
    else:
      return
```

The median of three anchors the pivot, which prevents the sorted and reversed shapes from degenerating. `selectByY` mirrors this code with `lessByY`.

**Tree construction.** Each subtree scans its box, picks the wider axis, and stores its median point.

```nim
proc buildTree(lo, hi: int): int32 =
  if lo > hi:
    return -1
  let firstIndex = order[lo]
  var lowX = pointX[firstIndex]
  var highX = lowX
  var lowY = pointY[firstIndex]
  var highY = lowY
  for position in lo + 1 .. hi:
    let index = order[position]
    if pointX[index] < lowX: lowX = pointX[index]
    if pointX[index] > highX: highX = pointX[index]
    if pointY[index] < lowY: lowY = pointY[index]
    if pointY[index] > highY: highY = pointY[index]
  let middle = (lo + hi) shr 1
  let useX = (highX - lowX) >= (highY - lowY)
  if useX:
    selectByX(lo, hi, middle)
  else:
    selectByY(lo, hi, middle)
  let nodeIndex = middle
  let pointIndex = order[nodeIndex]
  nodeX[nodeIndex] = pointX[pointIndex]
  nodeY[nodeIndex] = pointY[pointIndex]
  nodeOriginal[nodeIndex] = int32(pointIndex)
  nodeAxis[nodeIndex] = int8(if useX: 0 else: 1)
  nodeLeft[nodeIndex] = buildTree(lo, middle - 1)
  nodeRight[nodeIndex] = buildTree(middle + 1, hi)
  return int32(nodeIndex)
```

The scan costs linear time per level. The median split keeps the depth near log n.

**Nearest query.** An explicit stack replaces recursion, and each pending subtree carries its line bound.

```nim
proc nearestDistance(root: int32, queryX, queryY: int64, selfIndex: int32): int64 =
  var best = high(int64)
  var stackNode: array[128, int32]
  var stackBound: array[128, int64]
  var depth = 0
  var node = root
  while true:
    if node >= 0:
      let index = int(node)
      let deltaX = queryX - int64(nodeX[index])
      let deltaY = queryY - int64(nodeY[index])
      let distance = deltaX * deltaX + deltaY * deltaY
      if nodeOriginal[index] != selfIndex and distance < best:
        best = distance
      let splitDelta = if nodeAxis[index] == 0: deltaX else: deltaY
      let planeDistance = splitDelta * splitDelta
      var nearChild = nodeLeft[index]
      var farChild = nodeRight[index]
      if splitDelta > 0:
        nearChild = nodeRight[index]
        farChild = nodeLeft[index]
      if farChild >= 0 and planeDistance < best:
        stackNode[depth] = farChild
        stackBound[depth] = planeDistance
        depth += 1
      node = nearChild
    elif depth == 0:
      break
    else:
      depth -= 1
      let pending = stackNode[depth]
      if stackBound[depth] < best:
        node = pending
      else:
        node = -1
  return best
```

The near child is visited first. A pending subtree is skipped when its bound no longer beats `best`.

**Case loop.** Each case builds one tree and answers every point in input order.

```nim
let testCount = int(nextInt(inputData, scanPos))
for testIndex in 0 .. testCount - 1:
  let pointCount = int(nextInt(inputData, scanPos))
  pointX.setLen pointCount
  pointY.setLen pointCount
  order.setLen pointCount
  nodeX.setLen pointCount
  nodeY.setLen pointCount
  nodeOriginal.setLen pointCount
  nodeAxis.setLen pointCount
  nodeLeft.setLen pointCount
  nodeRight.setLen pointCount
  for pointIndex in 0 .. pointCount - 1:
    let xValue = nextInt(inputData, scanPos)
    let yValue = nextInt(inputData, scanPos)
    pointX[pointIndex] = int32(xValue)
    pointY[pointIndex] = int32(yValue)
    order[pointIndex] = pointIndex
  let rootIndex = buildTree(0, pointCount - 1)
  for pointIndex in 0 .. pointCount - 1:
    let bestDistance = nearestDistance(rootIndex, int64(pointX[pointIndex]),
                                       int64(pointY[pointIndex]), int32(pointIndex))
    appendOutput($bestDistance)
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Coordinates stay in input order for queries. Each answer is a squared distance. One line is written per point, and the buffer flushes once at the end.

## Complexity

A case sorts by quickselect, builds the tree, and queries once per point.

| phase | time | space |
|---|---|---|
| input read | one pass over coordinate tokens | input string |
| build | O(n log n) expected | five node arrays |
| nearest queries | O(log n) nodes per point on typical data | stack of 128 entries |
| output | one line per point | block buffer |

The node arrays keep 32-bit coordinates and indices, so the hot set stays in cache.

| measure | Big O |
|---|---|
| build | O(n log n) expected |
| query | O(log n) average per point |
| space | O(n) |

Checking all point pairs costs O(n²), which cannot handle 100000 points. The split-line bound replaces that scan with a short walk.
