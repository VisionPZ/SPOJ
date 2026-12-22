{.push checks: off.}
{.passC: "-O3".}

const
  MaxPoints = 50005
  InputChunk = 1 shl 18
  OutputChunk = 1 shl 18
  RadixBits = 11
  RadixSize = 1 shl RadixBits
  RadixMask = (1'i64 shl RadixBits) - 1
  CoordShift = 16
  IndexMask = (1'i64 shl CoordShift) - 1

var
  inputBuf: array[InputChunk, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputChunk, char]
  outputPos: int
  digitsBuf: array[32, char]
  coordX: array[MaxPoints, int32]
  yPairs: array[MaxPoints, int64]
  packedPts: array[MaxPoints, int64]
  scratchArr: array[MaxPoints, int64]
  buckets: array[RadixSize, int32]
  fenwick: array[MaxPoints, int32]
  totalY: array[MaxPoints, int32]
  prefY: array[MaxPoints, int32]
  seenY: array[MaxPoints, int32]

proc nextChar(): int {.inline.} =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], InputChunk)
    inputPos = 0
    if inputLen == 0:
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc readInt(): int {.inline.} =
  var byteVal = nextChar()
  while byteVal >= 0 and byteVal <= 32:
    byteVal = nextChar()
  if byteVal < 0:
    return 0
  var value = 0
  while byteVal >= ord('0') and byteVal <= ord('9'):
    value = value * 10 + (byteVal - ord('0'))
    byteVal = nextChar()
  return value

proc flushOutput() {.inline.} =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc writeInt64(value: int64) =
  if outputPos + 32 >= OutputChunk:
    flushOutput()
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var remaining = value
  var digitCount = 0
  while remaining > 0:
    digitsBuf[digitCount] = char(ord('0') + int(remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  for i in countdown(digitCount - 1, 0):
    outputBuf[outputPos] = digitsBuf[i]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc radixSort(target: var array[MaxPoints, int64], count: int, startShift: int, numPasses: int) =
  var inTarget = true
  var shift = startShift
  for passIdx in 0 ..< numPasses:
    for i in 0 ..< RadixSize:
      buckets[i] = 0
    if inTarget:
      for i in 0 ..< count:
        let key = int((target[i] shr shift) and RadixMask)
        inc buckets[key]
      var prefix = 0'i32
      for i in 0 ..< RadixSize:
        let bucketCount = buckets[i]
        buckets[i] = prefix
        prefix += bucketCount
      for i in 0 ..< count:
        let entry = target[i]
        let key = int((entry shr shift) and RadixMask)
        let dest = int(buckets[key])
        scratchArr[dest] = entry
        inc buckets[key]
    else:
      for i in 0 ..< count:
        let key = int((scratchArr[i] shr shift) and RadixMask)
        inc buckets[key]
      var prefix = 0'i32
      for i in 0 ..< RadixSize:
        let bucketCount = buckets[i]
        buckets[i] = prefix
        prefix += bucketCount
      for i in 0 ..< count:
        let entry = scratchArr[i]
        let key = int((entry shr shift) and RadixMask)
        let dest = int(buckets[key])
        target[dest] = entry
        inc buckets[key]
    inTarget = not inTarget
    shift += RadixBits
  if not inTarget:
    for i in 0 ..< count:
      target[i] = scratchArr[i]

proc fenwickAdd(index: int, limit: int) {.inline.} =
  var cursor = index
  while cursor <= limit:
    inc fenwick[cursor]
    cursor += cursor and (-cursor)

proc fenwickQuery(index: int): int {.inline.} =
  var cursor = index
  var total = 0
  while cursor > 0:
    total += int(fenwick[cursor])
    cursor -= cursor and (-cursor)
  return total

proc solveCase() =
  let numPoints = readInt()
  for i in 0 ..< numPoints:
    let x = readInt()
    let y = readInt()
    coordX[i] = int32(x)
    yPairs[i] = (int64(y) shl CoordShift) or int64(i)

  if numPoints < 3:
    writeInt64(0)
    return

  radixSort(yPairs, numPoints, CoordShift, 3)

  var distinctY = 0
  var prevY = -1'i64
  for i in 0 ..< numPoints:
    let rawY = yPairs[i] shr CoordShift
    let pointIdx = int(yPairs[i] and IndexMask)
    if i == 0 or rawY != prevY:
      inc distinctY
      prevY = rawY
      totalY[distinctY] = 0
    inc totalY[distinctY]
    packedPts[pointIdx] = (int64(coordX[pointIdx]) shl CoordShift) or int64(distinctY)

  prefY[0] = 0
  for i in 1 .. distinctY:
    prefY[i] = prefY[i - 1] + totalY[i]
    seenY[i] = 0
    fenwick[i] = 0

  radixSort(packedPts, numPoints, 0, 4)

  var answer = 0'i64
  var totalLeft = 0'i64
  var groupStart = 0
  let totalPoints64 = int64(numPoints)

  while groupStart < numPoints:
    let currentX = packedPts[groupStart] shr CoordShift
    var groupEnd = groupStart + 1
    while groupEnd < numPoints and (packedPts[groupEnd] shr CoordShift) == currentX:
      inc groupEnd
    let groupSize = int64(groupEnd - groupStart)
    for i in groupStart ..< groupEnd:
      let rankY = int(packedPts[i] and IndexMask)
      let lessLeft = int64(fenwickQuery(rankY - 1))
      let leftEqual = int64(seenY[rankY])
      let lessOrEqualLeft = lessLeft + leftEqual
      let greaterOrEqualLeft = totalLeft - lessLeft
      let rightEqual = int64(totalY[rankY]) - 1 - leftEqual
      let downEqual = int64(i - groupStart)
      let upEqual = groupSize - 1 - downEqual
      let southWest = lessOrEqualLeft + downEqual
      let northWest = greaterOrEqualLeft + upEqual
      let southEast = int64(prefY[rankY]) - 1 - lessOrEqualLeft
      let northEast = totalPoints64 - 1 - int64(prefY[rankY - 1]) - greaterOrEqualLeft
      answer += southWest * northEast + northWest * southEast - leftEqual * rightEqual - downEqual * upEqual
    for i in groupStart ..< groupEnd:
      let rankY = int(packedPts[i] and IndexMask)
      fenwickAdd(rankY, distinctY)
      inc seenY[rankY]
      inc totalLeft
    groupStart = groupEnd

  writeInt64(answer * 2)

proc main() =
  let numCases = readInt()
  for caseIdx in 0 ..< numCases:
    solveCase()
  flushOutput()

main()
