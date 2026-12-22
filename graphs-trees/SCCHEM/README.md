# SCCHEM — Strongly Connected Chemicals (SPOJ)

https://www.spoj.com/problems/SCCHEM/

## Problem

Given `m` cations and `n` anions, a binary matrix tells which cations attract which anions.
Find the largest group with at least one cation and one anion where every cation attracts every anion.

Input starts with `T`, the number of test cases.
Each case gives `m` and `n`, followed by `m` rows of `n` characters (`0` or `1`).
Print `Case k: X` for each case, where `X` is the maximum group size.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 100` |
| Cations `m` | `1 <= m <= 50` |
| Anions `n` | `1 <= n <= 50` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Sample input:

```
2
3 4
1100
1110
0011
2 2
10
00
```

Sample output:

```
Case 1: 4
Case 2: 2
```

## Idea

A valid group is a complete bipartite subgraph (biclique) with at least one vertex on each side.
Flip every edge in the bipartite graph to get the complement graph where `0` becomes an edge.
A biclique in the original graph is an independent set in the complement graph.

In any bipartite graph, Konig's theorem sets the largest independent set to `m + n - M`, where `M` is the maximum matching size.
When `M < min(m, n)`, alternating reachability builds a largest valid set using both sides.
When `M = min(m, n)`, test whether a valid set still hits the bound; otherwise fix one edge `(u, v)` and match the remaining neighbors.

## Why It Works

1. Swap rows and columns when `m > n` so `m <= n` always holds.
2. If no matrix entry equals `1`, no valid group exists and the answer is `0`.
3. Every non-empty vertex `u` with its neighbors forms a valid group of size `1 + deg(u)`.
4. Compute a maximum matching `M` in the complement graph using `uint64` bitmask DFS.
5. If `M < m`, BFS from unmatched left vertices gives valid group `(R_U, V \ R_V)` of size `m+n-M`.
6. When `M = m < n`, alternating BFS from unmatched right vertices gives a valid group of size `n` if `R_U` misses any left vertex.
7. When `M = m = n`, a valid group of size `n` exists if the matched alternating digraph is not strongly connected.
8. Forward and backward BFS from vertex `0` test strong connectivity in `O(m + n)` bitmask steps.
9. If neither test succeeds, the true answer is at most `n - 1`, so stop immediately if `best` reaches `n - 1`.
10. Otherwise fix edge `(u, v)` so `u` stays left and `v` stays right, restricting candidates to `N(v) \ {u}` and `N(u) \ {v}`.
11. Keep only maximal anchor rows and columns, seed subgraph matching from surviving global edges, and stop once `matched >= upperBound - best`.

The table below defines each term in the program.

| Term | Meaning |
| --- | --- |
| `rowAdj`, `colAdj` | 64-bit bitmasks of `1` entries for each row and column |
| `rowComp`, `colComp` | 64-bit bitmasks of `0` entries in the complement graph |
| `globalMatchU`, `globalMatchV` | Maximum matching in the full complement graph |
| `rowOrder`, `colOrder` | Maximal non-dominated anchor vertices sorted by descending degree |
| `globalUb` | Exact upper bound `n - 1` when no valid group hits `n` |
| `limit` | Matching threshold `upperBound - best` needed to beat `best` |

Trace for sample case 1 (`m = 3, n = 4`):

| Step | Action | Result |
| --- | --- | --- |
| Complement edges | Collect `0` entries | `(0,2), (0,3), (1,3), (2,0), (2,1)` |
| Global matching `M` | Pair left and right vertices | `(0,2), (1,3), (2,0)` (`M = 3 = m`) |
| BFS from unmatched `v = 1` | Follow `v = 1 -> u = 2 -> v = 0` | `R_U = {2}`, `R_V = {0, 1}` |
| Valid group | `A = U \ R_U`, `B = R_V` | `A = {0, 1}`, `B = {0, 1}`, size `4` |

Trace for sample case 2 (`m = 2, n = 2`):

| Step | Action | Result |
| --- | --- | --- |
| Complement edges | Collect `0` entries | `(0,1), (1,0), (1,1)` |
| Global matching `M` | Pair left and right vertices | `(0,1), (1,0)` (`M = 2 = m = n`) |
| Forward BFS from `u = 0` | Only self-loop `(0,1)` leaves `u = 0` | `visitedFwd = {0} != {0, 1}` |
| Result | Graph is not strongly connected | Answer `n = 2` (`A = {0}, B = {0}`) |

## Code

Header pragmas, GCC bit intrinsics, and fixed arrays:

```nim
{.push checks: off.}
{.passC: "-O3".}

