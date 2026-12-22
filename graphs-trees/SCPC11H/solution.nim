{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxDolls = 500
  bitWordCount = 8
  fullWordMask = 0xFFFFFFFFFFFFFFFF'u64
  deBruijnMul = 0x022fdd63cc95386d'u64
  shellGaps = [301, 132, 57, 23, 10, 4, 1]
  deBruijnTable = [
    0, 1, 2, 53, 3, 7, 54, 27, 4, 38, 41, 8, 34, 55, 48, 28,
    62, 5, 39, 46, 44, 42, 22, 9, 24, 35, 59, 56, 49, 18, 29, 11,
    63, 52, 6, 26, 37, 40, 33, 47, 61, 45, 43, 21, 23, 58, 17, 10,
    51, 25, 36, 32, 60, 20, 57, 16, 50, 31, 19, 15, 30, 14, 13, 12
  ]

type
  Doll = object
    width: int32
    length: int32
    height: int32

var
  dolls: array[maxDolls, Doll]
  adjBits: array[maxDolls, array[bitWordCount, uint64]]
  matchLeft: array[maxDolls, int32]
  matchRight: array[maxDolls, int32]
  distLeft: array[maxDolls, int32]
  bfsQueue: array[maxDolls, int32]
  allRightMask: array[bitWordCount, uint64]
  freeRight: array[bitWordCount, uint64]
  unvisitedRight: array[bitWordCount, uint64]
  liveMatchedRight: array[bitWordCount, uint64]

proc nextInt(inputData: string; scanPos: var int; value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let currentChar = inputData[scanPos]
    if currentChar >= '0' and currentChar <= '9':
      break
    scanPos += 1
  if scanPos >= dataLen:
    return false
  var parsed = 0
  while scanPos < dataLen:
    let currentChar = inputData[scanPos]
    if currentChar < '0' or currentChar > '9':
      break
    parsed = parsed * 10 + (int(currentChar) - firstDigitValue)
    scanPos += 1
  value = parsed
  true

proc lowestBitIndex(isolatedBit: uint64): int {.inline.} =
  deBruijnTable[int((isolatedBit * deBruijnMul) shr 58)]

proc dollComesBefore(leftDoll: Doll; rightDoll: Doll): bool {.inline.} =
  if leftDoll.width != rightDoll.width:
    return leftDoll.width < rightDoll.width
  if leftDoll.length != rightDoll.length:
    return leftDoll.length < rightDoll.length
  leftDoll.height < rightDoll.height

proc sortDolls(dollCount: int) =
  for gap in shellGaps:
    if gap >= dollCount:
      continue
    var insertIdx = gap
    while insertIdx < dollCount:
      let keyDoll = dolls[insertIdx]
      var shiftIdx = insertIdx
      while shiftIdx >= gap and dollComesBefore(keyDoll, dolls[shiftIdx - gap]):
        dolls[shiftIdx] = dolls[shiftIdx - gap]
        shiftIdx -= gap
      dolls[shiftIdx] = keyDoll
      insertIdx += 1

proc dfsAugment(leftIdx: int; wordLimit: int): bool =
  for wordIdx in 0 ..< wordLimit:
    let directCandidates = adjBits[leftIdx][wordIdx] and freeRight[wordIdx]
    if directCandidates != 0'u64:
      let isolatedBit = directCandidates and (0'u64 - directCandidates)
      let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
      freeRight[wordIdx] = freeRight[wordIdx] xor isolatedBit
      matchLeft[leftIdx] = int32(rightIdx)
      matchRight[rightIdx] = int32(leftIdx)
      distLeft[leftIdx] = -1
      return true
  let nextDist = distLeft[leftIdx] + 1
  for wordIdx in 0 ..< wordLimit:
    var candidates = adjBits[leftIdx][wordIdx] and liveMatchedRight[wordIdx]
    while candidates != 0'u64:
      let isolatedBit = candidates and (0'u64 - candidates)
      candidates = candidates xor isolatedBit
      let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
      let pairedLeft = int(matchRight[rightIdx])
      if distLeft[pairedLeft] == nextDist:
        if dfsAugment(pairedLeft, wordLimit):
          liveMatchedRight[wordIdx] = liveMatchedRight[wordIdx] xor isolatedBit
          matchLeft[leftIdx] = int32(rightIdx)
          matchRight[rightIdx] = int32(leftIdx)
          distLeft[leftIdx] = -1
          return true
        liveMatchedRight[wordIdx] = liveMatchedRight[wordIdx] xor isolatedBit
  distLeft[leftIdx] = -1
  false

proc solveCase(dollCount: int): int =
  if dollCount <= 1:
    return dollCount
  sortDolls(dollCount)
  let wordLimit = (dollCount + 63) shr 6
  for wordIdx in 0 ..< wordLimit:
    allRightMask[wordIdx] = fullWordMask
  let tailBits = dollCount and 63
  if tailBits != 0:
    allRightMask[wordLimit - 1] = (1'u64 shl tailBits) - 1'u64
  for wordIdx in 0 ..< wordLimit:
    freeRight[wordIdx] = allRightMask[wordIdx]
  for leftIdx in 0 ..< dollCount:
    matchLeft[leftIdx] = -1
    matchRight[leftIdx] = -1
    for wordIdx in 0 ..< wordLimit:
      adjBits[leftIdx][wordIdx] = 0'u64
  for firstIdx in 0 ..< dollCount:
    let firstDoll = dolls[firstIdx]
    let firstWidth = firstDoll.width
    let firstLength = firstDoll.length
    let firstHeight = firstDoll.height
    var secondIdx = firstIdx + 1
    while secondIdx < dollCount and dolls[secondIdx].width == firstWidth:
      secondIdx += 1
    while secondIdx < dollCount:
      let secondDoll = dolls[secondIdx]
      if firstLength < secondDoll.length and firstHeight < secondDoll.height:
        let wordIdx = secondIdx shr 6
        adjBits[firstIdx][wordIdx] =
          adjBits[firstIdx][wordIdx] or (1'u64 shl (secondIdx and 63))
      secondIdx += 1
  var matchedCount = 0
  for leftIdx in 0 ..< dollCount:
    for wordIdx in 0 ..< wordLimit:
      let candidates = adjBits[leftIdx][wordIdx] and freeRight[wordIdx]
      if candidates != 0'u64:
        let isolatedBit = candidates and (0'u64 - candidates)
        let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
        freeRight[wordIdx] = freeRight[wordIdx] xor isolatedBit
        matchLeft[leftIdx] = int32(rightIdx)
        matchRight[rightIdx] = int32(leftIdx)
        matchedCount += 1
        break
  while true:
    var queueHead = 0
    var queueTail = 0
    for wordIdx in 0 ..< wordLimit:
      unvisitedRight[wordIdx] = allRightMask[wordIdx]
      liveMatchedRight[wordIdx] = 0'u64
    for leftIdx in 0 ..< dollCount:
      if matchLeft[leftIdx] == -1:
        distLeft[leftIdx] = 0
        bfsQueue[queueTail] = int32(leftIdx)
        queueTail += 1
      else:
        distLeft[leftIdx] = -1
    var foundAugmenting = false
    var targetDist = dollCount + 1
    while queueHead < queueTail:
      let leftIdx = int(bfsQueue[queueHead])
      queueHead += 1
      let nextDist = distLeft[leftIdx] + 1
      if nextDist > targetDist:
        break
      for wordIdx in 0 ..< wordLimit:
        var candidates = adjBits[leftIdx][wordIdx] and unvisitedRight[wordIdx]
        while candidates != 0'u64:
          let isolatedBit = candidates and (0'u64 - candidates)
          candidates = candidates xor isolatedBit
          unvisitedRight[wordIdx] = unvisitedRight[wordIdx] xor isolatedBit
          let rightIdx = (wordIdx shl 6) + lowestBitIndex(isolatedBit)
          let pairedLeft = int(matchRight[rightIdx])
          if pairedLeft == -1:
            foundAugmenting = true
            targetDist = nextDist
          elif nextDist < targetDist and distLeft[pairedLeft] == -1:
            distLeft[pairedLeft] = nextDist
            bfsQueue[queueTail] = int32(pairedLeft)
            queueTail += 1
    if not foundAugmenting:
      break
    for queueIdx in 0 ..< queueTail:
      let leftIdx = int(bfsQueue[queueIdx])
      if distLeft[leftIdx] > 0:
        let pairedRight = int(matchLeft[leftIdx])
        let wordIdx = pairedRight shr 6
        liveMatchedRight[wordIdx] =
          liveMatchedRight[wordIdx] or (1'u64 shl (pairedRight and 63))
    for leftIdx in 0 ..< dollCount:
      if matchLeft[leftIdx] == -1:
        if dfsAugment(leftIdx, wordLimit):
          matchedCount += 1
  dollCount - matchedCount

proc main() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')
  var scanPos = 0
  var dollCount = 0
  var outputBuffer = ""
  while nextInt(inputData, scanPos, dollCount):
    if dollCount == 0:
      break
    for dollIdx in 0 ..< dollCount:
      var widthVal = 0
      var lengthVal = 0
      var heightVal = 0
      discard nextInt(inputData, scanPos, widthVal)
      discard nextInt(inputData, scanPos, lengthVal)
      discard nextInt(inputData, scanPos, heightVal)
      dolls[dollIdx] = Doll(
        width: int32(widthVal),
        length: int32(lengthVal),
        height: int32(heightVal)
      )
    let outerCount = solveCase(dollCount)
    outputBuffer.add($outerCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
