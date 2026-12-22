# RS2D — Happiness at the lowest cost (SPOJ)

<https://www.spoj.com/problems/RS2D/>

## Problem

Each instance gives a directed map of one-way streets with positive toll costs between points numbered `1` through `N`. Compute the minimum total cost to travel from point `1` to point `N` for each instance.

The input starts with `K`, the number of instances. Each instance gives `N` and `M`, followed by `M` triples `A`, `B`, and `C` for one-way streets. For each instance, print `Rafael will find his love for P RS2D.` where `P` is the minimum total cost.

The bounds from the statement:

| Item | Bound |
|---|---|
| Instances (`K`) | `1 <= K <= 20` |
| Points (`N`) | `1 <= N <= 10^6` |
| Streets (`M`) | `1 <= M <= 10^6` |
| Street cost (`C`) | `1 <= C <= 10^6` |
| Judge limit | `0.100 s`, `1536 MB`, `50000 B` |

The large `N` and `M` bounds under a `100 ms` limit require fast input scanning, flat arrays, and a low-overhead shortest path search.

The sample input and output:

```
2
6 9
1 2 7
1 5 14
1 3 9
2 4 15
2 3 10
3 5 2
3 4 11
5 6 9
4 6 6
5 7
1 2 1
1 3 5
2 4 2
3 4 2
3 5 3
2 5 3
4 5 1
```

```
Rafael will find his love for 20 RS2D.
Rafael will find his love for 4 RS2D.
```

## Idea

Imagine ripples expanding from point `1` where the cheapest unvisited point always settles next. That drives Dijkstra's algorithm with a flat 4-ary min-heap (four children per parent). Edges live in a forward-star array (linked indices stored flat).

Each edge is checked once, and each vertex settles once at a total cost of `O((N + M) log N)` per instance. A naive scan for the next closest vertex costs `O(N^2)` and exceeds the time limit for large `N`.

Stamp counters mark active vertices per instance so arrays stay reusable across cases without clearing them.

## Why It Works

Three facts prove the answer is exact and fast.

1. Every street has a positive cost (`C >= 1`), so a later path through an unsettled vertex cannot beat the smallest distance in the heap.
2. When `topNode` equals `targetNode`, its popped distance `topDist` is final, and the loop stops immediately.
3. Checking `topDist != distValue[topNode]` skips outdated heap entries without needing a decrease-key operation.

The main arrays and their roles:

| Name | Meaning |
|---|---|
| `headEdge`, `headStamp` | Head edge index for each vertex and the stamp marking active entries |
| `edgeTo`, `edgeNext`, `edgeCost` | Flat forward-star storage for directed edges and costs |
| `distValue`, `distStamp` | Best 64-bit distance found per vertex and its active stamp |
| `heapNode`, `heapDist` | Parallel arrays holding the 4-ary min-heap entries |

Parallel flat arrays keep every lookup inside contiguous memory and avoid per-vertex allocations.

The script-traced execution on the first sample instance:

```
Start: dist[1] = 0, heap = [(0, 1)]
Pop (0, 1): finalize dist[1] = 0
  Relax: dist[2]=7, dist[5]=14, dist[3]=9
Pop (7, 2): finalize dist[2] = 7
  Relax: dist[4]=22
Pop (9, 3): finalize dist[3] = 9
  Relax: dist[5]=11, dist[4]=20
Pop (11, 5): finalize dist[5] = 11
  Relax: dist[6]=20
Pop (14, 5): stale, skip
Pop (20, 4): finalize dist[4] = 20
Pop (20, 6): finalize dist[6] = 20
Reached node 6 with cost 20.
```

Popping node `6` with cost `20` produces `Rafael will find his love for 20 RS2D.`, matching the sample.

A path can cross up to `N - 1` edges costing `10^6`, giving up to `10^12`. Storing `distValue` and `heapDist` as 64-bit integers prevents 32-bit overflow.

## Code

**Fast chunked input scanner.** This block reads stdin in 1 MiB chunks and parses non-negative integers by byte code.

```nim
var inputBuffer: array[inputChunkBytes, char]
var inputPos = 0
var inputEnd = 0

proc refillBuffer() =
  inputEnd = stdin.readBuffer(addr inputBuffer[0], inputChunkBytes)
  inputPos = 0

proc nextInt(): int {.inline.} =
  var pos = inputPos
  var limit = inputEnd
  while true:
    if pos >= limit:
      refillBuffer()
      pos = 0
      limit = inputEnd
      if limit == 0:
        inputPos = 0
        return 0
    let code = int(inputBuffer[pos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    pos += 1
  var value = 0
  while true:
    if pos >= limit:
      refillBuffer()
      pos = 0
      limit = inputEnd
      if limit == 0:
        inputPos = 0
        return value
    let code = int(inputBuffer[pos])
    if code < firstDigitValue or code > lastDigitValue:
      inputPos = pos
      return value
    value = value * 10 + code - firstDigitValue
    pos += 1
```

Reading fixed chunks avoids one system call per line and handles blank lines, tabs, and CRLF endings. Accumulating `value` across refills handles numbers split between two chunks. Each input byte is visited once.

