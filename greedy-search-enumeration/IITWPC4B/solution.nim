{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const roundingOffset = 24
const scaleFactor = 48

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
for caseIndex in 0 .. caseCount - 1:
  let perimeter = int64(nextInt(inputData, scanPos))
  var squaredValue: int64
  if (perimeter mod 2) == 0:
    squaredValue = perimeter * perimeter
  else:
    let shiftedPerimeter = perimeter + 3
    squaredValue = shiftedPerimeter * shiftedPerimeter
  let triangleCount = (squaredValue + int64(roundingOffset)) div int64(scaleFactor)
  appendOutput($triangleCount)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
