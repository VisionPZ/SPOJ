{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos]) - firstDigitValue
    if byteValue >= 0 and byteValue <= 9:
      break
    inc scanPos
  if scanPos >= dataLength:
    return false
  var accumulator = 0
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos]) - firstDigitValue
    if byteValue < 0 or byteValue > 9:
      break
    accumulator = accumulator * 10 + byteValue
    inc scanPos
  parsedValue = accumulator
  return true

proc polygonGrundy(sideCount: int): int =
  if sideCount == 3 or sideCount == 6 or sideCount == 12:
    return 0
  return (sideCount + 2) mod 3

var inputData = newStringOfCap(1 shl 12)
var inputLine = newStringOfCap(1 shl 8)
while readLine(stdin, inputLine):
  inputData.add(inputLine)
  inputData.add('\n')

var outputBuffer = newStringOfCap(flushBlockBytes)
var scanPos = 0
var caseCount = 0

if readNextInt(inputData, scanPos, caseCount):
  for caseIndex in 0 ..< caseCount:
    var polygonCount = 0
    if not readNextInt(inputData, scanPos, polygonCount):
      break
    var nimSum = 0
    for polygonIndex in 0 ..< polygonCount:
      var sideCount = 0
      if not readNextInt(inputData, scanPos, sideCount):
        break
      nimSum = nimSum xor polygonGrundy(sideCount)
    if nimSum != 0:
      outputBuffer.add("Aang\n")
    else:
      outputBuffer.add("Korra\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

if outputBuffer.len > 0:
  stdout.write(outputBuffer)
