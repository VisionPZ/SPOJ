{.push checks: off.}
{.passC: "-O3".}

const radixBits = 16
const radixSize = 1 shl radixBits
const radixMask = radixSize - 1

type Soldier = object
  coordX: int
  coordY: int

var inputData = newString(1 shl 20)
var usedBytes = 0
while true:
  if usedBytes == inputData.len:
    inputData.setLen(inputData.len * 2)
  let gotBytes = stdin.readBuffer(addr inputData[usedBytes], inputData.len - usedBytes)
  if gotBytes <= 0:
    break
  usedBytes += gotBytes
inputData.setLen(usedBytes)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc radixSortByX(values: var seq[Soldier], scratch: var seq[Soldier]) =
  var bucketStart = newSeq[int](radixSize)
  for shift in [0, radixBits]:
    for bucket in 0 .. radixSize - 1:
      bucketStart[bucket] = 0
    for soldier in values:
      bucketStart[(soldier.coordX shr shift) and radixMask] += 1
    var nextIndex = 0
    for bucket in 0 .. radixSize - 1:
      let bucketCount = bucketStart[bucket]
      bucketStart[bucket] = nextIndex
      nextIndex += bucketCount
    for soldier in values:
      let bucket = (soldier.coordX shr shift) and radixMask
      scratch[bucketStart[bucket]] = soldier
      bucketStart[bucket] += 1
    swap(values, scratch)

let soldierCount = nextInt(inputData, scanPos)
var soldiers = newSeq[Soldier](soldierCount)
for soldierIndex in 0 .. soldierCount - 1:
  soldiers[soldierIndex].coordX = nextInt(inputData, scanPos)
  soldiers[soldierIndex].coordY = nextInt(inputData, scanPos)

var needsSorting = false
for soldierIndex in 1 .. soldierCount - 1:
  if soldiers[soldierIndex].coordX < soldiers[soldierIndex - 1].coordX:
    needsSorting = true
    break
if needsSorting:
  var scratch = newSeq[Soldier](soldierCount)
  radixSortByX(soldiers, scratch)

var frontlineCount = 0
var bestRightHeight = -1
var scanIndex = soldierCount - 1
while scanIndex >= 0:
  let groupX = soldiers[scanIndex].coordX
  var groupHeight = -1
  while scanIndex >= 0 and soldiers[scanIndex].coordX == groupX:
    if soldiers[scanIndex].coordY > groupHeight:
      groupHeight = soldiers[scanIndex].coordY
    scanIndex -= 1
  if groupHeight > bestRightHeight:
    frontlineCount += 1
    bestRightHeight = groupHeight

var outputBuffer = ""
outputBuffer.add $frontlineCount
outputBuffer.add '\n'
stdout.write outputBuffer
