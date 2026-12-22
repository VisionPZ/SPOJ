# SPACEBRG — Space Bridges (SPOJ)

https://www.spoj.com/problems/SPACEBRG/

## Problem

Given two trees of sizes `n` and `m`, we connect them with one bridge between any vertex `x` in the first tree and any vertex `y` in the second tree. The value of bridge `(x, y)` is the longest simple path that starts in one tree and ends in the other. Sum the values over all `n * m` possible bridges.

Input begins with `T`, the number of test cases. Each case gives `n` and `m`, then `n - 1` edges for the first tree, then `m - 1` edges for the second tree. Output one line per case in the format `Case k: total`.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 20` |
| Tree sizes `n, m` | `1 <= n, m <= 100,000` |
| Vertex labels | `1 .. n` and `1 .. m` |
| Maximum answer | `1,500,000,000,000,000` (16 digits) |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest answer exceeds signed 32-bit math but fits inside a signed 64-bit integer.

Sample input:

```text
2
2 4
2 1
2 3
3 1
3 4
2 1
2 1
```

Sample output:

```text
Case 1: 30
Case 2: 4
```

## Idea

Checking every bridge separately wastes work because the two trees never interact inside the distance term, like computing two price lists before multiplying them together. For bridge `(x, y)`, the farthest vertex across the bridge is the farthest vertex from `x` in tree 1 plus the bridge edge plus the farthest vertex from `y` in tree 2. That splits the double sum into one eccentricity (maximum distance to any node in the same tree) sum per tree.

Three breadth-first searches (BFS) find all eccentricities of a tree in `O(n)` time and `O(n)` memory. A direct all-pairs check takes `O(n * m + n^2 + m^2)` time, which fails when `n` and `m` reach `100,000`.

## Why It Works

1. Adding one bridge `(x, y)` between two trees forms one larger tree. Every simple path between a vertex `u` in tree 1 and a vertex `v` in tree 2 must cross `(x, y)`.
2. The length of that path is `dist1(u, x) + 1 + dist2(y, v)`. Because `u` and `v` vary independently, the maximum equals `ecc1(x) + 1 + ecc2(y)`.
3. Summing over all `n * m` pairs gives `m * sumEcc1 + n * sumEcc2 + n * m`.
4. In any tree, a BFS from an arbitrary vertex ends at some vertex `endFirst` that lies at one end of a longest path (diameter).
5. A second BFS from `endFirst` records `distFirst[v]` for every vertex and ends at the opposite endpoint `endSecond`.
6. Every vertex reaches its farthest partner at either `endFirst` or `endSecond`, so `ecc[v] = max(distFirst[v], distSecond[v])`.
7. A third BFS from `endSecond` computes `distSecond[v]` and adds `max(distFirst[v], distSecond[v])` into `sumEcc` without storing a second distance array.

This table defines each term in the final strength formula.

| Term | Meaning |
| --- | --- |
| `n`, `m` | Vertex counts of the first and second trees |
| `ecc1(x)` | Maximum distance from vertex `x` inside tree 1 |
| `ecc2(y)` | Maximum distance from vertex `y` inside tree 2 |
| `sumEcc1` | Sum of `ecc1(x)` over all `x` from `1` to `n` |
| `sumEcc2` | Sum of `ecc2(y)` over all `y` from `1` to `m` |
| `strength` | `m * sumEcc1 + n * sumEcc2 + n * m` |

Each tree contributes only its node count and its eccentricity sum.

Worked trace for Sample 1 (`n = 2`, `m = 4`):

```text
Tree 1 edges: (2, 1)
  Pass 1 from 1: queue [1, 2], endFirst = 2
  Pass 2 from 2: distFirst = {2: 0, 1: 1}, endSecond = 1
  Pass 3 from 1: distSecond = {1: 0, 2: 1}
  ecc1: {1: 1, 2: 1}, sumEcc1 = 2

Tree 2 edges: (2, 3), (3, 1), (3, 4)
  Pass 1 from 1: queue [1, 3, 2, 4], endFirst = 4
  Pass 2 from 4: distFirst = {4: 0, 3: 1, 2: 2, 1: 2}, endSecond = 1
  Pass 3 from 1: distSecond = {1: 0, 3: 1, 2: 2, 4: 2}
  ecc2: {1: 2, 2: 2, 3: 1, 4: 2}, sumEcc2 = 7

strength = 4 * 2 + 2 * 7 + 2 * 4 = 8 + 14 + 8 = 30
```

When a tree has one vertex (`n = 1` or `m = 1`), its eccentricity sum is `0`, as in Sample 2 where `1 * 2 + 2 * 0 + 2 * 1 = 4`.

## Code

Compiler pragmas and fixed global arrays eliminate runtime checks and avoid per-case heap allocations.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxNodes = 100000
  maxAdj = 200000
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
```

Setting `flushMargin = 64` leaves room for a full output line before flushing the 256 KiB buffer.

The input scanner reads stdin in 256 KiB chunks and parses unsigned integers without creating token strings.

