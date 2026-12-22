# FZ10B — Nubulsa Expo (SPOJ)

https://www.spoj.com/problems/FZ10B/

## Problem

An undirected graph models museums connected by two-way roads with integer capacities, and one museum is fixed as the entrance.
Find the smallest possible maximum flow when you pick any other museum as the exit.

Each test case gives `N`, `M`, and `S`, followed by `M` lines with endpoints `X`, `Y`, and capacity `K`.
Input stops at `0 0 0`.
Print one integer `W` per test case on its own line.

This table lists the stated input bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Museums `N` | `1 < N <= 300` |
| Roads `M` | `0 < M <= 50000` |
| Nodes `S, X, Y` | `0 < S, X, Y <= N` |
| Road capacity `K` | `0 < K <= 1000000` |
| Time limit | `0.101 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The program must handle parallel edges between the same pair of museums and ignore self-loops.

Sample input:

```text
5 5 1
1 2 5
2 4 6
1 3 7
3 4 3
5 1 10
0 0 0
```

Sample output:

```text
8
```

## Idea

The fixed entrance does not change the answer because the minimum flow to any other museum equals the graph's global minimum cut (the lightest split of all nodes into two nonempty groups).
Think of tying rubber bands around pairs of tightly wired pins so no light cut can ever separate them.
We run Stoer-Wagner maximum-adjacency search (growing a set by repeatedly picking the outside node with the largest total edge weight into the set) and add Nagamochi-Ibaraki multi-contraction (merging every pair proved to stay on one side of any cut lighter than `bestCut`).

Each phase takes `O(k^2)` work on `k` active nodes, and repeated merging often drops `k` faster than one node per phase.
A naive solution runs separate max-flow queries from `S` to all `N - 1` other museums, which repeats work across the same graph.
Computing the global minimum cut directly solves every test case in one contraction sequence.

## Why It Works

1. Every nontrivial cut `(A, B)` puts `S` on one side and at least one other museum `T` on the opposite side.
   By the max-flow min-cut theorem, `min_{T != S} maxFlow(S, T)` equals the global minimum cut of the undirected graph.
2. Merging parallel edges into `adjacency[leftNode][rightNode]` preserves every cut value because both copies cross the same splits.
   Skipping self-loops removes zero-contribution edges so each row sum equals the exact node degree.
3. Each node's degree is a valid cut separating that node from all others, so `bestCut` starts at the smallest initial degree.
4. In a maximum-adjacency order `v_0, v_1, ..., v_{k-1}`, let `keyHistory[step]` be the total weight from `v_step` to `{v_0, ..., v_{step-1}}`.
   The cut isolating `v_{k-1}` has value `keyHistory[k-1]`, and every cut separating `v_{step-1}` from `v_step` has capacity at least `keyHistory[step]`.
5. For any edge `(chosenNode, otherNode)` where `otherNode` is still outside the visited prefix, its connectivity is at least the updated `keyValues[otherNode]`.
   When that value meets or exceeds `bestCut`, no strictly lighter cut separates those two nodes, so we merge them safely.
6. Updating `bestCut` with `lastKey` before merging only lowers `bestCut`, so every queued pair keeps its validity condition.
   All valid pairs are transitive constraints on cuts lighter than `bestCut`, so disjoint-set merging (`findRoot` and `mergePair`) combines them together without conflict.
7. Total edge weight can reach `50000 * 1000000 = 5 * 10^10`, which overflows 32-bit signed integers.
   Every weight, key, and cut value uses `int64`.

This table maps each quantity in the reduction to its exact meaning.

| Term | Meaning |
| :--- | :--- |
| `adjacency[u][v]` | Summed capacity of all edges between super-nodes `u` and `v` |
| `keyValues[v]` | Weight from unvisited node `v` to the nodes already added this phase |
| `keyHistory[step]` | Value of `keyValues` when `visitOrder[step]` enters the order |
| `lastKey` | Cut value isolating the last node `visitOrder[k-1]` |
| `bestCut` | Smallest valid cut capacity found so far |

Every contraction rule in `globalMinCut` merges only pairs whose minimum separating cut is at least `bestCut`.

On the sample graph, initial node degrees are `{1: 22, 2: 11, 3: 10, 4: 9, 5: 10}`, so `bestCut` starts at `9`.
This table traces each phase on the sample.

| Phase | Visit order | `keyHistory` | `lastKey` | `bestCut` after phase | Merged pairs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `[1, 5, 3, 2, 4]` | `[0, 10, 7, 5, 9]` | `9` | `9` | `(2, 4)`, `(1, 5)` |
| 2 | `[1, 3, 2]` | `[0, 7, 8]` | `8` | `8` | `(3, 2)` |
| 3 | `[1, 3]` | `[0, 12]` | `12` | `8` | `(1, 3)` |

Phase 1 merges `(1, 5)` early because node `5` hits key `10 >= 9`, and the run ends with `8`.

## Code

Bulk input reads stdin into one growable string without stopping early on short pipe reads.
The loop doubles `capacity` whenever fewer than `readChunkBytes` bytes remain, avoiding repeated small copies.
Cost is linear in input bytes.

```nim
proc readAllInput() =
  var capacity = readChunkBytes
  inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if capacity - totalBytes < readChunkBytes:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  inputData.setLen(totalBytes)
