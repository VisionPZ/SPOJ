# INDISET — Find all independent nodes (SPOJ)

<https://www.spoj.com/problems/INDISET/>

## Problem

Given an undirected graph, pick as many nodes as possible so that no edge connects any two chosen nodes. Print the chosen node indices on one line separated by single spaces.

The first line gives node count and edge count. Each remaining line gives one undirected edge as two 1-based node indices. Output one line listing distinct valid independent nodes in any order, separated by single spaces.

The bounds from the statement:

| Item | Bound |
|---|---|
| Nodes | `3` to `2000` |
| Edges | `3` to `40000` |
| Node labels | `1` to `n`, unordered |
| Time limit | `0.200s` to `1.799s` (Cube) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The tight `200 ms` floor drives the solver budget and flat bitset layout.

The sample case:

```
6 7
1 2
1 5
2 3
2 5
3 4
3 6
5 6
```

```
1 4 6
```

## Idea

Think of seating guests at a party so no pair of rivals sits together. First apply exact shrinking rules that lock in safe seats, then swap one seated guest for two free rivals.

This program combines exact graph reductions (isolated nodes, degree-1 leaves, degree-2 triangles, degree-2 vertex folding, and neighbor domination) with iterated local search using `(1, 2)`-swaps. A flat 64-bit adjacency bitset answers edge tests in one shift and mask, while a compact neighbor list iterates only real edges.

A naive greedy picker stops at the first maximal set, leaving easy gains untouched.

## Why It Works

Five exact rules shrink the graph before search starts.

1. A degree-0 node has no conflicts, so adding it never hurts.
2. A degree-1 node can always replace its only neighbor without shrinking the maximum set.
3. A degree-2 node inside a triangle can replace either neighbor because all three conflict pairwise.
4. A degree-2 node with non-adjacent neighbors `leftNode` and `rightNode` folds into one merged vertex `leftNode`, preserving `alpha(G) = alpha(G') + 1`.
5. If `u` and `v` are adjacent and every neighbor of `u` is also in `v`'s closed neighborhood, removing `v` preserves the maximum size.

The main search terms used in the residual solver:

| Term | Meaning |
|---|---|
| `tightness[v]` | count of neighbors of `v` currently in the independent set |
| `tightXor[v]` | bitwise XOR of all neighbors of `v` currently in the set |
| `dirtyQueue` | set members that gained a 1-tight neighbor to test for `(1, 2)`-swaps |
| `foldPivot`, `foldLeft`, `foldRight` | undo stack restoring exact choices after degree-2 folds |
| `maxSearchWork` | fixed operation cap keeping the search deterministic and fast |

When `tightness[v]` equals `1`, `tightXor[v]` names the unique blocking node in constant time.

A traced run on the sample graph:

```
Sample graph: 6 nodes, 7 edges
  node 1: degree 2, neighbors [2, 5]
  node 2: degree 3, neighbors [1, 3, 5]
  node 3: degree 3, neighbors [2, 4, 6]
  node 4: degree 1, neighbors [3]
  node 5: degree 3, neighbors [1, 2, 6]
  node 6: degree 2, neighbors [3, 5]
Optimal independent set: [1, 4, 6] (size 3)
  excluded node 2 blocked by [1]
  excluded node 3 blocked by [4, 6]
  excluded node 5 blocked by [1, 6]
```

Node `4` has degree `1`, so the reduction locks in `4` and drops `3`. The remaining graph simplifies directly to `{1, 4, 6}`, matching the sample output size of `3`.

## Code

**Fast input scanner.** Reads all lines into one buffer and scans non-negative integers without token splitting.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let ch = ord(inputData[scanPos])
    if ch >= firstDigitValue and ch <= lastDigitValue:
      break
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let ch = ord(inputData[scanPos])
    if ch < firstDigitValue or ch > lastDigitValue:
      break
    value = value * 10 + (ch - firstDigitValue)
    inc scanPos
  result = value
