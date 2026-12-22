# INCEST — Snail family problems (SPOJ)

https://www.spoj.com/problems/INCEST/

## Problem

You get a tree of snails connected by direct family links. Pairs of snails marry and later divorce. When a query picks one snail as the oldest ancestor (the root), count how many active marriages link an ancestor to a descendant.

Input gives `N` on the first line, then `N - 1` edges `a b` with `1 <= a < b <= N`. The next line gives `Q`, followed by `Q` commands:

- `Q n`: print the count of bad marriages if snail `n` is the root.
- `M a b`: marry distinct snails `a` and `b` (never already married).
- `D a b`: divorce currently married snails `a` and `b`.

Output prints one integer line per `Q` command.

The table below lists the input bounds and judge limits.

| Item | Limit |
| --- | --- |
| Snails `N` | `2 <= N <= 200000` |
| Commands `Q` | `1 <= Q <= 300000` |
| Time | `1000 ms` |
| Memory | `1536 MB` |
| Source size | `50000 B` |

Every query fits in 32-bit signed integers because at most `Q` marriages exist at once.

Sample input and output appear verbatim below.

Input:

```text
5
1 2
1 3
2 4
2 5
9
Q 1
M 3 5
Q 1
Q 3
M 1 4
Q 3
Q 4
D 3 5
Q 3
```

Output:

```text
0
0
1
2
1
1
```

## Idea

Imagine shining a flashlight from each possible root onto one marriage path. A marriage turns bad whenever the beam hits one spouse before the other. Fix root `1` once and flatten the tree into entry ranges (Euler tour) with heavy-light decomposition (HLD).

Each marriage updates at most two ranges in a Fenwick tree (a prefix-sum array) in `O(log N)` time. Each query reads one point in `O(log N)` time. The naive way re-roots per query and scans every active marriage, costing `O(Q * (N + Q))` time.

For every reader, the restatement above sets the goal, the code section shows the mechanics, and the complexity section gives the exact Big-O bounds.

One marriage changes the answer for every root inside a fixed union of subtrees, so updates and queries stay logarithmic.

## Why It Works

Root the tree at snail `1`. Every node `u` gets a contiguous entry interval `[entryTime[u], entryTime[u] + subtreeSize[u] - 1]`.

1. A pair `{u, v}` is bad for root `r` unless `r` sits strictly between `u` and `v`.
2. When neither `u` nor `v` is an ancestor of the other in the root-`1` tree, their subtrees are disjoint. A root sees one as an ancestor of the other exactly when `r` lies inside `subtree(u)` or `subtree(v)`.
3. When `u` is a proper ancestor of `v` in the root-`1` tree, let `w` be the child of `u` toward `v`. A root avoids the bad condition exactly when `r` lies inside `subtree(w)` and outside `subtree(v)`.
4. If `w == v`, the pair `{u, v}` is a tree edge. It adds `delta` to `globalBadCount` and leaves the Fenwick tree unchanged.
5. Marriages never duplicate while active, and divorces always remove an active pair. An `M` command uses `delta = +1`, and a `D` command uses `delta = -1`, with no hash table needed.
6. Heavy-light decomposition places every heavy child immediately after its parent in the entry order. Pushing light children onto a LIFO stack keeps every subtree interval contiguous without recursion.

The table below lists the range updates for one command with sign `delta` (`+1` for `M`, `-1` for `D`).

| Case in root-`1` tree | `globalBadCount` | Subtree updates |
| --- | --- | --- |
| Disjoint (`u`, `v` unrelated) | `+0` | `+delta` on `subtree(u)`, `+delta` on `subtree(v)` |
| Ancestor (`u` above `v`), `w == v` | `+delta` | none |
| Ancestor (`u` above `v`), `w != v` | `+delta` | `-delta` on `subtree(w)`, `+delta` on `subtree(v)` |

Every case applies at most two range updates and preserves exact counts for all `N` roots.

For the sample tree rooted at `1`, HLD gives `entryTime = {1:1, 2:2, 4:3, 5:4, 3:5}`, `subtreeSize = {1:5, 2:3, 4:1, 5:1, 3:1}`, and `heavyChild = {1:2, 2:4}`. The table below traces every sample command across `entryTime` positions `1..5` (nodes `1, 2, 4, 5, 3`).

