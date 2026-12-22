{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const oddRemainder = 1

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..<caseCount:
  let elementCount = nextInt(inputData, scanPos)
  let firstValue = nextInt(inputData, scanPos)
  var totalSum = firstValue
  var minimumValue = firstValue
  for elementIndex in 1..<elementCount:
    let value = nextInt(inputData, scanPos)
    totalSum += value
    if value < minimumValue:
      minimumValue = value
  let doubledAnswer = totalSum + minimumValue
  var answerLine = $(doubledAnswer div 2)
  if (doubledAnswer mod 2) == oddRemainder:
    answerLine.add ".5"
  else:
    answerLine.add ".0"
  answerLine.add '\n'
  appendOutput(answerLine)

stdout.write outputBuffer
outputBuffer.setLen 0
