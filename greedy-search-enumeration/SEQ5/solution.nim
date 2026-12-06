{.push checks: off.}
{.passC: "-O3".}
const inputBlockBytes = 1 shl 24
const hashMultiplier = 0x9E3779B97F4A7C15'u64

var inputData = newString(inputBlockBytes)
var inputLength = 0
while true:
  if inputLength == inputData.len:
    inputData.setLen(inputData.len * 2)
  let readCount = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount
inputData.setLen(inputLength)

var scanPos = 0

proc nextInt64(data: string, pos: var int): int64 =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var sign: int64 = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(ord(data[pos]) - 48)
    pos += 1
  return value * sign

let seriesLength = int(nextInt64(inputData, scanPos))
let lowerDistinct = int(nextInt64(inputData, scanPos))
let upperDistinct = int(nextInt64(inputData, scanPos))
var seriesValues = newSeq[int64](seriesLength)
for valueIndex in 0 .. seriesLength - 1:
  seriesValues[valueIndex] = nextInt64(inputData, scanPos)

var hashTableBits = 2
while (1 shl hashTableBits) < seriesLength * 2:
  hashTableBits += 1
let hashTableSize = 1 shl hashTableBits
let hashTableMask = hashTableSize - 1
let hashShift = 64 - hashTableBits

var tableKeys = newSeq[int64](hashTableSize)
var tableCounts = newSeq[int32](hashTableSize)
var tableStamps = newSeq[int32](hashTableSize)
var currentStamp: int32 = 0

proc countAtMost(values: seq[int64], limit: int): int64 =
  if limit <= 0 or values.len == 0:
    return 0
  if limit >= values.len:
    return int64(values.len) * int64(values.len + 1) div 2
  currentStamp += 1
  var leftIndex = 0
  var distinctCount = 0
  var total: int64 = 0
  for rightIndex in 0 ..< values.len:
    let value = values[rightIndex]
    var slot = int((cast[uint64](value) * hashMultiplier) shr hashShift)
    while true:
      if tableStamps[slot] != currentStamp:
        tableStamps[slot] = currentStamp
        tableKeys[slot] = value
        tableCounts[slot] = 1
        distinctCount += 1
        break
      if tableKeys[slot] == value:
        if tableCounts[slot] == 0:
          distinctCount += 1
        tableCounts[slot] += 1
        break
      slot = (slot + 1) and hashTableMask
    while distinctCount > limit:
      let oldValue = values[leftIndex]
      var oldSlot = int((cast[uint64](oldValue) * hashMultiplier) shr hashShift)
      while tableKeys[oldSlot] != oldValue:
        oldSlot = (oldSlot + 1) and hashTableMask
      tableCounts[oldSlot] -= 1
      if tableCounts[oldSlot] == 0:
        distinctCount -= 1
      leftIndex += 1
    total += int64(rightIndex - leftIndex + 1)
  return total

var answer: int64 = 0
if lowerDistinct <= upperDistinct:
  answer = countAtMost(seriesValues, upperDistinct) - countAtMost(seriesValues, lowerDistinct - 1)
stdout.write($answer)
stdout.write('\n')
