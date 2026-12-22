{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const zeroDigitCode = 48
const nineDigitCode = 57
const spaceChar = ' '
const lineFeedChar = '\n'
const minusOneLine = "-1\n"

const baseModZeroThreshold = 36
const baseModOneThreshold = 85
const baseModTwoThreshold = 86

const baseModZero: array[4, array[3, int]] = [
  [1, 17, 18],
  [2, 13, 21],
  [3, 11, 22],
  [6, 7, 23]
]

const baseModOne: array[4, array[3, int]] = [
  [1, 38, 46],
  [2, 34, 49],
  [4, 29, 52],
  [13, 16, 56]
]

const baseModTwo: array[4, array[3, int]] = [
  [1, 41, 44],
  [5, 28, 53],
  [8, 23, 55],
  [11, 19, 56]
]

proc readAllInput(): string =
  var inputData = ""
  var lineText = ""
  while stdin.readLine(lineText):
    inputData.add(lineText)
    inputData.add(spaceChar)
  inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen:
    let byteCode = int(inputData[scanPos])
    if byteCode >= zeroDigitCode and byteCode <= nineDigitCode:
      break
    inc(scanPos)
  var value = 0
  while scanPos < inputLen:
    let byteCode = int(inputData[scanPos])
    if byteCode < zeroDigitCode or byteCode > nineDigitCode:
      break
    value = value * 10 + (byteCode - zeroDigitCode)
    inc(scanPos)
  value

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if forceFlush and outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  elif outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendSolution(
  outputBuffer: var string,
  baseTriples: array[4, array[3, int]],
  shiftAmount: int
) =
  for rowIndex in 0 .. 3:
    outputBuffer.add($(baseTriples[rowIndex][0] + shiftAmount))
    outputBuffer.add(spaceChar)
    outputBuffer.add($(baseTriples[rowIndex][1] + shiftAmount))
    outputBuffer.add(spaceChar)
    outputBuffer.add($(baseTriples[rowIndex][2] + shiftAmount))
    outputBuffer.add(lineFeedChar)
  flushBuffer(outputBuffer, false)

proc solveGlass() =
  let inputData = readAllInput()
  var scanPos = 0
  let glassCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  let remainder = glassCount mod 3
  if remainder == 0:
    if glassCount < baseModZeroThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModZero, (glassCount - baseModZeroThreshold) div 3)
  elif remainder == 1:
    if glassCount < baseModOneThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModOne, (glassCount - baseModOneThreshold) div 3)
  else:
    if glassCount < baseModTwoThreshold:
      outputBuffer.add(minusOneLine)
    else:
      appendSolution(outputBuffer, baseModTwo, (glassCount - baseModTwoThreshold) div 3)
  flushBuffer(outputBuffer, true)

solveGlass()
