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

let originalNumber = nextInt(inputData, scanPos)
var remainingNumber = originalNumber
var reversedNumber = 0
while remainingNumber > 0:
  reversedNumber = reversedNumber * 10 + (remainingNumber mod 10)
  remainingNumber = remainingNumber div 10
if reversedNumber == originalNumber:
  appendOutput("YA")
else:
  appendOutput("TIDAK")
outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
