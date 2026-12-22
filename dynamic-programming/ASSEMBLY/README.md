# ASSEMBLY — Assembly Line (SPOJ)

https://www.spoj.com/problems/ASSEMBLY/

## Problem

You are given `k` piece symbols and a `k x k` assembly table.
Merging consecutive pieces `i` and `j` takes `cost[i][j]` minutes and produces piece `prod[i][j]`.
The table is not symmetric, so order matters.

Each test case gives `n` query strings of length at most `200`.
For each string, find the minimum total time to combine all pieces into one piece.
On ties, pick the resulting symbol that appears earliest in the test case symbol line.

Input ends with a line containing `0`.
Print one `time-result` line per query.
Print one blank line between test cases.

| Item | Value |
| --- | --- |
| Symbol count `k` | `1` to `26` (`a` to `z`) |
| Merge cost | `0` to `1,000,000` |
| Query length `L` | At most `200` |
| Time limit | `21640` ms |
| Source limit | `50000` bytes |
| Memory limit | `1536` MB |

Sample input:

```
2
a b
3-b 5-b
6-a 2-b
2
aba
bba
2
m e
5-e 4-m
3-e 4-m
1
eme
0
```

Sample output:

```
9-b
8-a

7-m
```

## Idea

Use bottom-up interval dynamic programming over every substring `[l, r]`.
Each substring stores the minimum cost to produce each reachable symbol.
Sorting reachable symbols by ascending cost lets the split loop prune hopeless pairs early.

Two extra bounds speed up large tables with `k = 26` and `L = 200`.
First, try the split with the smallest left-plus-right base cost to tighten upper bounds early.
Second, track bitmasks of filled symbols so saturated splits stop as soon as costs exceed the bound.

## Why It Works

1. Any full reduction of `s[l..r]` performs one final merge between some `s[l..m]` and `s[m+1..r]`.
   Both halves are independent subproblems whose best costs per symbol are already known.

2. Sorting each interval's reachable pairs `(val, sym)` by ascending `val` keeps `baseL[l][m] = valL[l][m][0]` and `baseR[r][m+1] = valR[r][m+1][0]`.
   For a split `m`, every merge costs at least `baseL[l][m] + baseR[r][m+1] + minGlobal`.

3. Processing `bestM` first fills `cur[c]` with valid upper bounds.
   Let `maxCur` be the largest filled cost, and let `missing` be the unfilled bits in `globalProdMask`.

4. When `missing` is `0`, any split with `splitLb[m] + minGlobal >= maxCur` cannot improve any symbol.
   Inside a kept split, `lv + br >= thr` stops the left loop and `rv >= limB` stops the right loop.

5. When `missing` is nonzero and `splitLb[m] + minGlobal >= maxCur`, the split can only fill missing symbols.
   Bitmask checks with `rowUnionL`, `colUnionR`, and `invLeft` skip the split if no missing symbol is producible.

6. For the full string `[0, L - 1]`, only the overall minimum cost matters.
   Pruning uses strict inequality against `minCur` so tied symbols with smaller indices are still checked.

7. At the end, scanning `valL[0][L - 1]` up to the minimum cost picks the smallest symbol index.
   Because indices match input order, ties automatically return the earliest listed symbol.

8. All costs are at most `199 * 1,000,000 = 199,000,000`, well below `Inf = 500,000,000`.
   Adding two costs or `Inf` values stays inside signed 32-bit integers without overflow.

9. Fast cases `L = 1`, `k = 1`, and `L = 2` return directly without touching the DP arrays.

## Code

