# SENSORNT — Sensor Network (SPOJ)

https://www.spoj.com/problems/SENSORNT/

## Problem

A building has `n` doors and `m` sensors.
Each sensor monitors two doors and has a recommended voltage `w`.
Pick an admissible subset of sensors that covers every door and stays connected through shared doors.

All chosen sensors receive the same supply voltage, which cannot fall below any chosen sensor's rating.
Minimize the margin, which is the largest voltage difference between any two chosen sensors.
The input repeats test cases separated by blank lines and ends with `0`.

| Item | Value |
| --- | --- |
| Doors `n` | 2 to 350 |
| Sensors `m` | `n - 1` to `n (n - 1) / 2` |
| Door indices `a`, `b` | 0 to `n - 1` |
| Voltage `w` | 1 to 32768 (rendered as `215` for `2^15`; sample has `220`) |
| Time limit | 16760 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
3
3
0 1 220
1 2 120
2 0 160

4
5
2 3 80
1 3 80
0 1 180
2 1 200
3 0 140

0
```

Sample output:

```
40
60
```

## Idea

Model doors as vertices and sensors as undirected weighted edges.
An admissible sensor subset covers all vertices and forms one connected component of edges.
That condition holds if and only if the subset contains a spanning tree of the graph.

Removing extra edges from a connected spanning subgraph never increases the voltage margin.
So the task asks for a spanning tree minimizing `max(w) - min(w)`.

Sort all edges by non-decreasing voltage and insert them one at a time.
Keep a maximum spanning forest in a link-cut tree with explicit edge nodes.
When a full spanning tree exists, compare the newest voltage to the smallest active tree voltage.

## Why It Works

1. Any spanning tree covers every door because `n >= 2` and every vertex has degree at least one.
   It is connected in the line graph because a vertex path between two edges yields shared-door hops.
2. Conversely, an admissible subset induces a connected graph over all `n` doors.
   Any spanning tree of that subgraph keeps a margin no larger than the original subset.
3. Process sorted edges `e_0, e_1, ..., e_(m-1)` in order.
   For a fixed prefix `0..i`, the spanning tree with the largest minimum edge weight gives the best margin ending at `e_i`.
4. Adding `e_i` to a maximum spanning forest either joins two trees or closes a cycle.
   Replacing the minimum-index edge on that cycle maintains a maximum spanning forest by the cycle property.
5. Equal-weight replacements do not alter the weight multiset of any maximum spanning forest.
   Skipping them preserves optimality while avoiding unnecessary tree updates.
6. Active tree edges carry a flag in `inTree`, indexed in sorted order.
   Advancing `minPtr` only forward finds the exact minimum active edge index in linear total time.
7. Edge weights fit in `0..32768`, so counting sort orders them quickly when the span is at most `131072`.
   A bottom-up merge sort handles larger spans without changing the core algorithm.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  InfEdge = 2147483647'i32
  CountSortLimit = 131072'i64
  OutCap = 1 shl 18

var
  inputData: string
  inputLen = 0
  inputPos = 0
  outBuf = newString(OutCap)
  outPos = 0

  rawU: seq[int32]
  rawV: seq[int32]
  rawW: seq[int64]
  sortedU: seq[int32]
  sortedV: seq[int32]
  sortedW: seq[int64]
  order: seq[int32]
  mergeTmp: seq[int32]
  counts: seq[int32]
  inTree: seq[uint8]

  leftChild: seq[int32]
  rightChild: seq[int32]
  parentNode: seq[int32]
  revFlag: seq[uint8]
  nodeEdge: seq[int32]
  minNode: seq[int32]
  slotU: seq[int32]
  slotV: seq[int32]
  splayStack: seq[int32]
  freeSlots: seq[int32]

proc loadInput() =
  var cap = 1 shl 20
  inputData = newString(cap)
  while true:
    if inputLen == cap:
      cap = cap shl 1
      inputData.setLen(cap)
    let chunk = stdin.readBuffer(addr inputData[inputLen], cap - inputLen)
    if chunk <= 0:
      break
    inputLen += chunk

proc readNextInt(value: var int64): bool =
  while inputPos < inputLen and ord(inputData[inputPos]) <= 32:
    inc inputPos
  if inputPos >= inputLen:
    return false
  var neg = false
  if inputData[inputPos] == '-':
    neg = true
    inc inputPos
  var acc = 0'i64
  while inputPos < inputLen:
    let ch = ord(inputData[inputPos])
    if ch < ord('0') or ch > ord('9'):
      break
    acc = acc * 10'i64 + int64(ch - ord('0'))
    inc inputPos
  if neg:
    acc = -acc
  value = acc
  return true

proc flushOutput() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeIntLine(value: int64) =
  if outPos + 32 > OutCap:
    flushOutput()
  var v = value
  if v == 0'i64:
    outBuf[outPos] = '0'
    inc outPos
  else:
    var digits: array[24, char]
    var k = 0
    while v > 0'i64:
      let q = v div 10'i64
      digits[k] = char(ord('0') + int(v - q * 10'i64))
      v = q
      inc k
    while k > 0:
      dec k
      outBuf[outPos] = digits[k]
      inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc ensureEdgeCap(m: int) =
  if rawU.len < m:
    rawU.setLen(m)
    rawV.setLen(m)
    rawW.setLen(m)
    sortedU.setLen(m)
    sortedV.setLen(m)
    sortedW.setLen(m)
    inTree.setLen(m)

proc ensureNodeCap(limit: int) =
  if leftChild.len < limit:
    leftChild.setLen(limit)
    rightChild.setLen(limit)
    parentNode.setLen(limit)
    revFlag.setLen(limit)
    nodeEdge.setLen(limit)
    minNode.setLen(limit)
    slotU.setLen(limit)
    slotV.setLen(limit)
    splayStack.setLen(limit)
    freeSlots.setLen(limit)

proc pull(x: int32) {.inline.} =
  var best = x
  var bestKey = nodeEdge[x]
  let lc = leftChild[x]
  if lc != 0'i32:
    let ml = minNode[lc]
    if nodeEdge[ml] < bestKey:
      best = ml
      bestKey = nodeEdge[ml]
  let rc = rightChild[x]
  if rc != 0'i32:
    let mr = minNode[rc]
    if nodeEdge[mr] < bestKey:
      best = mr
  minNode[x] = best

proc applyRev(x: int32) {.inline.} =
  if x != 0'i32:
    let tmp = leftChild[x]
    leftChild[x] = rightChild[x]
    rightChild[x] = tmp
    revFlag[x] = revFlag[x] xor 1'u8

proc push(x: int32) {.inline.} =
  if revFlag[x] != 0'u8:
    applyRev(leftChild[x])
    applyRev(rightChild[x])
    revFlag[x] = 0'u8

proc isRoot(x: int32): bool {.inline.} =
  let p = parentNode[x]
  p == 0'i32 or (leftChild[p] != x and rightChild[p] != x)

proc rotate(x: int32) =
  let p = parentNode[x]
  let g = parentNode[p]
  if not isRoot(p):
    if leftChild[g] == p:
      leftChild[g] = x
    else:
      rightChild[g] = x
  parentNode[x] = g
  if leftChild[p] == x:
    let sub = rightChild[x]
    leftChild[p] = sub
    if sub != 0'i32:
      parentNode[sub] = p
    rightChild[x] = p
  else:
    let sub = leftChild[x]
    rightChild[p] = sub
    if sub != 0'i32:
      parentNode[sub] = p
    leftChild[x] = p
  parentNode[p] = x
  pull(p)
  pull(x)

proc splay(x: int32) =
  var top = 0
  var cur = x
  splayStack[top] = cur
  inc top
  while not isRoot(cur):
    cur = parentNode[cur]
    splayStack[top] = cur
    inc top
  while top > 0:
    dec top
    push(splayStack[top])
  while not isRoot(x):
    let p = parentNode[x]
    if not isRoot(p):
      let g = parentNode[p]
      if (leftChild[p] == x) == (leftChild[g] == p):
        rotate(p)
      else:
        rotate(x)
    rotate(x)

proc access(x: int32) =
  var last = 0'i32
  var cur = x
  while cur != 0'i32:
    splay(cur)
    rightChild[cur] = last
    pull(cur)
    last = cur
    cur = parentNode[cur]
  splay(x)

proc makeRoot(x: int32) {.inline.} =
  access(x)
  applyRev(x)

proc linkEdge(slot, edgeIdx, u, v: int32) =
  nodeEdge[slot] = edgeIdx
  minNode[slot] = slot
  leftChild[slot] = 0'i32
  rightChild[slot] = 0'i32
  parentNode[slot] = 0'i32
  revFlag[slot] = 0'u8
  slotU[slot] = u
  slotV[slot] = v
  makeRoot(u)
  parentNode[u] = slot
  parentNode[slot] = v

proc cutEdge(slot: int32) =
  let eu = slotU[slot]
  let ev = slotV[slot]
  makeRoot(eu)
  access(slot)
  leftChild[slot] = 0'i32
  parentNode[eu] = 0'i32
  pull(slot)
  makeRoot(slot)
  access(ev)
  leftChild[ev] = 0'i32
  parentNode[slot] = 0'i32
  pull(ev)

proc sortEdges(m: int; minW, maxW: int64) =
  let span = maxW - minW
  if span <= CountSortLimit:
    let buckets = int(span) + 1
    if counts.len < buckets:
      counts.setLen(buckets)
    for b in 0 ..< buckets:
      counts[b] = 0'i32
    for i in 0 ..< m:
      inc counts[int(rawW[i] - minW)]
    var total = 0'i32
    for b in 0 ..< buckets:
      let c = counts[b]
      counts[b] = total
      total += c
    for i in 0 ..< m:
      let b = int(rawW[i] - minW)
      let dst = int(counts[b])
      inc counts[b]
      sortedU[dst] = rawU[i]
      sortedV[dst] = rawV[i]
      sortedW[dst] = rawW[i]
  else:
    if order.len < m:
      order.setLen(m)
      mergeTmp.setLen(m)
    for i in 0 ..< m:
      order[i] = int32(i)
    var width = 1
    while width < m:
      var left = 0
      while left < m:
        var mid = left + width
        if mid > m:
          mid = m
        var right = mid + width
        if right > m:
          right = m
        var p = left
        var q = mid
        var k = left
        while p < mid and q < right:
          if rawW[order[p]] <= rawW[order[q]]:
            mergeTmp[k] = order[p]
            inc p
          else:
            mergeTmp[k] = order[q]
            inc q
          inc k
        while p < mid:
          mergeTmp[k] = order[p]
          inc p
          inc k
        while q < right:
          mergeTmp[k] = order[q]
          inc q
          inc k
        for t in left ..< right:
          order[t] = mergeTmp[t]
        left += width shl 1
      width = width shl 1
    for i in 0 ..< m:
      let src = int(order[i])
      sortedU[i] = rawU[src]
      sortedV[i] = rawV[src]
      sortedW[i] = rawW[src]

proc solveCase(n, m: int; minW, maxW: int64): int64 =
  sortEdges(m, minW, maxW)
  let totalNodes = n * 2 + 2
  ensureNodeCap(totalNodes)
  leftChild[0] = 0'i32
  rightChild[0] = 0'i32
  parentNode[0] = 0'i32
  revFlag[0] = 0'u8
  nodeEdge[0] = InfEdge
  minNode[0] = 0'i32
  for v in 1 .. n:
    let vi = int32(v)
    leftChild[v] = 0'i32
    rightChild[v] = 0'i32
    parentNode[v] = 0'i32
    revFlag[v] = 0'u8
    nodeEdge[v] = InfEdge
    minNode[v] = vi
  var freeTop = 0
  for s in n + 1 ..< n * 2:
    freeSlots[freeTop] = int32(s)
    inc freeTop
  for i in 0 ..< m:
    inTree[i] = 0'u8

  let targetEdges = n - 1
  var edgeCount = 0
  var minPtr = 0
  var hasTree = false
  var bestMargin = 0'i64

  for i in 0 ..< m:
    let u = sortedU[i]
    let v = sortedV[i]
    if u == v:
      continue
    makeRoot(u)
    access(v)
    if parentNode[u] == 0'i32:
      dec freeTop
      let slot = freeSlots[freeTop]
      linkEdge(slot, int32(i), u, v)
      inTree[i] = 1'u8
      inc edgeCount
    else:
      let worstSlot = minNode[v]
      let oldIdx = int(nodeEdge[worstSlot])
      if sortedW[oldIdx] == sortedW[i]:
        continue
      inTree[oldIdx] = 0'u8
      cutEdge(worstSlot)
      linkEdge(worstSlot, int32(i), u, v)
      inTree[i] = 1'u8
    if edgeCount == targetEdges:
      while inTree[minPtr] == 0'u8:
        inc minPtr
      let margin = sortedW[i] - sortedW[minPtr]
      if not hasTree or margin < bestMargin:
        hasTree = true
        bestMargin = margin
        if bestMargin == 0'i64:
          break
  return bestMargin

proc main() =
  loadInput()
  var val = 0'i64
  while readNextInt(val):
    let n = int(val)
    if n == 0:
      break
    discard readNextInt(val)
    let m = int(val)
    ensureEdgeCap(m)
    var minW = 0'i64
    var maxW = 0'i64
    var a = 0'i64
    var b = 0'i64
    var w = 0'i64
    for i in 0 ..< m:
      discard readNextInt(a)
      discard readNextInt(b)
      discard readNextInt(w)
      rawU[i] = int32(a + 1'i64)
      rawV[i] = int32(b + 1'i64)
      rawW[i] = w
      if i == 0:
        minW = w
        maxW = w
      else:
        if w < minW:
          minW = w
        if w > maxW:
          maxW = w
    writeIntLine(solveCase(n, m, minW, maxW))
  flushOutput()

main()
```

## Complexity

- **Time:** `O(m log n + range)` with counting sort for spans up to `131072`.
  Larger spans use merge sort and run in `O(m log m + m log n)`.
  Each edge triggers at most one query, cut, and link in the link-cut tree in `O(log n)` amortized time.
  The pointer `minPtr` scans `inTree` once in `O(m)` total time.
- **Space:** `O(n + m + range)` with counting sort, or `O(n + m)` with merge sort.
  The link-cut tree stores `n` vertex nodes and `n - 1` reusable edge slots.
