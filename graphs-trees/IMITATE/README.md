# IMITATE — Imitation (SPOJ)

Problem URL: https://www.spoj.com/problems/IMITATE/

## Problem

You are given a directed graph of `N` joints and `M` ordered pairs `(X, Y)`. Its correlation contains every ordered pair of distinct joints `(u, v)` where a directed path runs from `u` to `v`.

Find the minimum and maximum number of directed edges in a simple graph on the same `N` joints that produces the exact same correlation.

### Input

- Line 1 holds the test-case count `T`.
- Each test case starts with two integers `N` and `M`.
- The next `M` lines each hold two integers `Xi` and `Yi` from `1` to `N`.

### Output

For each test case `i` (starting at `1`), print `Case #i: minEdges maxEdges` on its own line.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | About `100` |
| Joints `N` | `1 <= N <= 1000` |
| Ordered pairs `M` | `0 <= M <= 10000` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

Self-loops and duplicate pairs do not add extra correlation entries.

### Sample

Input:

```text
3
3 3
1 2
2 3
1 3
3 3
1 2
2 3
3 1
9 9
1 2
2 3
3 1
4 5
5 6
6 4
7 8
8 9
9 7
```

Output:

```text
Case #1: 2 3
Case #2: 3 6
Case #3: 9 18
```

## Idea

Think of merging each mutually reachable group into one city block and keeping only the essential one-way roads between blocks.

Group the graph into strongly connected components (maximal sets where every vertex reaches every other vertex). Shrink each component into one node to form a directed acyclic graph (a graph with no cycles).

The program uses iterative Tarjan's algorithm to build components in sink-to-source order. It sorts unique cross-component edges in descending target order and sweeps 64-bit reachability masks from sinks to sources.

Each irredundant road adds `1` to the minimum, and every reachable vertex adds to the maximum. A naive vertex-by-vertex transitive closure repeats work on large cycles and slows down on dense graphs.

Combining component contraction with 64-bit masks solves every test case in milliseconds.

## Why It Works

1. Two graphs share the same correlation if and only if they have the same strongly connected components and the same reachability between components.
2. Self-loops `(u, u)` and duplicate edges do not change reachability, so the loader skips self-loops and deduplicates cross-component edges.
3. Inside a component of size `s`, a single directed cycle needs `s` edges when `s >= 2` and `0` edges when `s == 1`.
4. Cross-component edges never help form a cycle inside a component because the contracted graph has no cycles.
5. The contracted graph has a unique transitive reduction (smallest edge subset with the same reachability), and each kept edge needs `1` representative pair.
6. Tarjan's algorithm finishes sink components first, so every cross-component edge `u -> v` satisfies `u > v`.
7. When outgoing targets of component `u` are visited in strictly descending order, a target `v` is redundant if and only if `v` already sits in `reach[u]`.
8. The maximum graph contains all pairs in the correlation, giving `size[u] * (reachNodeCount[u] - 1)` pairs from each component `u`.

This table defines the main terms used in the program.

| Term | Meaning |
| --- | --- |
| `compCount` | Number of strongly connected components `K` |
| `compSize[c]` | Vertex count inside component `c` |
| `condHead[c]` | Linked list of unique targets leaving `c`, sorted descending |
| `reach` | Flat 64-bit matrix where bit `t` marks `c` reaches `t` |
| `nonSingletonMask` | Bitmask of components with `compSize[c] > 1` |

Every variable holds one flat array value with zero per-case heap churn.

### Worked Example

Consider `N = 5` with edges `(1, 2), (2, 3), (3, 2), (3, 4), (4, 5), (5, 4), (1, 4), (1, 5), (2, 5)`. Tarjan's algorithm produces three components in sink-to-source order.

This table traces each component as the sweep runs from sink `0` to source `2`.

| Component | Vertices | `compSize` | Descending targets | Kept roads | `reachNodeCount` |
| --- | --- | --- | --- | --- | --- |
| `0` | `{4, 5}` | `2` | none | `0` | `2` |
| `1` | `{2, 3}` | `2` | `0` | `1` (`1 -> 0`) | `4` |
| `2` | `{1}` | `1` | `1, 0` | `1` (`2 -> 1`) | `5` |

When component `2` inspects target `0`, bit `0` is already set from `reach[1]`, so road `2 -> 0` is skipped.

Cycle edges total `2 + 2 + 0 = 4`, and kept cross-component roads total `1 + 1 = 2`, so `minPairs = 6`.

