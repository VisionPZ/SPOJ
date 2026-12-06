{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const maxStudentCount = 20
const largestMask = 1 shl maxStudentCount
const firstDigitValue = 48

var popCountOf: seq[int]
var waysByMask: seq[int64]
var likedMasks: seq[int]

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value

proc appendOutput(text: string, outputBuffer: var string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

popCountOf.setLen(largestMask)
waysByMask.setLen(largestMask)
likedMasks.setLen(maxStudentCount)
popCountOf[0] = 0
for maskValue in 1 ..< largestMask:
  popCountOf[maskValue] = popCountOf[maskValue shr 1] + (maskValue and 1)

var outputBuffer = ""
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let studentCount = nextInt(inputData, scanPos)
  let fullMask = (1 shl studentCount) - 1
  for studentIndex in 0 ..< studentCount:
    var likedMask = 0
    for topicIndex in 0 ..< studentCount:
      let likesTopic = nextInt(inputData, scanPos)
      if likesTopic == 1:
        likedMask = likedMask or (1 shl topicIndex)
    likedMasks[studentIndex] = likedMask
  for maskValue in 0 .. fullMask:
    waysByMask[maskValue] = 0'i64
  waysByMask[0] = 1'i64
  for maskValue in 0 .. fullMask:
    let ways = waysByMask[maskValue]
    if ways == 0'i64:
      continue
    let studentIndex = popCountOf[maskValue]
    if studentIndex >= studentCount:
      continue
    var availableTopics = likedMasks[studentIndex] and (fullMask xor maskValue)
    while availableTopics != 0:
      let lowestTopic = availableTopics and -availableTopics
      availableTopics = availableTopics xor lowestTopic
      waysByMask[maskValue or lowestTopic] += ways
  appendOutput($(waysByMask[fullMask]), outputBuffer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
