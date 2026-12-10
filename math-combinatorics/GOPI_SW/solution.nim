{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const modulusValue: int64 = 1000000007
const largestSplit = 1000000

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

var smallestPossible = newSeq[int64](largestSplit + 1)
smallestPossible[2] = 2
for splitCount in 3 .. largestSplit:
  let previous = smallestPossible[splitCount - 1]
  smallestPossible[splitCount] = (previous * (previous + 1)) mod modulusValue

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let partCount = nextInt(inputData, scanPos)
  appendOutput($smallestPossible[partCount])
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
