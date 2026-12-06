{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const firstMatch = 192'i64
const stepStride = 250'i64
const flushBlockBytes = 1 shl 17

proc nextInt64(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos = scanPos + 1
  return value

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = int(nextInt64(inputData, scanPos))
var outputBuffer = ""
for _ in 1 .. caseCount:
  let rankIndex = nextInt64(inputData, scanPos)
  let answer = firstMatch + (rankIndex - 1'i64) * stepStride
  outputBuffer.add $answer
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
