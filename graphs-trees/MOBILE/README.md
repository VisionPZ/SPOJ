# MOBILE — Mobile (SPOJ)

<https://www.spoj.com/problems/MOBILE/>

## Problem

Manfred hangs CDs from horizontal bars. Every CD hangs at the same height. For each pair of CDs he writes down the height of the lowest bar that holds both of them. The input gives that table of heights, and the task is to decide whether some mobile can produce exactly this table.

Input holds several matrices back to back. Each matrix starts with its size n on a line, then n lines with n heights each. A line with a single 0 ends the file.

Output is one line per matrix, `true` if a mobile exists, `false` otherwise.

A table describes a mobile exactly when it is a distance table at all - symmetric, with a zero diagonal, since a CD's height above itself is zero - and is an **ultrametric**: for every three CDs, the two largest of their three heights are equal. The program checks the diagonal and the symmetry first and reports `false` when either fails.

The table lists every bound the statement gives.

| Item | Value |
|---|---|
| Matrices per file | several, ended by a 0 size |
| Matrix size n | 1 to 2048 |
| Height entries | 1 to 2047 |
| Diagonal entries | present; must be 0 |
| Time limit | 3.545 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Only the count of matrices is open, so each matrix is handled in O(n²).

Sample, verbatim from the statement:

```
5
0 1 1 1 3
1 0 1 1 3
1 1 0 1 3
1 1 1 0 3
3 3 3 3 0
3
0 1 2
1 0 3
2 3 0
3
1 1 1
1 0 2
1 1 0
0
```

The three answers are `true`, `false`, `false`. The last matrix already fails on its diagonal, which holds 1s and a 2; CDs 1, 2 and 3 also have heights 1, 1 and 2, whose two largest differ.

## Idea

A mobile is a set of nested groups, like folders inside folders. A bar is a folder, and two CDs share a folder only when they hang under the same bar. The height of their lowest shared bar is the depth of their deepest shared folder.

The trick is to never touch a triple. Build a minimum spanning tree of the complete graph whose edge between two CDs weighs their written height. Then read the largest edge on the tree path between each pair. The table is realizable when that largest edge equals the written height for every pair.

The work is n² steps for the tree, n² steps for the path check and n² cells to read, so O(n²) per matrix. Checking every triple instead costs n³/6 steps, which is 1.4 billion triples at n = 2048, far too many for the limit.

## Why It Works

1. A real table is symmetric with a zero diagonal, and in a rooted tree three leaves have three lowest common ancestors with two of those nodes the same. So the two largest of the three heights are equal, and the rule above is necessary.
2. The same rule is a strong triangle inequality: D[i][j] ≤ max(D[i][k], D[k][j]) for every CD k. Chaining it along a route i = v0, v1, ..., vm = j gives D[i][j] ≤ the largest edge on that route.
3. A minimum spanning tree realizes the cheapest route. The largest edge on its path from i to j is the smallest bottleneck any route can offer.
4. Points 2 and 3 fix the test. A realizable matrix passes it, because no route beats the direct pair. A matrix that passes it obeys the rule of point 1, so it is realizable.

The table names the objects of the test.

| Term | Meaning |
|---|---|
| D[i][j] | written height of the lowest bar above CDs i and j |
| T | minimum spanning tree of the complete graph weighted by D |
| pathMax(i, j) | largest edge on the T path from i to j |
| test | D[i][j] = pathMax(i, j) for every pair |

The test compares one number per pair, so it costs one pass over the matrix.

The first sample matrix makes the test concrete. Prim grows the tree from CD 1 and adds edges 1-2 at 1, 1-3 at 1, 1-4 at 1 and 1-5 at 3.

| Pair | Tree path | Largest edge | D[i][j] |
|---|---|---|---|
| 2 and 3 | 2-1-3 | 1 | 1 |
| 2 and 5 | 2-1-5 | 3 | 3 |
| 3 and 4 | 3-1-4 | 1 | 1 |
| 4 and 5 | 4-1-5 | 3 | 3 |

Every pair matches, so the first matrix answers `true`. The second matrix fails the same test. Its cheapest tree forces a largest edge of 3 between CDs 2 and 3, while the table says 1.

## Code

Input: one bulk read. `1 shl 17` is 128 KiB, the flush point. `1 shl 30` is a sentinel above every real height.

