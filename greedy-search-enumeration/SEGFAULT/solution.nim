{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let rowCount = nextInt(inputData, scanPos)
let columnCount = nextInt(inputData, scanPos)
let cellCount = rowCount * columnCount

var owner = newSeq[uint8](cellCount)
var startIndex = 0
for rowIndex in 0 .. rowCount - 1:
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let rowOffset = rowIndex * columnCount
  for columnIndex in 0 .. columnCount - 1:
    let cellChar = inputData[scanPos + columnIndex]
    if cellChar == '#':
      owner[rowOffset + columnIndex] = 1'u8
    elif cellChar == 'S':
      owner[rowOffset + columnIndex] = 2'u8
      startIndex = rowOffset + columnIndex
  scanPos += columnCount

var programFlags = newSeq[uint8](cellCount)
var nikolajCurrent = newSeq[int32]()
var nikolajNext = newSeq[int32]()
let programCount = nextInt(inputData, scanPos)
for programIndex in 0 .. programCount - 1:
  let startRow = nextInt(inputData, scanPos) - 1
  let startColumn = nextInt(inputData, scanPos) - 1
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let directionChar = inputData[scanPos]
  scanPos += 1
  let cellIndex = startRow * columnCount + startColumn
  if owner[cellIndex] != 0'u8:
    continue
  var directionCode = -1
  case directionChar
  of 'R':
    directionCode = 0
  of 'L':
    directionCode = 1
  of 'D':
    directionCode = 2
  of 'U':
    directionCode = 3
  else:
    discard
  if directionCode >= 0:
    let directionBit = uint8(1 shl directionCode)
    if (programFlags[cellIndex] and directionBit) == 0'u8:
      programFlags[cellIndex] = programFlags[cellIndex] or directionBit
      nikolajCurrent.add int32((cellIndex shl 2) or directionCode)

var visitedDir = newSeq[uint8](cellCount)
var petarQueue = newSeq[int32](cellCount)
var petarHead = 0
var petarTail = 0
petarQueue[0] = int32(startIndex)
petarTail = 1

while petarHead < petarTail:
  nikolajNext.setLen 0
  for itemIndex in 0 .. nikolajCurrent.len - 1:
    let encoded = int(nikolajCurrent[itemIndex])
    let cellIndex = encoded shr 2
    let directionCode = encoded and 3
    if owner[cellIndex] == 1'u8 or owner[cellIndex] == 2'u8:
      continue
    let directionBit = uint8(1 shl directionCode)
    if (visitedDir[cellIndex] and directionBit) != 0'u8:
      continue
    visitedDir[cellIndex] = visitedDir[cellIndex] or directionBit
    owner[cellIndex] = 3'u8
    if directionCode == 0:
      if (cellIndex mod columnCount) + 1 < columnCount:
        nikolajNext.add int32(((cellIndex + 1) shl 2) or 0)
    elif directionCode == 1:
      if (cellIndex mod columnCount) > 0:
        nikolajNext.add int32(((cellIndex - 1) shl 2) or 1)
    elif directionCode == 2:
      if cellIndex + columnCount < cellCount:
        nikolajNext.add int32(((cellIndex + columnCount) shl 2) or 2)
    else:
      if cellIndex >= columnCount:
        nikolajNext.add int32(((cellIndex - columnCount) shl 2) or 3)
  swap(nikolajCurrent, nikolajNext)

  let layerEnd = petarTail
  while petarHead < layerEnd:
    let currentIndex = int(petarQueue[petarHead])
    petarHead += 1
    let currentRow = currentIndex div columnCount
    let currentColumn = currentIndex - currentRow * columnCount
    if currentRow > 0:
      let neighbor = currentIndex - columnCount
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentRow + 1 < rowCount:
      let neighbor = currentIndex + columnCount
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentColumn > 0:
      let neighbor = currentIndex - 1
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1
    if currentColumn + 1 < columnCount:
      let neighbor = currentIndex + 1
      if owner[neighbor] == 0'u8:
        owner[neighbor] = 2'u8
        petarQueue[petarTail] = int32(neighbor)
        petarTail += 1

appendOutput($petarTail)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
