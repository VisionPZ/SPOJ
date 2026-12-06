{.push checks: off.}
{.passC: "-O3".}

const readBlockBytes = 1 shl 20
const flushBlockBytes = 1 shl 18

proc nextInt(data: string, pos: var int): int {.inline.} =
  var scan = pos
  while data[scan] <= ' ':
    inc scan
  var value = 0
  while data[scan] >= '0' and data[scan] <= '9':
    value = value * 10 + int(data[scan]) - 48
    inc scan
  pos = scan
  result = value

var inputData = newString(readBlockBytes)
var inputLength = 0
while true:
  if inputData.len - inputLength < readBlockBytes:
    var grownLength = inputData.len * 2
    if grownLength - inputLength < readBlockBytes:
      grownLength = inputLength + readBlockBytes
    inputData.setLen(grownLength)
  let grabbed = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if grabbed <= 0:
    break
  inputLength += grabbed
inputData.setLen(inputLength)
inputData.add '\n'

var scanPos = 0
let strandLength = nextInt(inputData, scanPos)
while inputData[scanPos] <= ' ':
  inc scanPos
let firstStrandStart = scanPos
scanPos += strandLength
while inputData[scanPos] <= ' ':
  inc scanPos
let secondStrandStart = scanPos
scanPos += strandLength
let queryCount = nextInt(inputData, scanPos)

let rowWidth = strandLength + 1
var similarityTable = newSeq[uint16](rowWidth * rowWidth)
var firstIndex = strandLength - 1
while firstIndex >= 0:
  let rowBase = firstIndex * rowWidth
  let nextRowBase = rowBase + rowWidth
  let firstNucleotide = inputData[firstStrandStart + firstIndex]
  var secondIndex = strandLength - 1
  while secondIndex >= 0:
    var matchValue = 0'u16
    if firstNucleotide == inputData[secondStrandStart + secondIndex]:
      matchValue = 1
    similarityTable[rowBase + secondIndex] =
      matchValue + similarityTable[nextRowBase + secondIndex + 1]
    dec secondIndex
  dec firstIndex

var answerText = newSeq[string](strandLength + 1)
for value in 0 .. strandLength:
  answerText[value] = $(value) & "\n"

var outputBuffer = ""
for queryIndex in 0 .. queryCount - 1:
  let firstStart = nextInt(inputData, scanPos) - 1
  let secondStart = nextInt(inputData, scanPos) - 1
  let regionLength = nextInt(inputData, scanPos)
  let fullScore = int(similarityTable[firstStart * rowWidth + secondStart])
  let tailScore = int(similarityTable[(firstStart + regionLength) * rowWidth + secondStart + regionLength])
  outputBuffer.add answerText[fullScore - tailScore]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