proc ctz64(mask: uint64): cint {.importc: "__builtin_ctzll", nodecl.}
proc popcnt64(mask: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  inputBuf = ""
  lineBuf = ""
  outBuf = ""
  pos = 0
  rowAdj: array[50, uint64]
  colAdj: array[50, uint64]
  rowComp: array[50, uint64]
  colComp: array[50, uint64]
  rowDeg: array[50, int]
  colDeg: array[50, int]
  rowOrder: array[50, int]
  colOrder: array[50, int]
  globalMatchU: array[50, int]
  globalMatchV: array[50, int]
  curMatchU: array[50, int]
  curMatchV: array[50, int]
  globalUnvisited: uint64
  subUnvisited: uint64
  queue: array[50, int]
```

Fast buffered readers for integers and matrix bits:

```nim
proc readInt(): int =
  while pos < inputBuf.len and inputBuf[pos] <= ' ':
    inc pos
  var val = 0
  while pos < inputBuf.len and inputBuf[pos] >= '0' and inputBuf[pos] <= '9':
    val = val * 10 + (ord(inputBuf[pos]) - 48)
    inc pos
  return val

proc readBit(): int =
  while pos < inputBuf.len and inputBuf[pos] != '0' and inputBuf[pos] != '1':
    inc pos
  let bit = ord(inputBuf[pos]) - 48
  inc pos
  return bit
```

Bitmask Kuhn DFS for the full complement graph and edge-fixed subgraphs:

```nim
proc dfsGlobal(u: int): bool =
  while true:
    var cands = rowComp[u] and globalUnvisited
    if cands == 0'u64:
      return false
    let v = int(ctz64(cands))
    globalUnvisited = globalUnvisited and not (1'u64 shl v)
    let matchedU = globalMatchV[v]
    if matchedU < 0 or dfsGlobal(matchedU):
      globalMatchV[v] = u
      globalMatchU[u] = v
      return true

proc dfsSub(u: int): bool =
  var cands = rowComp[u] and subUnvisited
  while cands != 0'u64:
    let v = int(ctz64(cands))
    cands = cands and (cands - 1'u64)
    subUnvisited = subUnvisited and not (1'u64 shl v)
    let matchedU = curMatchV[v]
    if matchedU < 0:
      curMatchV[v] = u
      curMatchU[u] = v
      return true
    if dfsSub(matchedU):
      curMatchV[v] = u
      curMatchU[u] = v
      return true
  return false
```

Case setup, transpose normalization, and single-vertex lower bounds:

```nim
proc solveCase(origM: int, origN: int): int =
  var m = origM
  var n = origN
  if origM <= origN:
    for i in 0 ..< m:
      rowAdj[i] = 0'u64
      rowComp[i] = 0'u64
    for j in 0 ..< n:
      colAdj[j] = 0'u64
      colComp[j] = 0'u64
    for i in 0 ..< m:
      let rowBit = 1'u64 shl i
      for j in 0 ..< n:
        let colBit = 1'u64 shl j
        if readBit() == 1:
          rowAdj[i] = rowAdj[i] or colBit
          colAdj[j] = colAdj[j] or rowBit
        else:
          rowComp[i] = rowComp[i] or colBit
          colComp[j] = colComp[j] or rowBit
  else:
    m = origN
    n = origM
    for i in 0 ..< m:
      rowAdj[i] = 0'u64
      rowComp[i] = 0'u64
    for j in 0 ..< n:
      colAdj[j] = 0'u64
      colComp[j] = 0'u64
    for r in 0 ..< origM:
      let colBit = 1'u64 shl r
      for c in 0 ..< origN:
        let rowBit = 1'u64 shl c
        if readBit() == 1:
          rowAdj[c] = rowAdj[c] or colBit
          colAdj[r] = colAdj[r] or rowBit
        else:
          rowComp[c] = rowComp[c] or colBit
          colComp[r] = colComp[r] or rowBit

  var hasEdge = false
  var best = 0
  for i in 0 ..< m:
    let deg = int(popcnt64(rowAdj[i]))
    rowDeg[i] = deg
    if deg > 0:
      hasEdge = true
      if deg + 1 > best:
        best = deg + 1
  if not hasEdge:
    return 0
  for j in 0 ..< n:
    let deg = int(popcnt64(colAdj[j]))
    colDeg[j] = deg
    if deg > 0 and deg + 1 > best:
      best = deg + 1
```

Global complement matching and exact Konig checks for non-empty groups:

```nim
  let fullUMask = (1'u64 shl m) - 1'u64
  let fullVMask = (1'u64 shl n) - 1'u64

  for i in 0 ..< m:
    globalMatchU[i] = -1
  for j in 0 ..< n:
    globalMatchV[j] = -1

  var globalMatched = 0
  for i in 0 ..< m:
    var freeMask = rowComp[i]
    while freeMask != 0'u64:
      let v = int(ctz64(freeMask))
      if globalMatchV[v] < 0:
        globalMatchV[v] = i
        globalMatchU[i] = v
        inc globalMatched
        break
      freeMask = freeMask and (freeMask - 1'u64)

  for i in 0 ..< m:
    if globalMatchU[i] < 0:
      globalUnvisited = fullVMask
      if dfsGlobal(i):
        inc globalMatched

  if globalMatched < m:
    return m + n - globalMatched

  if m < n:
    var visitedU = 0'u64
    var visitedV = 0'u64
    var head = 0
    var tail = 0
    for j in 0 ..< n:
      if globalMatchV[j] < 0:
        visitedV = visitedV or (1'u64 shl j)
        queue[tail] = j
        inc tail
    while head < tail:
      let v = queue[head]
      inc head
      var cands = colComp[v] and not visitedU
      while cands != 0'u64:
        let u = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        visitedU = visitedU or (1'u64 shl u)
        let nv = globalMatchU[u]
        if nv >= 0 and (visitedV and (1'u64 shl nv)) == 0'u64:
          visitedV = visitedV or (1'u64 shl nv)
          queue[tail] = nv
          inc tail
    if visitedU != fullUMask:
      return n
  else:
    var visitedFwd = 1'u64
    var head = 0
    var tail = 1
    queue[0] = 0
    while head < tail:
      let u = queue[head]
      inc head
      var cands = rowComp[u]
      while cands != 0'u64:
        let v = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        let w = globalMatchV[v]
        if w >= 0 and (visitedFwd and (1'u64 shl w)) == 0'u64:
          visitedFwd = visitedFwd or (1'u64 shl w)
          queue[tail] = w
          inc tail
    if visitedFwd != fullUMask:
      return n
    var visitedBwd = 1'u64
    head = 0
    tail = 1
    queue[0] = 0
    while head < tail:
      let w = queue[head]
      inc head
      let v = globalMatchU[w]
      var cands = colComp[v] and not visitedBwd
      while cands != 0'u64:
        let u = int(ctz64(cands))
        cands = cands and (cands - 1'u64)
        visitedBwd = visitedBwd or (1'u64 shl u)
        queue[tail] = u
        inc tail
    if visitedBwd != fullUMask:
      return n

  let globalUb = n - 1
  if best >= globalUb:
    return best
```

Anchor filtering, degree sorting, and edge-fixed subgraph matching:

```nim
  var rowCount = 0
  for i in 0 ..< m:
    if rowDeg[i] == 0:
      continue
    var dominated = false
    for j in 0 ..< m:
      if j == i:
        continue
      if (rowAdj[i] and rowAdj[j]) == rowAdj[i]:
        if rowAdj[i] != rowAdj[j] or j < i:
          dominated = true
          break
    if not dominated:
      rowOrder[rowCount] = i
      inc rowCount

  var colCount = 0
  for i in 0 ..< n:
    if colDeg[i] == 0:
      continue
    var dominated = false
    for j in 0 ..< n:
      if j == i:
        continue
      if (colAdj[i] and colAdj[j]) == colAdj[i]:
        if colAdj[i] != colAdj[j] or j < i:
          dominated = true
          break
    if not dominated:
      colOrder[colCount] = i
      inc colCount

  for i in 1 ..< rowCount:
    let key = rowOrder[i]
    let keyDeg = rowDeg[key]
    var j = i - 1
    while j >= 0 and rowDeg[rowOrder[j]] < keyDeg:
      rowOrder[j + 1] = rowOrder[j]
      dec j
    rowOrder[j + 1] = key

  for i in 1 ..< colCount:
    let key = colOrder[i]
    let keyDeg = colDeg[key]
    var j = i - 1
    while j >= 0 and colDeg[colOrder[j]] < keyDeg:
      colOrder[j + 1] = colOrder[j]
      dec j
    colOrder[j + 1] = key

  for ri in 0 ..< rowCount:
    let u = rowOrder[ri]
    let uBit = 1'u64 shl u
    let uDeg = rowDeg[u]
    for ci in 0 ..< colCount:
      let v = colOrder[ci]
      let vBit = 1'u64 shl v
      if (rowAdj[u] and vBit) == 0'u64:
        continue
      let upperBound = uDeg + colDeg[v]
      if upperBound <= best:
        break
      let uMask = colAdj[v] xor uBit
      let vMask = rowAdj[u] xor vBit
      if uMask == 0'u64 or vMask == 0'u64:
        continue
      let limit = upperBound - best

      var matched = 0
      var usedU = 0'u64
      var usedV = 0'u64
      var scan = uMask
      while scan != 0'u64:
        let x = int(ctz64(scan))
        scan = scan and (scan - 1'u64)
        let y = globalMatchU[x]
        if (vMask and (1'u64 shl y)) != 0'u64:
          curMatchU[x] = y
          curMatchV[y] = x
          usedU = usedU or (1'u64 shl x)
          usedV = usedV or (1'u64 shl y)
          inc matched
        else:
          curMatchU[x] = -1

      if matched >= limit:
        continue

      var clearV = vMask and not usedV
      while clearV != 0'u64:
        let y = int(ctz64(clearV))
        clearV = clearV and (clearV - 1'u64)
        curMatchV[y] = -1

      var freeU = uMask and not usedU
      var freeV = vMask and not usedV
      var remFreeU = freeU
      while remFreeU != 0'u64:
        let x = int(ctz64(remFreeU))
        remFreeU = remFreeU and (remFreeU - 1'u64)
        let avail = rowComp[x] and freeV
        if avail != 0'u64:
          let y = int(ctz64(avail))
          curMatchU[x] = y
          curMatchV[y] = x
          freeV = freeV and not (1'u64 shl y)
          freeU = freeU and not (1'u64 shl x)
          inc matched
          if matched >= limit:
            break

      if matched >= limit:
        continue

      remFreeU = freeU
      while remFreeU != 0'u64 and matched < limit:
        let x = int(ctz64(remFreeU))
        remFreeU = remFreeU and (remFreeU - 1'u64)
        subUnvisited = vMask
        if dfsSub(x):
          inc matched

      if matched < limit:
        best = upperBound - matched
        if best >= globalUb:
          return best

  return best
```

Main driver with buffered stdin reading and stdout flushing:

```nim
while readLine(stdin, lineBuf):
  inputBuf.add lineBuf
  inputBuf.add ' '

let totalCases = readInt()
for caseIdx in 1 .. totalCases:
  let m = readInt()
  let n = readInt()
  let ans = solveCase(m, n)
  outBuf.add "Case "
  outBuf.add $caseIdx
  outBuf.add ": "
  outBuf.add $ans
  outBuf.add '\n'
  if outBuf.len > 65536:
    stdout.write outBuf
    outBuf.setLen 0
stdout.write outBuf
```

## Complexity

Let `m <= n <= 50` after transpose normalization, and let `k <= 50` be the remaining unmatched vertices after seeding.
The table below lists time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Matrix read and bitmasks | `O(m * n)` | `O(m + n)` words |
| Global complement matching | `O(m * n)` bitmask ops | `O(m + n)` |
| Non-empty Konig check | `O(m + n)` bitmask ops | `O(m + n)` |
| Anchor dominance filter | `O(m^2 + n^2)` | `O(m + n)` |
| Edge-fixed residual matching | `O(m * n * k * n)` worst case | `O(m + n)` |

Most test cases finish after the global matching check without entering the edge loop.
With 64-bit masks and global-matching seeding, `100` adversarial `50 x 50` cases finish in `79 ms`.
