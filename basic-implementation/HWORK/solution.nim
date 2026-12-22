{.push checks: off.}
{.passC: "-O3".}

const
  MaxWords = 512
  MaxWordLen = 12
  MaxTapeLen = MaxWords * MaxWordLen + 64
  HashSize = 2048
  HashMask = HashSize - 1
  ReadBufCap = 1 shl 18
  WriteBufCap = 1 shl 18
  Chars = ['a', 'b', 'c', 'd']

var
  inBuf: array[ReadBufCap, char]
  inPos = 0
  inLen = 0
  outBuf: array[WriteBufCap, char]
  outPos = 0

proc readByte(): int {.inline.} =
  if inPos >= inLen:
    inLen = readBuffer(stdin, addr inBuf[0], ReadBufCap)
    inPos = 0
    if inLen == 0:
      return -1
  result = ord(inBuf[inPos])
  inc(inPos)

proc readInt(val: var int): bool {.inline.} =
  var c = readByte()
  while c >= 0 and c <= 32:
    c = readByte()
  if c < 0:
    return false
  var neg = false
  if c == ord('-'):
    neg = true
    c = readByte()
  var acc = 0
  while c >= ord('0') and c <= ord('9'):
    acc = acc * 10 + (c - ord('0'))
    c = readByte()
  if neg:
    acc = -acc
  val = acc
  return true

proc readWord(dst: var array[MaxWordLen, uint8], length: var int32): bool =
  var c = readByte()
  while c >= 0 and c <= 32:
    c = readByte()
  if c < 0:
    return false
  var wlen: int32 = 0
  while c > 32:
    if c >= ord('a') and c <= ord('d') and wlen < MaxWordLen:
      dst[wlen] = uint8(c - ord('a'))
      inc(wlen)
    c = readByte()
  length = wlen
  return true

proc flushOut() {.inline.} =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc writeChar(ch: char) {.inline.} =
  if outPos >= WriteBufCap:
    flushOut()
  outBuf[outPos] = ch
  inc(outPos)

proc writeStr(s: string) {.inline.} =
  for i in 0..<s.len:
    writeChar(s[i])

proc writeIntVal(x: int) =
  var tmp: array[24, char]
  var n = 0
  var v = x
  if v == 0:
    writeChar('0')
    return
  if v < 0:
    writeChar('-')
    v = -v
  while v > 0:
    tmp[n] = char(ord('0') + (v mod 10))
    v = v div 10
    inc(n)
  while n > 0:
    dec(n)
    writeChar(tmp[n])

var
  wordCh: array[MaxWords, array[MaxWordLen, uint8]]
  wordLen: array[MaxWords, int32]
  wordCode: array[MaxWords, uint32]
  wordOrder: array[MaxWords, int32]
  wordTotalLen = 0
  numWords = 0
  capK = 1

  bestLen = 0
  bestStr: array[MaxTapeLen, uint8]
  bestPos: array[MaxWords, int32]

  curLen: int32 = 0
  curStr: array[MaxTapeLen, uint8]
  curPos: array[MaxWords, int32]

  bAlive: array[MaxWords, bool]
  bExcluded: array[MaxWords, bool]
  bPar: array[MaxWords, int32]
  bDelta: array[MaxWords, int32]
  bLen: array[MaxWords, int32]
  bWordCnt: array[MaxWords, int32]
  bPrefCh: array[MaxWords, array[MaxWordLen, uint8]]
  bPrefDp: array[MaxWords, array[MaxWordLen, uint16]]
  bSuffCh: array[MaxWords, array[MaxWordLen, uint8]]
  bSuffDp: array[MaxWords, array[MaxWordLen, uint16]]
  bPrefLen: array[MaxWords, int32]
  bSuffLen: array[MaxWords, int32]
  bPrefCode: array[MaxWords, uint32]
  bSuffCode: array[MaxWords, uint32]
  bPrefMax: array[MaxWords, uint16]
  bSuffMax: array[MaxWords, uint16]

  activeList: array[MaxWords, int32]
  activeCnt = 0
  deferredList: array[MaxWords, int32]
  deferredCnt = 0
  blockBase: array[MaxWords, int32]

  tapeCh: array[MaxTapeLen, uint8]
  tapeDp: array[MaxTapeLen, uint16]
  tapeBlock: array[MaxTapeLen, int32]
  tapeEnd: array[MaxTapeLen, int32]
  tapeLen: int32 = 0

  kmerHead: array[256, int32]
  kmerPrev: array[MaxTapeLen, int32]
  kmerNext: array[MaxTapeLen, int32]

  htStamp: array[HashSize, int32]
  htKey: array[HashSize, uint32]
  htHead: array[HashSize, int32]
  curStamp: int32 = 0
  bktNext: array[MaxWords, int32]

  dirStamp: array[1024, int32]
  dirHead: array[1024, int32]

  compactPref: array[MaxTapeLen + 1, int32]
  newTapeCh: array[MaxTapeLen, uint8]
  newTapeDp: array[MaxTapeLen, uint16]

  tmpStack: array[MaxWords, int32]
  groupSeen: array[MaxWords, bool]
  sortBuf: array[MaxWords, int32]

