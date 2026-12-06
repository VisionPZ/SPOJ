{.push checks: off.}
{.passC: "-O3".}

import algorithm

const firstDigitValue = 48
const flushBlockBytes = 1 shl 17

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var heights: seq[int]
var outputBuffer = ""

for _ in 1 .. caseCount:
  let kidCount = nextInt(inputData, scanPos)
  let pickCount = nextInt(inputData, scanPos)
  heights.setLen kidCount
  for idx in 0 ..< kidCount:
    heights[idx] = nextInt(inputData, scanPos)
  heights.sort(system.cmp[int])
  var minSpread = heights[pickCount - 1] - heights[0]
  for leftIdx in 1 .. kidCount - pickCount:
    let spread = heights[leftIdx + pickCount - 1] - heights[leftIdx]
    if spread < minSpread:
      minSpread = spread
  outputBuffer.add $minSpread
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
