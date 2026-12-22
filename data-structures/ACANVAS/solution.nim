{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 64
  TableSize = 1 shl 18
  InBufSize = 1 shl 18
  OutBufSize = 1 shl 18

var
  inBuf: array[InBufSize, char]
  inPos: int = 0
  inLen: int = 0
  outBuf: array[OutBufSize, char]
  outPos: int = 0

  heights: array[MaxN, int64]
  groupVal: array[MaxN, int64]
  groupCnt: array[MaxN, int32]

  dpTable: array[2, array[TableSize, int64]]
  stateList: array[2, array[TableSize, int32]]
  seenStamp: array[TableSize, int32]
  curStamp: int32 = 0

proc flushOut() =
  if outPos > 0:
    discard writeBuffer(stdout, addr outBuf[0], outPos)
    outPos = 0

proc writeChar(ch: char) =
  if outPos == OutBufSize:
    flushOut()
  outBuf[outPos] = ch
  inc outPos

proc writeInt64(value: int64) =
  var num = value
  var digits: array[24, char]
  var count = 0
  if num == 0:
    writeChar('0')
    writeChar('\n')
    return
  if num < 0:
    writeChar('-')
    num = -num
  while num > 0:
    digits[count] = char(ord('0') + (num mod 10))
    num = num div 10
    inc count
  while count > 0:
    dec count
    writeChar(digits[count])
  writeChar('\n')

proc nextChar(): int =
  if inPos >= inLen:
    inLen = readBuffer(stdin, addr inBuf[0], InBufSize)
    inPos = 0
    if inLen == 0:
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc readNextInt64(ok: var bool): int64 =
  var ch = nextChar()
  while ch >= 0 and ch <= 32:
    ch = nextChar()
  if ch < 0:
    ok = false
    return 0
  var negative = false
  if ch == ord('-'):
    negative = true
    ch = nextChar()
  var acc: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10 + int64(ch - ord('0'))
    ch = nextChar()
  ok = true
  if negative:
    return -acc
  return acc

proc sortHeights(n: int) =
  for i in 1 ..< n:
    let key = heights[i]
    var j = i - 1
    while j >= 0 and heights[j] > key:
      heights[j + 1] = heights[j]
      dec j
    heights[j + 1] = key

proc nextStamp(): int32 =
  if curStamp >= 2000000000'i32:
    zeroMem(addr seenStamp[0], sizeof(seenStamp))
    curStamp = 0
  inc curStamp
  return curStamp

proc solveCase(n: int): int64 =
  if n <= 0:
    return 0
  if n == 1:
    return 1

  sortHeights(n)

  var numGroups = 0
  var idx = 0
  while idx < n:
    var endIdx = idx
    let val = heights[idx]
    while endIdx < n and heights[endIdx] == val:
      inc endIdx
    let freq = endIdx - idx
    if freq >= 3:
      return 0
    inc numGroups
    groupVal[numGroups] = val
    groupCnt[numGroups] = int32(freq)
    idx = endIdx

  let maxVal = groupVal[numGroups]
  let remCount = numGroups - 1
  if remCount == 0:
    return 1

  groupVal[0] = 0

  var firstSingle = -1
  for g in 1 .. remCount:
    if groupCnt[g] == 1:
      firstSingle = g
      break

  if firstSingle == -1:
    groupVal[remCount + 1] = maxVal
    for g in 1 .. remCount:
      if 2 * groupVal[g] - groupVal[g - 1] <= groupVal[g + 1]:
        return 0
    return 1

  let f = firstSingle
  for g in 1 .. (f - 2):
    if 2 * groupVal[g] - groupVal[g - 1] <= groupVal[g + 1]:
      return 0
  if f >= 2 and 2 * groupVal[f - 1] - groupVal[f - 2] <= groupVal[f]:
    return 0

  var initA2 = f - 1
  let initB1 = f - 1
  var initB2 = if f >= 2: f - 2 else: 0
  if 2 * groupVal[f] - groupVal[initA2] > maxVal:
    initA2 = 0
  if initB1 > 0 and 2 * groupVal[initB1] - groupVal[initB2] > maxVal:
    initB2 = 0

  var curSlot = 0
  var curCount = 1
  let initKey = (initA2 shl 12) or (initB1 shl 6) or initB2
  stateList[0][0] = int32(initKey)
  dpTable[0][initKey] = 1

  var prevG = f
  for g in (f + 1) .. remCount:
    let curVal = groupVal[g]
    let curFreq = groupCnt[g]
    let prevVal = groupVal[prevG]
    let twicePrev = 2 * prevVal
    let twiceCur = 2 * curVal
    let nxtSlot = curSlot xor 1
    var nxtCount = 0
    let stamp = nextStamp()

    for s in 0 ..< curCount:
      let key = int(stateList[curSlot][s])
      let ways = dpTable[curSlot][key]
      let a2 = key shr 12
      let b1 = (key shr 6) and 63
      let b2 = key and 63
      let okA = (twicePrev - groupVal[a2] > curVal)
      let okB = (b1 == 0) or (2 * groupVal[b1] - groupVal[b2] > curVal)

      if curFreq == 1:
        if okA:
          var na2 = prevG
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          let nkey = (na2 shl 12) or (b1 shl 6) or b2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways
        if okB:
          var na2 = b1
          let nb1 = prevG
          var nb2 = a2
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          if nb1 > 0 and 2 * groupVal[nb1] - groupVal[nb2] > maxVal:
            nb2 = 0
          let nkey = (na2 shl 12) or (nb1 shl 6) or nb2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways
      else:
        if okA and okB:
          var na2 = b1
          let nb1 = g
          var nb2 = prevG
          if twiceCur - groupVal[na2] > maxVal:
            na2 = 0
          if twiceCur - groupVal[nb2] > maxVal:
            nb2 = 0
          let nkey = (na2 shl 12) or (nb1 shl 6) or nb2
          if seenStamp[nkey] != stamp:
            seenStamp[nkey] = stamp
            dpTable[nxtSlot][nkey] = ways
            stateList[nxtSlot][nxtCount] = int32(nkey)
            inc nxtCount
          else:
            dpTable[nxtSlot][nkey] += ways

    curSlot = nxtSlot
    curCount = nxtCount
    prevG = g
    if curCount == 0:
      return 0

  var ans: int64 = 0
  let twiceLast = 2 * groupVal[prevG]
  for s in 0 ..< curCount:
    let key = int(stateList[curSlot][s])
    let a2 = key shr 12
    let b1 = (key shr 6) and 63
    let b2 = key and 63
    if (twiceLast - groupVal[a2] > maxVal) and ((b1 == 0) or (2 * groupVal[b1] - groupVal[b2] > maxVal)):
      ans += dpTable[curSlot][key]

  return ans * 2

proc main() =
  var ok = true
  while true:
    let nVal = readNextInt64(ok)
    if not ok or nVal < 0:
      break
    let n = int(nVal)
    for i in 0 ..< n:
      let h = readNextInt64(ok)
      if not ok:
        flushOut()
        return
      heights[i] = h
    writeInt64(solveCase(n))
  flushOut()

main()
