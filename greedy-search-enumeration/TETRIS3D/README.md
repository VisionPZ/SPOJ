# TETRIS3D — Tetris 3D (SPOJ)

<https://www.spoj.com/problems/TETRIS3D/>

## Problem

Find the final height of the tallest point after cuboids fall onto a rectangular platform in a fixed order. Each cuboid drops vertically with its `d` by `s` face down and stops on the highest obstacle under its footprint. It then raises every cell of that footprint to that support height plus its own height `w`.

The first input line holds `D S N`: platform length, depth, and block count. Each of the next `N` lines holds `d s w x y`, where `(x,y)` is the lower-left corner of the footprint. Output one integer: the highest final height.

| item | bound |
|---|---|
| platform D, S | 1 to 1000 |
| block count N | 1 to 20000 |
| block height w | 1 to 100000 |
| judge limit | 1000 ms, 1536 MB |

The sample input:

```
7 5 4
4 3 2 0 0
3 3 1 3 0
7 1 2 0 3
2 3 3 2 2
```

The sample output:

```
6
```

## Idea

Think of the platform as a sheet of columns whose heights you query and raise in rectangles. Two nested segment trees answer each rectangle, like a table of totals whose rows are first grouped into halves and then split by column. The outer tree splits the platform length into halves, and every outer node carries an inner tree over the depth. A lazy tag lets one update stop at a covered box instead of visiting every cell. One block then costs about `log^2(1000)` tag writes, not a scan of its footprint.

## Why It Works

1. A falling block rests on the maximum height over its footprint, because that is the first obstacle it meets.
2. After landing, every covered cell holds support plus `w`, which is at least its old height.
3. Heights only grow, so raising a range to a value gives the same result as assigning it.
4. The outer length tree splits any footprint into at most two ranges per level.
5. Each outer node owns an inner depth tree with a stored maximum and a lazy tag.
6. The `support` tree of an outer node stores the maximum over its whole length subtree.
7. The `cover` tree of an outer node stores values written exactly to its length range.
8. A query reads cover trees on the way down and support trees of fully covered nodes; every value it reads lies inside the footprint.
9. The support tree at the root length range holds the global maximum, so its first cell is the answer.

| term | meaning |
|---|---|
| `gridSize` | smallest power of two covering both platform sides |
| `treeDepth` | number of halvings that reach one cell |
| `coverMax` | values written exactly to one length range |
| `supportMax` | maximum over a whole length subtree |
| `supportHeight` | highest existing cell under the current footprint |

The table names the arrays and the landing computation.

A worked trace of the sample:

| block | footprint | support | new height |
|---|---|---|---|
| 1 | x 0-3, y 0-2 | 0 | 2 |
| 2 | x 3-5, y 0-2 | 2 | 3 |
| 3 | x 0-6, y 3 | 0 | 2 |
| 4 | x 2-3, y 2-4 | 3 | 6 |

The last block rests on the height-3 cell left by block 2, so the answer is 6.

## Code

**Input, buffer, and dimensions.** All lines enter one buffer, and the grid snaps up to a power of two.

```nim
{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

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
```

Both coordinates are non-negative, so the scanner needs no sign branch.
The padding rows and columns past the platform stay at zero and never enter a query.

**Tree storage.** Four flat arrays hold one cover tree and one support tree per outer node.

```nim
let platformLength = nextInt(inputData, scanPos)
let platformDepth = nextInt(inputData, scanPos)
let blockCount = nextInt(inputData, scanPos)

var gridSize = 1
var treeDepth = 0
while gridSize < platformLength or gridSize < platformDepth:
  gridSize *= 2
  treeDepth += 1

let nodeStride = 2 * gridSize
let totalSlots = nodeStride * nodeStride

var coverTag = newSeq[int32](totalSlots)
var coverMax = newSeq[int32](totalSlots)
var supportTag = newSeq[int32](totalSlots)
var supportMax = newSeq[int32](totalSlots)
```

`nodeStride` slots belong to each outer node, and the inner tree uses the same power-of-two size.
Heights stay below `2^31` because at most 20000 blocks add 100000 each.

**Lazy mechanics.** A tag marks a depth range that is raised as a whole, and the maximum above it follows.

```nim
proc pushSlot(tag, tree: var seq[int32], base, node: int) {.inline.} =
  let pending = tag[base + node]
  if pending > 0:
    let leftChild = 2 * node
    let rightChild = leftChild + 1
    if pending > tag[base + leftChild]: tag[base + leftChild] = pending
    if pending > tree[base + leftChild]: tree[base + leftChild] = pending
    if pending > tag[base + rightChild]: tag[base + rightChild] = pending
    if pending > tree[base + rightChild]: tree[base + rightChild] = pending

proc pullSlot(tag, tree: var seq[int32], base, node: int) {.inline.} =
  var highest = tree[base + 2 * node]
  if tree[base + 2 * node + 1] > highest: highest = tree[base + 2 * node + 1]
  if tag[base + node] > highest: highest = tag[base + node]
  tree[base + node] = highest
```

A zero tag means no pending work, and all real heights are positive.
`pullSlot` keeps the parent maximum equal to the best of its own tag and its two children.

**Range raise.** The inner tree is walked bottom-up without recursion.