Reachable pairs total `2*(2-1) + 2*(4-1) + 1*(5-1) = 2 + 6 + 4 = 12`, so `maxPairs = 12`.

## Code

### Bulk Input and Bit Helpers

The helpers compute trailing-zero index and set-bit count on 64-bit masks while reading stdin into one flat buffer.

```nim
proc ctz64(word: uint64): int =
  let isolated = word and (0'u64 - word)
  ctzTable[int((isolated * debruijn64) shr 58)]

proc popcount64(word: uint64): int =
  var bits = word
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  int((bits * 0x0101010101010101'u64) shr 56)

proc readAllInput(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == buffer.len:
      buffer.setLen(buffer.len * 2)
    let freeBytes = buffer.len - totalBytes
    let gotBytes = readBuffer(stdin, addr buffer[totalBytes], freeBytes)
    if gotBytes <= 0:
      break
    totalBytes += gotBytes
  buffer.setLen(totalBytes)
  buffer
```

- `0'u64 - word` uses unsigned wrapping subtraction to isolate the lowest set bit without signed overflow.
- `readAllInput` doubles one buffer until EOF, handling arbitrary line lengths and missing trailing newlines.
- Cost is `O(inputBytes)` time and memory.

### Fast Integer Scanner

`nextInt` skips whitespace and reads non-negative integers by byte offset without splitting strings.

```nim
proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10 + digitValue
    inc scanPos
  value
```

- `scanPos` advances once across the buffer across all test cases.
- Blank lines, tabs, CRLF endings, and leading zeros all parse identically.
- Cost is `O(inputBytes)` total.

### Iterative Tarjan SCC

An explicit DFS stack finds all strongly connected components without risking call-stack overflow.

```nim
    for startNode in 1..nodeCount:
      if disc[startNode] != 0:
        continue
      disc[startNode] = tarjanTimer
      low[startNode] = tarjanTimer
      inc tarjanTimer
      tarjanStack[tarjanTop] = startNode
      inc tarjanTop
      inStack[startNode] = true
      dfsNodeStack[dfsTop] = startNode
      dfsEdgeStack[dfsTop] = head[startNode]
      inc dfsTop

      while dfsTop > 0:
        let frameIdx = dfsTop - 1
        let currentNode = dfsNodeStack[frameIdx]
        let currentEdge = dfsEdgeStack[frameIdx]
        if currentEdge != -1:
          dfsEdgeStack[frameIdx] = edgeNext[currentEdge]
          let neighbor = edgeTo[currentEdge]
          if disc[neighbor] == 0:
            disc[neighbor] = tarjanTimer
            low[neighbor] = tarjanTimer
            inc tarjanTimer
            tarjanStack[tarjanTop] = neighbor
            inc tarjanTop
            inStack[neighbor] = true
            dfsNodeStack[dfsTop] = neighbor
            dfsEdgeStack[dfsTop] = head[neighbor]
            inc dfsTop
          elif inStack[neighbor]:
            if disc[neighbor] < low[currentNode]:
              low[currentNode] = disc[neighbor]
        else:
          dec dfsTop
          if low[currentNode] == disc[currentNode]:
            var memberCount = 0
            while true:
              dec tarjanTop
              let poppedNode = tarjanStack[tarjanTop]
              inStack[poppedNode] = false
              compId[poppedNode] = compCount
              inc memberCount
              if poppedNode == currentNode:
                break
            compSize[compCount] = memberCount
            inc compCount
          if dfsTop > 0:
            let parentNode = dfsNodeStack[dfsTop - 1]
            if low[currentNode] < low[parentNode]:
              low[parentNode] = low[currentNode]
```

- Components pop from sinks to sources, guaranteeing `sourceComp > targetComp` for every cross-component edge.
- Reusing `tarjanStack`, `dfsNodeStack`, and `dfsEdgeStack` avoids allocations inside the test loop.
- Cost is `O(N + M)` per test case.

### Descending Target Buckets

A counting pass groups edges by target component and reverses them into deduplicated descending adjacency lists.

