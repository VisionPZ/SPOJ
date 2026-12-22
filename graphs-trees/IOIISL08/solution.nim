{.push checks: off.}
{.passC: "-O3".}

const BufCap = 1 shl 18
const NegInf = -4_000_000_000_000_000_000'i64

var readBuf = newString(BufCap)
var readPos = 0
var readLen = 0
var writeBuf = newString(BufCap)
var writePos = 0

proc refillRead(): bool =
  readPos = 0
  readLen = stdin.readBuffer(addr readBuf[0], BufCap)
  result = readLen > 0

proc readInt(): int32 =
  var cur: char
  while true:
    if readPos >= readLen:
      if not refillRead():
        return 0
    cur = readBuf[readPos]
    inc readPos
    if cur >= '0' and cur <= '9':
      break
  var val: int32 = int32(ord(cur) - ord('0'))
  while true:
    if readPos >= readLen:
      if not refillRead():
        return val
    cur = readBuf[readPos]
    if cur < '0' or cur > '9':
      inc readPos
      return val
    val = val * 10 + int32(ord(cur) - ord('0'))
    inc readPos

proc flushWrite() =
  if writePos > 0:
    discard stdout.writeBuffer(addr writeBuf[0], writePos)
    writePos = 0

proc writeByte(ch: char) =
  if writePos >= BufCap:
    flushWrite()
  writeBuf[writePos] = ch
  inc writePos

proc writeInt64Line(value: int64) =
  var digits: array[32, char]
  var count = 0
  var rem = value
  if rem == 0:
    digits[0] = '0'
    count = 1
  else:
    while rem > 0:
      let quot = rem div 10
      digits[count] = chr(ord('0') + int(rem - quot * 10))
      inc count
      rem = quot
  var i = count - 1
  while i >= 0:
    writeByte(digits[i])
    dec i
  writeByte('\n')

proc main() =
  let islandCount = int(readInt())
  var target = newSeq[int32](islandCount + 1)
  var bridgeLen = newSeq[int32](islandCount + 1)
  var inDeg = newSeq[int32](islandCount + 1)
  for i in 1 .. islandCount:
    let dest = readInt()
    let length = readInt()
    target[i] = dest
    bridgeLen[i] = length
    inc inDeg[int(dest)]
  var queue = newSeq[int32](islandCount)
  var headIdx = 0
  var tailIdx = 0
  for i in 1 .. islandCount:
    if inDeg[i] == 0:
      queue[tailIdx] = int32(i)
      inc tailIdx
  var bestDepth = newSeq[int64](islandCount + 1)
  var treeDiam = newSeq[int64](islandCount + 1)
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
  var totalAns: int64 = 0
  for start in 1 .. islandCount:
    if inDeg[start] > 0:
      var cycleSum: int64 = 0
      var maxMinus: int64 = 0
      var maxPlus: int64 = 0
      var bestNoWrap: int64 = NegInf
      var bestWrapMinusSum: int64 = NegInf
      var compDiam: int64 = 0
      var cur = start
      var first = true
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
      if bestNoWrap > compDiam:
        compDiam = bestNoWrap
      let bestWrap = bestWrapMinusSum + cycleSum
      if bestWrap > compDiam:
        compDiam = bestWrap
      totalAns += compDiam
  writeInt64Line(totalAns)
  flushWrite()

main()
