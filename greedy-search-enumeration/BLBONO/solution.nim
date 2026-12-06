{.push checks: off.}
{.passC: "-O3".}

const boardCellCount = 9
const stateCount = 1 shl boardCellCount
const firstDigitValue = 48
const flushBlockBytes = 1 shl 17
const readBlockBytes = 1 shl 16
const winningLines = [7, 56, 448, 73, 146, 292, 273, 84]

proc hasWinningLine(boardMask: int): bool =
  for lineMask in winningLines:
    if (boardMask and lineMask) == lineMask:
      return true
  return false

proc buildGrundyValues(): array[stateCount, int] =
  for boardMask in countdown(stateCount - 1, 0):
    if hasWinningLine(boardMask):
      result[boardMask] = 0
    else:
      var seenValues = 0
      for cellIndex in 0 .. boardCellCount - 1:
        if (boardMask and (1 shl cellIndex)) == 0:
          let nextMask = boardMask or (1 shl cellIndex)
          var nextValue = 0
          if not hasWinningLine(nextMask):
            nextValue = result[nextMask]
          seenValues = seenValues or (1 shl nextValue)
      var mexValue = 0
      while (seenValues and (1 shl mexValue)) != 0:
        mexValue += 1
      result[boardMask] = mexValue

const grundyValues = buildGrundyValues()

proc readAllInput(): string =
  result = newString(readBlockBytes)
  var filled = 0
  while true:
    if filled == result.len:
      result.setLen(result.len * 2)
    let bytesRead = readBuffer(stdin, addr result[filled], result.len - filled)
    if bytesRead <= 0:
      break
    inc filled, bytesRead
  result.setLen(filled)

let inputData = readAllInput()
let inputLength = inputData.len

var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if inputLength > 0:
  let data = cast[ptr UncheckedArray[char]](unsafeAddr inputData[0])
  var scanPos = 0

  proc nextInt(): int =
    while scanPos < inputLength and (data[scanPos] < '0' or data[scanPos] > '9'):
      inc scanPos
    var value = 0
    while scanPos < inputLength and data[scanPos] >= '0' and data[scanPos] <= '9':
      value = value * 10 + (int(data[scanPos]) - firstDigitValue)
      inc scanPos
    return value

  proc nextBoardMask(): int =
    while scanPos < inputLength and data[scanPos] != '0' and data[scanPos] != '1':
      inc scanPos
    var maskValue = 0
    if scanPos + boardCellCount <= inputLength:
      for _ in 0 .. boardCellCount - 1:
        maskValue = (maskValue shl 1) or (int(data[scanPos]) - firstDigitValue)
        inc scanPos
    else:
      while scanPos < inputLength and data[scanPos] >= '0' and data[scanPos] <= '1':
        maskValue = (maskValue shl 1) or (int(data[scanPos]) - firstDigitValue)
        inc scanPos
    return maskValue

  let gameCount = nextInt()
  for gameIndex in 0 .. gameCount - 1:
    let boardCount = nextInt()
    var combinedValue = 0
    for boardIndex in 0 .. boardCount - 1:
      combinedValue = combinedValue xor grundyValues[nextBoardMask()]
    if combinedValue != 0:
      outputBuffer.add "Kang"
    else:
      outputBuffer.add "Kung"
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
  flushOutput()
