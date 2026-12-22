{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  whitespaceCutoff = 32
  initialHashCapacity = 512
  hashOffsetBasis = 14695981039346656037'u64
  hashPrimeFactor = 1099511628211'u64
  targetAuthorName = "ORIZONDO"
  targetAuthorLength = 8

var
  inputBuffer = newString(readChunkBytes)
  inputLength = 0
  scanPos = 0
  outputBuffer = newStringOfCap(flushBlockBytes + 4096)

  hashSlots = newSeq[int](initialHashCapacity)
  touchedSlots: seq[int] = @[]

  authorStarts: seq[int] = @[]
  authorLengths: seq[int] = @[]
  authorDists: seq[int] = @[]
  authorPubHead: seq[int] = @[]
  authorOrder: seq[int] = @[]
  authorCount = 0
  targetAuthorId = -1

  pubStarts: seq[int] = @[]
  pubEnds: seq[int] = @[]
  pubVisited: seq[bool] = @[]
  pubAuthors: seq[int] = @[]

  authorPubIds: seq[int] = @[]
  authorPubNext: seq[int] = @[]

  bfsQueue: seq[int] = @[]

proc loadAllInput() =
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = readBuffer(stdin, addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputLength = totalRead
  inputBuffer.setLen(totalRead)

proc flushOutput() =
  var writtenTotal = 0
  let totalBytes = outputBuffer.len
  while writtenTotal < totalBytes:
    let wroteBytes = writeBuffer(stdout, addr outputBuffer[writtenTotal], totalBytes - writtenTotal)
    if wroteBytes <= 0:
      break
    writtenTotal += wroteBytes
  outputBuffer.setLen(0)

proc appendSlice(sliceStart: int, sliceLength: int) =
  let oldLength = outputBuffer.len
  outputBuffer.setLen(oldLength + sliceLength)
  if sliceLength > 0:
    copyMem(addr outputBuffer[oldLength], addr inputBuffer[sliceStart], sliceLength)

proc appendChar(character: char) =
  outputBuffer.add(character)

proc appendNonNegativeInt(numberValue: int) =
  if numberValue < 10:
    outputBuffer.add(chr(firstDigitCode + numberValue))
  elif numberValue < 100:
    outputBuffer.add(chr(firstDigitCode + (numberValue div 10)))
    outputBuffer.add(chr(firstDigitCode + (numberValue mod 10)))
  else:
    var digitChars: array[24, char]
    var digitCount = 0
    var remainingValue = numberValue
    while remainingValue > 0:
      digitChars[digitCount] = chr(firstDigitCode + (remainingValue mod 10))
      remainingValue = remainingValue div 10
      inc digitCount
    var reversePos = digitCount - 1
    while reversePos >= 0:
      outputBuffer.add(digitChars[reversePos])
      dec reversePos

proc skipWhitespace() =
  while scanPos < inputLength and ord(inputBuffer[scanPos]) <= whitespaceCutoff:
    inc scanPos

proc readNextInt(): int =
  skipWhitespace()
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = ord(inputBuffer[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  return parsedValue

proc computeSliceHash(sliceStart: int, sliceLength: int): uint64 =
  var hashValue = hashOffsetBasis
  let sliceEnd = sliceStart + sliceLength
  var cursorPos = sliceStart
  while cursorPos < sliceEnd:
    hashValue = (hashValue xor uint64(ord(inputBuffer[cursorPos]))) * hashPrimeFactor
    inc cursorPos
  hashValue = hashValue xor (hashValue shr 33)
  return hashValue

proc isTargetAuthor(sliceStart: int, sliceLength: int): bool =
  if sliceLength != targetAuthorLength:
    return false
  for i in 0 ..< targetAuthorLength:
    if inputBuffer[sliceStart + i] != targetAuthorName[i]:
      return false
  return true

proc slicesEqual(firstStart: int, firstLength: int, secondStart: int, secondLength: int): bool =
  if firstLength != secondLength:
    return false
  for i in 0 ..< firstLength:
    if inputBuffer[firstStart + i] != inputBuffer[secondStart + i]:
      return false
  return true

proc growHashTable() =
  let newCapacity = hashSlots.len * 2
  let newMask = newCapacity - 1
  hashSlots.setLen(newCapacity)
  for i in 0 ..< newCapacity:
    hashSlots[i] = 0
  touchedSlots.setLen(0)
  var idIndex = 0
  while idIndex < authorCount:
    let rawHash = computeSliceHash(authorStarts[idIndex], authorLengths[idIndex])
    var slotPos = int(rawHash and uint64(newMask))
    while hashSlots[slotPos] != 0:
      slotPos = (slotPos + 1) and newMask
    hashSlots[slotPos] = idIndex + 1
    touchedSlots.add(slotPos)
    inc idIndex

proc internAuthor(sliceStart: int, sliceLength: int): int =
  if authorCount * 2 >= hashSlots.len:
    growHashTable()
  let slotMask = hashSlots.len - 1
  let rawHash = computeSliceHash(sliceStart, sliceLength)
  var slotPos = int(rawHash and uint64(slotMask))
  while true:
    let entryValue = hashSlots[slotPos]
    if entryValue == 0:
      break
    let candidateId = entryValue - 1
    if slicesEqual(authorStarts[candidateId], authorLengths[candidateId], sliceStart, sliceLength):
      return candidateId
    slotPos = (slotPos + 1) and slotMask
  let assignedId = authorCount
  inc authorCount
  if assignedId == authorStarts.len:
    authorStarts.add(sliceStart)
    authorLengths.add(sliceLength)
    authorDists.add(-1)
    authorPubHead.add(-1)
    authorOrder.add(assignedId)
  else:
    authorStarts[assignedId] = sliceStart
    authorLengths[assignedId] = sliceLength
    authorDists[assignedId] = -1
    authorPubHead[assignedId] = -1
    authorOrder[assignedId] = assignedId
  hashSlots[slotPos] = assignedId + 1
  touchedSlots.add(slotPos)
  if targetAuthorId < 0 and isTargetAuthor(sliceStart, sliceLength):
    targetAuthorId = assignedId
  return assignedId

proc resetCaseState() =
  for i in 0 ..< touchedSlots.len:
    hashSlots[touchedSlots[i]] = 0
  touchedSlots.setLen(0)
  authorCount = 0
  targetAuthorId = -1
  pubStarts.setLen(0)
  pubEnds.setLen(0)
  pubVisited.setLen(0)
  pubAuthors.setLen(0)
  authorPubIds.setLen(0)
  authorPubNext.setLen(0)

proc isAuthorBefore(leftId: int, rightId: int): bool =
  let leftStart = authorStarts[leftId]
  let rightStart = authorStarts[rightId]
  let leftLength = authorLengths[leftId]
  let rightLength = authorLengths[rightId]
  let sharedLength = if leftLength < rightLength: leftLength else: rightLength
  var offsetPos = 0
  while offsetPos < sharedLength:
    let leftByte = ord(inputBuffer[leftStart + offsetPos])
    let rightByte = ord(inputBuffer[rightStart + offsetPos])
    if leftByte != rightByte:
      return leftByte < rightByte
    inc offsetPos
  return leftLength < rightLength

proc siftDown(heapRoot: int, heapSize: int) =
  var parentPos = heapRoot
  while true:
    var largestPos = parentPos
    let leftChildPos = parentPos * 2 + 1
    let rightChildPos = leftChildPos + 1
    if leftChildPos < heapSize and isAuthorBefore(authorOrder[largestPos], authorOrder[leftChildPos]):
      largestPos = leftChildPos
    if rightChildPos < heapSize and isAuthorBefore(authorOrder[largestPos], authorOrder[rightChildPos]):
      largestPos = rightChildPos
    if largestPos == parentPos:
      break
    swap(authorOrder[parentPos], authorOrder[largestPos])
    parentPos = largestPos

proc sortAuthorOrder() =
  if authorCount <= 1:
    return
  var startRoot = (authorCount div 2) - 1
  while startRoot >= 0:
    siftDown(startRoot, authorCount)
    dec startRoot
  var unsortedEnd = authorCount - 1
  while unsortedEnd > 0:
    swap(authorOrder[0], authorOrder[unsortedEnd])
    siftDown(0, unsortedEnd)
    dec unsortedEnd

proc computeDistances() =
  if targetAuthorId < 0:
    return
  if bfsQueue.len < authorCount:
    bfsQueue.setLen(authorCount)
  var queueHead = 0
  var queueTail = 0
  authorDists[targetAuthorId] = 0
  bfsQueue[queueTail] = targetAuthorId
  inc queueTail
  while queueHead < queueTail:
    let currentAuthor = bfsQueue[queueHead]
    inc queueHead
    let nextDist = authorDists[currentAuthor] + 1
    var edgeIndex = authorPubHead[currentAuthor]
    while edgeIndex >= 0:
      let pubIndex = authorPubIds[edgeIndex]
      if not pubVisited[pubIndex]:
        pubVisited[pubIndex] = true
        let pubBegin = pubStarts[pubIndex]
        let pubStop = pubEnds[pubIndex]
        var memberPos = pubBegin
        while memberPos < pubStop:
          let neighborAuthor = pubAuthors[memberPos]
          if authorDists[neighborAuthor] < 0:
            authorDists[neighborAuthor] = nextDist
            bfsQueue[queueTail] = neighborAuthor
            inc queueTail
          inc memberPos
      edgeIndex = authorPubNext[edgeIndex]

proc solveAllCases() =
  loadAllInput()
  if inputLength == 0:
    return
  let caseCount = readNextInt()
  var caseIndex = 0
  while caseIndex < caseCount:
    resetCaseState()
    let pubCount = readNextInt()
    var pubIndex = 0
    while pubIndex < pubCount:
      skipWhitespace()
      if scanPos >= inputLength:
        break
      let pubStartPos = pubAuthors.len
      while scanPos < inputLength:
        while scanPos < inputLength and (inputBuffer[scanPos] == ' ' or inputBuffer[scanPos] == '\t'):
          inc scanPos
        if scanPos >= inputLength or inputBuffer[scanPos] == '\n' or inputBuffer[scanPos] == '\r':
          break
        let tokenStart = scanPos
        while scanPos < inputLength and ord(inputBuffer[scanPos]) > whitespaceCutoff:
          inc scanPos
        let tokenLength = scanPos - tokenStart
        let authorId = internAuthor(tokenStart, tokenLength)
        pubAuthors.add(authorId)
        let edgeIndex = authorPubIds.len
        authorPubIds.add(pubIndex)
        authorPubNext.add(authorPubHead[authorId])
        authorPubHead[authorId] = edgeIndex
      pubStarts.add(pubStartPos)
      pubEnds.add(pubAuthors.len)
      pubVisited.add(false)
      inc pubIndex
    computeDistances()
    sortAuthorOrder()
    var outIndex = 0
    while outIndex < authorCount:
      if outIndex > 0:
        appendChar(' ')
      let authorId = authorOrder[outIndex]
      appendSlice(authorStarts[authorId], authorLengths[authorId])
      let distValue = authorDists[authorId]
      if distValue >= 0:
        appendChar(' ')
        appendNonNegativeInt(distValue)
      if outputBuffer.len >= flushBlockBytes:
        flushOutput()
      inc outIndex
    appendChar('\n')
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
    inc caseIndex
  if outputBuffer.len > 0:
    flushOutput()

solveAllCases()