```nim
    var bucketCount = 0
    for edgeIdx in 0..<keptEdgeCount:
      let sourceComp = compId[edgeFrom[edgeIdx]]
      let targetComp = compId[edgeTo[edgeIdx]]
      if sourceComp != targetComp:
        bucketSource[bucketCount] = sourceComp
        bucketNext[bucketCount] = bucketHead[targetComp]
        bucketHead[targetComp] = bucketCount
        inc bucketCount

    ensureIntLen(condTarget, bucketCount)
    ensureIntLen(condNext, bucketCount)

    var condEdgeCount = 0
    for targetComp in 0..<compCount:
      var walkIdx = bucketHead[targetComp]
      while walkIdx != -1:
        let sourceComp = bucketSource[walkIdx]
        if lastTarget[sourceComp] != targetComp:
          lastTarget[sourceComp] = targetComp
          condTarget[condEdgeCount] = targetComp
          condNext[condEdgeCount] = condHead[sourceComp]
          condHead[sourceComp] = condEdgeCount
          inc condEdgeCount
        walkIdx = bucketNext[walkIdx]
```

- Scanning `targetComp` upward while prepending to `condHead[sourceComp]` produces strictly descending targets.
- Checking `lastTarget[sourceComp] != targetComp` drops duplicate cross-component edges in constant time.
- Cost is `O(K + M)` with no sorting overhead.

### Transitive Reduction and Reachability Sweep

One bottom-up pass marks irredundant edges and computes reachable vertex totals with 64-bit masks.

```nim
    var maxPairs: int64 = 0
    for compIdx in 0..<compCount:
      let rowOffset = compIdx * wordCount
      for wordIdx in 0..<wordCount:
        reach[rowOffset + wordIdx] = 0'u64
      reach[rowOffset + (compIdx shr 6)] = 1'u64 shl (compIdx and 63)

      var walkIdx = condHead[compIdx]
      while walkIdx != -1:
        let targetComp = condTarget[walkIdx]
        let targetWord = targetComp shr 6
        let targetBit = 1'u64 shl (targetComp and 63)
        if (reach[rowOffset + targetWord] and targetBit) == 0'u64:
          inc minPairs
          let targetOffset = targetComp * wordCount
          for wordIdx in 0..<wordCount:
            reach[rowOffset + wordIdx] = reach[rowOffset + wordIdx] or reach[targetOffset + wordIdx]
        walkIdx = condNext[walkIdx]

      var reachNodeCount: int64 = 0
      for wordIdx in 0..<wordCount:
        let word = reach[rowOffset + wordIdx]
        if word != 0'u64:
          reachNodeCount += int64(popcount64(word))
          var extraBits = word and nonSingletonMask[wordIdx]
          let baseComp = wordIdx shl 6
          while extraBits != 0'u64:
            let bitPos = ctz64(extraBits)
            reachNodeCount += int64(compSize[baseComp + bitPos] - 1)
            extraBits = extraBits and (extraBits - 1'u64)

      maxPairs += int64(compSize[compIdx]) * (reachNodeCount - 1)
```

- Because targets arrive in descending order, a skipped edge already has its entire reachability merged into `reach[rowOffset]`.
- `popcount64` counts `1` per reachable component, and `extraBits` adds the remaining `compSize - 1` only for non-singleton components.
- Cost is `O((K + |E_R|) * K / 64 + K * (N - K))` where `|E_R|` is the transitive-reduction edge count.

### Buffered Output

Results append into one growable buffer and flush in `256 KiB` blocks with a final flush after the loop.

```nim
    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    outputBuffer.add(": ")
    outputBuffer.add($minPairs)
    outputBuffer.add(' ')
    outputBuffer.add($maxPairs)
    outputBuffer.add('\n')

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

- Reusing `outputBuffer` via `setLen(0)` keeps memory bounded to one block.
- Cost is `O(outputBytes)`.

## Complexity

Let `N` be the joint count, `M` the pair count, `K <= N` the component count, and `W = ceil(K / 64) <= 16`.

This table reports time and space complexity per phase for one test case.

| Phase | Time | Space |
| --- | --- | --- |
| Read edges and skip self-loops | `O(N + M)` | `O(N + M)` |
| Iterative Tarjan SCC | `O(N + M)` | `O(N)` |
| Descending target bucketing | `O(K + M)` | `O(K + M)` |
| Reduction sweep and bitset ORs | `O(K * W + |E_R| * W)` | `O(K * W)` |
| Reachable vertex totals | `O(K * W + K * (N - K))` | `O(W)` |
| Total per test case | `O(N + M + (K + |E_R|) * K / 64 + K * (N - K))` | `O(N + M + K^2 / 64)` |

Note that `K * (N - K)` never exceeds `N^2 / 4`, and `|E_R| <= M`.

A naive Floyd-Warshall algorithm runs in `O(N^3)` per case, which performs roughly `10^9` steps when `N = 1000`.
