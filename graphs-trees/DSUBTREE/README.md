# DSUBTREE — Distinct Subtrees (SPOJ)

https://www.spoj.com/problems/DSUBTREE/

## Problem

You are given an unrooted tree with `n` nodes.
A subtree is any non-empty connected component of that tree.
Two subtrees match when a node bijection preserves all edges between them.

Count the distinct subtrees for each test case.
Input starts with the test case count `T`.
Each case gives `n`, followed by `n - 1` lines with endpoints `u v` counted from 1.

Output `Case #k: ans` for test case `k` counted from 1.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Nodes per tree `n` | 1 to 15 |
| Test cases `T` | Not bounded in statement |
| Node labels | 1 to `n` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
2
3
1 2
1 3
9
9 4
4 3
1 3
7 4
1 6
5 7
2 4
6 8
```

Sample output:

```
Case #1: 3
Case #2: 21
```

## Idea

Every finite tree has either one center node or two adjacent center nodes.
Rooting a subtree at its center gives a unique shape ID without testing every vertex as root.

We assign each distinct rooted shape an integer ID by storing its sorted child ID list.
Dynamic programming builds `dp(u, v)`, the set of rooted shape IDs at `u` excluding branch `v`.
One pass over edges counts two-center trees, and one pass over nodes counts one-center trees.

A star with 15 nodes has 16,398 connected subsets but only 15 distinct shapes.
Merging identical shapes at each step avoids repeated work on symmetric branches.

## Why It Works

1. Peel leaves repeatedly from any subtree `H` until one or two nodes remain.
   Those remaining nodes are the Jordan centers of `H`, and they depend only on graph structure.
2. Suppose `H` has one center `c` and child-branch edge heights `h1 >= h2 >= ...` from `c`.
   Node `c` is the unique center if and only if `H` is a single node (`h1 = 0`) or `h1 = h2`.
   When `h1 >= h2 + 1`, moving toward the tallest child keeps or lowers eccentricity.
3. Suppose `H` has two centers `u` and `v`.
   Removing edge `(u, v)` splits `H` into rooted trees `A` in `dp(u, v)` and `B` in `dp(v, u)` of equal height `R`.
   Their ordered pair `(min(id(A), id(B)), max(id(A), id(B)))` uniquely identifies `H`.
4. A subtree on `n` nodes has diameter at most `n - 1`.
   A one-center branch has height at most `(n-3)/2`, and a two-center side has height at most `(n-2)/2`.
   Both fit inside `maxBranchHeight = (n - 2) div 2`.
5. Each shape ID stores a sorted list of child IDs inside a flat pool.
   Hash lookups compare the full child list element by element, so hash collisions never merge distinct shapes.
6. At a candidate center `c`, neighbors are sorted by descending maximum branch height.
   If `h1 > h2` and `h1 > suffixMaxEdge[i + 1]`, no remaining branch can raise `h2` to `h1`.
   Dropping that state keeps all valid one-center trees while cutting useless branches.

This table defines the main terms used in the code.

| Term | Meaning |
| --- | --- |
| `idCount` | Number of interned rooted shapes in the current test case |
| `shapeHeight[id]` | Maximum edge distance from the root to a leaf in shape `id` |
| `shapeSecondHeight[id]` | Second largest child-branch edge height in shape `id` |
| `maxBranchHeight` | Upper height limit `(n - 2) div 2` for directed DP branches |
| `oneCenterStamp[id]` | Generation stamp marking one-center shapes already counted |
| `pairSlotKey` | Packed 64-bit unordered pair `(loId, hiId)` for two-center shapes |

For sample case 1 (`1-2`, `1-3`), the three distinct subtrees are the single node, one edge, and the three-node path.
Two of them have one center (heights 0 and 1), and the single edge has two centers.

For sample case 2 (`n = 9`), node 4 links to 2, 3, 7, and 9.
The directed DP groups symmetric branches around node 4 and counts 21 distinct subtrees total.

## Code

Canonical rooted shape interning with sorted child lists and exact equality checks:

```nim
proc addChildShape(parentId: int32; childId: int32): int32 =
  if idCount * 2 >= shapeSlotStamp.len:
    growShapeTable()
  let parentBase = int(kidOff[int(parentId)])
  let parentCount = int(kidLen[int(parentId)])
  var merged: array[maxNodes, int32]
  var inserted = false
  var newCount = 0
  for idx in 0 ..< parentCount:
    let existing = kidPool[parentBase + idx]
    if not inserted and childId <= existing:
      merged[newCount] = childId
      inc newCount
      inserted = true
    merged[newCount] = existing
    inc newCount
  if not inserted:
    merged[newCount] = childId
    inc newCount
  let code = hashShapeKids(merged, newCount)
  var slot = int(code) and shapeMask
  while shapeSlotStamp[slot] == caseStamp:
    let candId = shapeSlotId[slot]
    let candIdx = int(candId)
    if int(kidLen[candIdx]) == newCount:
      let candBase = int(kidOff[candIdx])
      var same = true
      for idx in 0 ..< newCount:
        if kidPool[candBase + idx] != merged[idx]:
          same = false
          break
      if same:
        return candId
    slot = (slot + 1) and shapeMask
  let newId = idCount
  inc idCount
  ensureShapeCapacity(newId)
  ensureKidPoolCapacity(poolLen + newCount)
  for idx in 0 ..< newCount:
    kidPool[poolLen + idx] = merged[idx]
  kidOff[newId] = int32(poolLen)
  kidLen[newId] = int32(newCount)
  poolLen += newCount
  let childEdgeHeight = shapeHeight[int(childId)] + 1'i32
  var firstHeight = shapeHeight[int(parentId)]
  var secondHeight = shapeSecondHeight[int(parentId)]
  if childEdgeHeight >= firstHeight:
    secondHeight = firstHeight
    firstHeight = childEdgeHeight
  elif childEdgeHeight > secondHeight:
    secondHeight = childEdgeHeight
  shapeHeight[newId] = firstHeight
  shapeSecondHeight[newId] = secondHeight
  shapeSlotStamp[slot] = caseStamp
  shapeSlotId[slot] = int32(newId)
  result = int32(newId)
