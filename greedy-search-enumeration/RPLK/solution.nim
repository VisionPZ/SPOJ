const flushBlockBytes = 1 shl 17

{.push checks: off.}
{.passC: "-O3".}

proc readInput(): string =
  var chunk = newString(1 shl 20)
  while true:
    let got = stdin.readBuffer(addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + got)
    copyMem(addr result[oldLength], addr chunk[0], got)

proc nextInt(data: string, scanPos: var int): int {.inline.} =
  let length = data.len
  while scanPos < length and (data[scanPos] < '0' or data[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < length and data[scanPos] >= '0' and data[scanPos] <= '9':
    value = value * 10 + (int(data[scanPos]) - 48)
    scanPos += 1
  value

let inputData = readInput()
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var pieceHeights: seq[int] = @[]
var pieceStepCounts: seq[int] = @[]

for caseIndex in 1 .. caseCount:
  let pieceCount = nextInt(inputData, scanPos)
  let overlap = nextInt(inputData, scanPos)
  let separatorHeight = nextInt(inputData, scanPos)
  let maxSteps = nextInt(inputData, scanPos)
  let stepWidth = overlap + 1
  if pieceHeights.len < pieceCount:
    pieceHeights.setLen(pieceCount)
    pieceStepCounts.setLen(pieceCount)
  var highestHeight = 0
  for pieceIndex in 0 ..< pieceCount:
    let height = nextInt(inputData, scanPos)
    let width = nextInt(inputData, scanPos)
    pieceHeights[pieceIndex] = height
    pieceStepCounts[pieceIndex] = width div stepWidth
    if height > highestHeight:
      highestHeight = height
  var stepsByHeight = newSeq[int](highestHeight + 1)
  for pieceIndex in 0 ..< pieceCount:
    stepsByHeight[pieceHeights[pieceIndex]] += pieceStepCounts[pieceIndex]
  var remainingSteps = maxSteps
  var totalHeight: int64 = 0
  var heightCursor = highestHeight
  while heightCursor >= 0 and remainingSteps > 0:
    let availableSteps = stepsByHeight[heightCursor]
    if availableSteps > 0:
      let stepValue = heightCursor + separatorHeight
      if availableSteps > remainingSteps:
        totalHeight += int64(remainingSteps) * int64(stepValue)
        remainingSteps = 0
      else:
        totalHeight += int64(availableSteps) * int64(stepValue)
        remainingSteps -= availableSteps
    heightCursor -= 1
  appendOutput("Scenario #")
  appendOutput($caseIndex)
  appendOutput(": ")
  appendOutput($totalHeight)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