proc findRoot(node: int32): int32 =
  var cur = node
  var top = 0
  while bPar[cur] != cur:
    tmpStack[top] = cur
    inc(top)
    cur = bPar[cur]
  let root = cur
  while top > 0:
    dec(top)
    let x = tmpStack[top]
    bDelta[x] += bDelta[bPar[x]]
    bPar[x] = root
  return root

proc updatePrefStats(b: int32) {.inline.} =
  let pl = bPrefLen[b]
  var code: uint32 = 0
  var mx: uint16 = 0
  for j in 0..<pl:
    code = code or (uint32(bPrefCh[b][j]) shl (j shl 1))
    if bPrefDp[b][j] > mx:
      mx = bPrefDp[b][j]
  bPrefCode[b] = code
  bPrefMax[b] = mx

proc updateSuffStats(b: int32) {.inline.} =
  let sl = bSuffLen[b]
  var code: uint32 = 0
  var mx: uint16 = 0
  for j in 0..<sl:
    code = code or (uint32(bSuffCh[b][j]) shl (j shl 1))
    if bSuffDp[b][j] > mx:
      mx = bSuffDp[b][j]
  bSuffCode[b] = code
  bSuffMax[b] = mx

proc initBlocks(orderArr: openArray[int32], count: int) =
  for i in 0..<numWords:
    bAlive[i] = true
    bExcluded[i] = false
    bPar[i] = int32(i)
    bDelta[i] = 0
    let wl = wordLen[i]
    bLen[i] = wl
    bWordCnt[i] = 1
    bPrefLen[i] = wl
    bSuffLen[i] = wl
    for j in 0..<wl:
      let ch = wordCh[i][j]
      bPrefCh[i][j] = ch
      bPrefDp[i][j] = 1
      bSuffCh[i][j] = ch
      bSuffDp[i][j] = 1
    bPrefCode[i] = wordCode[i]
    bSuffCode[i] = wordCode[i]
    bPrefMax[i] = 1
    bSuffMax[i] = 1
  for i in 0..<count:
    wordOrder[i] = orderArr[i]

proc rebuildTape() =
  activeCnt = 0
  var total: int32 = 0
  for idx in 0..<numWords:
    let b = wordOrder[idx]
    if bAlive[b] and not bExcluded[b]:
      activeList[activeCnt] = b
      inc(activeCnt)
      blockBase[b] = total
      let bl = bLen[b]
      for j in 0..<bl:
        tapeDp[total + j] = 0
        tapeBlock[total + j] = b
        tapeEnd[total + j] = total + bl
      total += bl
  tapeLen = total
  for i in 0..<numWords:
    if bExcluded[i]:
      continue
    let r = findRoot(int32(i))
    let start = blockBase[r] + bDelta[i]
    let wl = wordLen[i]
    for j in 0..<wl:
      tapeCh[start + j] = wordCh[i][j]
      inc(tapeDp[start + j])
  for ai in 0..<activeCnt:
    let b = activeList[ai]
    let base = blockBase[b]
    let bl = bLen[b]
    let pl = if bl < MaxWordLen: bl else: int32(MaxWordLen)
    bPrefLen[b] = pl
    for j in 0..<pl:
      bPrefCh[b][j] = tapeCh[base + j]
      bPrefDp[b][j] = tapeDp[base + j]
    updatePrefStats(b)
    let sl = pl
    bSuffLen[b] = sl
    let sOff = base + bl - sl
    for j in 0..<sl:
      bSuffCh[b][j] = tapeCh[sOff + j]
      bSuffDp[b][j] = tapeDp[sOff + j]
    updateSuffStats(b)