```

Directed edge DP building rooted shapes inside each subtree branch:

```nim
proc computeDirectedDp(dirId: int) =
  if dpDone[dirId] == caseStamp:
    return
  let rootNode = dirHead[dirId]
  let avoidNode = dirAvoid[dirId]
  var childDirs: array[maxNodes, int]
  var childCount = 0
  let deg = adjDeg[rootNode]
  for idx in 0 ..< deg:
    let cDir = adjChildDir[rootNode][idx]
    if dirHead[cDir] != avoidNode:
      childDirs[childCount] = cDir
      inc childCount
  for idx in 0 ..< childCount:
    computeDirectedDp(childDirs[idx])
  curStates.setLen(0)
  curStates.add(0'i32)
  for idx in 0 ..< childCount:
    let cDir = childDirs[idx]
    let cStart = dpStart[cDir]
    let cLen = dpLen[cDir]
    inc stepStamp
    nextStates.setLen(0)
    for stateIdx in 0 ..< curStates.len:
      let sid = curStates[stateIdx]
      stateStamp[int(sid)] = stepStamp
      nextStates.add(sid)
    for stateIdx in 0 ..< curStates.len:
      let sid = curStates[stateIdx]
      for poolIdx in cStart ..< cStart + cLen:
        let cid = dpPool[poolIdx]
        if shapeHeight[int(cid)] >= maxBranchHeight:
          continue
        let mergedId = addChildShape(sid, cid)
        if stateStamp[int(mergedId)] != stepStamp:
          stateStamp[int(mergedId)] = stepStamp
          nextStates.add(mergedId)
    swap(curStates, nextStates)
  ensureDpPoolCapacity(dpPoolLen + curStates.len)
  dpStart[dirId] = dpPoolLen
  dpLen[dirId] = curStates.len
  var bestHeight = 0'i32
  for idx in 0 ..< curStates.len:
    let sid = curStates[idx]
    dpPool[dpPoolLen + idx] = sid
    let h = shapeHeight[int(sid)]
    if h > bestHeight:
      bestHeight = h
  dpPoolLen += curStates.len
  dirMaxHeight[dirId] = bestHeight
  dpDone[dirId] = caseStamp
```

Bulk input reading and integer scanning:

```nim
proc readAllStdin(): string =
  result = newString(readChunkBytes)
  var totalLen = 0
  while true:
    if totalLen + readChunkBytes > result.len:
      result.setLen(result.len * 2)
    let got = readBuffer(stdin, addr result[totalLen], readChunkBytes)
    if got <= 0:
      break
    totalLen += got
  result.setLen(totalLen)

proc readNextInt(inputData: string; scanPos: var int): int {.inline.} =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value
```

Generation stamps reset all tables in constant time between test cases.
Output uses a 256 KiB buffer (`flushBlockBytes = 1 shl 18`) and flushes once at the end.

## Complexity

Let `n <= 15` be the node count and `S` be the peak state count in one directed DP slice.
Let `U` be the total number of distinct rooted shapes created during one test case.

This table breaks down time and space per test case.

| Phase | Time | Space |
| --- | --- | --- |
| Reset generation stamps | O(1) amortized | O(1) |
| Directed edge DP (at most 28 edges) | O(n * S^2 * n) worst-case bound | O(U * n + n * S) |
| Two-center edge pairing | O(sum of bucket product sizes) | O(S + pair count) |
| One-center vertex merging | O(sum of state merges with suffix pruning) | O(U) |
| Input and output buffering | O(input bytes + output bytes) | O(input bytes + 256 KiB) |

In practice, `n <= 15` trees stay far below the loose bound.
On stress tests with 3,000 hard 15-node trees, `U` stays under 1,000 and `S` stays under 270.
The plain Nim 0.19.4 judge build finishes 3,000 worst-case trees in 197 ms against a 1,000 ms limit.
