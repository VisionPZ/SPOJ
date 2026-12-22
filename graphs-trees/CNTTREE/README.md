# CNTTREE — Trees Again (SPOJ)

<https://www.spoj.com/problems/CNTTREE/>

## Problem

Given a tree, count how many connected subtrees have diameter at most K.

A subtree is a connected set of vertices together with every edge between them, so a single vertex is a subtree. Its diameter is the length in edges of the longest shortest path inside it.

Input: T test cases. Each case starts with N and K, then N-1 lines with the endpoints of one edge. A blank line follows each case. Output: one answer per case.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Nodes N | 2 to 60 |
| Diameter limit K | 1 to N-1 |
| Node labels | 0 to N-1 |
| Judge limit | 0.3 s, 1536 MB, 50000 B source |

N is small and T is large, so the design cares about the per-case cost.

The sample input:

```
2
3 1
0 1
1 2

6 3
0 1
1 2
2 3
2 4
3 5
```

The sample output:

```
5
23
```

## Idea

Root the tree anywhere. Every connected subtree has exactly one vertex closest to the root, so count each subtree at that top vertex and add the counts up. Think of a family tree: each household is registered once at its highest member.

For one vertex, keep an array `heightWays` indexed by height: the number of connected subtrees inside its rooted subtree that contain the vertex, have height h (the largest distance from the vertex down to any member), and already have diameter at most K. Start with a one-entry array holding 1, the vertex alone. Merge each child branch in turn. A branch of height h1 and the part built so far of height h2 join at the vertex, and the longest path through the vertex is `h1 + h2`, so the pair is kept only when `h1 + h2 <= K`.

Each merge costs `O(K^2)`, so one case costs `O(N * K^2)`, at most about 216 thousand steps for N = 60 and K = 59. Listing all 2^N vertex subsets and measuring each one is hopeless at N = 60.

The takeaway: a diameter bound turns into a height bound plus one pairwise check at each join.

## Why It Works

1. Rooting the tree gives every connected subtree a unique highest vertex, the one closest to the root.
2. A subtree counted at vertex v lies entirely in v's rooted subtree: a connected set that contained v's parent would have a higher vertex.
3. When child branches merge at v, every path in the union either stays inside one merged part or passes through v.
4. The longest path through v joins the deepest vertex of one part to the deepest vertex of the other, so its length is the sum of the two heights.
5. The state keeps every subtree whose internal diameter is at most K and drops a pair exactly when its cross path exceeds K, so the invariant holds after each merge.
6. Summing `heightWays` at each vertex counts every connected subtree once, because the top vertex is unique.

The main terms:

| Term | Meaning |
|---|---|
| `heightWays` | ways at a vertex, indexed by height |
| `currentWays` | merged state while children are processed |
| `childWays` | finished state of one child |
| `attachedHeight` | `childHeight + 1`, height after the edge |
| `mergedHeight` | larger of the two joined heights |

A script trace on the second sample case, rooted at node 0 with K = 3:

```
node 5: [1]
node 4: [1]
node 3: [1, 1]
node 2: [1, 3, 2]
node 1: [1, 1, 3, 2]
node 0: [1, 1, 1, 3]
total 1 + 1 + 2 + 6 + 7 + 6 = 23
```

Node 1 reaches 7 ways because its child subtree lets it pair height 3 with a fresh edge while the diameter stays at most 3.

## Code

**Integer scanner.** One pass over the whole input buffer, no per-line parsing.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

It skips any separator, so blank lines, tabs and CRLF all work.

**Rooting.** A breadth-first pass records parents and a processing order.

```nim
  var parentOf = newSeq[int](nodeCount)
  for node in 0..<nodeCount:
    parentOf[node] = -2
  parentOf[0] = -1
  var visitOrder = newSeq[int](nodeCount)
  visitOrder[0] = 0
  var orderLength = 1
  var readIndex = 0
  while readIndex < orderLength:
    let node = visitOrder[readIndex]
    inc readIndex
    for neighbor in adjacency[node]:
      if parentOf[neighbor] == -2:
        parentOf[neighbor] = node
        visitOrder[orderLength] = neighbor
        inc orderLength
```

The reversed order processes children before parents.

**Merge.** One child branch at a time, with the diameter check on each pair.

```nim
    for child in adjacency[node]:
      if parentOf[child] != node:
        continue
      let childWays = heightWays[child]
      var nextWays = newSeq[int64](diameterLimit + 1)
      for height in 0..diameterLimit:
        if currentWays[height] == 0:
          continue
        nextWays[height] += currentWays[height]
        for childHeight in 0..diameterLimit - 1:
          if childWays[childHeight] == 0:
            continue
          let attachedHeight = childHeight + 1
          if height + attachedHeight <= diameterLimit:
            let mergedHeight = if height > attachedHeight: height else: attachedHeight
            nextWays[mergedHeight] += currentWays[height] * childWays[childHeight]
      currentWays = nextWays
```

Skipping the child keeps the old state, attaching multiplies the counts, and the length check enforces the bound.

**Collect and print.** Each vertex contributes the sum over all heights.

```nim
    heightWays[node] = currentWays
    for height in 0..diameterLimit:
      answer += currentWays[height]
```

```nim
  outputBuffer.add $answer
  outputBuffer.add '\n'
  if outputBuffer.len > 65536:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The output is a few kilobytes, and the buffer flushes in blocks.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and scan | `O(input bytes)` | `O(input bytes)` |
| Root the tree | `O(N)` | `O(N)` |
| Merge children | `O(N * K^2)` | `O(N * K)` |
| Output | `O(T)` | `O(T)` |

| Measure | Big O |
|---|---|
| Time per case | `O(N * K^2)` |
| Space per case | `O(N * K)` |

With N = 60 and K = 59 the merge is about 216 thousand steps per case. Enumerating every vertex subset instead is `O(2^N * N)`, which is why the height DP matters.
