{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const unreachablePosition = 1 shl 29

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return sign * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseTotal = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseTotal - 1:
  let stationCount = nextInt(inputData, scanPos)
  let teleporterCount = nextInt(inputData, scanPos)
  var teleporterValues = newSeq[int](teleporterCount)
  var teleporterIndex = 0
  while teleporterIndex < teleporterCount:
    teleporterValues[teleporterIndex] = nextInt(inputData, scanPos)
    teleporterIndex += 1
  let destination = nextInt(inputData, scanPos)
  let visitLimit = nextInt(inputData, scanPos)

  let maskCount = 1 shl teleporterCount
  var shiftSums = newSeq[int](maskCount)
  var usedCounts = newSeq[int](maskCount)
  var lowestStation = newSeq[int](maskCount)
  var maskValue = 0
  while maskValue < maskCount:
    lowestStation[maskValue] = unreachablePosition
    maskValue += 1
  lowestStation[0] = 0
  var bestAnswer = unreachablePosition
  maskValue = 0
  while maskValue < maskCount:
    let currentPosition = lowestStation[maskValue]
    if currentPosition < unreachablePosition:
      if currentPosition <= destination:
        let walkCount = destination - shiftSums[maskValue]
        let moveCount = usedCounts[maskValue] + walkCount
        if moveCount <= visitLimit and moveCount < bestAnswer:
          bestAnswer = moveCount
      teleporterIndex = 0
      while teleporterIndex < teleporterCount:
        let bitValue = 1 shl teleporterIndex
        if (maskValue and bitValue) == 0:
          let nextMask = maskValue or bitValue
          let teleporterShift = teleporterValues[teleporterIndex]
          var landingStation = currentPosition + teleporterShift
          var usableLanding = true
          if landingStation < 0:
            if -teleporterShift <= stationCount:
              landingStation = 0
            else:
              usableLanding = false
          elif landingStation > stationCount:
            usableLanding = false
          if usableLanding and landingStation < lowestStation[nextMask]:
            lowestStation[nextMask] = landingStation
            shiftSums[nextMask] = shiftSums[maskValue] + teleporterShift
            usedCounts[nextMask] = usedCounts[maskValue] + 1
        teleporterIndex += 1
    maskValue += 1

  var answer = -1
  if bestAnswer <= visitLimit:
    answer = bestAnswer
  appendOutput("Scenario #" & $(caseIndex + 1) & ": " & $answer & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
