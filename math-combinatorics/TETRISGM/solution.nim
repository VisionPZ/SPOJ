{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const shapeTypeCount = 15

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    pos += 1
  return value

var outputBuffer = ""

proc flushIfNeeded() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendInt(value: int64) =
  var digitBuffer: array[24, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    outputBuffer.add '0'
    return
  while remaining > 0:
    digitBuffer[digitCount] = char(firstDigitValue + int(remaining mod 10))
    remaining = remaining div 10
    digitCount += 1
  for digitIdx in countdown(digitCount - 1, 0):
    outputBuffer.add digitBuffer[digitIdx]

proc appendCaseResult(caseNumber: int64, aliceWins: bool) =
  outputBuffer.add "Case #"
  appendInt(caseNumber)
  if aliceWins:
    outputBuffer.add ": Alice\n"
  else:
    outputBuffer.add ": Bob\n"
  flushIfNeeded()

let caseCount = nextInt(inputData, scanPos)
var tileCounts: array[shapeTypeCount, int64]

for caseNumber in 1..caseCount:
  for shapeIdx in 0..<shapeTypeCount:
    tileCounts[shapeIdx] = nextInt(inputData, scanPos)

  let halfScore =
    4'i64 * (tileCounts[0] - tileCounts[1]) -
    (tileCounts[2] + tileCounts[3]) +
    (tileCounts[4] + tileCounts[5]) +
    (tileCounts[6] + tileCounts[7]) -
    (tileCounts[8] + tileCounts[9])

  let unitSwitchCount = tileCounts[14]
  let halfSwitchCount = tileCounts[2] + tileCounts[3] + tileCounts[4] + tileCounts[5]
  let starParity = (tileCounts[10] + tileCounts[11] + tileCounts[12] + tileCounts[13]) and 1

  var switchGain: int64 = 0
  if (unitSwitchCount and 1) == 1:
    if (halfSwitchCount and 1) == 1:
      switchGain = 1
    else:
      switchGain = 2
  else:
    if (halfSwitchCount and 1) == 1:
      switchGain = 1
    else:
      switchGain = 0

  let finalScore = halfScore + switchGain
  let expectedStarParity = (unitSwitchCount + halfSwitchCount + 1) and 1
  let aliceWins = finalScore > 0 or (finalScore == 0 and starParity == expectedStarParity)
  appendCaseResult(caseNumber, aliceWins)

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
