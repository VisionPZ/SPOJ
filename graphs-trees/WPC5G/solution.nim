{.push checks: off.}
{.passC: "-O3".}

const
  maxMemberId = 1000000
  maxCivilians = 500
  maxPerList = 50
  maxSlots = maxCivilians * maxPerList + 1
  maxListEntries = maxCivilians * maxPerList + 1
  maxWords = (maxCivilians + 63) shr 6
  maxEdges = 65536
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  noMatch = -1'i32
  unvisitedLevel = -1'i32

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  orgSlot: array[maxMemberId + 1, int32]
  mpSlot: array[maxMemberId + 1, int32]
  orgMasks: array[maxSlots, array[maxWords, uint64]]
  mpMasks: array[maxSlots, array[maxWords, uint64]]
  orgSlotCount: int
  mpSlotCount: int
  hateList: array[maxListEntries, int32]
  loveList: array[maxListEntries, int32]
  rightHateStart: array[maxCivilians, int32]
  rightHateEnd: array[maxCivilians, int32]
  rightLoveStart: array[maxCivilians, int32]
  rightLoveEnd: array[maxCivilians, int32]
  hateListLen: int
  loveListLen: int
  conflictMask: array[maxWords, uint64]
  headLeft: array[maxCivilians, int32]
  edgeTo: array[maxEdges, int16]
  edgeNext: array[maxEdges, int32]
  edgeCount: int
  matchLeft: array[maxCivilians, int32]
  matchRight: array[maxCivilians, int32]
  levelLeft: array[maxCivilians, int32]
  queueLeft: array[maxCivilians, int32]
  shortestLevel: int32

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readGroupChar(groupChar: var char): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      groupChar = ch
      return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var negative = false
  if ch == '-':
    negative = true
    if not nextByte(ch):
      return false
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if negative:
    parsed = -acc
  else:
    parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc addEdge(leftIdx: int, rightIdx: int) {.inline.} =
  inc edgeCount
  edgeTo[edgeCount] = int16(rightIdx)
  edgeNext[edgeCount] = headLeft[leftIdx]
  headLeft[leftIdx] = int32(edgeCount)

proc buildLevels(leftCount: int): bool =
  var queueHead = 0
  var queueTail = 0
  shortestLevel = int32(maxCivilians + 1)
  for leftIdx in 0 .. leftCount - 1:
    if matchLeft[leftIdx] == noMatch:
      levelLeft[leftIdx] = 0'i32
      queueLeft[queueTail] = int32(leftIdx)
      inc queueTail
    else:
      levelLeft[leftIdx] = unvisitedLevel
  var foundAugment = false
  while queueHead < queueTail:
    let currLeft = int(queueLeft[queueHead])
    inc queueHead
    let currLevel = levelLeft[currLeft]
    if currLevel >= shortestLevel:
      continue
    var edgeIdx = headLeft[currLeft]
    while edgeIdx != 0'i32:
      let rightIdx = int(edgeTo[edgeIdx])
      let pairedLeft = int(matchRight[rightIdx])
      if pairedLeft == noMatch:
        if currLevel + 1'i32 < shortestLevel:
          shortestLevel = currLevel + 1'i32
        foundAugment = true
      elif levelLeft[pairedLeft] == unvisitedLevel:
        levelLeft[pairedLeft] = currLevel + 1'i32
        queueLeft[queueTail] = int32(pairedLeft)
        inc queueTail
      edgeIdx = edgeNext[edgeIdx]
  return foundAugment

proc tryAugment(currLeft: int): bool =
  let currLevel = levelLeft[currLeft]
  var edgeIdx = headLeft[currLeft]
  while edgeIdx != 0'i32:
    let rightIdx = int(edgeTo[edgeIdx])
    let pairedLeft = int(matchRight[rightIdx])
    if pairedLeft == noMatch:
      if currLevel + 1'i32 == shortestLevel:
        matchLeft[currLeft] = int32(rightIdx)
        matchRight[rightIdx] = int32(currLeft)
        return true
    elif levelLeft[pairedLeft] == currLevel + 1'i32:
      if tryAugment(pairedLeft):
        matchLeft[currLeft] = int32(rightIdx)
        matchRight[rightIdx] = int32(currLeft)
        return true
    edgeIdx = edgeNext[edgeIdx]
  levelLeft[currLeft] = unvisitedLevel
  return false

