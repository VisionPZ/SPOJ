# TUPLEDIV — Tuple Division (SPOJ)

https://www.spoj.com/problems/TUPLEDIV/

## Problem

You are given `N` tuples, each with `M` integer values.
You must pick disjoint subsets for `M` groups, where group `j` has size `C_j`.
Each tuple can belong to at most one group.

The score of group `j` is the sum of dimension `j` across its chosen tuples.
Output the lexicographically largest score vector `(score_1, score_2, ..., score_M)`.

Input starts with `T`, the number of test cases.
Each case gives `N`, `M`, the `M` group sizes `C_j`, and `N` lines of `M` integers `T_ij`.
Output one line of `M` space-separated scores per test case.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | Up to 50 |
| Tuples `N` | 1 to 10000 |
| Dimensions `M` | 1 to 10 |
| Values `T_ij` | 0 to 10000 |
| Group sizes `C_j` | `C_j >= 0`, sum at most `N` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
2
4 2
2 1
3 2
2 1
2 2
1 1
4 3
1 1 2
8 7 1
8 7 2
8 7 4
8 2 3
```

Sample output:

```
5 2
8 7 7
```

## Idea

We pick groups one by one from group 0 to group `M - 1`.
Think of each processed group as a room that holds `C_j` tuples.
Some tuples can move between rooms without lowering any earlier score.

At step `k`, every tuple keeps a bitmask of earlier rooms it may join.
A flag marks whether that tuple may stay free or enter room `k`.
We sort eligible tuples descending by dimension `k` and fill room `k` via augmenting paths.

After filling room `k`, we solve a tiny difference-constraint graph on `k + 2` nodes.
That graph gives exact integer dual potentials for every room and the free pool.
We keep only tight edges for later steps, preserving all optimal choices.

## Why It Works

1. Treat earlier choices as a bipartite matching between `N` tuples and rooms `0..k-1`.
   Each matched edge carries zero weight in step `k`.
2. Edges from room `k` to eligible tuples carry weight `T_ik`.
   Every unmatched eligible tuple acts as a free sink with weight zero.
3. Let `R` be the set of rooms that can reach a free tuple in the residual graph.
   A tuple `i` can enter room `k` if its current owner is in `R` or free.
4. Every augmenting path from `i` to a free tuple has total weight exactly `T_ik`.
   All shifted edges along the path belong to earlier rooms and have weight zero.
5. During step `k`, augmenting only moves tuples that already belong to rooms in `R`.
   No room outside `R` can gain an edge into `R`, so `R` only shrinks.
6. Scanning eligible tuples in descending `T_ik` order finds the exact maximum-weight matching.
   Taking `C_k` reachable tuples achieves the optimal score for group `k`.
7. After step `k`, integer potentials `dual[0..k+1]` satisfy every dual inequality with `dual[sink] = 0`.
   By complementary slackness, an edge belongs to an optimal prefix matching only if it is tight.
8. Every non-tight edge can be dropped, and no optimal assignment is lost.
   Every remaining prefix matching achieves the exact same score tuple `(opt_0, ..., opt_k)`.

This table defines the main terms used in the code.

| Term | Meaning |
| --- | --- |
| `owner[i]` | Room holding tuple `i`, or `FreeSlot` if unmatched |
| `avail[i]` | Bitmask of rooms `0..k-1` tight for tuple `i` |
| `canFree[i]` | True if tuple `i` may stay unmatched for later groups |
| `reach[g]` | True if room `g` can reach an unmatched tuple |
| `bucketLen[s][g]` | Count of tuples owned by `s` with bit `g` set |
| `dual[v]` | Integer potential on room `v` or the free sink |

On sample case 2, `N = 4`, `M = 3`, and `C = [1, 1, 2]`.
The four tuples are `(8, 7, 1)`, `(8, 7, 2)`, `(8, 7, 4)`, and `(8, 2, 3)`.

This table traces the state after each step on sample case 2.

| Step | Score | `canFree` tuples | Notes |
| --- | --- | --- | --- |
| `k = 0` | 8 | All 4 tuples | All tie at 8, all get bit 0 |
| `k = 1` | 7 | All 4 tuples | Tuples 0, 1, 2 tie at 7 and get bit 1 |
| `k = 2` | 7 | Not needed | Picks 4 and 3 directly for room 2 |

The output line is `8 7 7`.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 10000
  MaxM = 10
  MaxV = 10000
  FreeSlot = MaxM
  NegInf = -1000000000'i32
  InBufCap = 1 shl 20
  OutBufCap = 1 shl 18

var
  inBuf: array[InBufCap, char]
  inPos = 0
  inLen = 0
  outBuf: array[OutBufCap, char]
  outLen = 0
  numBuf: array[24, char]

  values: array[MaxM * MaxN, int32]
  demand: array[MaxM, int32]
  scores: array[MaxM, int64]
  owner: array[MaxN, int8]
  avail: array[MaxN, int16]
  canFree: array[MaxN, bool]
  freeItems: array[MaxN, int32]
  sortedItems: array[MaxN, int32]
  valCount: array[MaxV + 1, int32]
  bucketData: seq[int32]
  bucketPos: seq[int32]
  bucketLen: array[MaxM + 1, array[MaxM, int32]]
  reach: array[MaxM + 1, bool]
  parentGroup: array[MaxM + 1, int32]
  bfsQueue: array[MaxM + 2, int32]

proc refillInput() {.inline.} =
  inLen = stdin.readBuffer(addr inBuf[0], InBufCap)
  inPos = 0

proc readByte(): int {.inline.} =
  if inPos >= inLen:
    refillInput()
    if inLen == 0:
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc nextInt(): int =
  var ch = readByte()
  while ch >= 0 and ch <= 32:
    ch = readByte()
  if ch < 0:
    return -1
  var acc = 0
  while ch >= 48 and ch <= 57:
    acc = acc * 10 + (ch - 48)
    ch = readByte()
  result = acc

proc flushOutput() {.inline.} =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeByte(ch: char) {.inline.} =
  if outLen >= OutBufCap:
    flushOutput()
  outBuf[outLen] = ch
  inc outLen

proc writeInt64(val: int64) {.inline.} =
  if outLen + 32 > OutBufCap:
    flushOutput()
  if val == 0:
    outBuf[outLen] = '0'
    inc outLen
    return
  var x = val
  var cnt = 0
  while x > 0:
    let q = x div 10
    numBuf[cnt] = chr(48 + int(x - q * 10))
    inc cnt
    x = q
  while cnt > 0:
    dec cnt
    outBuf[outLen] = numBuf[cnt]
    inc outLen

proc lowestBit(mask: int): int {.inline.} =
  var m = mask
  var idx = 0
  if (m and 255) == 0:
    m = m shr 8
    idx += 8
  if (m and 15) == 0:
    m = m shr 4
    idx += 4
  if (m and 3) == 0:
    m = m shr 2
    idx += 2
  if (m and 1) == 0:
    idx += 1
  result = idx

proc addToBucket(slot: int, grp: int, item: int) {.inline.} =
  let base = (slot * MaxM + grp) * MaxN
  let idx = int(bucketLen[slot][grp])
  bucketData[base + idx] = int32(item)
  bucketPos[grp * MaxN + item] = int32(idx)
  bucketLen[slot][grp] = int32(idx + 1)

proc removeFromBucket(slot: int, grp: int, item: int) {.inline.} =
  let base = (slot * MaxM + grp) * MaxN
  let lastIdx = int(bucketLen[slot][grp]) - 1
  let idx = int(bucketPos[grp * MaxN + item])
  if idx != lastIdx:
    let lastItem = int(bucketData[base + lastIdx])
    bucketData[base + idx] = int32(lastItem)
    bucketPos[grp * MaxN + lastItem] = int32(idx)
  bucketLen[slot][grp] = int32(lastIdx)

proc computeReach(curGroup: int) {.inline.} =
  for g in 0..<curGroup:
    reach[g] = false
  reach[FreeSlot] = true
  var qHead = 0
  var qTail = 1
  bfsQueue[0] = int32(FreeSlot)
  while qHead < qTail:
    let targetSlot = int(bfsQueue[qHead])
    inc qHead
    for g in 0..<curGroup:
      if not reach[g] and bucketLen[targetSlot][g] > 0:
        reach[g] = true
        bfsQueue[qTail] = int32(g)
        inc qTail

proc chooseItem(item: int, curGroup: int) =
  let startSlot = int(owner[item])
  var needRecompute = false
  var m = int(avail[item])
  while m != 0:
    let j = lowestBit(m)
    m = m and (m - 1)
    removeFromBucket(startSlot, j, item)
    if bucketLen[startSlot][j] == 0:
      needRecompute = true
  owner[item] = int8(curGroup)
  if startSlot != FreeSlot:
    for g in 0..<curGroup:
      parentGroup[g] = -1
    parentGroup[FreeSlot] = FreeSlot
    var qHead = 0
    var qTail = 1
    bfsQueue[0] = int32(FreeSlot)
    while qHead < qTail:
      let targetSlot = int(bfsQueue[qHead])
      inc qHead
      if targetSlot == startSlot:
        break
      for g in 0..<curGroup:
        if parentGroup[g] == -1 and bucketLen[targetSlot][g] > 0:
          parentGroup[g] = int32(targetSlot)
          bfsQueue[qTail] = int32(g)
          inc qTail
    var cur = startSlot
    while cur != FreeSlot:
      let nextSlot = int(parentGroup[cur])
      let base = (nextSlot * MaxM + cur) * MaxN
      let movedItem = int(bucketData[base])
      var mm = int(avail[movedItem])
      while mm != 0:
        let j = lowestBit(mm)
        mm = mm and (mm - 1)
        removeFromBucket(nextSlot, j, movedItem)
        if bucketLen[nextSlot][j] == 0:
          needRecompute = true
        addToBucket(cur, j, movedItem)
      owner[movedItem] = int8(cur)
      cur = nextSlot
  if needRecompute:
    computeReach(curGroup)

proc solveCase(n: int, m: int) =
  var lastNonEmpty = -1
  for k in 0..<m:
    scores[k] = 0
    if demand[k] > 0:
      lastNonEmpty = k
  if lastNonEmpty < 0:
    return
  for i in 0..<n:
    owner[i] = int8(FreeSlot)
    avail[i] = 0
    canFree[i] = true
  var hasPrev = false
  for k in 0..lastNonEmpty:
    let need = int(demand[k])
    if need == 0:
      continue
    let colOff = k * MaxN
    var freeCount = 0
    var maxVal = 0
    for i in 0..<n:
      if canFree[i]:
        freeItems[freeCount] = int32(i)
        inc freeCount
        let tv = int(values[colOff + i])
        if tv > maxVal:
          maxVal = tv
    for v in 0..maxVal:
      valCount[v] = 0
    for idx in 0..<freeCount:
      let tv = int(values[colOff + int(freeItems[idx])])
      inc valCount[tv]
    var running = 0
    for v in countdown(maxVal, 0):
      let c = int(valCount[v])
      valCount[v] = int32(running)
      running += c
    for idx in 0..<freeCount:
      let item = freeItems[idx]
      let tv = int(values[colOff + int(item)])
      let pos = int(valCount[tv])
      sortedItems[pos] = item
      valCount[tv] = int32(pos + 1)
    if not hasPrev:
      var totalScore = 0'i64
      for idx in 0..<need:
        let item = int(sortedItems[idx])
        totalScore += int64(values[colOff + item])
        owner[item] = int8(k)
      scores[k] = totalScore
      if k < lastNonEmpty:
        let threshold = values[colOff + int(sortedItems[need - 1])]
        let bit = int16(1 shl k)
        for i in 0..<n:
          let tv = values[colOff + i]
          if tv > threshold:
            avail[i] = bit
            canFree[i] = false
          elif tv == threshold:
            avail[i] = bit
            canFree[i] = true
          else:
            avail[i] = 0
            canFree[i] = true
      hasPrev = true
      continue
    for g in 0..<k:
      bucketLen[FreeSlot][g] = 0
    for slot in 0..<k:
      for g in 0..<k:
        bucketLen[slot][g] = 0
    for i in 0..<n:
      var mask = int(avail[i])
      if mask != 0:
        let slot = int(owner[i])
        while mask != 0:
          let j = lowestBit(mask)
          mask = mask and (mask - 1)
          addToBucket(slot, j, i)
    computeReach(k)
    var picked = 0
    var totalScore = 0'i64
    var scanIdx = 0
    while picked < need:
      let item = int(sortedItems[scanIdx])
      inc scanIdx
      let ow = int(owner[item])
      if ow != k and reach[ow]:
        chooseItem(item, k)
        totalScore += int64(values[colOff + item])
        inc picked
    scores[k] = totalScore
    if k < lastNonEmpty:
      let numNodes = k + 2
      let sinkNode = k + 1
      var mat: array[MaxM + 2, array[MaxM + 2, int32]]
      for o in 0..<numNodes:
        for b in 0..<numNodes:
          mat[o][b] = NegInf
      for i in 0..<n:
        let ow = int(owner[i])
        let o = if ow == FreeSlot: sinkNode else: ow
        let tv = values[colOff + i]
        let off = if ow == k: tv else: 0'i32
        if canFree[i]:
          let toSink = -off
          if toSink > mat[o][sinkNode]:
            mat[o][sinkNode] = toSink
          let toCur = tv - off
          if toCur > mat[o][k]:
            mat[o][k] = toCur
        var mask = int(avail[i])
        while mask != 0:
          let j = lowestBit(mask)
          mask = mask and (mask - 1)
          let toJ = -off
          if toJ > mat[o][j]:
            mat[o][j] = toJ
      var dual: array[MaxM + 2, int32]
      for v in 0..<numNodes:
        dual[v] = 0
      for iter in 0..numNodes:
        var changed = false
        for b in 0..<numNodes:
          let db = dual[b]
          for o in 0..<numNodes:
            let w = mat[o][b]
            if w > NegInf:
              let cand = db + w
              if cand > dual[o]:
                dual[o] = cand
                changed = true
        if not changed:
          break
      let shift = dual[sinkNode]
      for v in 0..<numNodes:
        dual[v] -= shift
      let dualCur = dual[k]
      let curBit = 1 shl k
      for i in 0..<n:
        let ow = int(owner[i])
        let tv = values[colOff + i]
        let yi =
          if ow == FreeSlot: 0'i32
          elif ow == k: dualCur + tv
          else: dual[ow]
        var newAvail = 0
        var mask = int(avail[i])
        while mask != 0:
          let j = lowestBit(mask)
          mask = mask and (mask - 1)
          if yi == dual[j]:
            newAvail = newAvail or (1 shl j)
        if canFree[i] and yi == dualCur + tv:
          newAvail = newAvail or curBit
        avail[i] = int16(newAvail)
        canFree[i] = canFree[i] and (yi == 0'i32)

proc main() =
  bucketData = newSeq[int32]((MaxM + 1) * MaxM * MaxN)
  bucketPos = newSeq[int32](MaxM * MaxN)
  let t = nextInt()
  if t < 0:
    return
  for tc in 0..<t:
    let n = nextInt()
    let m = nextInt()
    for j in 0..<m:
      demand[j] = int32(nextInt())
    for i in 0..<n:
      for j in 0..<m:
        values[j * MaxN + i] = int32(nextInt())
    solveCase(n, m)
    for j in 0..<m:
      if j > 0:
        writeByte(' ')
      writeInt64(scores[j])
    writeByte('\n')
  flushOutput()

main()
```

## Complexity

Let `N` be the tuple count, `M` the dimension count, and `V` the maximum value `10000`.

- Counting sort on step `k` takes `O(N + V)` time and needs no comparison sort.
- Bucket rebuilds and Bellman-Ford matrix setup take `O(N * M)` time per step.
- Bellman-Ford itself runs on at most `M + 2` nodes and takes `O(M^3)` time per step.
- Total augmentations across all steps are at most `N`.
- Each hop moves one tuple across at most `M` buckets in `O(1)` time per bit.
- Overall time per test case is `O(N * M^2 + M * V)` in the worst case.
- Total memory is `O(N * M^2 + V)`, around 5 MB for `N = 10000` and `M = 10`.
- Reusing one static set of buffers avoids heap churn across all `T` test cases.
