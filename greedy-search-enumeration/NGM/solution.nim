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

proc skipNonDigits(data: string, pos: var int) =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1

proc nextInt64(data: string, pos: var int): int64 =
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while true:
  skipNonDigits(inputData, scanPos)
  if scanPos >= inputData.len:
    break
  let startValue = nextInt64(inputData, scanPos)
  let lastDigit = int(startValue mod 10)
  if lastDigit == 0:
    appendOutput("2\n")
  else:
    appendOutput("1\n")
    outputBuffer.add char(firstDigitValue + lastDigit)
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
