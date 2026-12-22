{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 500
  MaxEvents = (MaxN * (MaxN - 1)) div 2
  RadixBits = 14
  RadixSize = 1 shl RadixBits
  RadixMask = RadixSize - 1
  TimeShift = 18
  IdxShift = 9
  IdxMask = 511'i64
  InChunk = 1 shl 16
  OutChunk = 1 shl 18

var
  cartX: array[MaxN, int64]
  cartY: array[MaxN, int64]
  cartDir: array[MaxN, int]
  dieTime: array[MaxN, int64]
  events: array[MaxEvents, int64]
  tmpEvents: array[MaxEvents, int64]
  buckets: array[RadixSize, int32]
  outBuf = newString(OutChunk)
  outPos = 0

proc readAllInput(): string =
  var data = newString(InChunk)
  var totalLen = 0
  while true:
    if totalLen + InChunk > data.len:
      data.setLen(data.len * 2)
    let got = stdin.readBuffer(addr data[totalLen], InChunk)
    if got <= 0:
      break
    totalLen += got
  data.setLen(totalLen)
  return data

proc nextInt(buf: string; pos: var int; value: var int64): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  var acc = 0'i64
  while pos < totalLen and buf[pos] >= '0' and buf[pos] <= '9':
    acc = acc * 10'i64 + int64(ord(buf[pos]) - ord('0'))
    inc pos
  value = acc
  return true

proc nextDir(buf: string; pos: var int; dirCode: var int): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  let firstChar = buf[pos]
  var secondChar = '\0'
  if pos + 1 < totalLen:
    secondChar = buf[pos + 1]
  while pos < totalLen and buf[pos] > ' ':
    inc pos
  if firstChar == 'g':
    dirCode = 0
  elif firstChar == 'd' and secondChar == 'o':
    dirCode = 1
  elif firstChar == 'l':
    dirCode = 2
  else:
    dirCode = 3
  return true

proc flushOut() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeIntLine(val: int) =
  if outPos + 16 > OutChunk:
    flushOut()
  var digits: array[12, char]
  var count = 0
  var rem = val
  while rem > 0:
    let nextRem = rem div 10
    digits[count] = chr(ord('0') + (rem - nextRem * 10))
    inc count
    rem = nextRem
  for i in countdown(count - 1, 0):
    outBuf[outPos] = digits[i]
    inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc writeNema() =
  if outPos + 8 > OutChunk:
    flushOut()
  outBuf[outPos] = 'n'
  outBuf[outPos + 1] = 'e'
  outBuf[outPos + 2] = 'm'
  outBuf[outPos + 3] = 'a'
  outBuf[outPos + 4] = '\n'
  outPos += 5

proc collisionTimeTwice(i, j: int): int64 =
  let di = cartDir[i]
  let dj = cartDir[j]
  if di == dj:
    return 0'i64
  let xi = cartX[i]
  let yi = cartY[i]
  let xj = cartX[j]
  let yj = cartY[j]
  if (di xor dj) == 1:
    if di == 0:
      if xi == xj and yj > yi:
        return yj - yi
      return 0'i64
    if di == 1:
      if xi == xj and yi > yj:
        return yi - yj
      return 0'i64
    if di == 2:
      if yi == yj and xi > xj:
        return xi - xj
      return 0'i64
    if yi == yj and xj > xi:
      return xj - xi
    return 0'i64
  var hx = xi
  var hy = yi
  var hDir = di
  var vx = xj
  var vy = yj
  var vDir = dj
  if di < 2:
    hx = xj
    hy = yj
    hDir = dj
    vx = xi
    vy = yi
    vDir = di
  let tH = if hDir == 3: vx - hx else: hx - vx
  let tV = if vDir == 0: hy - vy else: vy - hy
  if tH > 0'i64 and tH == tV:
    return tH * 2'i64
  return 0'i64

proc sortEvents(eventCount: int) =
  for i in 0 ..< RadixSize:
    buckets[i] = 0'i32
  for i in 0 ..< eventCount:
    let b = int((events[i] shr TimeShift) and int64(RadixMask))
    inc buckets[b]
  var prefix: int32 = 0'i32
  for i in 0 ..< RadixSize:
    let c = buckets[i]
    buckets[i] = prefix
    prefix += c
  for i in 0 ..< eventCount:
    let ev = events[i]
    let b = int((ev shr TimeShift) and int64(RadixMask))
    tmpEvents[buckets[b]] = ev
    inc buckets[b]
  let highShift = TimeShift + RadixBits
  for i in 0 ..< RadixSize:
    buckets[i] = 0'i32
  for i in 0 ..< eventCount:
    let b = int((tmpEvents[i] shr highShift) and int64(RadixMask))
    inc buckets[b]
  prefix = 0'i32
  for i in 0 ..< RadixSize:
    let c = buckets[i]
    buckets[i] = prefix
    prefix += c
  for i in 0 ..< eventCount:
    let ev = tmpEvents[i]
    let b = int((ev shr highShift) and int64(RadixMask))
    events[buckets[b]] = ev
    inc buckets[b]

proc main() =
  let inputData = readAllInput()
  var pos = 0
  var nVal = 0'i64
  if not nextInt(inputData, pos, nVal):
    return
  let n = int(nVal)
  for i in 0 ..< n:
    var xv = 0'i64
    var yv = 0'i64
    var dc = 0
    discard nextInt(inputData, pos, xv)
    discard nextInt(inputData, pos, yv)
    discard nextDir(inputData, pos, dc)
    cartX[i] = xv
    cartY[i] = yv
    cartDir[i] = dc
    dieTime[i] = 0'i64
  var eventCount = 0
  for i in 0 ..< n:
    let iShifted = int64(i) shl IdxShift
    for j in i + 1 ..< n:
      let t2 = collisionTimeTwice(i, j)
      if t2 > 0'i64:
        events[eventCount] = (t2 shl TimeShift) or iShifted or int64(j)
        inc eventCount
  if eventCount > 1:
    sortEvents(eventCount)
  for k in 0 ..< eventCount:
    let ev = events[k]
    let curTime = ev shr TimeShift
    let u = int((ev shr IdxShift) and IdxMask)
    let v = int(ev and IdxMask)
    if (dieTime[u] == 0'i64 or dieTime[u] == curTime) and
       (dieTime[v] == 0'i64 or dieTime[v] == curTime):
      dieTime[u] = curTime
      dieTime[v] = curTime
  var survivors = 0
  for i in 0 ..< n:
    if dieTime[i] == 0'i64:
      writeIntLine(i + 1)
      inc survivors
  if survivors == 0:
    writeNema()
  flushOut()

main()
{.pop.}
