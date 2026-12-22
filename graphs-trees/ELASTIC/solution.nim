{.push checks: off.}
{.passC: "-O3".}

import math

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9') and data[pos] != '-':
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc formatThousandths(thousandths: int): string =
  let whole = thousandths div 1000
  let fraction = thousandths mod 1000
  var fractionText = $fraction
  while fractionText.len < 3:
    fractionText = "0" & fractionText
  return $whole & "." & fractionText

proc bandLength(firstX, firstY, firstRadius: float64,
                secondX, secondY, secondRadius: float64): float64 =
  let offsetX = firstX - secondX
  let offsetY = firstY - secondY
  let distance = sqrt(offsetX * offsetX + offsetY * offsetY)
  let radiusGap = firstRadius - secondRadius
  let tangent = sqrt(distance * distance - radiusGap * radiusGap)
  let wrapped = arcsin(radiusGap / distance)
  return 2.0 * tangent + Pi * (firstRadius + secondRadius) + 2.0 * wrapped * radiusGap

var centerX: seq[float64]
var centerY: seq[float64]
var radius: seq[float64]
var cheapestEdge: seq[float64]
var connected: seq[bool]

while scanPos < inputData.len:
  let circleCount = nextInt(inputData, scanPos)
  if circleCount <= 0:
    break
  centerX.setLen circleCount
  centerY.setLen circleCount
  radius.setLen circleCount
  for i in 0..<circleCount:
    centerX[i] = float64(nextInt(inputData, scanPos))
    centerY[i] = float64(nextInt(inputData, scanPos))
    radius[i] = float64(nextInt(inputData, scanPos))
  cheapestEdge.setLen circleCount
  connected.setLen circleCount
  for i in 0..<circleCount:
    cheapestEdge[i] = 1e300
    connected[i] = false
  cheapestEdge[0] = 0.0
  var total = 0.0
  var compensation = 0.0
  for step in 0..<circleCount:
    var picked = -1
    for i in 0..<circleCount:
      if not connected[i] and (picked < 0 or cheapestEdge[i] < cheapestEdge[picked]):
        picked = i
    connected[picked] = true
    let term = cheapestEdge[picked] - compensation
    let adjusted = total + term
    compensation = (adjusted - total) - term
    total = adjusted
    for i in 0..<circleCount:
      if not connected[i]:
        let weight = bandLength(centerX[picked], centerY[picked], radius[picked],
                                centerX[i], centerY[i], radius[i])
        if weight < cheapestEdge[i]:
          cheapestEdge[i] = weight
  appendOutput(formatThousandths(int(floor(total * 1000.0 + 0.5))))
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