```

The hand scanner skips whitespace and non-digits, then folds ASCII digits directly into `parsedValue`.
It stops at `inputLength` so missing trailing newlines and `CRLF` endings parse cleanly without allocating token strings.
Cost is `O(1)` per input byte.

```nim
proc nextInt(): int =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  parsedValue
```

Disjoint-set lookup resolves merged super-nodes iteratively with path compression, avoiding recursion stack depth.
`mergePair` folds `dropRoot` into `keepRoot`, removes `dropRoot` from `activeNodes` in `O(1)` using swap-pop, and sums both rows.
Skipping `otherNode == keepRoot` prevents creating a self-loop on the merged super-node.
Each merge costs `O(activeCount)`.

```nim
proc findRoot(node: int32): int32 =
  var currentNode = node
  while parentNode[currentNode] != currentNode:
    currentNode = parentNode[currentNode]
  var fixNode = node
  while parentNode[fixNode] != currentNode:
    let nextParent = parentNode[fixNode]
    parentNode[fixNode] = currentNode
    fixNode = nextParent
  currentNode

proc mergePair(leftNode, rightNode: int32, activeCount: var int) =
  let keepRoot = findRoot(leftNode)
  let dropRoot = findRoot(rightNode)
  if keepRoot == dropRoot:
    return
  parentNode[dropRoot] = keepRoot
  let dropPos = posInActive[dropRoot]
  dec activeCount
  let tailNode = activeNodes[activeCount]
  activeNodes[dropPos] = tailNode
  posInActive[tailNode] = dropPos
  for i in 0..<activeCount:
    let otherNode = activeNodes[i]
    if otherNode != keepRoot:
      let mergedWeight = adjacency[keepRoot][otherNode] + adjacency[dropRoot][otherNode]
      adjacency[keepRoot][otherNode] = mergedWeight
      adjacency[otherNode][keepRoot] = mergedWeight
