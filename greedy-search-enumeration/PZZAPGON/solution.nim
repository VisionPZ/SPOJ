{.push checks: off.}
{.passC: "-O3".}

import math

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const maximumExactCoordinate: int64 = 2147483647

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

proc isDirectionLetter(character: char): bool =
  return character == 'N' or character == 'S' or character == 'E' or character == 'W'

proc ceilingSquareRoot(value: int64): int64 =
  if value <= 0:
    return 0
  var root = int64(sqrt(float64(value)))
  if root < 1:
    root = 1
  while root > value div root:
    root = (root + value div root) div 2
  while root + 1 <= value div (root + 1):
    root += 1
  if root * root < value:
    root += 1
  return root

discard nextInt(inputData, scanPos)
var northSouth: int64 = 0
var eastWest: int64 = 0
while scanPos < inputData.len:
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  var stepCount: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    stepCount = stepCount * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  while scanPos < inputData.len and not isDirectionLetter(inputData[scanPos]):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  let directionChar = inputData[scanPos]
  scanPos += 1
  case directionChar:
    of 'N':
      northSouth += stepCount
    of 'S':
      northSouth -= stepCount
    of 'E':
      eastWest += stepCount
    of 'W':
      eastWest -= stepCount
    else:
      discard

let northDistance = abs(northSouth)
let eastDistance = abs(eastWest)
if northDistance == 0:
  appendOutput($eastDistance)
elif eastDistance == 0:
  appendOutput($northDistance)
elif northDistance <= maximumExactCoordinate and eastDistance <= maximumExactCoordinate:
  let squaredDistance = northDistance * northDistance + eastDistance * eastDistance
  appendOutput($ceilingSquareRoot(squaredDistance))
else:
  let approximateDistance = sqrt(float64(northDistance) * float64(northDistance) + float64(eastDistance) * float64(eastDistance))
  var root = int64(approximateDistance)
  if float64(root) < approximateDistance:
    root += 1
  appendOutput($root)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