proc buildKmerIndex() =
  for h in 0..<256:
    kmerHead[h] = -1
  let kLim = uint16(capK)
  for p in 0'i32..<tapeLen:
    let e = tapeEnd[p]
    if p + 4 > e:
      continue
    if tapeDp[p] >= kLim or tapeDp[p + 1] >= kLim or tapeDp[p + 2] >= kLim or tapeDp[p + 3] >= kLim:
      continue
    let h = int(tapeCh[p]) or (int(tapeCh[p + 1]) shl 2) or (int(tapeCh[p + 2]) shl 4) or (int(tapeCh[p + 3]) shl 6)
    let oldH = kmerHead[h]
    kmerNext[p] = oldH
    kmerPrev[p] = -1
    if oldH >= 0:
      kmerPrev[oldH] = p
    kmerHead[h] = p

proc unlinkKmer(h: int, p: int32) {.inline.} =
  let pr = kmerPrev[p]
  let nx = kmerNext[p]
  if pr >= 0:
    kmerNext[pr] = nx
  else:
    kmerHead[h] = nx
  if nx >= 0:
    kmerPrev[nx] = pr

proc embedWordFromIndex(bi: int32): bool =
  let wl = wordLen[bi]
  let kLim = uint16(capK)
  let h = int(wordCh[bi][0]) or (int(wordCh[bi][1]) shl 2) or (int(wordCh[bi][2]) shl 4) or (int(wordCh[bi][3]) shl 6)
  var p = kmerHead[h]
  while p >= 0:
    let nx = kmerNext[p]
    let ai = tapeBlock[p]
    if not bAlive[ai] or tapeDp[p] >= kLim or tapeDp[p + 1] >= kLim or tapeDp[p + 2] >= kLim or tapeDp[p + 3] >= kLim:
      unlinkKmer(h, p)
      p = nx
      continue
    if ai != bi and p + wl <= tapeEnd[p]:
      var ok = true
      for j in 0..<wl:
        if tapeCh[p + j] != wordCh[bi][j] or tapeDp[p + j] >= kLim:
          ok = false
          break
      if ok:
        for j in 0..<wl:
          inc(tapeDp[p + j])
        let off = p - blockBase[ai]
        bPar[bi] = ai
        bDelta[bi] = off
        bAlive[bi] = false
        bExcluded[bi] = false
        bWordCnt[ai] += bWordCnt[bi]
        let pl = bPrefLen[ai]
        if off < pl:
          let lim = if off + wl < pl: off + wl else: pl
          for j in off..<lim:
            bPrefDp[ai][j] = tapeDp[blockBase[ai] + j]
          updatePrefStats(ai)
        let sStart = bLen[ai] - bSuffLen[ai]
        if off + wl > sStart:
          let st = if off > sStart: off else: sStart
          let en = if off + wl < bLen[ai]: off + wl else: bLen[ai]
          for j in st..<en:
            bSuffDp[ai][j - sStart] = tapeDp[blockBase[ai] + j]
          updateSuffStats(ai)
        return true
    p = nx
  return false

proc embedAllWithLength(targetLen: int32) =
  rebuildTape()
  var hasCand = false
  for ai in 0..<activeCnt:
    let bi = activeList[ai]
    if bAlive[bi] and bWordCnt[bi] == 1 and (targetLen == 0 or wordLen[bi] == targetLen):
      hasCand = true
      break
  if not hasCand:
    return
  buildKmerIndex()
  for ai in 0..<activeCnt:
    let bi = activeList[ai]
    if bAlive[bi] and bWordCnt[bi] == 1 and (targetLen == 0 or wordLen[bi] == targetLen):
      discard embedWordFromIndex(bi)

proc embedDeferredWords() =
  if deferredCnt == 0:
    return
  rebuildTape()
  buildKmerIndex()
  for di in 0..<deferredCnt:
    let bi = deferredList[di]
    if not embedWordFromIndex(bi):
      bExcluded[bi] = false
      bAlive[bi] = true

