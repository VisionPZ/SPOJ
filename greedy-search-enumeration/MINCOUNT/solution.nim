{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextUint64(data: string, pos: var int): uint64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: uint64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + uint64(data[pos]) - uint64(firstDigitValue)
    pos += 1
  return value

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc minCount(h: uint64): uint64 =
  let a = if h mod 2 == 0: h div 2 else: h
  let b = if h mod 2 == 0: h + 1 else: (h + 1) div 2
  let aMod3 = a mod 3
  result = (a div 3) * b + (aMod3 * b) div 3

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0..caseCount-1:
  let height = nextUint64(inputData, scanPos)
  appendOutput($minCount(height))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0