```nim
{.push checks: off, stackTrace: off, lineTrace: off.}
{.passC: "-O3".}

const
  MaxK = 26
  MaxLen = 208
  Inf = 500_000_000'i32
  ReadChunk = 1 shl 16
  OutBufSize = 1 shl 18

var
  inBuf: seq[char]
  inPos: int
  inLen: int
  outBuf: array[OutBufSize, char]
  outPos: int

  symChar: array[MaxK, char]
  symIdx: array[26, int32]
  costTbl: array[MaxK, array[MaxK, int32]]
  prodTbl: array[MaxK, array[MaxK, int32]]
  invLeft: array[MaxK, array[MaxK, uint32]]
  rowMask: array[MaxK, uint32]
  colMask: array[MaxK, uint32]
  minCostA: array[MaxK, int32]
  minGlobal: int32
  globalProdMask: uint32
  seqIdx: array[MaxLen, int32]

  baseL: array[MaxLen, array[MaxLen, int32]]
  baseR: array[MaxLen, array[MaxLen, int32]]
  maskL: array[MaxLen, array[MaxLen, uint32]]
  maskR: array[MaxLen, array[MaxLen, uint32]]
  rowUnionL: array[MaxLen, array[MaxLen, uint32]]
  colUnionR: array[MaxLen, array[MaxLen, uint32]]
  valL: array[MaxLen, array[MaxLen, array[MaxK, int32]]]
  valR: array[MaxLen, array[MaxLen, array[MaxK, int32]]]
  symL: array[MaxLen, array[MaxLen, array[MaxK, int32]]]
  symR: array[MaxLen, array[MaxLen, array[MaxK, int32]]]
  cntL: array[MaxLen, array[MaxLen, int32]]
  cntR: array[MaxLen, array[MaxLen, int32]]

proc loadInput() =
  var cap = ReadChunk
  inBuf = newSeq[char](cap)
  inLen = 0
  while true:
    if inLen + ReadChunk > cap:
      cap = cap * 2
      inBuf.setLen(cap)
    let got = stdin.readBuffer(addr inBuf[inLen], ReadChunk)
    if got <= 0:
      break
    inLen += got
  inPos = 0

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeByte(ch: char) =
  if outPos >= OutBufSize:
    flushOut()
  outBuf[outPos] = ch
  inc outPos

proc writeResult(totalCost: int32, sym: char) =
  if outPos + 32 >= OutBufSize:
    flushOut()
  var digits: array[16, char]
  var dLen = 0
  var val = totalCost
  if val == 0:
    digits[0] = '0'
    dLen = 1
  else:
    while val > 0:
      let q = val div 10
      digits[dLen] = chr(ord('0') + (val - q * 10))
      val = q
      inc dLen
  var i = dLen - 1
  while i >= 0:
    outBuf[outPos] = digits[i]
    inc outPos
    dec i
  outBuf[outPos] = '-'
  inc outPos
  outBuf[outPos] = sym
  inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc skipSpaces() =
  while inPos < inLen and inBuf[inPos] <= ' ':
    inc inPos

proc readInt(): int32 =
  skipSpaces()
  if inPos >= inLen:
    return -1
  var val: int32 = 0
  while inPos < inLen:
    let c = inBuf[inPos]
    if c < '0' or c > '9':
      break
    val = val * 10 + int32(ord(c) - ord('0'))
    inc inPos
  return val

proc readLetter(): char =
  skipSpaces()
  if inPos >= inLen:
    return '\0'
  result = inBuf[inPos]
  inc inPos

proc readPair(): tuple[timeVal: int32, sym: char] =
  let t = readInt()
  while inPos < inLen and inBuf[inPos] != '-':
    inc inPos
  if inPos < inLen:
    inc inPos
  let ch = readLetter()
  result = (t, ch)

proc readSequence(): int =
  skipSpaces()
  var length = 0
  while inPos < inLen and inBuf[inPos] > ' ':
    seqIdx[length] = symIdx[ord(inBuf[inPos]) - ord('a')]
    inc length
    inc inPos
  return length

proc canMakeAnyMissing(missing: uint32, ml: uint32, cr: int32,
                       sR: ptr array[MaxK, int32]): bool {.inline.} =
  var bits = missing
  var c = 0
  while bits != 0'u32:
    if (bits and 1'u32) != 0'u32:
      let invC = addr invLeft[c]
      for bi in 0 ..< cr:
        if (invC[sR[bi]] and ml) != 0'u32:
          return true
    bits = bits shr 1
    inc c
  return false

proc recomputeMaxCur(k: int, filledMask: uint32,
                     cur: ptr array[MaxK, int32]): int32 {.inline.} =
  var mx: int32 = 0
  for c in 0 ..< k:
    if (filledMask and (1'u32 shl c)) != 0'u32 and cur[c] > mx:
      mx = cur[c]
  return mx

proc solveQuery(k: int, length: int) =
  if length == 0:
    return
  if length == 1:
    writeResult(0, symChar[seqIdx[0]])
    return
  if k == 1:
    writeResult(int32(length - 1) * costTbl[0][0], symChar[0])
    return
  if length == 2:
    let a = seqIdx[0]
    let b = seqIdx[1]
    writeResult(costTbl[a][b], symChar[prodTbl[a][b]])
    return

  for i in 0 ..< length:
    let baseSym = seqIdx[i]
    let bit = 1'u32 shl baseSym
    baseL[i][i] = 0
    baseR[i][i] = 0
    maskL[i][i] = bit
    maskR[i][i] = bit
    rowUnionL[i][i] = rowMask[baseSym]
    colUnionR[i][i] = colMask[baseSym]
    valL[i][i][0] = 0
    valR[i][i][0] = 0
    symL[i][i][0] = baseSym
    symR[i][i][0] = baseSym
    cntL[i][i] = 1
    cntR[i][i] = 1

  var cur: array[MaxK, int32]
  var splitLb: array[MaxLen, int32]

  for span in 1 ..< length:
    let lastLeft = length - span
    let isRoot = (span == length - 1)
    for l in 0 ..< lastLeft:
      let r = l + span
      for c in 0 ..< k:
        cur[c] = Inf
      var bestSplit = Inf
      var bestM = l
      for m in l ..< r:
        let lb = baseL[l][m] + baseR[r][m + 1]
        splitLb[m] = lb
        if lb < bestSplit:
          bestSplit = lb
          bestM = m

      var filledMask: uint32 = 0
      var minCur = Inf

      block:
        let m = bestM
        let cl = cntL[l][m]
        let cr = cntR[r][m + 1]
        let vL = addr valL[l][m]
        let vR = addr valR[r][m + 1]
        let sL = addr symL[l][m]
        let sR = addr symR[r][m + 1]
        for ai in 0 ..< cl:
          let a = sL[ai]
          let lv = vL[ai]
          let ca = addr costTbl[a]
          let pa = addr prodTbl[a]
          for bi in 0 ..< cr:
            let b = sR[bi]
            let c = pa[b]
            let v = lv + vR[bi] + ca[b]
            if v < cur[c]:
              filledMask = filledMask or (1'u32 shl c)
              cur[c] = v
              if v < minCur:
                minCur = v

      var maxCur = recomputeMaxCur(k, filledMask, addr cur)

      for m in l ..< r:
        if m == bestM:
          continue
        let lb = splitLb[m]
        let cl = cntL[l][m]
        let cr = cntR[r][m + 1]
        let vL = addr valL[l][m]
        let vR = addr valR[r][m + 1]
        let sL = addr symL[l][m]
        let sR = addr symR[r][m + 1]
        let br = baseR[r][m + 1]
        if isRoot:
          if lb + minGlobal > minCur:
            continue
          let thr = minCur - minGlobal
          for ai in 0 ..< cl:
            let lv = vL[ai]
            if lv + br > thr:
              break
            let a = sL[ai]
            if lv + br + minCostA[a] > minCur:
              continue
            let limB = thr - lv
            let ca = addr costTbl[a]
            let pa = addr prodTbl[a]
            for bi in 0 ..< cr:
              let rv = vR[bi]
              if rv > limB:
                break
              let b = sR[bi]
              let c = pa[b]
              let v = lv + rv + ca[b]
              if v < cur[c]:
                filledMask = filledMask or (1'u32 shl c)
                cur[c] = v
                if v < minCur:
                  minCur = v
          continue

        let missing = globalProdMask and (not filledMask)
        var updated = false
        if missing == 0'u32:
          if lb + minGlobal >= maxCur:
            continue
          let thr = maxCur - minGlobal
          for ai in 0 ..< cl:
            let lv = vL[ai]
            if lv + br >= thr:
              break
            let a = sL[ai]
            if lv + br + minCostA[a] >= maxCur:
              continue
            let limB = thr - lv
            let ca = addr costTbl[a]
            let pa = addr prodTbl[a]
            for bi in 0 ..< cr:
              let rv = vR[bi]
              if rv >= limB:
                break
              let b = sR[bi]
              let c = pa[b]
              let v = lv + rv + ca[b]
              if v < cur[c]:
                cur[c] = v
                updated = true
        elif lb + minGlobal >= maxCur:
          if cl == 1 and cr == 1:
            let a = sL[0]
            let b = sR[0]
            let c = prodTbl[a][b]
            let bit = 1'u32 shl c
            if (missing and bit) != 0'u32:
              cur[c] = vL[0] + vR[0] + costTbl[a][b]
              filledMask = filledMask or bit
              updated = true
          else:
            let poss = rowUnionL[l][m] and colUnionR[r][m + 1] and missing
            if poss == 0'u32 or not canMakeAnyMissing(poss, maskL[l][m], cr, sR):
              continue
            for ai in 0 ..< cl:
              let a = sL[ai]
              if (rowMask[a] and poss) == 0'u32:
                continue
              let lv = vL[ai]
              let ca = addr costTbl[a]
              let pa = addr prodTbl[a]
              for bi in 0 ..< cr:
                let b = sR[bi]
                let c = pa[b]
                let bit = 1'u32 shl c
                if (missing and bit) == 0'u32:
                  continue
                let v = lv + vR[bi] + ca[b]
                if v < cur[c]:
                  filledMask = filledMask or bit
                  cur[c] = v
                  updated = true
        else:
          for ai in 0 ..< cl:
            let a = sL[ai]
            let lv = vL[ai]
            let ca = addr costTbl[a]
            let pa = addr prodTbl[a]
            for bi in 0 ..< cr:
              let b = sR[bi]
              let c = pa[b]
              let v = lv + vR[bi] + ca[b]
              if v < cur[c]:
                filledMask = filledMask or (1'u32 shl c)
                cur[c] = v
                updated = true
        if updated:
          maxCur = recomputeMaxCur(k, filledMask, addr cur)

      var cCnt = 0
      var ru: uint32 = 0
      var cu: uint32 = 0
      let ovL = addr valL[l][r]
      let ovR = addr valR[r][l]
      let osL = addr symL[l][r]
      let osR = addr symR[r][l]
      for c in 0 ..< k:
        let val = cur[c]
        if val < Inf:
          ru = ru or rowMask[c]
          cu = cu or colMask[c]
          var pos = cCnt
          while pos > 0 and ovL[pos - 1] > val:
            ovL[pos] = ovL[pos - 1]
            osL[pos] = osL[pos - 1]
            dec pos
          ovL[pos] = val
          osL[pos] = int32(c)
          inc cCnt
      for i in 0 ..< cCnt:
        ovR[i] = ovL[i]
        osR[i] = osL[i]
      baseL[l][r] = ovL[0]
      baseR[r][l] = ovL[0]
      maskL[l][r] = filledMask
      maskR[r][l] = filledMask
      rowUnionL[l][r] = ru
      colUnionR[r][l] = cu
      cntL[l][r] = int32(cCnt)
      cntR[r][l] = int32(cCnt)

  let lastPos = length - 1
  let bestCost = valL[0][lastPos][0]
  var bestSym = int(symL[0][lastPos][0])
  let topCnt = cntL[0][lastPos]
  for i in 1 ..< topCnt:
    if valL[0][lastPos][i] > bestCost:
      break
    let s = int(symL[0][lastPos][i])
    if s < bestSym:
      bestSym = s
  writeResult(bestCost, symChar[bestSym])

proc main() =
  loadInput()
  var firstCase = true
  while true:
    let k = int(readInt())
    if k <= 0:
      break
    if not firstCase:
      writeByte('\n')
    firstCase = false
    for i in 0 ..< 26:
      symIdx[i] = 0
    for i in 0 ..< k:
      let ch = readLetter()
      symChar[i] = ch
      symIdx[ord(ch) - ord('a')] = int32(i)
    for c in 0 ..< k:
      rowMask[c] = 0
      colMask[c] = 0
      for b in 0 ..< k:
        invLeft[c][b] = 0
    minGlobal = Inf
    globalProdMask = 0
    for i in 0 ..< k:
      var ma = Inf
      for j in 0 ..< k:
        let p = readPair()
        let tv = p.timeVal
        let pr = symIdx[ord(p.sym) - ord('a')]
        costTbl[i][j] = tv
        prodTbl[i][j] = pr
        let pBit = 1'u32 shl pr
        invLeft[pr][j] = invLeft[pr][j] or (1'u32 shl i)
        rowMask[i] = rowMask[i] or pBit
        colMask[j] = colMask[j] or pBit
        globalProdMask = globalProdMask or pBit
        if tv < ma:
          ma = tv
        if tv < minGlobal:
          minGlobal = tv
      minCostA[i] = ma
    let n = int(readInt())
    for q in 0 ..< n:
      let length = readSequence()
      solveQuery(k, length)
  flushOut()

main()
```

## Complexity

Let `L` be the length of one query string and `k` be the number of symbols.

- **Time:** `O(L^3 * k^2)` in the worst case per query, plus `O(k^2)` preprocessing per test case.
  Sorted symbol lists, `bestM`-first upper bounds, and bitmask pruning skip most transitions in practice.
- **Space:** `O(L^2 * k)` for the sorted left and right DP arrays and `O(k^2)` for the tables.
  With `MaxLen = 208` and `MaxK = 26`, the static arrays take about `18` MB.
