{.push checks: off.}
{.passC: "-O3".}

const BufSize = 1 shl 18

var inBuf: array[BufSize, char]
var inPos = 0
var inLen = 0

var outBuf: array[BufSize, char]
var outPos = 0

var dist: seq[int64] = @[]
var fuelCost: seq[int64] = @[]
var nextCheaper: seq[int] = @[]
var monotoneStack: seq[int] = @[]

proc refillInput() =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], BufSize)

proc readChar(ch: var char): bool =
  if inPos >= inLen:
    refillInput()
    if inLen == 0:
      return false
  ch = inBuf[inPos]
  inc inPos
  return true

proc readInt64(val: var int64): bool =
  var ch = '\0'
  while true:
    if not readChar(ch):
      return false
    if ch > ' ':
      break
  var negative = false
  if ch == '-':
    negative = true
    if not readChar(ch):
      return false
  elif ch == '+':
    if not readChar(ch):
      return false
  var mag: uint64 = 0'u64
  while ch >= '0' and ch <= '9':
    mag = mag * 10'u64 + uint64(ord(ch) - ord('0'))
    if not readChar(ch):
      break
  if negative:
    val = -int64(mag)
  else:
    val = int64(mag)
  return true

proc flushOutput() =
  if outPos > 0:
    discard stdout.writeBuffer(addr outBuf[0], outPos)
    outPos = 0

proc writeLineInt64(val: int64) =
  if outPos + 24 > BufSize:
    flushOutput()
  var num: uint64
  if val < 0'i64:
    outBuf[outPos] = '-'
    inc outPos
    num = uint64(-(val + 1'i64)) + 1'u64
  else:
    num = uint64(val)
  if num == 0'u64:
    outBuf[outPos] = '0'
    inc outPos
  else:
    var digits: array[24, char]
    var count = 0
    while num > 0'u64:
      let q = num div 10'u64
      digits[count] = char(ord('0') + int(num - q * 10'u64))
      inc count
      num = q
    while count > 0:
      dec count
      outBuf[outPos] = digits[count]
      inc outPos
  outBuf[outPos] = '\n'
  inc outPos

proc ensureCapacity(stationCount: int) =
  let needed = stationCount + 2
  if dist.len < needed:
    dist.setLen(needed)
    fuelCost.setLen(needed)
    nextCheaper.setLen(needed)
    monotoneStack.setLen(needed)

proc solveCase(stationCount: int, capacity: int64): int64 =
  if stationCount <= 0:
    return 0'i64
  ensureCapacity(stationCount)
  dist[0] = 0'i64
  for idx in 1 .. stationCount:
    var dVal: int64 = 0'i64
    discard readInt64(dVal)
    dist[idx] = dVal
  for idx in 0 ..< stationCount:
    var cVal: int64 = 0'i64
    discard readInt64(cVal)
    fuelCost[idx] = cVal
  var stackTop = 0
  for idx in 0 ..< stationCount:
    let curCost = fuelCost[idx]
    while stackTop > 0 and fuelCost[monotoneStack[stackTop - 1]] > curCost:
      dec stackTop
      nextCheaper[monotoneStack[stackTop]] = idx
    monotoneStack[stackTop] = idx
    inc stackTop
  while stackTop > 0:
    dec stackTop
    nextCheaper[monotoneStack[stackTop]] = stationCount
  var tankFuel: int64 = 0'i64
  var totalCost: int64 = 0'i64
  for idx in 0 ..< stationCount:
    let targetIdx = nextCheaper[idx]
    let span = dist[targetIdx] - dist[idx]
    let targetFuel = if span < capacity: span else: capacity
    if tankFuel < targetFuel:
      totalCost += (targetFuel - tankFuel) * fuelCost[idx]
      tankFuel = targetFuel
    tankFuel -= dist[idx + 1] - dist[idx]
  return totalCost

proc main() =
  var testCountVal: int64 = 0'i64
  if not readInt64(testCountVal):
    return
  let testCount = int(testCountVal)
  for caseIdx in 0 ..< testCount:
    var nVal: int64 = 0'i64
    var capacity: int64 = 0'i64
    if not readInt64(nVal):
      break
    discard readInt64(capacity)
    writeLineInt64(solveCase(int(nVal), capacity))
  flushOutput()

main()
