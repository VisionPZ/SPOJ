{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxCityCount = 10000
  maxDirectedEdges = (maxCityCount - 1) * 2
  edgeFree = 0'u8
  edgeOpen = 1'u8
  edgeClosed = 2'u8

var
  inputData = newStringOfCap(1 shl 21)
  readChunk = newString(readChunkBytes)
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 64)
  headEdge = newSeq[int32](maxCityCount)
  nextEdge = newSeq[int32](maxDirectedEdges)
  edgeTarget = newSeq[int32](maxDirectedEdges)
  parentCity = newSeq[int32](maxCityCount)
  bfsOrder = newSeq[int32](maxCityCount)
  edgeState = newSeq[uint8](maxCityCount)

proc loadAllInput() =
  while true:
    let gotBytes = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + gotBytes)
    copyMem(addr inputData[prevLength], addr readChunk[0], gotBytes)

proc nextInt(): int {.inline.} =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var value = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  value

proc flushOutput() {.inline.} =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendLine(value: int) {.inline.} =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc solveCase(): int =
  let cityCount = nextInt()
  if cityCount <= 1:
    return 0
  for cityIndex in 0 ..< cityCount:
    headEdge[cityIndex] = -1'i32
    parentCity[cityIndex] = -1'i32
  var edgeCount = 0'i32
  for _ in 1 ..< cityCount:
    let firstCity = nextInt()
    let secondCity = nextInt()
    edgeTarget[int(edgeCount)] = int32(secondCity)
    nextEdge[int(edgeCount)] = headEdge[firstCity]
    headEdge[firstCity] = edgeCount
    inc edgeCount
    edgeTarget[int(edgeCount)] = int32(firstCity)
    nextEdge[int(edgeCount)] = headEdge[secondCity]
    headEdge[secondCity] = edgeCount
    inc edgeCount
  var orderSize = 1
  bfsOrder[0] = 0'i32
  parentCity[0] = 0'i32
  var queueIndex = 0
  while queueIndex < orderSize:
    let city = int(bfsOrder[queueIndex])
    inc queueIndex
    var edgeIndex = int(headEdge[city])
    while edgeIndex != -1:
      let neighbor = int(edgeTarget[edgeIndex])
      if parentCity[neighbor] == -1'i32:
        parentCity[neighbor] = int32(city)
        bfsOrder[orderSize] = int32(neighbor)
        inc orderSize
      edgeIndex = int(nextEdge[edgeIndex])
  var robotCount = 0
  for orderIndex in countdown(orderSize - 1, 0):
    let city = int(bfsOrder[orderIndex])
    let parent = int(parentCity[city])
    var freeCount = 0
    var openCount = 0
    var edgeIndex = int(headEdge[city])
    while edgeIndex != -1:
      let neighbor = int(edgeTarget[edgeIndex])
      if neighbor != parent:
        let childState = edgeState[neighbor]
        if childState == edgeFree:
          inc freeCount
        elif childState == edgeOpen:
          inc openCount
      edgeIndex = int(nextEdge[edgeIndex])
    if orderIndex == 0:
      if openCount == 0:
        if freeCount > 0:
          inc robotCount
      else:
        robotCount += (openCount + 1) shr 1
    else:
      if openCount == 0:
        if freeCount == 0:
          edgeState[city] = edgeFree
        else:
          edgeState[city] = edgeOpen
      else:
        robotCount += openCount shr 1
        if (openCount and 1) != 0:
          edgeState[city] = edgeOpen
        else:
          edgeState[city] = edgeClosed
  robotCount

loadAllInput()
let caseCount = nextInt()
for _ in 0 ..< caseCount:
  appendLine(solveCase())
flushOutput()
