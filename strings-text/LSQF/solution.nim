{.push checks: off.}
{.passC: "-O3".}

const
  ReadBufCap = 1 shl 16
  OutBufCap = 1 shl 18

var
  inputChunk: array[ReadBufCap, uint8]
  outBuf: array[OutBufCap, char]
  outLen = 0
  letters: seq[uint8]
  revLetters: seq[uint8]
  fwdRank: seq[int32]
  fwdSparse: seq[int32]
  revRank: seq[int32]
  revSparse: seq[int32]
  logTable: seq[int32]
  stride = 0
  textLen = 0

proc flushOut() =
  if outLen > 0:
    discard stdout.writeBuffer(addr outBuf[0], outLen)
    outLen = 0

proc writeChar(ch: char) {.inline.} =
  if outLen == OutBufCap:
    flushOut()
  outBuf[outLen] = ch
  inc outLen

proc writeInt(val: int) =
  var digits: array[24, char]
  var n = val
  var count = 0
  if n == 0:
    writeChar('0')
    return
  while n > 0:
    digits[count] = char(ord('0') + (n mod 10))
    n = n div 10
    inc count
  while count > 0:
    dec count
    writeChar(digits[count])

proc readInput() =
  letters = newSeq[uint8](0)
  var started = false
  while true:
    let got = stdin.readBuffer(addr inputChunk[0], ReadBufCap)
    if got <= 0:
      break
    var i = 0
    while i < got:
      let b = inputChunk[i]
      if b >= uint8(ord('a')) and b <= uint8(ord('z')):
        letters.add(b - uint8(ord('a')))
        started = true
      elif started:
        return
      inc i

proc buildLogTable(limit: int) =
  logTable = newSeq[int32](limit + 1)
  if limit >= 1:
    logTable[1] = 0
  var i = 2
  while i <= limit:
    logTable[i] = logTable[i shr 1] + 1
    inc i

proc buildSuffixData(text: seq[uint8], rankOut: var seq[int32], sparseOut: var seq[int32]) =
  let n = text.len
  var sa = newSeq[int32](n)
  var tmpSa = newSeq[int32](n)
  var tmpRank = newSeq[int32](n)
  rankOut = newSeq[int32](n)
  var cntCap = n
  if cntCap < 26:
    cntCap = 26
  var cnt = newSeq[int32](cntCap)
  var i = 0
  while i < n:
    inc cnt[int(text[i])]
    inc i
  var c = 1
  while c < 26:
    cnt[c] = cnt[c] + cnt[c - 1]
    inc c
  i = n - 1
  while i >= 0:
    let ch = int(text[i])
    dec cnt[ch]
    sa[int(cnt[ch])] = int32(i)
    dec i
  rankOut[int(sa[0])] = 0
  var classes = 1
  i = 1
  while i < n:
    if text[int(sa[i])] != text[int(sa[i - 1])]:
      inc classes
    rankOut[int(sa[i])] = int32(classes - 1)
    inc i
  var step = 1
  while step < n and classes < n:
    var p = 0
    i = n - step
    while i < n:
      tmpSa[p] = int32(i)
      inc p
      inc i
    i = 0
    while i < n:
      let pos = int(sa[i])
      if pos >= step:
        tmpSa[p] = int32(pos - step)
        inc p
      inc i
    c = 0
    while c < classes:
      cnt[c] = 0
      inc c
    i = 0
    while i < n:
      inc cnt[int(rankOut[int(tmpSa[i])])]
      inc i
    c = 1
    while c < classes:
      cnt[c] = cnt[c] + cnt[c - 1]
      inc c
    i = n - 1
    while i >= 0:
      let pos = int(tmpSa[i])
      let cls = int(rankOut[pos])
      dec cnt[cls]
      sa[int(cnt[cls])] = int32(pos)
      dec i
    tmpRank[int(sa[0])] = 0
    var nextClasses = 1
    i = 1
    while i < n:
      let cur = int(sa[i])
      let prev = int(sa[i - 1])
      let curSecond = if cur + step < n: int(rankOut[cur + step]) else: -1
      let prevSecond = if prev + step < n: int(rankOut[prev + step]) else: -1
      if rankOut[cur] != rankOut[prev] or curSecond != prevSecond:
        inc nextClasses
      tmpRank[cur] = int32(nextClasses - 1)
      inc i
    swap(rankOut, tmpRank)
    classes = nextClasses
    step = step shl 1
  if n <= 1:
    sparseOut = newSeq[int32](0)
    return
  let m = n - 1
  var lcp = newSeq[int32](m)
  var matchLen = 0
  i = 0
  while i < n:
    let r = int(rankOut[i])
    if r == n - 1:
      matchLen = 0
    else:
      let j = int(sa[r + 1])
      while i + matchLen < n and j + matchLen < n and text[i + matchLen] == text[j + matchLen]:
        inc matchLen
      lcp[r] = int32(matchLen)
      if matchLen > 0:
        dec matchLen
    inc i
  var levels = 1
  while (1 shl levels) <= m:
    inc levels
  sparseOut = newSeq[int32](levels * m)
  i = 0
  while i < m:
    sparseOut[i] = lcp[i]
    inc i
  var lvl = 1
  while lvl < levels:
    let half = 1 shl (lvl - 1)
    let span = 1 shl lvl
    let rowOff = lvl * m
    let prevOff = (lvl - 1) * m
    let limit = m - span + 1
    i = 0
    while i < limit:
      let leftVal = sparseOut[prevOff + i]
      let rightVal = sparseOut[prevOff + i + half]
      sparseOut[rowOff + i] = if leftVal < rightVal: leftVal else: rightVal
      inc i
    inc lvl

