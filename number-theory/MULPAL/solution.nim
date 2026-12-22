{.push checks: off.}
{.passC: "-O3".}

const BufferSize = 1 shl 18

var inputBuffer: array[BufferSize, char]
var inputPos = 0
var inputLen = 0

var outputBuffer: array[BufferSize, char]
var outputLen = 0

proc readNextByte(): int {.inline.} =
  if inputPos >= inputLen:
    inputLen = readBuffer(stdin, addr inputBuffer[0], BufferSize)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = ord(inputBuffer[inputPos])
  inc inputPos

proc readInt64(): int64 {.inline.} =
  var ch = readNextByte()
  while ch >= 0 and ch <= 32:
    ch = readNextByte()
  var acc: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    acc = acc * 10 + int64(ch - ord('0'))
    ch = readNextByte()
  return acc

proc flushOutput() =
  if outputLen > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputLen)
    outputLen = 0

proc emitByte(ch: char) {.inline.} =
  if outputLen >= BufferSize:
    flushOutput()
  outputBuffer[outputLen] = ch
  inc outputLen

proc emitInt64(value: int64) =
  var digits: array[32, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    emitByte('0')
    return
  while remaining > 0:
    let nextValue = remaining div 10
    digits[digitCount] = chr(ord('0') + int(remaining - nextValue * 10))
    remaining = nextValue
    inc digitCount
  for i in countdown(digitCount - 1, 0):
    emitByte(digits[i])

proc main() =
  let count = int(readInt64())
  if count < 2:
    emitByte('0')
    emitByte('\n')
    flushOutput()
    return

  var values = newSeq[int32](count)
  for i in 0 ..< count:
    values[i] = int32(readInt64())

  var radii = newSeq[int32](count)
  var bestEnd = newSeq[int32](count)
  var bestStart = newSeq[int32](count)

  var leftBound = 0
  var rightBound = -1
  for i in 0 ..< count:
    var radius = 1
    if i <= rightBound:
      let mirrorRadius = int(radii[leftBound + rightBound - i])
      let limitRadius = rightBound - i + 1
      radius = if mirrorRadius < limitRadius: mirrorRadius else: limitRadius
    while i - radius >= 0 and i + radius < count and values[i - radius] == values[i + radius]:
      inc radius
    radii[i] = int32(radius)
    if i + radius - 1 > rightBound:
      leftBound = i - radius + 1
      rightBound = i + radius - 1
    let rightEnd = i + radius - 1
    let leftStart = i - radius + 1
    let palLen = int32(radius + radius - 1)
    if palLen > bestEnd[rightEnd]:
      bestEnd[rightEnd] = palLen
    if palLen > bestStart[leftStart]:
      bestStart[leftStart] = palLen

  leftBound = 0
  rightBound = -1
  for i in 0 ..< count:
    var radius = 0
    if i <= rightBound:
      let mirrorRadius = int(radii[leftBound + rightBound - i + 1])
      let limitRadius = rightBound - i + 1
      radius = if mirrorRadius < limitRadius: mirrorRadius else: limitRadius
    while i - radius - 1 >= 0 and i + radius < count and values[i - radius - 1] == values[i + radius]:
      inc radius
    radii[i] = int32(radius)
    if i + radius - 1 > rightBound:
      leftBound = i - radius
      rightBound = i + radius - 1
    if radius > 0:
      let rightEnd = i + radius - 1
      let leftStart = i - radius
      let palLen = int32(radius + radius)
      if palLen > bestEnd[rightEnd]:
        bestEnd[rightEnd] = palLen
      if palLen > bestStart[leftStart]:
        bestStart[leftStart] = palLen

  for i in countdown(count - 1, 1):
    let shrunken = bestEnd[i] - 2
    if shrunken > bestEnd[i - 1]:
      bestEnd[i - 1] = shrunken

  for i in 0 ..< count - 1:
    let shrunken = bestStart[i] - 2
    if shrunken > bestStart[i + 1]:
      bestStart[i + 1] = shrunken

  for i in 1 ..< count:
    if bestEnd[i - 1] > bestEnd[i]:
      bestEnd[i] = bestEnd[i - 1]

  for i in countdown(count - 2, 0):
    if bestStart[i + 1] > bestStart[i]:
      bestStart[i] = bestStart[i + 1]

  var bestProduct: int64 = 0
  for i in 0 ..< count - 1:
    let candidate = int64(bestEnd[i]) * int64(bestStart[i + 1])
    if candidate > bestProduct:
      bestProduct = candidate

  emitInt64(bestProduct)
  emitByte('\n')
  flushOutput()

main()
