{.push checks: off.}
{.passC: "-O3".}

import sequtils

const firstDigitValue = 48
const maxQueryValue = 500000
const flushBlockBytes = 1 shl 17

proc buildDivisorSums(): seq[int] =
  var sums = repeat(0, maxQueryValue + 1)
  for divisor in 1 .. maxQueryValue div 2:
    var multiple = divisor + divisor
    while multiple <= maxQueryValue:
      sums[multiple] = sums[multiple] + divisor
      multiple = multiple + divisor
  return sums

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

let properSums = buildDivisorSums()
var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for _ in 1 .. caseCount:
  let queryVal = nextInt(inputData, scanPos)
  outputBuffer.add $properSums[queryVal]
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
