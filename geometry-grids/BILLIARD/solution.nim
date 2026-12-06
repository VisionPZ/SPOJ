{.push checks: off.}
{.passC: "-O3".}

import math, strutils

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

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

while true:
  let tableWidth = nextInt(inputData, scanPos)
  let tableHeight = nextInt(inputData, scanPos)
  let travelSeconds = nextInt(inputData, scanPos)
  let verticalBounceCount = nextInt(inputData, scanPos)
  let horizontalBounceCount = nextInt(inputData, scanPos)
  if tableWidth == 0 and tableHeight == 0 and travelSeconds == 0 and
     verticalBounceCount == 0 and horizontalBounceCount == 0:
    break
  let unfoldedWidth = float(verticalBounceCount * tableWidth)
  let unfoldedHeight = float(horizontalBounceCount * tableHeight)
  let launchAngleDegrees = radToDeg(arctan2(unfoldedHeight, unfoldedWidth))
  let travelDistance = sqrt(unfoldedWidth * unfoldedWidth + unfoldedHeight * unfoldedHeight)
  let initialVelocity = travelDistance / float(travelSeconds)
  appendOutput(formatFloat(launchAngleDegrees, ffDecimal, 2))
  outputBuffer.add ' '
  appendOutput(formatFloat(initialVelocity, ffDecimal, 2))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