proc maxMatching(leftCount: int, rightCount: int): int =
  for leftIdx in 0 .. leftCount - 1:
    matchLeft[leftIdx] = noMatch
  for rightIdx in 0 .. rightCount - 1:
    matchRight[rightIdx] = noMatch
  var matchedCount = 0
  while buildLevels(leftCount):
    for leftIdx in 0 .. leftCount - 1:
      if matchLeft[leftIdx] == noMatch:
        if tryAugment(leftIdx):
          inc matchedCount
  return matchedCount

proc solve() =
  var organizerCount = 0
  var parliamentCount = 0
  var civilianCount = 0
  if not readNextInt(organizerCount):
    return
  if not readNextInt(parliamentCount):
    return
  if not readNextInt(civilianCount):
    return
  var leftCount = 0
  var rightCount = 0
  for civilianIdx in 0 .. civilianCount - 1:
    var groupChar = '\0'
    if not readGroupChar(groupChar):
      break
    if groupChar == 'A':
      let wordIdx = leftCount shr 6
      let bitMask = 1'u64 shl (leftCount and 63)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        var slot = int(orgSlot[memberId])
        if slot == 0:
          inc orgSlotCount
          slot = orgSlotCount
          orgSlot[memberId] = int32(slot)
        orgMasks[slot][wordIdx] = orgMasks[slot][wordIdx] or bitMask
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        var slot = int(mpSlot[memberId])
        if slot == 0:
          inc mpSlotCount
          slot = mpSlotCount
          mpSlot[memberId] = int32(slot)
        mpMasks[slot][wordIdx] = mpMasks[slot][wordIdx] or bitMask
      inc leftCount
    else:
      rightLoveStart[rightCount] = int32(loveListLen)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        loveList[loveListLen] = int32(memberId)
        inc loveListLen
      rightLoveEnd[rightCount] = int32(loveListLen)
      rightHateStart[rightCount] = int32(hateListLen)
      while true:
        var memberId = 0
        discard readNextInt(memberId)
        if memberId == -1:
          break
        hateList[hateListLen] = int32(memberId)
        inc hateListLen
      rightHateEnd[rightCount] = int32(hateListLen)
      inc rightCount
  var matchedCount = 0
  if leftCount > 0 and rightCount > 0:
    let wordCount = (leftCount + 63) shr 6
    for rightIdx in 0 .. rightCount - 1:
      for wordIdx in 0 .. wordCount - 1:
        conflictMask[wordIdx] = 0'u64
      for entryIdx in rightHateStart[rightIdx] .. rightHateEnd[rightIdx] - 1:
        let slot = int(orgSlot[hateList[entryIdx]])
        if slot != 0:
          for wordIdx in 0 .. wordCount - 1:
            conflictMask[wordIdx] = conflictMask[wordIdx] or orgMasks[slot][wordIdx]
      for entryIdx in rightLoveStart[rightIdx] .. rightLoveEnd[rightIdx] - 1:
        let slot = int(mpSlot[loveList[entryIdx]])
        if slot != 0:
          for wordIdx in 0 .. wordCount - 1:
            conflictMask[wordIdx] = conflictMask[wordIdx] or mpMasks[slot][wordIdx]
      for wordIdx in 0 .. wordCount - 1:
        var bits = conflictMask[wordIdx]
        if bits != 0'u64:
          let baseLeft = wordIdx shl 6
          var bitOffset = 0
          while bits != 0'u64:
            if (bits and 1'u64) != 0'u64:
              addEdge(baseLeft + bitOffset, rightIdx)
            bits = bits shr 1
            inc bitOffset
    matchedCount = maxMatching(leftCount, rightCount)
  writeIntLine(civilianCount - matchedCount)
  flushOutput()

solve()