proc htInsert(key: uint32, node: int32) {.inline.} =
  var slot = int((key * 2654435761'u32) shr 21) and HashMask
  while htStamp[slot] == curStamp and htKey[slot] != key:
    slot = (slot + 1) and HashMask
  if htStamp[slot] != curStamp:
    htStamp[slot] = curStamp
    htKey[slot] = key
    htHead[slot] = node
    bktNext[node] = -1
  else:
    bktNext[node] = htHead[slot]
    htHead[slot] = node

proc htFindSlot(key: uint32): int {.inline.} =
  var slot = int((key * 2654435761'u32) shr 21) and HashMask
  while htStamp[slot] == curStamp:
    if htKey[slot] == key:
      return slot
    slot = (slot + 1) and HashMask
  return -1

proc prefixMaxForOv(b: int32, ov: int32): uint16 {.inline.} =
  if ov == bPrefLen[b]:
    return bPrefMax[b]
  var mx: uint16 = 0
  for j in 0..<ov:
    if bPrefDp[b][j] > mx:
      mx = bPrefDp[b][j]
  return mx

proc suffixMaxForOv(b: int32, ov: int32): uint16 {.inline.} =
  let sl = bSuffLen[b]
  if ov == sl:
    return bSuffMax[b]
  var mx: uint16 = 0
  let st = sl - ov
  for j in st..<sl:
    if bSuffDp[b][j] > mx:
      mx = bSuffDp[b][j]
  return mx

proc mergeBlocks(u, v, ov: int32) =
  let lu = bLen[u]
  let lv = bLen[v]
  let shift = lu - ov
  let newLen = lu + lv - ov
  let slU = bSuffLen[u]
  var newPrefCh: array[MaxWordLen, uint8]
  var newPrefDp: array[MaxWordLen, uint16]
  var newSuffCh: array[MaxWordLen, uint8]
  var newSuffDp: array[MaxWordLen, uint16]
  let newPL: int32 = if newLen < MaxWordLen: newLen else: int32(MaxWordLen)
  for j in 0..<newPL:
    if j < lu:
      newPrefCh[j] = bPrefCh[u][j]
      var dp = bPrefDp[u][j]
      if j >= shift:
        dp = dp + bPrefDp[v][j - shift]
      newPrefDp[j] = dp
    else:
      let vj = j - shift
      newPrefCh[j] = bPrefCh[v][vj]
      newPrefDp[j] = bPrefDp[v][vj]
  let newSL = newPL
  let newSuffStart = newLen - newSL
  let vSuffStart = lv - bSuffLen[v]
  let uSuffStart = lu - slU
  for k in 0..<newSL:
    let pos = newSuffStart + k
    if pos >= shift:
      let vj = pos - shift
      newSuffCh[k] = bSuffCh[v][vj - vSuffStart]
      var dp = bSuffDp[v][vj - vSuffStart]
      if pos < lu:
        dp = dp + bSuffDp[u][pos - uSuffStart]
      newSuffDp[k] = dp
    else:
      newSuffCh[k] = bSuffCh[u][pos - uSuffStart]
      newSuffDp[k] = bSuffDp[u][pos - uSuffStart]
  for j in 0..<newPL:
    bPrefCh[u][j] = newPrefCh[j]
    bPrefDp[u][j] = newPrefDp[j]
  bPrefLen[u] = newPL
  updatePrefStats(u)
  for j in 0..<newSL:
    bSuffCh[u][j] = newSuffCh[j]
    bSuffDp[u][j] = newSuffDp[j]
  bSuffLen[u] = newSL
  updateSuffStats(u)
  bLen[u] = newLen
  bWordCnt[u] += bWordCnt[v]
  bPar[v] = u
  bDelta[v] = shift
  bAlive[v] = false

proc canOverlapExact(u, v, ov: int32): bool {.inline.} =
  let uOff = bSuffLen[u] - ov
  let kLim = uint16(capK)
  for j in 0..<ov:
    if bSuffDp[u][uOff + j] + bPrefDp[v][j] > kLim:
      return false
  return true

proc mergeAtOverlap(ov: int32, pickMinDepth: bool) =
  let kLim = uint16(capK)
  let mask: uint32 = (1'u32 shl (ov shl 1)) - 1'u32
  activeCnt = 0
  for idx in 0..<numWords:
    let b = wordOrder[idx]
    if bAlive[b] and not bExcluded[b] and bLen[b] >= ov:
      activeList[activeCnt] = b
      inc(activeCnt)
  if activeCnt <= 1:
    return
  let useDirect = ov <= 5
  inc(curStamp)
  if useDirect:
    for ai in 0..<activeCnt:
      let b = activeList[ai]
      if prefixMaxForOv(b, ov) >= kLim:
        continue
      let key = int(bPrefCode[b] and mask)
      if dirStamp[key] != curStamp:
        dirStamp[key] = curStamp
        dirHead[key] = b
        bktNext[b] = -1
      else:
        bktNext[b] = dirHead[key]
        dirHead[key] = b
  else:
    for ai in 0..<activeCnt:
      let b = activeList[ai]
      if prefixMaxForOv(b, ov) >= kLim:
        continue
      htInsert(bPrefCode[b] and mask, b)

  for ai in 0..<activeCnt:
    let u = activeList[ai]
    while bAlive[u] and bLen[u] >= ov:
      let sMax = suffixMaxForOv(u, ov)
      if sMax >= kLim:
        break
      let sl = bSuffLen[u]
      let key = (bSuffCode[u] shr ((sl - ov) shl 1)) and mask
      var slot = -1
      var head: int32 = -1
      if useDirect:
        let dk = int(key)
        if dirStamp[dk] != curStamp:
          break
        head = dirHead[dk]
      else:
        slot = htFindSlot(key)
        if slot < 0:
          break
        head = htHead[slot]

      var prev: int32 = -1
      var v = head
      var chosen: int32 = -1
      var chosenPrev: int32 = -1
      var bestMetric = 1000000
      var probes = 0
      while v >= 0:
        let nx = bktNext[v]
        if not bAlive[v] or bLen[v] < ov or prefixMaxForOv(v, ov) >= kLim:
          if prev >= 0:
            bktNext[prev] = nx
          else:
            if useDirect:
              dirHead[int(key)] = nx
            else:
              htHead[slot] = nx
          v = nx
          continue
        if v != u:
          let pMax = prefixMaxForOv(v, ov)
          let ok = (sMax + pMax <= kLim) or canOverlapExact(u, v, ov)
          if ok:
            if not pickMinDepth:
              chosen = v
              chosenPrev = prev
              break
            let metric = int(pMax) * 16 + int(suffixMaxForOv(v, if bSuffLen[v] < 4: bSuffLen[v] else: 4'i32))
            if metric < bestMetric:
              bestMetric = metric
              chosen = v
              chosenPrev = prev
            inc(probes)
            if probes >= 8:
              break
          else:
            inc(probes)
            if probes >= 48:
              break
        prev = v
        v = nx
      if chosen < 0:
        break
      let nxC = bktNext[chosen]
      if chosenPrev >= 0:
        bktNext[chosenPrev] = nxC
      else:
        if useDirect:
          dirHead[int(key)] = nxC
        else:
          htHead[slot] = nxC
      mergeBlocks(u, chosen, ov)

proc prestackDuplicates() =
  for i in 0..<numWords:
    groupSeen[i] = false
  for i in 0..<numWords:
    if groupSeen[i]:
      continue
    groupSeen[i] = true
    var curRoot = int32(i)
    var curCnt = 1
    let wl = wordLen[i]
    let wc = wordCode[i]
    for j in (i + 1)..<numWords:
      if not groupSeen[j] and wordLen[j] == wl and wordCode[j] == wc:
        groupSeen[j] = true
        if curCnt < capK:
          bPar[j] = curRoot
          bDelta[j] = 0
          bAlive[j] = false
          inc(curCnt)
          inc(bWordCnt[curRoot])
          for p in 0..<wl:
            inc(bPrefDp[curRoot][p])
            inc(bSuffDp[curRoot][p])
          bPrefMax[curRoot] = uint16(curCnt)
          bSuffMax[curRoot] = uint16(curCnt)
        else:
          curRoot = int32(j)
          curCnt = 1

proc materializeAndRefine() =
  var total: int32 = 0
  for idx in 0..<numWords:
    let b = wordOrder[idx]
    if bAlive[b] and not bExcluded[b]:
      blockBase[b] = total
      total += bLen[b]
  curLen = total
  for p in 0..<curLen:
    tapeDp[p] = 0
  for i in 0..<numWords:
    let r = findRoot(int32(i))
    let p = blockBase[r] + bDelta[i]
    curPos[i] = p
    let wl = wordLen[i]
    for j in 0..<wl:
      curStr[p + j] = wordCh[i][j]
      inc(tapeDp[p + j])

  for pass in 0..<2:
    let L = curLen
    for h in 0..<256:
      kmerHead[h] = -1
    let kLim = uint16(capK)
    for p in 0'i32..(L - 4):
      if tapeDp[p] >= kLim or tapeDp[p + 1] >= kLim or tapeDp[p + 2] >= kLim or tapeDp[p + 3] >= kLim:
        continue
      let h = int(curStr[p]) or (int(curStr[p + 1]) shl 2) or (int(curStr[p + 2]) shl 4) or (int(curStr[p + 3]) shl 6)
      let oldH = kmerHead[h]
      kmerNext[p] = oldH
      kmerPrev[p] = -1
      if oldH >= 0:
        kmerPrev[oldH] = p
      kmerHead[h] = p

    var moved = false
    for idx in 0..<numWords:
      let wi = wordOrder[idx]
      let wl = wordLen[wi]
      let op = curPos[wi]
      var excl = 0
      for j in 0..<wl:
        dec(tapeDp[op + j])
        if tapeDp[op + j] == 0'u16:
          inc(excl)
      if excl > 0:
        let h = int(wordCh[wi][0]) or (int(wordCh[wi][1]) shl 2) or (int(wordCh[wi][2]) shl 4) or (int(wordCh[wi][3]) shl 6)
        var q = kmerHead[h]
        var found: int32 = -1
        while q >= 0:
          let nx = kmerNext[q]
          if tapeDp[q] >= kLim or tapeDp[q + 1] >= kLim or tapeDp[q + 2] >= kLim or tapeDp[q + 3] >= kLim:
            if q + wl <= op or q >= op + wl:
              unlinkKmer(h, q)
              q = nx
              continue
          if q + wl <= L and (q + wl <= op or q >= op + wl):
            var ok = true
            for j in 0..<wl:
              if curStr[q + j] != wordCh[wi][j] or tapeDp[q + j] >= kLim:
                ok = false
                break
            if ok:
              found = q
              break
          q = nx
        if found >= 0:
          curPos[wi] = found
          for j in 0..<wl:
            inc(tapeDp[found + j])
          moved = true
          continue
      for j in 0..<wl:
        inc(tapeDp[op + j])
    if not moved:
      break
    var hasHole = false
    for p in 0..<L:
      if tapeDp[p] == 0'u16:
        hasHole = true
        break
    if hasHole:
      compactPref[0] = 0
      var nl: int32 = 0
      for p in 0..<L:
        if tapeDp[p] > 0'u16:
          newTapeCh[nl] = curStr[p]
          newTapeDp[nl] = tapeDp[p]
          inc(nl)
        compactPref[p + 1] = nl
      for p in 0..<nl:
        curStr[p] = newTapeCh[p]
        tapeDp[p] = newTapeDp[p]
      for i in 0..<numWords:
        curPos[i] = compactPref[curPos[i]]
      curLen = nl
    else:
      break

proc keepIfBetter() =
  if curLen < bestLen:
    bestLen = curLen
    for p in 0..<curLen:
      bestStr[p] = curStr[p]
    for i in 0..<numWords:
      bestPos[i] = curPos[i]

proc buildSortedOrder(descending: bool): int =
  var cnt = 0
  if descending:
    for ln in countdown(MaxWordLen, 4):
      for i in 0..<numWords:
        if wordLen[i] == ln:
          sortBuf[cnt] = int32(i)
          inc(cnt)
  else:
    for ln in 4..MaxWordLen:
      for i in 0..<numWords:
        if wordLen[i] == ln:
          sortBuf[cnt] = int32(i)
          inc(cnt)
  return cnt

proc runDynamicMode(pickMinDepth: bool, usePrestack: bool, reverseOrder: bool) =
  let cnt = buildSortedOrder(not reverseOrder)
  initBlocks(sortBuf, cnt)
  deferredCnt = 0
  if usePrestack:
    prestackDuplicates()
  var maxLen: int32 = 0
  for i in 0..<numWords:
    if wordLen[i] > maxLen:
      maxLen = wordLen[i]
  var ov = maxLen
  while ov >= 1:
    if ov >= 4 and ov <= maxLen:
      embedAllWithLength(ov)
    mergeAtOverlap(ov, pickMinDepth)
    dec(ov)
  materializeAndRefine()
  keepIfBetter()

proc runDeferMode(deferLimit: int32) =
  let cnt = buildSortedOrder(true)
  initBlocks(sortBuf, cnt)
  deferredCnt = 0
  for idx in 0..<numWords:
    let b = wordOrder[idx]
    if wordLen[b] <= deferLimit:
      bExcluded[b] = true
      bAlive[b] = false
      deferredList[deferredCnt] = b
      inc(deferredCnt)
  if deferredCnt == 0 or deferredCnt == numWords:
    return
  var maxLen: int32 = 0
  for i in 0..<numWords:
    if not bExcluded[i] and wordLen[i] > maxLen:
      maxLen = wordLen[i]
  var ov = maxLen
  while ov >= 1:
    if ov >= 4 and ov <= maxLen:
      embedAllWithLength(ov)
    mergeAtOverlap(ov, false)
    dec(ov)
  embedDeferredWords()
  var leftMax: int32 = 0
  for idx in 0..<numWords:
    let b = wordOrder[idx]
    if bAlive[b] and not bExcluded[b] and bLen[b] > leftMax:
      leftMax = bLen[b]
  if leftMax > MaxWordLen:
    leftMax = MaxWordLen
  ov = leftMax
  while ov >= 1:
    mergeAtOverlap(ov, false)
    dec(ov)
  materializeAndRefine()
  keepIfBetter()

proc solveCase(caseIdx: int) =
  bestLen = wordTotalLen
  var p: int32 = 0
  for i in 0..<numWords:
    bestPos[i] = p
    let wl = wordLen[i]
    for j in 0..<wl:
      bestStr[p + j] = wordCh[i][j]
    p += wl

  if capK > 1 and numWords > 1:
    var minLen: int32 = MaxWordLen
    var maxLen: int32 = 0
    for i in 0..<numWords:
      if wordLen[i] < minLen:
        minLen = wordLen[i]
      if wordLen[i] > maxLen:
        maxLen = wordLen[i]

    var hasDups = false
    inc(curStamp)
    for i in 0..<numWords:
      let key = wordCode[i] or (uint32(wordLen[i]) shl 24)
      if htFindSlot(key) >= 0:
        hasDups = true
        break
      htInsert(key, int32(i))

    runDynamicMode(false, false, false)
    if capK <= 6 or hasDups:
      runDynamicMode(true, false, false)
    if hasDups:
      runDynamicMode(false, true, false)
    if minLen <= 4 and maxLen >= 5:
      runDeferMode(4)
    if minLen <= 5 and maxLen >= 7:
      runDeferMode(5)

  writeStr("case ")
  writeIntVal(caseIdx)
  writeStr(" Y\n")
  for i in 0..<bestLen:
    writeChar(Chars[bestStr[i]])
  writeChar('\n')
  for i in 0..<numWords:
    writeIntVal(int(bestPos[i]) + 1)
    writeChar('\n')

proc main() =
  var t = 0
  if not readInt(t):
    return
  for tc in 1..t:
    var n = 0
    var k = 0
    if not readInt(n):
      break
    if not readInt(k):
      break
    numWords = n
    capK = k
    wordTotalLen = 0
    for i in 0..<n:
      var wl: int32 = 0
      discard readWord(wordCh[i], wl)
      wordLen[i] = wl
      var code: uint32 = 0
      for j in 0..<wl:
        code = code or (uint32(wordCh[i][j]) shl (j shl 1))
      wordCode[i] = code
      wordTotalLen += int(wl)
    solveCase(tc)
  flushOut()

main()