```

The scanner skips spaces, tabs, blank lines, and carriage returns. It avoids allocating one string per number and parses `80002` integers in one linear pass.

**Exact low-degree reduction and degree-2 folding.** Drains every node of degree at most `2`, handling triangles and non-edge folds iteratively.

```nim
      if deg == 0:
        vertexState[pivot] = stateIncluded
      elif deg == 1:
        var leftNode = 0
        var rightNode = 0
        let found = findTwoNeighbors(pivot, leftNode, rightNode)
        if found == 1:
          removeActiveVertex(leftNode)
          vertexState[pivot] = stateIncluded
      elif deg == 2:
        var leftNode = 0
        var rightNode = 0
        let found = findTwoNeighbors(pivot, leftNode, rightNode)
        if found < 2:
          continue
        let leftRow = leftNode * wordCount
        let rightWord = rightNode shr 6
        let rightBit = 1'u64 shl (rightNode and 63)
        if (adjBits[leftRow + rightWord] and rightBit) != 0'u64:
          removeActiveVertex(leftNode)
          removeActiveVertex(rightNode)
          vertexState[pivot] = stateIncluded
        else:
          removeActiveVertex(pivot)
```

An explicit queue avoids recursion on long paths or cycles up to `2000` nodes. Pushing neighbors whose degree drops to `2` or below makes reductions cascade automatically.

**Constant-time tightness tracking.** Updates neighbor conflict counts and the XOR owner when a node enters the set.

```nim
    proc addToSet(nodeId: int) =
      inSet[nodeId] = true
      inc currentSize
      let startPos = remHead[nodeId]
      let endPos = remHead[nodeId + 1]
      workUsed = workUsed + int64(endPos - startPos)
      for pos in startPos ..< endPos:
        let neighbor = remNbrs[pos]
        let nextTight = tightness[neighbor] + 1
        tightness[neighbor] = nextTight
        tightXor[neighbor] = tightXor[neighbor] xor nodeId
        if nextTight == 1:
          if not inDirty[nodeId]:
            inDirty[nodeId] = true
            dirtyQueue.add(nodeId)
```

The loop runs only over real neighbors stored in the flat CSR slice `remHead[nodeId] ..< remHead[nodeId + 1]`. XORing `nodeId` lets removal recover the lone remaining blocker without rescanning neighbors.

**Improving `(1, 2)`-swap search.** Removes one set member when two of its 1-tight neighbors share no edge.

```nim
        var swapped = false
        for firstIdx in 0 ..< candCount:
          let nodeA = candList[firstIdx]
          let rowA = nodeA * remWords
          for secondIdx in (firstIdx + 1) ..< candCount:
            inc workUsed
            let nodeB = candList[secondIdx]
            if (remBits[rowA + (nodeB shr 6)] and (1'u64 shl (nodeB and 63))) == 0'u64:
              removeFromSet(owner)
              addToSet(nodeA)
              addToSet(nodeB)
              maximizeFromFreeStack()
              swapped = true
              break
          if swapped or workUsed >= maxSearchWork:
            break
```

Each swap increases the set size by `1`, then `maximizeFromFreeStack` claims any newly freed nodes. The bitset check executes in constant time and `workUsed` keeps total work strictly bounded.

**Fold unwinding and buffered output.** Replays degree-2 folds in reverse order and writes the final indices in large blocks.

```nim
  var stackPos = foldKind.len - 1
  while stackPos >= 0:
    let pivot = foldPivot[stackPos]
    let leftNode = foldLeft[stackPos]
    let rightNode = foldRight[stackPos]
    if finalInSet[leftNode]:
      finalInSet[rightNode] = true
      finalInSet[pivot] = false
    else:
      finalInSet[rightNode] = false
      finalInSet[pivot] = true
    dec stackPos
```

Reverse replay restores both `leftNode` and `rightNode` whenever the merged vertex won, or `pivot` otherwise. Output accumulates in one growable buffer flushed every `262144` bytes.

## Complexity

The phase costs for a graph with `n` nodes, `m` edges, and `W = ceil(n / 64)` bitset words:

| Phase | Time | Space |
|---|---|---|
| Input read and graph build | `O(input + m)` | `O(input + n * W)` |
| Low-degree reductions and folds | `O(n * W + m)` | `O(n * W)` |
| Neighbor domination pass | `O(min(m * W, maxDominationWork))` | `O(n * W)` |
| Iterated `(1, 2)`-swap search | `O(maxSearchWork)` | `O(n * W + m)` |
| Unwind and output | `O(n)` | `O(flushBlockBytes)` |

Every phase operates on flat arrays and stays capped well inside the judge budget.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(input + m + n * W + maxSearchWork)` |
| Space | `O(input + n * W + m)` |

An exact exponential search needs `O(2^n)` worst-case time, which times out on dense graphs. Exact shrinking plus capped `(1, 2)`-swap search scales smoothly to `2000` nodes and `40000` edges.
