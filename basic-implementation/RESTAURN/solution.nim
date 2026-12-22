{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const maxSpaceCode = 32

var digitBuffer: array[24, char]

proc readAllInput(): string =
  var chunkBuffer = newString(flushBlockBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], flushBlockBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunkBuffer[0], bytesRead)

proc skipWhitespace(inputData: string, scanPos: var int, inputLength: int) {.inline.} =
  while scanPos < inputLength and int(inputData[scanPos]) <= maxSpaceCode:
    inc scanPos

proc readNextInt(inputData: string, scanPos: var int, inputLength: int): int {.inline.} =
  skipWhitespace(inputData, scanPos, inputLength)
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  result = parsedValue

proc readIsDropCommand(inputData: string, scanPos: var int, inputLength: int): bool {.inline.} =
  skipWhitespace(inputData, scanPos, inputLength)
  result = scanPos < inputLength and inputData[scanPos] == 'D'
  while scanPos < inputLength and int(inputData[scanPos]) > maxSpaceCode:
    inc scanPos

proc appendInt(outputBuffer: var string, number: int) {.inline.} =
  var remainingValue = number
  var digitCount = 0
  while true:
    let quotient = remainingValue div 10
    digitBuffer[digitCount] = char(firstDigitCode + remainingValue - quotient * 10)
    inc digitCount
    remainingValue = quotient
    if remainingValue == 0:
      break
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digitBuffer[digitCount])

proc flushIfFull(outputBuffer: var string) {.inline.} =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc solve() =
  let inputData = readAllInput()
  let inputLength = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var isFirstCase = true
  while scanPos < inputLength:
    skipWhitespace(inputData, scanPos, inputLength)
    if scanPos >= inputLength:
      break
    let commandCount = readNextInt(inputData, scanPos, inputLength)
    if commandCount == 0:
      break
    if not isFirstCase:
      outputBuffer.add('\n')
    isFirstCase = false
    var pileOneCount = 0
    var pileTwoCount = 0
    var remainingCommands = commandCount
    while remainingCommands > 0:
      dec remainingCommands
      let isDrop = readIsDropCommand(inputData, scanPos, inputLength)
      let plateCount = readNextInt(inputData, scanPos, inputLength)
      if isDrop:
        outputBuffer.add("DROP 2 ")
        appendInt(outputBuffer, plateCount)
        outputBuffer.add('\n')
        pileTwoCount += plateCount
      else:
        var remainingPlates = plateCount
        if pileOneCount > 0:
          let takeFromOne = if remainingPlates < pileOneCount: remainingPlates else: pileOneCount
          outputBuffer.add("TAKE 1 ")
          appendInt(outputBuffer, takeFromOne)
          outputBuffer.add('\n')
          pileOneCount -= takeFromOne
          remainingPlates -= takeFromOne
        if remainingPlates > 0:
          outputBuffer.add("MOVE 2->1 ")
          appendInt(outputBuffer, pileTwoCount)
          outputBuffer.add('\n')
          pileOneCount = pileTwoCount
          pileTwoCount = 0
          outputBuffer.add("TAKE 1 ")
          appendInt(outputBuffer, remainingPlates)
          outputBuffer.add('\n')
          pileOneCount -= remainingPlates
      flushIfFull(outputBuffer)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

solve()
