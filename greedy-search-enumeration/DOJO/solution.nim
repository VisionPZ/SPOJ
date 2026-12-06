{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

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

proc nextParity(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var lastDigit = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    lastDigit = int(data[pos]) - 48
    pos += 1
  return lastDigit and 1

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let rowParity = nextParity(inputData, scanPos)
  let columnParity = nextParity(inputData, scanPos)
  let pitRowParity = nextParity(inputData, scanPos)
  let pitColumnParity = nextParity(inputData, scanPos)
  if rowParity == 1 and columnParity == 1 and (pitRowParity + pitColumnParity) mod 2 == 0:
    appendOutput("Possible.\n")
  else:
    appendOutput("Impossible.\n")

stdout.write outputBuffer
outputBuffer.setLen 0
