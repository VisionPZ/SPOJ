{.push checks: off.}
{.passC: "-O3".}

const absentWeight = int32(-(1 shl 28))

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

let friendCount = nextInt(inputData, scanPos)
var friendship = newSeq[int32](friendCount * friendCount)
for rowIndex in 0 .. friendCount - 1:
  let rowOffset = rowIndex * friendCount
  for columnIndex in 0 .. friendCount - 1:
    friendship[rowOffset + columnIndex] = int32(nextInt(inputData, scanPos))

var groupWeight = newSeq[int32](friendCount)
var activeCount = friendCount
var bestCutValue = high(int32)

while activeCount > 1:
  for slotIndex in 0 .. activeCount - 1:
    groupWeight[slotIndex] = 0
  var lastSlot = -1
  var previousSlot = -1
  var phaseCutValue: int32 = 0
  var chosenSlot = 0
  var chosenWeight: int32 = 0
  for phaseStep in 0 .. activeCount - 1:
    groupWeight[chosenSlot] = absentWeight
    previousSlot = lastSlot
    lastSlot = chosenSlot
    phaseCutValue = chosenWeight
    let rowOffset = chosenSlot * friendCount
    var nextSlot = 0
    var nextWeight = absentWeight
    for slotIndex in 0 .. activeCount - 1:
      let updatedWeight = groupWeight[slotIndex] + friendship[rowOffset + slotIndex]
      groupWeight[slotIndex] = updatedWeight
      if updatedWeight > nextWeight:
        nextWeight = updatedWeight
        nextSlot = slotIndex
    chosenSlot = nextSlot
    chosenWeight = nextWeight
  if phaseCutValue < bestCutValue:
    bestCutValue = phaseCutValue
  let previousOffset = previousSlot * friendCount
  let lastOffset = lastSlot * friendCount
  for slotIndex in 0 .. activeCount - 1:
    friendship[previousOffset + slotIndex] += friendship[lastOffset + slotIndex]
  for slotIndex in 0 .. activeCount - 1:
    friendship[slotIndex * friendCount + previousSlot] += friendship[slotIndex * friendCount + lastSlot]
  let movedFrom = activeCount - 1
  if lastSlot != movedFrom:
    let movedRow = movedFrom * friendCount
    let removedRow = lastSlot * friendCount
    for slotIndex in 0 .. activeCount - 1:
      friendship[removedRow + slotIndex] = friendship[movedRow + slotIndex]
    for slotIndex in 0 .. activeCount - 1:
      friendship[slotIndex * friendCount + lastSlot] = friendship[slotIndex * friendCount + movedFrom]
  activeCount -= 1

var outputBuffer = ""
outputBuffer.add $(2'i64 * int64(bestCutValue))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