```nim
const flushBlockBytes = 1 shl 17
const infiniteWeight = 1 shl 30

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Parse integers by hand. The first loop skips spaces, tabs, CR and LF, so every line shape reads the same. The second loop builds the value and allocates nothing.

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

Output: one buffer, flushed in blocks. `setLen 0` reuses the string, and the flush keeps the write calls few.

```nim
proc flushBuffer() =
  stdout.write outputBuffer
  outputBuffer.setLen 0

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer()
```

Load one matrix into a flat array. Reject it when the diagonal is not zero or when it is not symmetric, then copy the upper triangle onto the lower one: the height of a pair is symmetric, so one copy makes every later step read a single index.

```nim
  let matrixSize = nextInt(inputData, scanPos)
  if matrixSize == 0:
    break
  let cellCount = matrixSize * matrixSize
  if distances.len < cellCount:
    distances.setLen(cellCount)
  for cellIndex in 0 .. cellCount - 1:
    distances[cellIndex] = nextInt(inputData, scanPos)
  var isUltrametric = true
  for rowIndex in 0 .. matrixSize - 1:
    let rowOffset = rowIndex * matrixSize
    if distances[rowOffset + rowIndex] != 0:
      isUltrametric = false
    for colIndex in rowIndex + 1 .. matrixSize - 1:
      if distances[rowOffset + colIndex] != distances[colIndex * matrixSize + rowIndex]:
        isUltrametric = false
  for rowIndex in 0 .. matrixSize - 1:
    let rowOffset = rowIndex * matrixSize
    for colIndex in rowIndex + 1 .. matrixSize - 1:
      distances[colIndex * matrixSize + rowIndex] = distances[rowOffset + colIndex]
```

Build the minimum spanning tree. `bestWeight` holds the cheapest edge from each outside CD. The outer loop runs n times and both inner loops run n times, so the phase is O(n²).

```nim
  bestWeight[0] = 0
  treeParent[0] = -1
  for step in 0 .. matrixSize - 1:
    var picked = -1
    var pickedWeight = infiniteWeight
    for vertex in 0 .. matrixSize - 1:
      if not inTree[vertex] and bestWeight[vertex] < pickedWeight:
        pickedWeight = bestWeight[vertex]
        picked = vertex
    inTree[picked] = true
    let pickedRow = picked * matrixSize
    for vertex in 0 .. matrixSize - 1:
      if not inTree[vertex]:
        let weight = distances[pickedRow + vertex]
        if weight < bestWeight[vertex]:
          bestWeight[vertex] = weight
          treeParent[vertex] = picked
```

Store the tree as flat edge lists. Each tree edge becomes two directed edges, and `edgeHead` starts every list at -1.

```nim
  for vertex in 1 .. matrixSize - 1:
    let parent = treeParent[vertex]
    let weight = distances[parent * matrixSize + vertex]
    edgeTarget[freeEdge] = vertex
    edgeWeight[freeEdge] = weight
    edgeNext[freeEdge] = edgeHead[parent]
    edgeHead[parent] = freeEdge
    freeEdge += 1
    edgeTarget[freeEdge] = parent
    edgeWeight[freeEdge] = weight
    edgeNext[freeEdge] = edgeHead[vertex]
    edgeHead[vertex] = freeEdge
    freeEdge += 1
```

Compare every pair with its tree path. One walk per source carries the running maximum on a stack of at most n entries. A single mismatch ends the matrix early.

```nim
  for source in 0 .. matrixSize - 1:
    if not isUltrametric:
      break
    let sourceRow = source * matrixSize
    var stackSize = 1
    stackNode[0] = source
    stackPrevious[0] = -1
    stackMaximum[0] = 0
    while stackSize > 0:
      stackSize -= 1
      let vertex = stackNode[stackSize]
      let previous = stackPrevious[stackSize]
      let pathMaximum = stackMaximum[stackSize]
      if vertex != source and distances[sourceRow + vertex] != pathMaximum:
        isUltrametric = false
        break
      var edge = edgeHead[vertex]
      while edge >= 0:
        let target = edgeTarget[edge]
        if target != previous:
          let weight = edgeWeight[edge]
          var nextMaximum = pathMaximum
          if weight > nextMaximum:
            nextMaximum = weight
          stackNode[stackSize] = target
          stackPrevious[stackSize] = vertex
          stackMaximum[stackSize] = nextMaximum
          stackSize += 1
        edge = edgeNext[edge]
```

Append one word per matrix. The closing flush ships the tail of the buffer.

```nim
  if isUltrametric:
    appendOutput("true\n")
  else:
    appendOutput("false\n")
flushBuffer()
```

## Complexity

Each phase touches the matrix a fixed number of times.

| Phase | Time | Space |
|---|---|---|
| Read, validate and mirror | O(n²) | O(n²) |
| Build tree | O(n²) | O(n) |
| Compare all pairs | O(n²) | O(n) |
| Answer | O(1) | O(1) |

Total: O(n²) time and O(n²) space per matrix. The triple check needs O(n³) time, which is 1.4 billion triples at n = 2048. The tree check stays at a few passes over the n² cells.
