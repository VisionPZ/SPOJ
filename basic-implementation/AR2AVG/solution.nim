{.push checks: off.}
{.passC: "-O3".}

import strutils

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

let rowCount = nextInt(inputData, scanPos)
let columnCount = nextInt(inputData, scanPos)
let elementCount = rowCount * columnCount
var totalSum: int64 = 0
for elementIndex in 0 .. elementCount - 1:
  totalSum = totalSum + int64(nextInt(inputData, scanPos))
let divisor = float64(elementCount)
let averageValue = float64(totalSum) / divisor
appendOutput(formatFloat(averageValue, ffDecimal, 6))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
