{.push checks: off.}
{.passC: "-O3".}

const sequenceLength = 5000000
const maximumFirstBits = 12
const maximumFirstBuckets = 1 shl maximumFirstBits
const maximumSecondBuckets = 1 shl (32 - maximumFirstBits)

var generatedValues: array[sequenceLength, uint32]
var firstCounts: array[maximumFirstBuckets, int32]
var secondCounts: array[maximumSecondBuckets, int32]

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

let firstSeed = uint32(nextInt(inputData, scanPos))
let secondSeed = uint32(nextInt(inputData, scanPos))
let modulus = uint32(nextInt(inputData, scanPos))
let targetRank = nextInt(inputData, scanPos)

var valueBits = 0
var probe = modulus - 1
while probe > 0'u32:
  valueBits += 1
  probe = probe shr 1

var firstBits = maximumFirstBits
if firstBits > valueBits:
  firstBits = valueBits
let shift = valueBits - firstBits
let firstBucketCount = 1 shl firstBits
let secondBucketCount = 1 shl shift

var stateFirst = firstSeed
var stateSecond = secondSeed
for valueIndex in 0 .. sequenceLength - 1:
  stateFirst = 31014'u32 * (stateFirst and 65535'u32) + (stateFirst shr 16)
  stateSecond = 17508'u32 * (stateSecond and 65535'u32) + (stateSecond shr 16)
  let generatedValue = ((stateFirst shl 16) + stateSecond) mod modulus
  generatedValues[valueIndex] = generatedValue
  firstCounts[int(generatedValue shr shift)] += 1

var selectedFirst = 0
var seenBefore = 0
for bucket in 0 .. firstBucketCount - 1:
  let nextSeen = seenBefore + int(firstCounts[bucket])
  if nextSeen >= targetRank:
    selectedFirst = bucket
    break
  seenBefore = nextSeen
let targetWithin = targetRank - seenBefore

var answer = uint32(selectedFirst)
if shift > 0:
  let lowMask = uint32(secondBucketCount - 1)
  for valueIndex in 0 .. sequenceLength - 1:
    let generatedValue = generatedValues[valueIndex]
    if int(generatedValue shr shift) == selectedFirst:
      secondCounts[int(generatedValue and lowMask)] += 1
  var selectedSecond = 0
  var lowSeen = 0
  for bucket in 0 .. secondBucketCount - 1:
    let nextSeen = lowSeen + int(secondCounts[bucket])
    if nextSeen >= targetWithin:
      selectedSecond = bucket
      break
    lowSeen = nextSeen
  answer = (uint32(selectedFirst) shl shift) or uint32(selectedSecond)

var outputBuffer = ""
outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