**Forward-star graph loading.** This block reads all `M` directed edges into parallel arrays tagged with `currentStamp`.

```nim
  let nodeCount = nextInt()
  let edgeCount = nextInt()
  currentStamp += 1
  ensureNodes(nodeCount)
  ensureEdges(edgeCount)
  for edgeIndex in 0..<edgeCount:
    let fromNode = int32(nextInt())
    let toNode = int32(nextInt())
    let travelCost = int32(nextInt())
    edgeTo[edgeIndex] = toNode
    edgeCost[edgeIndex] = travelCost
    if headStamp[fromNode] == currentStamp:
      edgeNext[edgeIndex] = headEdge[fromNode]
    else:
      edgeNext[edgeIndex] = -1'i32
      headStamp[fromNode] = currentStamp
    headEdge[fromNode] = int32(edgeIndex)
```

Checking `headStamp[fromNode] == currentStamp` avoids zeroing the vertex arrays between instances. When `nodeCount` equals `1`, the edges still get consumed so the next instance stays aligned. Loading runs in `O(M)` time.

**4-ary heap extraction.** This block pops the smallest distance entry and sifts the last element down through up to four children.

```nim
  while heapSize > 0:
    let topNode = heapNode[0]
    let topDist = heapDist[0]
    heapSize -= 1
    if heapSize > 0:
      let lastNode = heapNode[heapSize]
      let lastDist = heapDist[heapSize]
      var hole = 0
      while true:
        let firstChild = (hole shl heapShift) + 1
        if firstChild >= heapSize:
          break
        var bestChild = firstChild
        var bestDist = heapDist[firstChild]
        if firstChild + 1 < heapSize and heapDist[firstChild + 1] < bestDist:
          bestDist = heapDist[firstChild + 1]
          bestChild = firstChild + 1
        if firstChild + 2 < heapSize and heapDist[firstChild + 2] < bestDist:
          bestDist = heapDist[firstChild + 2]
          bestChild = firstChild + 2
        if firstChild + 3 < heapSize and heapDist[firstChild + 3] < bestDist:
          bestDist = heapDist[firstChild + 3]
          bestChild = firstChild + 3
        if lastDist <= bestDist:
          break
        heapNode[hole] = heapNode[bestChild]
        heapDist[hole] = bestDist
        hole = bestChild
      heapNode[hole] = lastNode
      heapDist[hole] = lastDist
```

Using `heapShift = 2` cuts heap height in half compared to a binary heap and reduces cache misses. The bounds checks skip missing children at the bottom row. Each pop takes `O(log_4 (M + 1))` steps.

**Stale filtering and edge relaxation.** This block skips outdated pops, stops at `targetNode`, and pushes strictly shorter paths.

```nim
    if topDist != distValue[topNode]:
      continue
    if topNode == targetNode:
      answerCost = topDist
      break
    if headStamp[topNode] != currentStamp:
      continue
    var edgeIndex = headEdge[topNode]
    while edgeIndex >= 0'i32:
      let neighbor = edgeTo[edgeIndex]
      let candidateDist = topDist + int64(edgeCost[edgeIndex])
      if distStamp[neighbor] != currentStamp or candidateDist < distValue[neighbor]:
        distStamp[neighbor] = currentStamp
        distValue[neighbor] = candidateDist
        var hole = heapSize
        heapSize += 1
        while hole > 0:
          let parent = (hole - 1) shr heapShift
          if candidateDist >= heapDist[parent]:
            break
          heapNode[hole] = heapNode[parent]
          heapDist[hole] = heapDist[parent]
          hole = parent
        heapNode[hole] = neighbor
        heapDist[hole] = candidateDist
      edgeIndex = edgeNext[edgeIndex]
```

Short-circuiting `distStamp[neighbor] != currentStamp` ensures stale distances from earlier instances are never read. Each edge causes at most one heap push, so `heapNode` of length `edgeCount + 2` never overflows. Checking `topNode == targetNode` exits before exploring edges past the destination.

**Buffered output.** This block appends the formatted sentence and flushes in 256 KiB blocks.

```nim
  outputBuffer.add outputPrefix
  outputBuffer.add $answerCost
  outputBuffer.add outputSuffix
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

A final `flushOutput()` after the instance loop emits any remaining lines in one write. This keeps output work at `O(K)` bytes with minimal system calls.

## Complexity

One table breaks down time and space per phase for a single instance.

| Phase | Time | Space |
|---|---|---|
| Input read and graph load | `O(M)` | `O(N + M)` |
| 4-ary heap Dijkstra | `O((N + M) log N)` | `O(N + M)` |
| Output write | `O(1)` per instance | `O(1)` block buffer |

Total arrays grow once to the largest `N` and `M` seen across all `K` instances and stay reused.

The overall asymptotic bounds across `K` instances:

| Measure | Big O |
|---|---|
| Time | `O(sum((N + M) log N))` |
| Space | `O(max(N) + max(M))` |

Naive vertex scanning costs `O(N^2)` per instance, while the 4-ary heap scales linearly up to a log factor.
