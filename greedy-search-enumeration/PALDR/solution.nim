{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  if inputLine.len > 0 and inputLine[inputLine.len - 1] == '\r':
    inputLine.setLen inputLine.len - 1
  inputData.add inputLine
  inputData.add '\n'

var evenRadius: seq[int] = @[]

proc computeEvenRadius(data: string, startIndex, endIndex: int) =
  let textLength = endIndex - startIndex
  evenRadius.setLen(textLength + 1)
  var leftEdge = 0
  var rightEdge = -1
  for center in 0 .. textLength:
    var grow = 0
    if center <= rightEdge:
      grow = min(evenRadius[leftEdge + rightEdge - center + 1], rightEdge - center + 1)
    while center + grow < textLength and center - grow - 1 >= 0 and
          data[startIndex + center + grow] == data[startIndex + center - grow - 1]:
      grow += 1
    evenRadius[center] = grow
    if center + grow - 1 > rightEdge:
      leftEdge = center - grow
      rightEdge = center + grow - 1

proc tilesIntoEvenPalindromes(data: string, startIndex, endIndex: int): bool =
  let textLength = endIndex - startIndex
  if textLength == 0:
    return true
  computeEvenRadius(data, startIndex, endIndex)
  var position = 0
  while position < textLength:
    var halfLength = 1
    while true:
      if 2 * halfLength > textLength - position:
        return false
      if evenRadius[position + halfLength] >= halfLength:
        break
      halfLength += 1
    position += 2 * halfLength
  return true

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc readCount(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var scanPos = 0
let caseCount = readCount(inputData, scanPos)
while scanPos < inputData.len and inputData[scanPos] != '\n':
  scanPos += 1
if scanPos < inputData.len:
  scanPos += 1

for caseIndex in 0 .. caseCount - 1:
  var lineEnd = scanPos
  while lineEnd < inputData.len and inputData[lineEnd] != '\n':
    lineEnd += 1
  var finishIndex = lineEnd
  if finishIndex > scanPos and inputData[finishIndex - 1] == '\r':
    finishIndex -= 1
  if tilesIntoEvenPalindromes(inputData, scanPos, finishIndex):
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")
  scanPos = lineEnd + 1

stdout.write outputBuffer
outputBuffer.setLen 0