| Command | Rule applied | `globalBadCount` | Totals at positions `1..5` | Output |
| --- | --- | --- | --- | --- |
| `Q 1` | read position `1` | `0` | `[0, 0, 0, 0, 0]` | `0` |
| `M 3 5` | disjoint: `sub(3) +1`, `sub(5) +1` | `0` | `[0, 0, 0, 1, 1]` | - |
| `Q 1` | read position `1` | `0` | `[0, 0, 0, 1, 1]` | `0` |
| `Q 3` | read position `5` | `0` | `[0, 0, 0, 1, 1]` | `1` |
| `M 1 4` | ancestor `1 -> 4`, `w = 2`: `global +1`, `sub(2) -1`, `sub(4) +1` | `1` | `[1, 0, 1, 1, 2]` | - |
| `Q 3` | read position `5` | `1` | `[1, 0, 1, 1, 2]` | `2` |
| `Q 4` | read position `3` | `1` | `[1, 0, 1, 1, 2]` | `1` |
| `D 3 5` | disjoint: `sub(3) -1`, `sub(5) -1` | `1` | `[1, 0, 1, 0, 1]` | - |
| `Q 3` | read position `5` | `1` | `[1, 0, 1, 0, 1]` | `1` |

The final row prints `1` at node `3`, matching the sample output byte for byte.

## Code

Bulk input reads stdin once into a single string, and the scanner parses non-negative tokens by index.

```nim
const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var totalRead = 0
  while true:
    result.setLen(totalRead + readChunkBytes)
    let gotBytes = stdin.readBuffer(addr result[totalRead], readChunkBytes)
    totalRead += gotBytes
    if gotBytes < readChunkBytes:
      result.setLen(totalRead)
      break

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] > ' ':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc nextOp(inputData: string, scanPos: var int): char =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  result = inputData[scanPos]
  inc scanPos
```

Skipping bytes `<= ' '` handles spaces, tabs, carriage returns, blank lines, and missing trailing newlines in `O(input bytes)` total time.

The Fenwick tree and heavy-child jumper support logarithmic range updates and exact ancestor-step lookups.

```nim
proc bitAdd(fenwick: var seq[int32], startPos: int, delta: int32, limitPos: int) {.inline.} =
  var idx = startPos
  while idx <= limitPos:
    fenwick[idx] += delta
    idx += idx and (-idx)

proc bitPrefix(fenwick: seq[int32], targetPos: int): int32 {.inline.} =
  var idx = targetPos
  var total: int32 = 0
  while idx > 0:
    total += fenwick[idx]
    idx -= idx and (-idx)
  result = total

proc findChildToward(
  upperNode: int32,
  lowerNode: int32,
  parentNode: seq[int32],
  chainHead: seq[int32],
  heavyChild: seq[int32]
): int32 {.inline.} =
  var currNode = lowerNode
  let targetHead = chainHead[upperNode]
  while chainHead[currNode] != targetHead:
    let topNode = chainHead[currNode]
    let parentOfTop = parentNode[topNode]
    if parentOfTop == upperNode:
      return topNode
    currNode = parentOfTop
  result = heavyChild[upperNode]
```

`findChildToward` jumps one light edge per loop step, so it visits at most `log2(N)` chains. Checking `parentOfTop == upperNode` catches the light-child exit before the heavy-chain fallback.

Iterative BFS and a reverse sweep compute `parentNode`, `subtreeSize`, and `heavyChild` without risking stack overflow on a path tree.

```nim
  while readIdx < writeIdx:
    let currNode = bfsOrder[readIdx]
    inc readIdx
    var cursor = headEdge[currNode]
    while cursor != 0:
      let neighbor = edgeDest[cursor]
      if neighbor != parentNode[currNode]:
        parentNode[neighbor] = currNode
        bfsOrder[writeIdx] = neighbor
        inc writeIdx
      cursor = nextEdge[cursor]

  for idx in countdown(nodeCount - 1, 0):
    let currNode = bfsOrder[idx]
    var totalSize: int32 = 1
    var bestSize: int32 = 0
    var bestChild: int32 = 0
    var cursor = headEdge[currNode]
    while cursor != 0:
      let neighbor = edgeDest[cursor]
      if neighbor != parentNode[currNode]:
        let childSize = subtreeSize[neighbor]
        totalSize += childSize
        if childSize > bestSize:
          bestSize = childSize
          bestChild = neighbor
      cursor = nextEdge[cursor]
    subtreeSize[currNode] = totalSize
    heavyChild[currNode] = bestChild
```

Walking `bfsOrder` backward visits every child before its parent. Both loops touch each directed CSR edge once, giving `O(N)` time.

