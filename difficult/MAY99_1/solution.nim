{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var cellGrid: seq[uint8]
var tomDist: seq[int32]
var jerryDist: seq[int32]
var queueData: seq[int32]

var inputBuffer = newString(readChunkBytes)
var inputLength = 0
var scanPos = 0
var outputBuffer = newStringOfCap(flushBlockBytes)

proc loadAllInput() =
  while true:
    if inputLength + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let gotBytes = readBuffer(stdin, addr inputBuffer[inputLength], readChunkBytes)
    if gotBytes <= 0:
      break
    inputLength = inputLength + gotBytes
  inputBuffer.setLen(inputLength)

proc readNextInt(): int =
  while scanPos < inputLength and ord(inputBuffer[scanPos]) <= 32:
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputLength:
    let chCode = ord(inputBuffer[scanPos])
    if chCode < firstDigitValue or chCode > 57:
      break
    value = value * 10 + (chCode - firstDigitValue)
    scanPos = scanPos + 1
  return value

proc readNextCell(): char =
  while scanPos < inputLength:
    let ch = inputBuffer[scanPos]
    scanPos = scanPos + 1
    if ch == '.' or ch == '#' or ch == 'T' or ch == 'J':
      return ch
  return '#'

proc flushOutput(forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

proc runBfs(startIdx: int, rowStride: int, totalCells: int, infDist: int32, distArr: var seq[int32]) =
  for i in 0 ..< totalCells:
    distArr[i] = infDist
  var headIdx = 0
  var tailIdx = 0
  distArr[startIdx] = 0
  queueData[tailIdx] = int32(startIdx)
  tailIdx = tailIdx + 1
  while headIdx < tailIdx:
    let currIdx = int(queueData[headIdx])
    headIdx = headIdx + 1
    let nextDist = distArr[currIdx] + 1
    let upIdx = currIdx - rowStride
    if cellGrid[upIdx] != 0 and distArr[upIdx] == infDist:
      distArr[upIdx] = nextDist
      queueData[tailIdx] = int32(upIdx)
      tailIdx = tailIdx + 1
    let downIdx = currIdx + rowStride
    if cellGrid[downIdx] != 0 and distArr[downIdx] == infDist:
      distArr[downIdx] = nextDist
      queueData[tailIdx] = int32(downIdx)
      tailIdx = tailIdx + 1
    let leftIdx = currIdx - 1
    if cellGrid[leftIdx] != 0 and distArr[leftIdx] == infDist:
      distArr[leftIdx] = nextDist
      queueData[tailIdx] = int32(leftIdx)
      tailIdx = tailIdx + 1
    let rightIdx = currIdx + 1
    if cellGrid[rightIdx] != 0 and distArr[rightIdx] == infDist:
      distArr[rightIdx] = nextDist
      queueData[tailIdx] = int32(rightIdx)
      tailIdx = tailIdx + 1

proc main() =
  loadAllInput()
  let rowCount = readNextInt()
  let colCount = readNextInt()
  if rowCount <= 0 or colCount <= 0:
    return
  let rowStride = colCount + 2
  let totalCells = (rowCount + 2) * rowStride
  let infDist = int32(totalCells + 5)
  cellGrid = newSeq[uint8](totalCells)
  tomDist = newSeq[int32](totalCells)
  jerryDist = newSeq[int32](totalCells)
  queueData = newSeq[int32](totalCells)
  var tomStart = 0
  var jerryStart = 0
  for rowIdx in 0 ..< rowCount:
    let rowOffset = (rowIdx + 1) * rowStride
    for colIdx in 0 ..< colCount:
      let cellIdx = rowOffset + colIdx + 1
      let ch = readNextCell()
      if ch != '#':
        cellGrid[cellIdx] = 1
        if ch == 'T':
          tomStart = cellIdx
        elif ch == 'J':
          jerryStart = cellIdx
  if tomStart == 0 or jerryStart == 0:
    return
  runBfs(tomStart, rowStride, totalCells, infDist, tomDist)
  runBfs(jerryStart, rowStride, totalCells, infDist, jerryDist)
  var bestEscape = infDist
  var bestSurvive = 0'i32
  for rowIdx in 0 ..< rowCount:
    let rowOffset = (rowIdx + 1) * rowStride
    let onRowEdge = (rowIdx == 0) or (rowIdx == rowCount - 1)
    for colIdx in 0 ..< colCount:
      let cellIdx = rowOffset + colIdx + 1
      if cellGrid[cellIdx] == 0:
        continue
      let jerryTime = jerryDist[cellIdx]
      let tomTime = tomDist[cellIdx]
      if jerryTime < tomTime:
        if tomTime > bestSurvive:
          bestSurvive = tomTime
        if (onRowEdge or colIdx == 0 or colIdx == colCount - 1) and cellIdx != jerryStart:
          if jerryTime < bestEscape:
            bestEscape = jerryTime
  if bestEscape < infDist:
    outputBuffer.add("J ")
    outputBuffer.add($bestEscape)
    outputBuffer.add('\n')
  else:
    outputBuffer.add("T ")
    outputBuffer.add($bestSurvive)
    outputBuffer.add('\n')
  flushOutput(true)

main()
