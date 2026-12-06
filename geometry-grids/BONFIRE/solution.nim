{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const periodUnits = 3600000
const sentinelSpeed = -100

type BonfireEvent = object
  positionUnits: int64
  weightedStart: int64

type EnvelopeCopy = object
  centerUnits: int64
  weightedStart: int64

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc nextScaled(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ': scanPos += 1
  var signValue = 1
  if scanPos < inputData.len and (inputData[scanPos] == '-' or inputData[scanPos] == '+'):
    if inputData[scanPos] == '-': signValue = -1
    scanPos += 1
  var wholePart = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    wholePart = wholePart * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  var fractionPart = 0
  var fractionDigits = 0
  if scanPos < inputData.len and inputData[scanPos] == '.':
    scanPos += 1
    while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9' and fractionDigits < 2:
      fractionPart = fractionPart * 10 + int(inputData[scanPos]) - firstDigitValue
      fractionDigits += 1
      scanPos += 1
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9': scanPos += 1
  var scaleFactor = 1
  if fractionDigits == 0: scaleFactor = 100
  elif fractionDigits == 1: scaleFactor = 10
  return int64(signValue) * int64(wholePart * 100 + fractionPart * scaleFactor)

proc appendOutput(outputBuffer: var string, text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc mergeEvents(events: var seq[BonfireEvent], buffer: var seq[BonfireEvent],
                 leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if events[leftPos].positionUnits <= events[rightPos].positionUnits:
      buffer[writePos] = events[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = events[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = events[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = events[rightPos]
    rightPos += 1
    writePos += 1

proc sortEvents(events: var seq[BonfireEvent]) =
  if events.len < 2: return
  var buffer = newSeq[BonfireEvent](events.len)
  var blockSize = 1
  while blockSize < events.len:
    var leftStart = 0
    while leftStart + blockSize < events.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, events.len)
      mergeEvents(events, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < events.len:
      buffer[leftStart] = events[leftStart]
      leftStart += 1
    swap events, buffer
    blockSize = blockSize * 2

proc mergeCopies(copies: var seq[EnvelopeCopy], buffer: var seq[EnvelopeCopy],
                 leftStart, middlePos, rightEnd: int) =
  var leftPos = leftStart
  var rightPos = middlePos
  var writePos = leftStart
  while leftPos < middlePos and rightPos < rightEnd:
    if copies[leftPos].centerUnits <= copies[rightPos].centerUnits:
      buffer[writePos] = copies[leftPos]
      leftPos += 1
    else:
      buffer[writePos] = copies[rightPos]
      rightPos += 1
    writePos += 1
  while leftPos < middlePos:
    buffer[writePos] = copies[leftPos]
    leftPos += 1
    writePos += 1
  while rightPos < rightEnd:
    buffer[writePos] = copies[rightPos]
    rightPos += 1
    writePos += 1

proc sortCopies(copies: var seq[EnvelopeCopy]) =
  if copies.len < 2: return
  var buffer = newSeq[EnvelopeCopy](copies.len)
  var blockSize = 1
  while blockSize < copies.len:
    var leftStart = 0
    while leftStart + blockSize < copies.len:
      let middlePos = leftStart + blockSize
      let rightEnd = min(leftStart + 2 * blockSize, copies.len)
      mergeCopies(copies, buffer, leftStart, middlePos, rightEnd)
      leftStart = leftStart + 2 * blockSize
    while leftStart < copies.len:
      buffer[leftStart] = copies[leftStart]
      leftStart += 1
    swap copies, buffer
    blockSize = blockSize * 2

proc formatMillis(value: int64): string =
  var signText = ""
  var absoluteValue = value
  if value < 0:
    signText = "-"
    absoluteValue = -value
  var digits = $absoluteValue
  while digits.len < 4: digits = "0" & digits
  let wholeDigits = digits[0 .. digits.len - 4]
  let fractionDigits = digits[digits.len - 3 .. digits.len - 1]
  return signText & wholeDigits & "." & fractionDigits

proc solveCase(speedUnits: int64, bonfireCount: int, scanPos: var int, inputData: string): string =
  var events = newSeq[BonfireEvent](bonfireCount)
  for eventIndex in 0..<bonfireCount:
    let timeUnits = nextScaled(inputData, scanPos)
    var positionUnits = nextScaled(inputData, scanPos)
    positionUnits = positionUnits * 100
    if positionUnits < 0: positionUnits = positionUnits + periodUnits
    events[eventIndex].positionUnits = positionUnits
    events[eventIndex].weightedStart = speedUnits * timeUnits
  sortEvents(events)

  var uniqueEvents = newSeq[BonfireEvent](0)
  for event in events:
    if uniqueEvents.len > 0 and uniqueEvents[uniqueEvents.len - 1].positionUnits == event.positionUnits:
      if event.weightedStart < uniqueEvents[uniqueEvents.len - 1].weightedStart:
        uniqueEvents[uniqueEvents.len - 1].weightedStart = event.weightedStart
    else:
      uniqueEvents.add event

  var copies = newSeq[EnvelopeCopy](uniqueEvents.len * 3)
  var copyIndex = 0
  for event in uniqueEvents:
    for shiftIndex in -1..1:
      copies[copyIndex].centerUnits = event.positionUnits + int64(shiftIndex) * periodUnits
      copies[copyIndex].weightedStart = event.weightedStart
      copyIndex += 1
  sortCopies(copies)

  let copyCount = copies.len
  var prefixMin = newSeq[int64](copyCount)
  var suffixMin = newSeq[int64](copyCount)
  var runningMin = int64(0)
  for index in 0..<copyCount:
    let candidate = copies[index].weightedStart - copies[index].centerUnits
    if index == 0 or candidate < runningMin: runningMin = candidate
    prefixMin[index] = runningMin
  runningMin = 0
  var reverseIndex = copyCount - 1
  while reverseIndex >= 0:
    let candidate = copies[reverseIndex].weightedStart + copies[reverseIndex].centerUnits
    if reverseIndex == copyCount - 1 or candidate < runningMin: runningMin = candidate
    suffixMin[reverseIndex] = runningMin
    reverseIndex -= 1

  var bestGrowth = int64(-1)
  var bestPositionTwice = int64(0)

  proc consider(candidateGrowth: int64, candidatePositionTwice: int64) =
    if candidateGrowth > bestGrowth or (candidateGrowth == bestGrowth and candidatePositionTwice < bestPositionTwice):
      bestGrowth = candidateGrowth
      bestPositionTwice = candidatePositionTwice

  for index in 0..<copyCount:
    let centerUnits = copies[index].centerUnits
    if centerUnits >= 0 and centerUnits < periodUnits:
      let leftLine = centerUnits + prefixMin[index]
      let rightLine = -centerUnits + suffixMin[index]
      consider(2 * min(leftLine, rightLine), 2 * centerUnits)

  for index in 0..<copyCount - 1:
    let crossingTwice = suffixMin[index + 1] - prefixMin[index]
    if crossingTwice < 0 or crossingTwice >= 2 * periodUnits: continue
    if crossingTwice < 2 * copies[index].centerUnits: continue
    if crossingTwice > 2 * copies[index + 1].centerUnits: continue
    consider(prefixMin[index] + suffixMin[index + 1], crossingTwice)

  var lastCopy = 0
  while lastCopy + 1 < copyCount and copies[lastCopy + 1].centerUnits <= 0: lastCopy += 1
  var firstCopy = copyCount - 1
  while firstCopy > 0 and copies[firstCopy - 1].centerUnits >= 0: firstCopy -= 1
  consider(2 * min(prefixMin[lastCopy], suffixMin[firstCopy]), 0)

  let timeMillis = (10 * bestGrowth + speedUnits) div (2 * speedUnits)
  var coordinateMillis = (bestPositionTwice + 10) div 20
  if coordinateMillis > 180000: coordinateMillis = coordinateMillis - 360000
  return formatMillis(timeMillis) & " " & formatMillis(coordinateMillis)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
var scanPos = 0
var outputBuffer = ""
while true:
  let speedUnits = nextScaled(inputData, scanPos)
  if speedUnits == sentinelSpeed: break
  let bonfireCount = nextInt(inputData, scanPos)
  appendOutput(outputBuffer, solveCase(speedUnits, bonfireCount, scanPos, inputData))
  outputBuffer.add '\n'
stdout.write outputBuffer