The second iterative pass assigns HLD chain heads and contiguous Euler entry times.

```nim
  while stackTop > 0:
    dec stackTop
    let headNode = pendingHeads[stackTop]
    var walker = headNode
    while walker != 0:
      inc timer
      entryTime[walker] = timer
      chainHead[walker] = headNode
      let chosenHeavy = heavyChild[walker]
      var cursor = headEdge[walker]
      while cursor != 0:
        let neighbor = edgeDest[cursor]
        if neighbor != parentNode[walker] and neighbor != chosenHeavy:
          pendingHeads[stackTop] = neighbor
          inc stackTop
        cursor = nextEdge[cursor]
      walker = chosenHeavy
```

Because `pendingHeads` is a LIFO stack, every light subtree finishes before any earlier sibling starts. Every subtree therefore covers `[entryTime[u], entryTime[u] + subtreeSize[u] - 1]` in `O(N)` time.

The query loop updates the Fenwick tree and flushes output in `256 KiB` blocks.

```nim
  for _ in 0 ..< queryCount:
    let opCode = nextOp(inputData, scanPos)
    if opCode == 'Q':
      let rootNode = int32(nextInt(inputData, scanPos))
      let answer = globalBadCount + bitPrefix(fenwick, int(entryTime[rootNode]))
      outputBuffer.add($answer)
      outputBuffer.add('\n')
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)
    else:
      let delta: int32 = if opCode == 'M': 1'i32 else: -1'i32
      let firstNode = int32(nextInt(inputData, scanPos))
      let secondNode = int32(nextInt(inputData, scanPos))
      let firstEntry = int(entryTime[firstNode])
      let secondEntry = int(entryTime[secondNode])
      let firstEnd = firstEntry + int(subtreeSize[firstNode])
      let secondEnd = secondEntry + int(subtreeSize[secondNode])

      if secondEntry >= firstEntry and secondEntry < firstEnd:
        globalBadCount += delta
        let childToward = findChildToward(firstNode, secondNode, parentNode, chainHead, heavyChild)
        if childToward != secondNode:
          let childStart = int(entryTime[childToward])
          let childEnd = childStart + int(subtreeSize[childToward])
          bitAdd(fenwick, childStart, -delta, nodeCount)
          if childEnd <= nodeCount:
            bitAdd(fenwick, childEnd, delta, nodeCount)
          bitAdd(fenwick, secondEntry, delta, nodeCount)
          if secondEnd <= nodeCount:
            bitAdd(fenwick, secondEnd, -delta, nodeCount)
      elif firstEntry >= secondEntry and firstEntry < secondEnd:
        globalBadCount += delta
        let childToward = findChildToward(secondNode, firstNode, parentNode, chainHead, heavyChild)
        if childToward != firstNode:
          let childStart = int(entryTime[childToward])
          let childEnd = childStart + int(subtreeSize[childToward])
          bitAdd(fenwick, childStart, -delta, nodeCount)
          if childEnd <= nodeCount:
            bitAdd(fenwick, childEnd, delta, nodeCount)
          bitAdd(fenwick, firstEntry, delta, nodeCount)
          if firstEnd <= nodeCount:
            bitAdd(fenwick, firstEnd, -delta, nodeCount)
      else:
        bitAdd(fenwick, firstEntry, delta, nodeCount)
        if firstEnd <= nodeCount:
          bitAdd(fenwick, firstEnd, -delta, nodeCount)
        bitAdd(fenwick, secondEntry, delta, nodeCount)
        if secondEnd <= nodeCount:
          bitAdd(fenwick, secondEnd, -delta, nodeCount)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Using `firstEnd = firstEntry + subtreeSize[firstNode]` avoids subtracting and adding `1` on every Fenwick boundary. Checking `end <= nodeCount` prevents out-of-range writes past the array end.

## Complexity

The table below gives time and space per phase for `N` snails and `Q` commands.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse tree | `O(N)` | `O(N)` |
| BFS, sizes, and HLD | `O(N)` | `O(N)` |
| Process `Q` commands | `O(Q log N)` | `O(N)` |
| Input and output buffers | `O(input + output)` | `O(input + flushBlockBytes)` |
| Total | `O(N + Q log N)` | `O(N + input)` |

Flat `int32` arrays avoid heap objects and keep the Fenwick tree compact in cache. A naive re-rooting scan takes `O(Q * (N + Q))` time, while this solution runs in `O(N + Q log N)` time and `O(N)` auxiliary space.