```nim
proc raiseRange(tag, tree: var seq[int32], base, queryLow, queryHigh, value: int) =
  var leftIndex = queryLow + gridSize
  var rightIndex = queryHigh + gridSize
  for level in countdown(treeDepth, 1):
    if ((leftIndex shr level) shl level) != leftIndex:
      pushSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pushSlot(tag, tree, base, (rightIndex - 1) shr level)
  let startLeft = leftIndex
  let startRight = rightIndex
  while leftIndex < rightIndex:
    if (leftIndex and 1) == 1:
      if value > int(tag[base + leftIndex]): tag[base + leftIndex] = int32(value)
      if value > int(tree[base + leftIndex]): tree[base + leftIndex] = int32(value)
      leftIndex += 1
    if (rightIndex and 1) == 1:
      rightIndex -= 1
      if value > int(tag[base + rightIndex]): tag[base + rightIndex] = int32(value)
      if value > int(tree[base + rightIndex]): tree[base + rightIndex] = int32(value)
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  leftIndex = startLeft
  rightIndex = startRight
  for level in 1 .. treeDepth:
    if ((leftIndex shr level) shl level) != leftIndex:
      pullSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pullSlot(tag, tree, base, (rightIndex - 1) shr level)
```

The first loop pushes pending tags down the two boundary paths.
The middle loop raises the covered nodes, and the last loop rebuilds the maxima above them.

**Range best.** The same walk returns the highest value over a depth range.

```nim
proc bestRange(tag, tree: var seq[int32], base, queryLow, queryHigh: int): int =
  var leftIndex = queryLow + gridSize
  var rightIndex = queryHigh + gridSize
  for level in countdown(treeDepth, 1):
    if ((leftIndex shr level) shl level) != leftIndex:
      pushSlot(tag, tree, base, leftIndex shr level)
    if ((rightIndex shr level) shl level) != rightIndex:
      pushSlot(tag, tree, base, (rightIndex - 1) shr level)
  var highest = 0
  while leftIndex < rightIndex:
    if (leftIndex and 1) == 1:
      if int(tree[base + leftIndex]) > highest:
        highest = int(tree[base + leftIndex])
      leftIndex += 1
    if (rightIndex and 1) == 1:
      rightIndex -= 1
      if int(tree[base + rightIndex]) > highest:
        highest = int(tree[base + rightIndex])
    leftIndex = leftIndex shr 1
    rightIndex = rightIndex shr 1
  return highest
```

Pushing before reading exposes tags that a parent still hides.
Every read value belongs to the requested depth range, so the maximum is exact.

**Rectangle query and update.** The outer length tree splits the footprint and drives both inner trees.

```nim
proc raiseRectangle(node, lowEdge, highEdge, queryLeft, queryRight,
                    queryTop, queryBottom, value: int) =
  if queryRight <= lowEdge or queryLeft >= highEdge:
    return
  let base = node * nodeStride
  raiseRange(supportTag, supportMax, base, queryTop, queryBottom, value)
  if queryLeft <= lowEdge and highEdge <= queryRight:
    raiseRange(coverTag, coverMax, base, queryTop, queryBottom, value)
    return
  let middleEdge = (lowEdge + highEdge) div 2
  raiseRectangle(2 * node, lowEdge, middleEdge, queryLeft, queryRight,
                 queryTop, queryBottom, value)
  raiseRectangle(2 * node + 1, middleEdge, highEdge, queryLeft, queryRight,
                 queryTop, queryBottom, value)

proc bestRectangle(node, lowEdge, highEdge, queryLeft, queryRight,
                   queryTop, queryBottom: int): int =
  if queryRight <= lowEdge or queryLeft >= highEdge:
    return 0
  let base = node * nodeStride
  if queryLeft <= lowEdge and highEdge <= queryRight:
    return bestRange(supportTag, supportMax, base, queryTop, queryBottom)
  var highest = bestRange(coverTag, coverMax, base, queryTop, queryBottom)
  let middleEdge = (lowEdge + highEdge) div 2
  let other = bestRectangle(2 * node, lowEdge, middleEdge, queryLeft, queryRight,
                            queryTop, queryBottom)
  if other > highest:
    highest = other
  let last = bestRectangle(2 * node + 1, middleEdge, highEdge, queryLeft, queryRight,
                           queryTop, queryBottom)
  if last > highest:
    highest = last
  return highest
```

Every visited outer node raises its support tree, and fully covered nodes also raise the cover tree.
A query takes cover values from the nodes it passes and support values from the nodes it fully covers.

**Block loop and output.** Each block reads its footprint, queries support, and writes the new height.

```nim
for blockIndex in 0 .. blockCount - 1:
  let blockLength = nextInt(inputData, scanPos)
  let blockDepth = nextInt(inputData, scanPos)
  let blockHeight = nextInt(inputData, scanPos)
  let startX = nextInt(inputData, scanPos)
  let startY = nextInt(inputData, scanPos)
  let supportHeight = bestRectangle(1, 0, gridSize, startX, startX + blockLength,
                                    startY, startY + blockDepth)
  raiseRectangle(1, 0, gridSize, startX, startX + blockLength,
                 startY, startY + blockDepth, supportHeight + blockHeight)

appendOutput($(int(supportMax[nodeStride + 1])))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The support root over the full length range is the tallest point after every block has landed.

## Complexity

Each block touches one outer path of about `2 * treeDepth` nodes, and each inner operation touches the same order.

| phase | time | space |
|---|---|---|
| input read | one pass over `5N + 3` integers | one input string |
| support query | O(log^2 gridSize) tag reads | four int32 arrays |
| landing update | O(log^2 gridSize) tag writes | four int32 arrays |
| output | one line | block buffer |

The phase table shows that queries and updates dominate for large `N`.

| measure | Big O |
|---|---|
| time | O(N * log^2(D+S)) |
| space | O(gridSize^2) |

Scanning each footprint cell costs O(d*s*N) and reaches two times ten to the ten cell writes. Nested lazy trees replace that scan with about a hundred tag writes per block.