proc queryLcp(rankData: seq[int32], sparseData: seq[int32], posA, posB: int): int {.inline.} =
  var ra = int(rankData[posA])
  var rb = int(rankData[posB])
  if ra > rb:
    swap(ra, rb)
  let length = rb - ra
  let lvl = int(logTable[length])
  let rowOff = lvl * stride
  let firstVal = int(sparseData[rowOff + ra])
  let secondVal = int(sparseData[rowOff + rb - (1 shl lvl)])
  if firstVal < secondVal: firstVal else: secondVal

proc solve() =
  readInput()
  textLen = letters.len
  if textLen < 2:
    return
  stride = textLen - 1
  buildLogTable(stride)
  revLetters = newSeq[uint8](textLen)
  var i = 0
  while i < textLen:
    revLetters[i] = letters[textLen - 1 - i]
    inc i
  buildSuffixData(letters, fwdRank, fwdSparse)
  buildSuffixData(revLetters, revRank, revSparse)
  var bestLen = 0
  var bestPos = -1
  var halfLen = textLen div 2
  while halfLen >= 1:
    var anchor = 0
    while anchor + halfLen < textLen:
      if letters[anchor] == letters[anchor + halfLen]:
        let fwdMatch = queryLcp(fwdRank, fwdSparse, anchor, anchor + halfLen)
        var backMatch = 0
        if anchor > 0 and letters[anchor - 1] == letters[anchor + halfLen - 1]:
          backMatch = queryLcp(revRank, revSparse, textLen - anchor, textLen - anchor - halfLen)
        if fwdMatch + backMatch >= halfLen:
          var lo = anchor - backMatch
          let minLo = anchor - halfLen + 1
          if lo < minLo:
            lo = minLo
          var hi = anchor + fwdMatch - halfLen
          if hi > anchor:
            hi = anchor
          if lo <= hi:
            bestLen = halfLen
            var pos = lo
            while pos <= hi:
              if bestPos < 0 or fwdRank[pos] < fwdRank[bestPos]:
                bestPos = pos
              inc pos
      anchor += halfLen
    if bestLen > 0:
      break
    dec halfLen
  writeInt(bestLen)
  writeChar('\n')
  i = 0
  while i < bestLen:
    writeChar(char(int(letters[bestPos + i]) + ord('a')))
    inc i
  writeChar('\n')
  flushOut()

solve()
