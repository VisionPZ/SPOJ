# IOIISL08 — Islands (SPOJ)

<https://www.spoj.com/problems/IOIISL08/>

## Problem

A park contains `N` islands numbered `1` to `N`.
Each island `i` builds one two-way bridge to a different island `Ii` with length `Li`.
Pairs of islands also have ferries, usable only to move to an unvisited island in a different connected component.

You start at any island and visit each island at most once.
You want the maximum total length of bridges you walk across.

**Input:** `N` (`2 <= N <= 100000`), followed by `N` lines holding `Ii` and `Li` (`1 <= Li <= 1000000`).
**Output:** One integer holding the maximum walking distance (fits in signed 64-bit integer).

## Idea

Each island has one outgoing edge, so every connected component contains exactly one cycle with rooted trees attached to its vertices.
The answer equals the sum of the longest simple path inside each connected component.

Peel all tree nodes off with a queue from leaves inward.
Each tree node updates its parent with the longest downward path and the longest path confined to that subtree.

When peeling ends, only cycle vertices remain with `inDeg` equal to `1`.
Walk each cycle once, splitting simple paths into two groups around the closing edge between the last and first cycle vertices.

Track two running prefix maxima while walking the cycle.
Update both groups in one pass with no extra deque or cycle array.

## Why It Works

Removing a component's single cycle breaks the component into disjoint rooted trees, one per cycle vertex.
Every simple path in the component takes one of two forms:

1. **Tree path:** It touches at most one cycle vertex, so it stays inside one attached tree.
   Its length is bounded by `treeDiam[cur]`, computed during leaf peeling.
2. **Cycle path:** It enters the cycle at vertex `i`, walks one arc to vertex `j`, and exits into `j`'s tree.
   Its length is `bestDepth[i] + dist(i, j) + bestDepth[j]`.

For a fixed cycle traversal `0..k-1` with prefix distances `P[j]` and total cycle length `S`, every pair `0 <= i < j < k` gives two arcs.
The table below compares both arc expressions in one forward pass.

| Arc group | Uses closing edge | Path length expression |
| --- | --- | --- |
| `noWrap` | No | `(bestDepth[j] + P[j]) + max(bestDepth[i] - P[i])` |
| `wrapVal` | Yes | `S + (bestDepth[j] - P[j]) + max(bestDepth[i] + P[i])` |

Both running maxima depend only on earlier indices `i < j`.
Adding `S` once after the loop finishes handles every wrap-around path, including parallel-edge 2-cycles (`k = 2`).

## Code

The full solution lives in [`solution.nim`](solution.nim).
Leaf peeling computes `bestDepth` and `treeDiam` iteratively without recursion.

```nim
  while headIdx < tailIdx:
    let node = int(queue[headIdx])
    inc headIdx
    let parent = int(target[node])
    let candidate = bestDepth[node] + int64(bridgeLen[node])
    let nodeDiam = treeDiam[node]
    if nodeDiam > treeDiam[parent]:
      treeDiam[parent] = nodeDiam
    let throughParent = bestDepth[parent] + candidate
    if throughParent > treeDiam[parent]:
      treeDiam[parent] = throughParent
    if candidate > bestDepth[parent]:
      bestDepth[parent] = candidate
    dec inDeg[parent]
    if inDeg[parent] == 0:
      queue[tailIdx] = int32(parent)
      inc tailIdx
```

Each remaining node with `inDeg[start] > 0` starts one unvisited cycle.
One loop clears the cycle, measures `bestNoWrap` and `bestWrapMinusSum`, and adds `compDiam` to `totalAns`.

```nim
      while true:
        inDeg[cur] = 0
        let curDepth = bestDepth[cur]
        let curTreeDiam = treeDiam[cur]
        if curTreeDiam > compDiam:
          compDiam = curTreeDiam
        if first:
          maxMinus = curDepth
          maxPlus = curDepth
          first = false
        else:
          let noWrap = curDepth + cycleSum + maxMinus
          if noWrap > bestNoWrap:
            bestNoWrap = noWrap
          let wrapVal = curDepth - cycleSum + maxPlus
          if wrapVal > bestWrapMinusSum:
            bestWrapMinusSum = wrapVal
          let candMinus = curDepth - cycleSum
          if candMinus > maxMinus:
            maxMinus = candMinus
          let candPlus = curDepth + cycleSum
          if candPlus > maxPlus:
            maxPlus = candPlus
        cycleSum += int64(bridgeLen[cur])
        cur = int(target[cur])
        if cur == start:
          break
```

## Complexity

The table below summarizes time and memory cost in terms of `N`.

| Metric | Bound | Notes |
| --- | --- | --- |
| Time | `O(N)` | Each node enters the queue or a cycle walk once. |
| Space | `O(N)` | Flat arrays store edges, degrees, depths, and diameters. |
| Max sum | `<= 10^11` | Fits inside signed 64-bit integers (`int64`). |

Linear time and iterative peeling keep deep trees safe from stack overflow and well under the 100 ms limit.
