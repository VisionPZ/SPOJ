{.push checks: off.}
{.passC: "-O3".}

import algorithm

const flushBlockBytes = 1 shl 17
const hilbertBits = 17

type QueryRecord = object
  leftEnd: int
  rightEnd: int
  timeIndex: int
  answerIndex: int
  orderKey: int64

proc hilbertDistance(first, second, third: int): int64 =
  var a = first
  var b = second
  var c = third
  var q = 1 shl (hilbertBits - 1)
  while q > 1:
    let mask = q - 1
    if (a and q) != 0:
      a = a xor mask
    if (b and q) != 0:
      a = a xor mask
    else:
      var swap = (a xor b) and mask
      a = a xor swap
      b = b xor swap
    if (c and q) != 0:
      a = a xor mask
    else:
      var swapOther = (a xor c) and mask
      a = a xor swapOther
      c = c xor swapOther
    q = q shr 1
  b = b xor a
  c = c xor b
  var flip = 0
  q = 1 shl (hilbertBits - 1)
  while q > 1:
    if (c and q) != 0:
      flip = flip xor (q - 1)
    q = q shr 1
  a = a xor flip
  b = b xor flip
  c = c xor flip
  var key: int64 = 0
  var bit = 0
  while bit < hilbertBits:
    key = key or (int64((a shr bit) and 1) shl (3 * bit + 2))
    key = key or (int64((b shr bit) and 1) shl (3 * bit + 1))
    key = key or (int64((c shr bit) and 1) shl (3 * bit))
    bit += 1
  return key

proc compareQueryRecords(leftQuery, rightQuery: QueryRecord): int =
  if leftQuery.orderKey < rightQuery.orderKey:
    return -1
  if leftQuery.orderKey > rightQuery.orderKey:
    return 1
  return 0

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

let problemCount = nextInt(inputData, scanPos)
var currentValues = newSeq[int](problemCount + 1)
var initialValues = newSeq[int](problemCount + 1)
var maxDifficulty = 0
for position in 1 .. problemCount:
  currentValues[position] = nextInt(inputData, scanPos)
  initialValues[position] = currentValues[position]
  if currentValues[position] > maxDifficulty:
    maxDifficulty = currentValues[position]
var angerValues = newSeq[int](problemCount + 1)
for position in 1 .. problemCount:
  angerValues[position] = nextInt(inputData, scanPos)
let operationCount = nextInt(inputData, scanPos)

var queryRecords = newSeq[QueryRecord]()
var modificationPositions = newSeq[int]()
var modificationOldValues = newSeq[int]()
var modificationNewValues = newSeq[int]()
modificationPositions.add 0
modificationOldValues.add 0
modificationNewValues.add 0
var updateCount = 0
for operationIndex in 0 .. operationCount - 1:
  let operationType = nextInt(inputData, scanPos)
  let firstValue = nextInt(inputData, scanPos)
  let secondValue = nextInt(inputData, scanPos)
  if operationType == 1:
    queryRecords.add QueryRecord(leftEnd: firstValue, rightEnd: secondValue, timeIndex: updateCount,
                                 answerIndex: queryRecords.len, orderKey: 0)
  else:
    updateCount += 1
    modificationPositions.add firstValue
    modificationOldValues.add currentValues[firstValue]
    modificationNewValues.add secondValue
    currentValues[firstValue] = secondValue
    if secondValue > maxDifficulty:
      maxDifficulty = secondValue

var workValues = newSeq[int](problemCount + 1)
for position in 1 .. problemCount:
  workValues[position] = initialValues[position]

for queryIndex in 0 .. queryRecords.len - 1:
  queryRecords[queryIndex].orderKey = hilbertDistance(
    queryRecords[queryIndex].leftEnd - 1,
    queryRecords[queryIndex].rightEnd - 1,
    queryRecords[queryIndex].timeIndex)
queryRecords.sort(compareQueryRecords)

var occurrenceCounts = newSeq[int](maxDifficulty + 1)
var activeSum: int64 = 0
var activeLeft = 1
var activeRight = 0
var activeTime = 0

{.push checks: off.}
proc addPosition(position: int) {.inline.} =
  let difficulty = workValues[position]
  occurrenceCounts[difficulty] += 1
  activeSum = activeSum + int64(difficulty) * int64(angerValues[occurrenceCounts[difficulty]])

proc removePosition(position: int) {.inline.} =
  let difficulty = workValues[position]
  occurrenceCounts[difficulty] -= 1
  activeSum = activeSum - int64(difficulty) * int64(angerValues[occurrenceCounts[difficulty] + 1])

proc applyModification(timeIndex: int) {.inline.} =
  let position = modificationPositions[timeIndex]
  let replacement = modificationNewValues[timeIndex]
  if position >= activeLeft and position <= activeRight:
    removePosition(position)
    workValues[position] = replacement
    addPosition(position)
  else:
    workValues[position] = replacement

proc revertModification(timeIndex: int) {.inline.} =
  let position = modificationPositions[timeIndex]
  let previous = modificationOldValues[timeIndex]
  if position >= activeLeft and position <= activeRight:
    removePosition(position)
    workValues[position] = previous
    addPosition(position)
  else:
    workValues[position] = previous

proc runSweep() =
  var answerValues = newSeq[int64](queryRecords.len)
  for queryRecord in queryRecords:
    while activeTime < queryRecord.timeIndex:
      activeTime += 1
      applyModification(activeTime)
    while activeTime > queryRecord.timeIndex:
      revertModification(activeTime)
      activeTime -= 1
    while activeLeft > queryRecord.leftEnd:
      activeLeft -= 1
      addPosition(activeLeft)
    while activeRight < queryRecord.rightEnd:
      activeRight += 1
      addPosition(activeRight)
    while activeLeft < queryRecord.leftEnd:
      removePosition(activeLeft)
      activeLeft += 1
    while activeRight > queryRecord.rightEnd:
      removePosition(activeRight)
      activeRight -= 1
    answerValues[queryRecord.answerIndex] = activeSum
  for answerValue in answerValues:
    appendOutput($answerValue)
    appendOutput("\n")

{.pop.}

runSweep()
stdout.write outputBuffer
outputBuffer.setLen 0
