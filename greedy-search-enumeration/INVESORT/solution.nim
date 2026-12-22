{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const albumCount = 10
const stateCount = 3628800

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos

var factorial: array[albumCount, int]
factorial[0] = 1
for index in 1..<albumCount:
  factorial[index] = factorial[index - 1] * index

proc rankOf(permutation: array[albumCount, int]): int =
  result = 0
  for leftIndex in 0..<albumCount:
    var smaller = 0
    for rightIndex in leftIndex + 1..<albumCount:
      if permutation[rightIndex] < permutation[leftIndex]:
        inc smaller
    result += smaller * factorial[albumCount - 1 - leftIndex]

proc decodeRank(rank: int, permutation: var array[albumCount, int]) =
  var available: array[albumCount, int]
  for index in 0..<albumCount:
    available[index] = index
  var remaining = rank
  var availableCount = albumCount
  for index in 0..<albumCount:
    let placeValue = factorial[albumCount - 1 - index]
    let chosen = remaining div placeValue
    remaining -= chosen * placeValue
    permutation[index] = available[chosen]
    for shift in chosen..<availableCount - 1:
      available[shift] = available[shift + 1]
    dec availableCount

var distanceTable = newSeq[uint8](stateCount)
for index in 0..<stateCount:
  distanceTable[index] = 255
var visitQueue = newSeq[int32](stateCount)
var headIndex = 0
var tailIndex = 0
distanceTable[0] = 0
visitQueue[tailIndex] = 0
inc tailIndex

var popcountTable: array[1024, uint8]
for mask in 0..1023:
  var bits = mask
  var total = 0
  while bits > 0:
    total += bits and 1
    bits = bits shr 1
  popcountTable[mask] = uint8(total)

var weight: array[albumCount, int]
for index in 0..<albumCount:
  weight[index] = factorial[albumCount - 1 - index]

var currentPermutation: array[albumCount, int]
var lehmerDigits: array[albumCount, int]

while headIndex < tailIndex:
  let currentRank = int(visitQueue[headIndex])
  inc headIndex
  let currentDistance = distanceTable[currentRank]
  decodeRank(currentRank, currentPermutation)
  for leftIndex in 0..<albumCount:
    var smaller = 0
    for rightIndex in leftIndex + 1..<albumCount:
      if currentPermutation[rightIndex] < currentPermutation[leftIndex]:
        inc smaller
    lehmerDigits[leftIndex] = smaller
  for rightIndex in 1..<albumCount:
    var rightMask = 0
    for slot in rightIndex + 1..<albumCount:
      rightMask = rightMask or (1 shl currentPermutation[slot])
    for leftIndex in 0..<rightIndex:
      var runningMask = 0
      var delta = 0
      for slot in countdown(rightIndex, leftIndex):
        let element = currentPermutation[leftIndex + rightIndex - slot]
        let smallerCount = int(popcountTable[(rightMask or runningMask) and ((1 shl element) - 1)])
        delta += (smallerCount - lehmerDigits[slot]) * weight[slot]
        runningMask = runningMask or (1 shl element)
      let nextRank = currentRank + delta
      if distanceTable[nextRank] == 255:
        distanceTable[nextRank] = currentDistance + 1
        visitQueue[tailIndex] = int32(nextRank)
        inc tailIndex

var outputBuffer = ""
while true:
  let currentOrder = nextToken()
  if currentOrder.len == 0 or currentOrder == "*":
    break
  let desiredOrder = nextToken()
  var albumPosition: array[albumCount, int]
  for index in 0..<albumCount:
    albumPosition[int(desiredOrder[index]) - 97] = index
  var permutation: array[albumCount, int]
  for index in 0..<albumCount:
    permutation[index] = albumPosition[int(currentOrder[index]) - 97]
  outputBuffer.add $distanceTable[rankOf(permutation)]
  outputBuffer.add '\n'

stdout.write outputBuffer