```

`globalMinCut` initializes `bestCut` from exact node degrees and exits immediately if any node is isolated (`bestCut == 0`).
Inside each phase, `remainingNodes` shrinks by swap-pop so neither inner loop checks a visited flag.
Every node `otherNode` is queued at most once (`isQueued[otherNode]`), bounding `mergeLeft` and `mergeRight` to `maxNodes`.
After updating `bestCut`, the procedure merges the last pair, every consecutive pair with `keyHistory[step] >= bestCut`, and every queued edge pair.

```nim
proc globalMinCut(nodeCount: int): int64 =
  var activeCount = nodeCount
  var bestCut = infinityCap
  for i in 0..<nodeCount:
    activeNodes[i] = int32(i)
    posInActive[i] = int32(i)
    parentNode[i] = int32(i)
    var rowSum: int64 = 0
    for j in 0..<nodeCount:
      rowSum += adjacency[i][j]
    if rowSum < bestCut:
      bestCut = rowSum
  if bestCut == 0:
    return 0
  while activeCount > 1:
    for i in 0..<activeCount:
      let node = activeNodes[i]
      keyValues[node] = 0
      isQueued[node] = false
      remainingNodes[i] = node
    var remainingCount = activeCount
    var mergeCount = 0
    for step in 0..<activeCount:
      var chosenPos = 0
      var bestKey = keyValues[remainingNodes[0]]
      for i in 1..<remainingCount:
        let candidateKey = keyValues[remainingNodes[i]]
        if candidateKey > bestKey:
          bestKey = candidateKey
          chosenPos = i
      let chosenNode = remainingNodes[chosenPos]
      dec remainingCount
      remainingNodes[chosenPos] = remainingNodes[remainingCount]
      visitOrder[step] = chosenNode
      keyHistory[step] = bestKey
      for i in 0..<remainingCount:
        let otherNode = remainingNodes[i]
        let edgeWeight = adjacency[chosenNode][otherNode]
        if edgeWeight > 0:
          let nextKey = keyValues[otherNode] + edgeWeight
          keyValues[otherNode] = nextKey
          if nextKey >= bestCut and not isQueued[otherNode]:
            isQueued[otherNode] = true
            mergeLeft[mergeCount] = chosenNode
            mergeRight[mergeCount] = otherNode
            inc mergeCount
    let lastKey = keyHistory[activeCount - 1]
    if lastKey < bestCut:
      bestCut = lastKey
      if bestCut == 0:
        return 0
    let previousCount = activeCount
    mergePair(visitOrder[previousCount - 2], visitOrder[previousCount - 1], activeCount)
    for step in 1..<(previousCount - 1):
      if activeCount == 1:
        break
      if keyHistory[step] >= bestCut:
        mergePair(visitOrder[step - 1], visitOrder[step], activeCount)
    for i in 0..<mergeCount:
      if activeCount == 1:
        break
      mergePair(mergeLeft[i], mergeRight[i], activeCount)
  bestCut
```

The main loop clears only the active `nodeCount x nodeCount` prefix of `adjacency`, accumulates parallel edges, and discards self-loops.
Outputs collect in `outputBuffer` and flush in `flushBlockBytes` (`262144` byte) blocks, followed by one final flush at EOF.
Notice `entranceNode` is read to stay aligned with the input stream and unused by the global cut reduction.

```nim
proc main() =
  readAllInput()
  while true:
    let nodeCount = nextInt()
    let edgeCount = nextInt()
    let entranceNode = nextInt()
    if nodeCount == 0 and edgeCount == 0 and entranceNode == 0:
      break
    for i in 0..<nodeCount:
      for j in 0..<nodeCount:
        adjacency[i][j] = 0
    for i in 0..<edgeCount:
      let leftNode = nextInt() - 1
      let rightNode = nextInt() - 1
      let roadCap = int64(nextInt())
      if leftNode != rightNode:
        adjacency[leftNode][rightNode] += roadCap
        adjacency[rightNode][leftNode] += roadCap
    let answer = globalMinCut(nodeCount)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

## Complexity

Total work per test case is `O(N^3)` in the worst case and `O(N^2)` space inside fixed global arrays.

This table breaks down time and space across each phase for one test case.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and parse | `O(input bytes + M)` | `O(input bytes)` |
| Matrix clear and load | `O(N^2 + M)` | `O(N^2)` |
| Initial degree scan | `O(N^2)` | `O(1)` |
| Maximum-adjacency phases | `O(N^3)` worst case | `O(N)` |
| Multi-contraction merges | `O(N^2)` total across all merges | `O(N)` |
| Output buffering | `O(1)` per case | `O(flushBlockBytes)` |
| Total per case | `O(N^3 + M)` | `O(N^2 + input bytes)` |

Because each distinct super-node disappears at most once, the sum of all `mergePair` calls is bounded by `(N - 1) * N`.

A naive fixed-`S` approach runs `N - 1` separate Dinic max-flow searches per test case (`O(N * N^2 * M)` worst case), whereas Stoer-Wagner with multi-contraction needs at most `N - 1` dense array scans and finishes well below the tight time limit.
