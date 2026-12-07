{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const startingInputBytes = 1 shl 16

proc readAllInput(): string =
  var capacity = startingInputBytes
  var buffer = newString(capacity)
  var used = 0
  while true:
    if used == capacity:
      capacity = capacity * 2
      buffer.setLen(capacity)
    let bytesRead = readBuffer(stdin, addr buffer[used], capacity - used)
    if bytesRead <= 0:
      break
    used += bytesRead
  buffer.setLen(used)
  return buffer

let inputData = readAllInput()
let inputLength = inputData.len
let colorCharacters = cast[ptr UncheckedArray[char]](cstring(inputData))
var scanPos = 0

proc nextInteger(): int =
  while scanPos < inputLength and (colorCharacters[scanPos] < '0' or colorCharacters[scanPos] > '9'):
    scanPos += 1
  var parsedValue = 0
  while scanPos < inputLength and colorCharacters[scanPos] >= '0' and colorCharacters[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(colorCharacters[scanPos]) - 48
    scanPos += 1
  return parsedValue

proc nextColor(): string =
  while scanPos < inputLength and (colorCharacters[scanPos] == ' ' or colorCharacters[scanPos] == '\n' or colorCharacters[scanPos] == '\r' or colorCharacters[scanPos] == '\t'):
    scanPos += 1
  let colorStart = scanPos
  while scanPos < inputLength and colorCharacters[scanPos] != ' ' and colorCharacters[scanPos] != '\n' and colorCharacters[scanPos] != '\r' and colorCharacters[scanPos] != '\t':
    scanPos += 1
  return inputData[colorStart ..< scanPos]

var outputBuffer = newString(flushBlockBytes)
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc writeByte(writtenByte: char) =
  if outputLength == flushBlockBytes:
    flushOutput()
  outputBuffer[outputLength] = writtenByte
  outputLength += 1

proc writeInteger(writtenValue: int) =
  if writtenValue < 0:
    writeByte('-')
    writeInteger(-writtenValue)
    return
  if writtenValue >= 10:
    writeInteger(writtenValue div 10)
  writeByte(char(48 + writtenValue mod 10))

let testCount = nextInteger()
for testIndex in 0 .. testCount - 1:
  let soldierCount = nextInteger()
  let strokeWidth = nextInteger()
  let colorText = nextColor()
  let colorLength = min(soldierCount, colorText.len)
  var longestRun = 0
  var strokeCount = 0
  var runStart = 0
  while runStart < colorLength:
    var runEnd = runStart + 1
    while runEnd < colorLength and colorText[runEnd] == colorText[runStart]:
      runEnd += 1
    let runLength = runEnd - runStart
    if runLength > longestRun:
      longestRun = runLength
    strokeCount += (runLength + strokeWidth - 1) div strokeWidth
    runStart = runEnd
  if longestRun < strokeWidth:
    writeInteger(-1)
  else:
    writeInteger(strokeCount)
  writeByte('\n')
flushOutput()
