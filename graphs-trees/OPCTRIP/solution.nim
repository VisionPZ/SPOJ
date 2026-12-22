{.push checks: off.}
{.passC: "-O3".}

const
  inputChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  asciiSpaceMax = 32
  asciiMinus = 45
  asciiZero = 48
  asciiNine = 57
  asciiNewline = '\n'

var
  inputBuffer: array[inputChunkBytes, uint8]
  inputPos = 0
  inputLen = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 64)

proc refillInput() {.inline.} =
  inputLen = stdin.readBuffer(addr inputBuffer[0], inputChunkBytes)
  inputPos = 0

proc nextByte(): int {.inline.} =
  if inputPos >= inputLen:
    refillInput()
    if inputLen == 0:
      return -1
  result = int(inputBuffer[inputPos])
  inc inputPos

proc nextInt64(): int64 {.inline.} =
  var ch = nextByte()
  while ch != -1 and ch <= asciiSpaceMax:
    ch = nextByte()
  if ch == -1:
    return 0'i64
  var negative = false
  if ch == asciiMinus:
    negative = true
    ch = nextByte()
  var value = 0'i64
  while ch >= asciiZero and ch <= asciiNine:
    value = value * 10'i64 + int64(ch - asciiZero)
    ch = nextByte()
  if negative: -value else: value

proc flushOutput(forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendInt64Line(value: int64) =
  var digits: array[24, char]
  var count = 0
  var number = value
  if number == 0'i64:
    outputBuffer.add('0')
  else:
    if number < 0'i64:
      outputBuffer.add('-')
      number = -number
    while number > 0'i64:
      let quotient = number div 10'i64
      digits[count] = char(asciiZero + int(number - quotient * 10'i64))
      inc count
      number = quotient
    for idx in countdown(count - 1, 0):
      outputBuffer.add(digits[idx])
  outputBuffer.add(asciiNewline)
  flushOutput(false)

proc minRegionCost(friends, regionTemp, maxTemp, refCost, busCost: int64): int64 {.inline.} =
  if friends <= 0'i64:
    return busCost
  let capacity = maxTemp - regionTemp
  let singleBusCost = busCost + friends * refCost
  if capacity <= 0'i64:
    return singleBusCost
  let coolBuses = (friends - 1'i64) div capacity + 1'i64
  let coolTotalCost = coolBuses * busCost
  if coolTotalCost < singleBusCost: coolTotalCost else: singleBusCost

proc main() =
  let testCount = nextInt64()
  for _ in 0 ..< int(testCount):
    let regionCount = nextInt64()
    let friends = nextInt64()
    var totalCost = 0'i64
    for _ in 0 ..< int(regionCount):
      let regionTemp = nextInt64()
      let maxTemp = nextInt64()
      let refCost = nextInt64()
      let busCost = nextInt64()
      totalCost += minRegionCost(friends, regionTemp, maxTemp, refCost, busCost)
    appendInt64Line(totalCost)
  flushOutput(true)

main()
