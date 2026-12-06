{.push checks: off.}
{.passC: "-O3".}
const inputBlockBytes = 1 shl 24
const hashTableBits = 21
const hashTableSize = 1 shl hashTableBits
const hashTableMask = hashTableSize - 1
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

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

let seriesLength = nextInt(inputData, scanPos)
let lowerDistinct = nextInt(inputData, scanPos)
let upperDistinct = nextInt(inputData, scanPos)
var seriesValues = newSeq[int](seriesLength)
for valueIndex in 0 .. seriesLength - 1:
  seriesValues[valueIndex] = nextInt(inputData, scanPos)

var tableKeys = newSeq[uint32](hashTableSize)
var tableCounts = newSeq[int32](hashTableSize)

proc countAtMost(values: seq[int], limit: int): int64 =
  if limit <= 0:
    return 0
  if limit >= values.len:
    return int64(values.len) * int64(values.len + 1) div 2
  zeroMem(addr tableKeys[0], tableKeys.len * sizeof(uint32))
  var leftIndex = 0
  var distinctCount = 0
  var total: int64 = 0
  for rightIndex in 0 ..< values.len:
    let value = uint32(values[rightIndex])
    var slot = int((uint64(value) * hashMultiplier) shr (64 - hashTableBits))
    while true:
      let key = tableKeys[slot]
      if key == value:
        if tableCounts[slot] == 0:
          distinctCount += 1
        tableCounts[slot] += 1
        break
      if key == 0'u32:
        tableKeys[slot] = value
        tableCounts[slot] = 1
        distinctCount += 1
        break
      slot = (slot + 1) and hashTableMask
    while distinctCount > limit:
      let oldValue = uint32(values[leftIndex])
      var oldSlot = int((uint64(oldValue) * hashMultiplier) shr (64 - hashTableBits))
      while tableKeys[oldSlot] != oldValue:
        oldSlot = (oldSlot + 1) and hashTableMask
      tableCounts[oldSlot] -= 1
      if tableCounts[oldSlot] == 0:
        distinctCount -= 1
      leftIndex += 1
    total += int64(rightIndex - leftIndex + 1)
  return total

let answer = countAtMost(seriesValues, upperDistinct) - countAtMost(seriesValues, lowerDistinct - 1)
stdout.write($answer)
stdout.write('\n')
