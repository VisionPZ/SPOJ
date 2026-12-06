{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const divideByThreeMagic = 43691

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

proc skipSpace(data: string, pos: var int) =
  while pos < data.len and (data[pos] == ' ' or data[pos] == '\n' or data[pos] == '\r' or data[pos] == '\t'):
    pos += 1

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let catCount = nextInt(inputData, scanPos)
let stepCount = nextInt(inputData, scanPos)
var state = newSeq[uint8](catCount)
for catIndex in 0 .. catCount - 1:
  skipSpace(inputData, scanPos)
  var value = 0
  if scanPos < inputData.len:
    let symbol = inputData[scanPos]
    scanPos += 1
    if symbol == 'R':
      value = 1
    elif symbol == 'G':
      value = 2
  if (catIndex and 1) == 1:
    value = (3 - value) mod 3
  state[catIndex] = uint8(value)

if catCount > 2:
  let tailSign = if (catCount and 1) == 1: 1 else: 2
  for stepIndex in 0 .. stepCount - 1:
    let firstColor = int(state[0])
    let secondColor = int(state[1])
    var runningSum = 2 * firstColor + secondColor
    var pairIndex = 2
    while pairIndex + 3 <= catCount - 1:
      runningSum += int(state[pairIndex])
      var quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex - 1] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 1])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 2])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex + 1] = uint8(runningSum - quotient * 3)
      runningSum += int(state[pairIndex + 3])
      quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex + 2] = uint8(runningSum - quotient * 3)
      pairIndex += 4
    while pairIndex <= catCount - 1:
      runningSum += int(state[pairIndex])
      let quotient = (runningSum * divideByThreeMagic) shr 17
      state[pairIndex - 1] = uint8(runningSum - quotient * 3)
      pairIndex += 1
    let head = runningSum * tailSign
    let finalColor = (head + firstColor - secondColor) mod 3
    state[0] = uint8((finalColor + 3) mod 3)
    state[catCount - 1] = uint8((tailSign * finalColor + 6) mod 3)
elif catCount == 2 and stepCount > 0:
  let pairColor = (3 - (int(state[0]) - int(state[1]) + 3) mod 3) mod 3
  state[0] = uint8(pairColor)
  state[1] = uint8((3 - pairColor) mod 3)

const colorLetters = "WRG"
var resultText = newString(catCount)
for catIndex in 0 .. catCount - 1:
  var value = int(state[catIndex])
  if (catIndex and 1) == 1:
    value = (3 - value) mod 3
  resultText[catIndex] = colorLetters[value]
appendOutput(resultText)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
