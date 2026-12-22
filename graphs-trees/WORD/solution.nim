{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  splitKeyLength = 7
  maxPackedLength = 14
  bitsPerByte = 8
  firstDigitCode = 48
  lastDigitCode = 57
  spaceCode = 32

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc nextWordStart(inputData: string, scanPos: var int, wordLength: int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  let startPos = scanPos
  scanPos = scanPos + wordLength
  result = startPos

proc packKey(inputData: string, startPos, keyLength: int, highKey, lowKey: var int64) =
  var firstPart: int64 = 0
  var secondPart: int64 = 0
  let firstLimit = if keyLength < splitKeyLength: keyLength else: splitKeyLength
  for offset in 0 ..< firstLimit:
    firstPart = (firstPart shl bitsPerByte) or int64(ord(inputData[startPos + offset]))
  for offset in firstLimit ..< keyLength:
    secondPart = (secondPart shl bitsPerByte) or int64(ord(inputData[startPos + offset]))
  highKey = firstPart
  lowKey = secondPart

proc compareSlices(inputData: string, leftStart, rightStart, length: int): int =
  for offset in 0 ..< length:
    let leftByte = ord(inputData[leftStart + offset])
    let rightByte = ord(inputData[rightStart + offset])
    if leftByte != rightByte:
      return leftByte - rightByte
  result = 0

proc sortWordStarts(inputData: string, wordStarts: var seq[int],
                    edgeCount, prefixLength: int) =
  var scratch = newSeq[int](edgeCount)
  var width = 1
  while width < edgeCount:
    var leftBegin = 0
    while leftBegin < edgeCount:
      let midIndex = if leftBegin + width < edgeCount: leftBegin + width else: edgeCount
      let rightEnd = if leftBegin + width * 2 < edgeCount: leftBegin + width * 2 else: edgeCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        if compareSlices(inputData, wordStarts[leftPos], wordStarts[rightPos], prefixLength) <= 0:
          scratch[writePos] = wordStarts[leftPos]
          inc leftPos
        else:
          scratch[writePos] = wordStarts[rightPos]
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        scratch[writePos] = wordStarts[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        scratch[writePos] = wordStarts[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for copyIndex in 0 ..< edgeCount:
      wordStarts[copyIndex] = scratch[copyIndex]
    width = width * 2

proc findVertexPacked(prefixHigh, prefixLow: seq[int64], vertexCount: int,
                      targetHigh, targetLow: int64): int =
  var leftIndex = 0
  var rightIndex = vertexCount - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let midHigh = prefixHigh[midIndex]
    if midHigh < targetHigh:
      leftIndex = midIndex + 1
    elif midHigh > targetHigh:
      rightIndex = midIndex - 1
    else:
      let midLow = prefixLow[midIndex]
      if midLow < targetLow:
        leftIndex = midIndex + 1
      elif midLow > targetLow:
        rightIndex = midIndex - 1
      else:
        return midIndex
  result = -1

proc findVertexRaw(inputData: string, vertexStartPos: seq[int],
                   vertexCount, targetPos, prefixLength: int): int =
  var leftIndex = 0
  var rightIndex = vertexCount - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let diff = compareSlices(inputData, vertexStartPos[midIndex], targetPos, prefixLength)
    if diff < 0:
      leftIndex = midIndex + 1
    elif diff > 0:
      rightIndex = midIndex - 1
    else:
      return midIndex
  result = -1

proc writeOutput(reconstructedWord: string, totalLetters: int) =
  var outputBuffer = newString(0)
  for pos in 0 ..< totalLetters:
    outputBuffer.add(reconstructedWord[pos])
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  outputBuffer.add('\n')
  stdout.write(outputBuffer)
  outputBuffer.setLen(0)

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let totalLetters = nextInt(inputData, scanPos)
  let wordLength = nextInt(inputData, scanPos)
  let edgeCount = totalLetters - wordLength + 1
  let prefixLength = wordLength - 1

  var wordStarts = newSeq[int](edgeCount)
  for edgeIndex in 0 ..< edgeCount:
    wordStarts[edgeIndex] = nextWordStart(inputData, scanPos, wordLength)

  if prefixLength == 0:
    var singleWord = newString(totalLetters)
    for edgeIndex in 0 ..< edgeCount:
      singleWord[edgeIndex] = inputData[wordStarts[edgeIndex]]
    writeOutput(singleWord, totalLetters)
    return

  var isSorted = true
  for edgeIndex in 1 ..< edgeCount:
    if compareSlices(inputData, wordStarts[edgeIndex - 1], wordStarts[edgeIndex], prefixLength) > 0:
      isSorted = false
      break
  if not isSorted:
    sortWordStarts(inputData, wordStarts, edgeCount, prefixLength)

  let usePacked = prefixLength <= maxPackedLength
  let maxVertices = edgeCount + 1
  var prefixHigh = newSeq[int64](if usePacked: maxVertices else: 0)
  var prefixLow = newSeq[int64](if usePacked: maxVertices else: 0)
  var adjEnd = newSeq[int](maxVertices)
  var adjCursor = newSeq[int](maxVertices)
  var inDegree = newSeq[int](maxVertices)
  var outDegree = newSeq[int](maxVertices)
  var vertexStartPos = newSeq[int](maxVertices)
  var vertexLastChar = newSeq[char](maxVertices)

  var prefixVertexCount = 0
  for edgeIndex in 0 ..< edgeCount:
    let startPos = wordStarts[edgeIndex]
    var isNewVertex = prefixVertexCount == 0
    var curHigh: int64 = 0
    var curLow: int64 = 0
    if usePacked:
      packKey(inputData, startPos, prefixLength, curHigh, curLow)
      if not isNewVertex:
        isNewVertex = curHigh != prefixHigh[prefixVertexCount - 1] or
                      curLow != prefixLow[prefixVertexCount - 1]
    elif not isNewVertex:
      isNewVertex = compareSlices(inputData, startPos, vertexStartPos[prefixVertexCount - 1], prefixLength) != 0
    if isNewVertex:
      if usePacked:
        prefixHigh[prefixVertexCount] = curHigh
        prefixLow[prefixVertexCount] = curLow
      adjCursor[prefixVertexCount] = edgeIndex
      adjEnd[prefixVertexCount] = edgeIndex + 1
      vertexStartPos[prefixVertexCount] = startPos
      vertexLastChar[prefixVertexCount] = inputData[startPos + prefixLength - 1]
      outDegree[prefixVertexCount] = 1
      inc prefixVertexCount
    else:
      let curVertex = prefixVertexCount - 1
      adjEnd[curVertex] = edgeIndex + 1
      inc outDegree[curVertex]

  var edgeTarget = newSeq[int](edgeCount)
  var totalVertices = prefixVertexCount
  var sinkVertex = -1
  for edgeIndex in 0 ..< edgeCount:
    let suffixPos = wordStarts[edgeIndex] + 1
    var targetVertex: int
    if usePacked:
      var sufHigh: int64
      var sufLow: int64
      packKey(inputData, suffixPos, prefixLength, sufHigh, sufLow)
      targetVertex = findVertexPacked(prefixHigh, prefixLow, prefixVertexCount, sufHigh, sufLow)
    else:
      targetVertex = findVertexRaw(inputData, vertexStartPos, prefixVertexCount, suffixPos, prefixLength)
    if targetVertex < 0:
      if sinkVertex < 0:
        sinkVertex = totalVertices
        vertexStartPos[sinkVertex] = suffixPos
        vertexLastChar[sinkVertex] = inputData[suffixPos + prefixLength - 1]
        adjCursor[sinkVertex] = 0
        adjEnd[sinkVertex] = 0
        outDegree[sinkVertex] = 0
        inc totalVertices
      targetVertex = sinkVertex
    edgeTarget[edgeIndex] = targetVertex
    inc inDegree[targetVertex]

  var startVertex = 0
  for vertexIndex in 0 ..< totalVertices:
    if outDegree[vertexIndex] > inDegree[vertexIndex]:
      startVertex = vertexIndex
      break

  var nodeStack = newSeq[int](edgeCount + 2)
  var stackTop = 0
  nodeStack[stackTop] = startVertex
  inc stackTop

  var reconstructedWord = newString(totalLetters)
  var writeIndex = edgeCount - 1
  while stackTop > 0:
    let currentVertex = nodeStack[stackTop - 1]
    if adjCursor[currentVertex] < adjEnd[currentVertex]:
      let edgeIndex = adjCursor[currentVertex]
      adjCursor[currentVertex] = edgeIndex + 1
      nodeStack[stackTop] = edgeTarget[edgeIndex]
      inc stackTop
    else:
      dec stackTop
      if stackTop > 0:
        reconstructedWord[prefixLength + writeIndex] = vertexLastChar[currentVertex]
        dec writeIndex

  let startWordPos = vertexStartPos[startVertex]
  for offset in 0 ..< prefixLength:
    reconstructedWord[offset] = inputData[startWordPos + offset]

  writeOutput(reconstructedWord, totalLetters)

solve()