```nim
proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Checking `ch > ' '` skips spaces, tabs, carriage returns, and blank lines. Stopping when `nextByte` returns false handles input with no trailing newline.

The solver builds a flat adjacency list (compressed sparse row format) for one tree, clearing only indices `1 .. nodeCount`.

```nim
proc sumEccentricities(nodeCount: int): int64 =
  if nodeCount <= 1:
    return 0'i64
  for nodeIdx in 1 .. nodeCount:
    degree[nodeIdx] = 0'i32
  let edgeCount = nodeCount - 1
  for edgeIdx in 0 ..< edgeCount:
    var nodeU = 0
    var nodeV = 0
    discard readNextInt(nodeU)
    discard readNextInt(nodeV)
    edgeU[edgeIdx] = int32(nodeU)
    edgeV[edgeIdx] = int32(nodeV)
    inc degree[nodeU]
    inc degree[nodeV]

  var offset = 0'i32
  for nodeIdx in 1 .. nodeCount:
    headOffset[nodeIdx] = offset
    writePos[nodeIdx] = offset
    offset += degree[nodeIdx]
  headOffset[nodeCount + 1] = offset

  for edgeIdx in 0 ..< edgeCount:
    let nodeU = int(edgeU[edgeIdx])
    let nodeV = int(edgeV[edgeIdx])
    let posU = int(writePos[nodeU])
    adjList[posU] = int32(nodeV)
    writePos[nodeU] = int32(posU + 1)
    let posV = int(writePos[nodeV])
    adjList[posV] = int32(nodeU)
    writePos[nodeV] = int32(posV + 1)
```

Returning early on `nodeCount <= 1` handles single-node trees with zero edges. Building the flat list costs `O(nodeCount)` time and avoids dynamic vectors or recursion.

Three iterative BFS loops use `parentNode` to avoid revisiting the parent, so no visited array needs clearing.

```nim
  parentNode[1] = 0'i32
  queueNode[0] = 1'i32
  var headIdx = 0
  var tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        queueNode[tailIdx] = nextNode
        inc tailIdx
    inc headIdx
  let endFirst = int(queueNode[tailIdx - 1])

  parentNode[endFirst] = 0'i32
  distFirst[endFirst] = 0'i32
  queueNode[0] = int32(endFirst)
  queueDist[0] = 0'i32
  headIdx = 0
  tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let nextDist = queueDist[headIdx] + 1'i32
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        distFirst[nextIdx] = nextDist
        queueNode[tailIdx] = nextNode
        queueDist[tailIdx] = nextDist
        inc tailIdx
    inc headIdx
  let endSecond = int(queueNode[tailIdx - 1])

  var sumEcc = int64(distFirst[endSecond])
  parentNode[endSecond] = 0'i32
  queueNode[0] = int32(endSecond)
  queueDist[0] = 0'i32
  headIdx = 0
  tailIdx = 1
  while headIdx < tailIdx:
    let currNode = int(queueNode[headIdx])
    let currParent = parentNode[currNode]
    let nextDist = queueDist[headIdx] + 1'i32
    let startEdge = int(headOffset[currNode])
    let endEdge = int(headOffset[currNode + 1])
    for adjIdx in startEdge ..< endEdge:
      let nextNode = adjList[adjIdx]
      if nextNode != currParent:
        let nextIdx = int(nextNode)
        parentNode[nextIdx] = int32(currNode)
        let firstDist = distFirst[nextIdx]
        if nextDist > firstDist:
          sumEcc += int64(nextDist)
        else:
          sumEcc += int64(firstDist)
        queueNode[tailIdx] = nextNode
        queueDist[tailIdx] = nextDist
        inc tailIdx
    inc headIdx
  result = sumEcc
```

In an unweighted BFS, the last vertex pushed into `queueNode` always achieves the maximum distance from the start. Initializing `sumEcc` to `distFirst[endSecond]` includes the starting vertex of the third pass, and each pass visits every vertex and directed edge once.

The driver combines both eccentricity sums using 64-bit arithmetic and flushes the output buffer once at the end.

```nim
proc main() =
  var testCount = 0
  if not readNextInt(testCount):
    return
  for caseNum in 1 .. testCount:
    var nodeCountFirst = 0
    var nodeCountSecond = 0
    discard readNextInt(nodeCountFirst)
    discard readNextInt(nodeCountSecond)
    let sumEccFirst = sumEccentricities(nodeCountFirst)
    let sumEccSecond = sumEccentricities(nodeCountSecond)
    let strength = int64(nodeCountSecond) * sumEccFirst +
                   int64(nodeCountFirst) * sumEccSecond +
                   int64(nodeCountFirst) * int64(nodeCountSecond)
    writeCaseLine(caseNum, strength)
  flushOutput()

main()
```

Casting counts to `int64` prevents 32-bit overflow when multiplying `100,000` by eccentricity sums near `7.5 * 10^9`.

## Complexity

Let `S` be the sum of `n + m` across all `T` test cases, and let `B` be the total input size in bytes.

This table lists time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Build flat adjacency lists | `O(S)` | `O(max(n, m))` |
| Three BFS passes per tree | `O(S)` | `O(max(n, m))` |
| Format and flush output | `O(T)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(B + S)` | `O(max(n, m))` |

Evaluating every bridge pair directly needs `O(n * m)` time per case, while this reduction runs in linear time over the input size with fixed memory under `5 MB`.
