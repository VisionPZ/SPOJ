{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const answerMod = 1000000007
const halfMod = 500000004
const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc reduceMod(value: int64): int64 =
  var remainder = value mod int64(answerMod)
  if remainder < 0:
    remainder += int64(answerMod)
  return remainder

type LeftEvent = object
  valueRank: int32
  deltaSlope: int32
  nextEvent: int32
  deltaConstant: int64

type RightEvent = object
  valueRank: int32
  groupCount: int32
  sign: int32
  nextEvent: int32

type Polynomial = object
  slope: int64
  linear: int64
  constant: int64

proc addLeftEvent(eventList: ptr UncheckedArray[LeftEvent], headList: var seq[int],
                  eventCount: var int, eventTime: int, valueRank: int,
                  deltaSlope: int, deltaConstant: int) =
  if eventTime > headList.len - 4:
    return
  var newEvent: LeftEvent
  newEvent.valueRank = int32(valueRank)
  newEvent.deltaSlope = int32(deltaSlope)
  newEvent.deltaConstant = int64(deltaConstant)
  newEvent.nextEvent = int32(headList[eventTime])
  eventList[eventCount] = newEvent
  headList[eventTime] = eventCount
  eventCount += 1

proc addRightEvent(eventList: ptr UncheckedArray[RightEvent], headList: var seq[int],
                   eventCount: var int, eventTime: int, valueRank: int,
                   groupCount: int, sign: int) =
  var newEvent: RightEvent
  newEvent.valueRank = int32(valueRank)
  newEvent.groupCount = int32(groupCount)
  newEvent.sign = int32(sign)
  newEvent.nextEvent = int32(headList[eventTime])
  eventList[eventCount] = newEvent
  headList[eventTime] = eventCount
  eventCount += 1

proc sortByDigit(values, source: seq[int], target: var seq[int],
                 bucket: var seq[int], shift: int, itemCount: int) =
  for index in 0 .. radixSize:
    bucket[index] = 0
  for position in 0 .. itemCount - 1:
    let digit = (values[source[position]] shr shift) and radixMask
    bucket[digit + 1] += 1
  for index in 1 .. radixSize:
    bucket[index] += bucket[index - 1]
  for position in 0 .. itemCount - 1:
    let item = source[position]
    let digit = (values[item] shr shift) and radixMask
    target[bucket[digit]] = item
    bucket[digit] += 1

let elementCount = nextInt(inputData, scanPos)
var values = newSeq[int](elementCount)
for elementIndex in 0 .. elementCount - 1:
  values[elementIndex] = nextInt(inputData, scanPos)

var order = newSeq[int](elementCount)
var scratchOrder = newSeq[int](elementCount)
var bucket = newSeq[int](radixSize + 2)
for position in 0 .. elementCount - 1:
  order[position] = position
sortByDigit(values, order, scratchOrder, bucket, 0, elementCount)
sortByDigit(values, scratchOrder, order, bucket, radixBits, elementCount)

var ranks = newSeq[int](elementCount)
var uniqueCount = 0
var previousValue = -1
for position in 0 .. elementCount - 1:
  let item = order[position]
  let currentValue = values[item]
  if currentValue != previousValue:
    uniqueCount += 1
    previousValue = currentValue
  ranks[item] = uniqueCount

var leftHead = newSeq[int](elementCount + 4)
var rightHead = newSeq[int](elementCount + 4)
for index in 0 .. elementCount + 3:
  leftHead[index] = -1
  rightHead[index] = -1
var leftEvents = newSeq[LeftEvent](2 * elementCount + 2)
var rightEvents = newSeq[RightEvent](2 * elementCount + 2)
var leftEventCount = 0
var rightEventCount = 0
let leftEventBase = cast[ptr UncheckedArray[LeftEvent]](addr leftEvents[0])
let rightEventBase = cast[ptr UncheckedArray[RightEvent]](addr rightEvents[0])

var stackValues = newSeq[int](elementCount)
var stackCounts = newSeq[int](elementCount)
var stackStarts = newSeq[int](elementCount)
var stackTop = 0
for boundary in 0 .. elementCount - 1:
  let currentRank = ranks[boundary]
  var groupCount = 1
  while stackTop > 0 and stackValues[stackTop - 1] > currentRank:
    stackTop -= 1
    let oldRank = stackValues[stackTop]
    let oldCount = stackCounts[stackTop]
    let firstBoundary = stackStarts[stackTop]
    let lastBoundary = boundary - 1
    addLeftEvent(leftEventBase, leftHead, leftEventCount, firstBoundary + 2,
                 oldRank, oldCount, -oldCount * (firstBoundary + 1))
    addLeftEvent(leftEventBase, leftHead, leftEventCount, lastBoundary + 2,
                 oldRank, -oldCount, oldCount * (lastBoundary + 2))
    groupCount += oldCount
  stackValues[stackTop] = currentRank
  stackCounts[stackTop] = groupCount
  stackStarts[stackTop] = boundary
  stackTop += 1
while stackTop > 0:
  stackTop -= 1
  let lastBoundary = elementCount - 1
  let firstBoundary = stackStarts[stackTop]
  addLeftEvent(leftEventBase, leftHead, leftEventCount, firstBoundary + 2,
               stackValues[stackTop], stackCounts[stackTop],
               -stackCounts[stackTop] * (firstBoundary + 1))
  addLeftEvent(leftEventBase, leftHead, leftEventCount, lastBoundary + 2,
               stackValues[stackTop], -stackCounts[stackTop],
               stackCounts[stackTop] * (lastBoundary + 2))

var rightValues = newSeq[int](elementCount)
var rightCounts = newSeq[int](elementCount)
var rightStarts = newSeq[int](elementCount)
var rightTop = 0
for position in countdown(elementCount - 1, 0):
  let currentRank = ranks[position]
  var groupCount = 1
  while rightTop > 0 and rightValues[rightTop - 1] > currentRank:
    rightTop -= 1
    let oldRank = rightValues[rightTop]
    let oldCount = rightCounts[rightTop]
    let creationIndex = rightStarts[rightTop]
    let firstStart = position + 2
    let lastStart = creationIndex + 1
    if firstStart - 1 >= 1:
      addRightEvent(rightEventBase, rightHead, rightEventCount, firstStart - 1,
                    oldRank, oldCount, -1)
    addRightEvent(rightEventBase, rightHead, rightEventCount, lastStart,
                  oldRank, oldCount, 1)
    groupCount += oldCount
  rightValues[rightTop] = currentRank
  rightCounts[rightTop] = groupCount
  rightStarts[rightTop] = position
  rightTop += 1
while rightTop > 0:
  rightTop -= 1
  addRightEvent(rightEventBase, rightHead, rightEventCount,
                rightStarts[rightTop] + 1, rightValues[rightTop],
                rightCounts[rightTop], 1)

let treeSize = uniqueCount + 3
var coefficientTree = newSeq[Polynomial](treeSize + 2)
let treeBase = cast[ptr UncheckedArray[Polynomial]](addr coefficientTree[0])
let treeLength = coefficientTree.len

proc addCoefficients(valueRank: int, slopeDelta: int64, linearDelta: int64,
                     constantDelta: int64) =
  var cursor = valueRank
  while cursor < treeLength:
    treeBase[cursor].slope += slopeDelta
    treeBase[cursor].linear += linearDelta
    treeBase[cursor].constant += constantDelta
    cursor += cursor and -cursor

proc updatePolynomial(valueRank: int, deltaSlope: int, deltaConstant: int,
                      eventTime: int) =
  var slopeDelta = int64(deltaSlope)
  if slopeDelta < 0:
    slopeDelta += int64(answerMod)
  var linearDelta = int64(deltaSlope) + 2 * int64(deltaConstant)
  linearDelta = linearDelta mod int64(answerMod)
  if linearDelta < 0:
    linearDelta += int64(answerMod)
  var constantDelta = -int64(deltaSlope) * int64(eventTime) *
                      int64(eventTime - 1) +
                      2 * int64(deltaConstant) * int64(1 - eventTime)
  constantDelta = constantDelta mod int64(answerMod)
  if constantDelta < 0:
    constantDelta += int64(answerMod)
  addCoefficients(valueRank, slopeDelta, linearDelta, constantDelta)

var goodness: int64 = 0
for boundary in 1 .. elementCount:
  var leftCursor = leftHead[boundary]
  while leftCursor != -1:
    let currentEvent = leftEventBase[leftCursor]
    updatePolynomial(int(currentEvent.valueRank), int(currentEvent.deltaSlope),
                     int(currentEvent.deltaConstant), boundary)
    leftCursor = int(currentEvent.nextEvent)
  var rightCursor = rightHead[boundary]
  let timeSquared = (int64(boundary) * int64(boundary)) mod int64(answerMod)
  while rightCursor != -1:
    let currentEvent = rightEventBase[rightCursor]
    var cursor = int(currentEvent.valueRank)
    var slope: int64 = 0
    var linear: int64 = 0
    var constant: int64 = 0
    while cursor > 0:
      slope += treeBase[cursor].slope
      linear += treeBase[cursor].linear
      constant += treeBase[cursor].constant
      cursor -= cursor and -cursor
    slope = slope mod int64(answerMod)
    linear = linear mod int64(answerMod)
    constant = constant mod int64(answerMod)
    let prefixTotal = (slope * timeSquared + linear * int64(boundary) +
                       constant) mod int64(answerMod)
    let weight = reduceMod(int64(currentEvent.groupCount) *
                           int64(currentEvent.sign) * int64(halfMod))
    goodness = (goodness + weight * prefixTotal) mod int64(answerMod)
    rightCursor = int(currentEvent.nextEvent)

appendOutput($goodness)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
