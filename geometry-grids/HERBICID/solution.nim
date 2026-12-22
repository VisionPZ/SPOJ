{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxWeeds = 1005
  bitWords = 16
  firstDigitCode = 48
  lastDigitCode = 57
  minusCode = 45
  plusCode = 43

type
  PointRec = object
    coordX: int32
    coordY: int32
    origIdx: int32

  SlopeRec = object
    slope: float64
    idx: int32

proc popcount64(value: uint64): cint {.importc: "__builtin_popcountll", nodecl.}

var
  inputBuf = newString(readChunkBytes)
  inputPos = 0
  inputLen = 0
  outputBuf = newString(flushBlockBytes)
  outputPos = 0
  numBuf: array[32, char]

  rawPoints: array[maxWeeds, PointRec]
  pointScratch: array[maxWeeds, PointRec]
  sortedX: array[maxWeeds, int32]
  sortedY: array[maxWeeds, int32]
  origToSorted: array[maxWeeds, int32]
  sameXBelow: array[maxWeeds, int32]
  xStart: array[maxWeeds, int32]
  rowStamp: array[maxWeeds, int32]
  currentStamp: int32 = 0

  belowCount: array[maxWeeds * maxWeeds, uint16]
  onEdgeCount: array[maxWeeds * maxWeeds, uint16]
  polyVerts: array[maxWeeds, int32]
  slopeItems: array[maxWeeds, SlopeRec]
  slopeScratch: array[maxWeeds, SlopeRec]

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc ensureOutputSpace(needed: int) =
  if outputPos + needed > flushBlockBytes:
    flushOutput()

proc writeCaseHeader(caseIdx: int) =
  ensureOutputSpace(32)
  outputBuf[outputPos] = 'C'
  outputBuf[outputPos + 1] = 'a'
  outputBuf[outputPos + 2] = 's'
  outputBuf[outputPos + 3] = 'e'
  outputBuf[outputPos + 4] = ' '
  outputBuf[outputPos + 5] = '#'
  outputPos += 6
  var value = caseIdx
  var len = 0
  while value > 0:
    numBuf[len] = chr(firstDigitCode + (value - (value div 10) * 10))
    value = value div 10
    inc len
  for i in countdown(len - 1, 0):
    outputBuf[outputPos] = numBuf[i]
    inc outputPos
  outputBuf[outputPos] = ':'
  outputBuf[outputPos + 1] = '\n'
  outputPos += 2

proc writeIntLine(value: int) =
  ensureOutputSpace(24)
  var cur = value
  if cur == 0:
    outputBuf[outputPos] = '0'
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  if cur < 0:
    outputBuf[outputPos] = '-'
    inc outputPos
    cur = -cur
  var len = 0
  while cur > 0:
    let nextVal = cur div 10
    numBuf[len] = chr(firstDigitCode + (cur - nextVal * 10))
    cur = nextVal
    inc len
  for i in countdown(len - 1, 0):
    outputBuf[outputPos] = numBuf[i]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc nextByte(): int =
  if inputPos >= inputLen:
    inputLen = stdin.readBuffer(addr inputBuf[0], readChunkBytes)
    inputPos = 0
    if inputLen <= 0:
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc nextInt(outVal: var int): bool =
  var ch = nextByte()
  while ch >= 0 and ch != minusCode and ch != plusCode and (ch < firstDigitCode or ch > lastDigitCode):
    ch = nextByte()
  if ch < 0:
    return false
  var negative = false
  if ch == minusCode:
    negative = true
    ch = nextByte()
  elif ch == plusCode:
    ch = nextByte()
  var value = 0
  while ch >= firstDigitCode and ch <= lastDigitCode:
    value = value * 10 + (ch - firstDigitCode)
    ch = nextByte()
  if negative:
    value = -value
  outVal = value
  result = true

proc sortPoints(pointCount: int) =
  var width = 1
  while width < pointCount:
    var leftBegin = 0
    while leftBegin < pointCount:
      let midIndex = if leftBegin + width < pointCount: leftBegin + width else: pointCount
      let rightEnd = if leftBegin + width * 2 < pointCount: leftBegin + width * 2 else: pointCount
      var leftPos = leftBegin
      var rightPos = midIndex
      var writePos = leftBegin
      while leftPos < midIndex and rightPos < rightEnd:
        let leftPt = rawPoints[leftPos]
        let rightPt = rawPoints[rightPos]
        if leftPt.coordX < rightPt.coordX or
           (leftPt.coordX == rightPt.coordX and leftPt.coordY <= rightPt.coordY):
          pointScratch[writePos] = leftPt
          inc leftPos
        else:
          pointScratch[writePos] = rightPt
          inc rightPos
        inc writePos
      while leftPos < midIndex:
        pointScratch[writePos] = rawPoints[leftPos]
        inc leftPos
        inc writePos
      while rightPos < rightEnd:
        pointScratch[writePos] = rawPoints[rightPos]
        inc rightPos
        inc writePos
      leftBegin = rightEnd
    for idx in 0 ..< pointCount:
      rawPoints[idx] = pointScratch[idx]
    width = width shl 1

proc sortSlopeItems(itemCount: int): bool =
  var width = 1
  var inMain = true
  while width < itemCount:
    var leftBegin = 0
    if inMain:
      while leftBegin < itemCount:
        let midIndex = if leftBegin + width < itemCount: leftBegin + width else: itemCount
        let rightEnd = if leftBegin + width * 2 < itemCount: leftBegin + width * 2 else: itemCount
        var leftPos = leftBegin
        var rightPos = midIndex
        var writePos = leftBegin
        while leftPos < midIndex and rightPos < rightEnd:
          if slopeItems[leftPos].slope <= slopeItems[rightPos].slope:
            slopeScratch[writePos] = slopeItems[leftPos]
            inc leftPos
          else:
            slopeScratch[writePos] = slopeItems[rightPos]
            inc rightPos
          inc writePos
        while leftPos < midIndex:
          slopeScratch[writePos] = slopeItems[leftPos]
          inc leftPos
          inc writePos
        while rightPos < rightEnd:
          slopeScratch[writePos] = slopeItems[rightPos]
          inc rightPos
          inc writePos
        leftBegin = rightEnd
    else:
      while leftBegin < itemCount:
        let midIndex = if leftBegin + width < itemCount: leftBegin + width else: itemCount
        let rightEnd = if leftBegin + width * 2 < itemCount: leftBegin + width * 2 else: itemCount
        var leftPos = leftBegin
        var rightPos = midIndex
        var writePos = leftBegin
        while leftPos < midIndex and rightPos < rightEnd:
          if slopeScratch[leftPos].slope <= slopeScratch[rightPos].slope:
            slopeItems[writePos] = slopeScratch[leftPos]
            inc leftPos
          else:
            slopeItems[writePos] = slopeScratch[rightPos]
            inc rightPos
          inc writePos
        while leftPos < midIndex:
          slopeItems[writePos] = slopeScratch[leftPos]
          inc leftPos
          inc writePos
        while rightPos < rightEnd:
          slopeItems[writePos] = slopeScratch[rightPos]
          inc rightPos
          inc writePos
        leftBegin = rightEnd
    inMain = not inMain
    width = width shl 1
  result = inMain

proc ensureRow(leftIdx, weedCount: int) =
  if rowStamp[leftIdx] == currentStamp:
    return
  rowStamp[leftIdx] = currentStamp
  let originX = sortedX[leftIdx]
  let originY = sortedY[leftIdx]
  var itemCount = 0
  for rightIdx in leftIdx + 1 ..< weedCount:
    let dx = sortedX[rightIdx] - originX
    if dx > 0:
      let dy = sortedY[rightIdx] - originY
      slopeItems[itemCount] = SlopeRec(slope: float64(dy) / float64(dx), idx: int32(rightIdx))
      inc itemCount
  if itemCount == 0:
    return
  let inMain = sortSlopeItems(itemCount)
  if not inMain:
    for idx in 0 ..< itemCount:
      slopeItems[idx] = slopeScratch[idx]
  var seenBits: array[bitWords, uint64]
  let rowBase = leftIdx * weedCount
  var groupStart = 0
  while groupStart < itemCount:
    let groupSlope = slopeItems[groupStart].slope
    var groupEnd = groupStart + 1
    while groupEnd < itemCount and slopeItems[groupEnd].slope == groupSlope:
      inc groupEnd
    for pos in groupStart ..< groupEnd:
      let targetIdx = int(slopeItems[pos].idx)
      let limitIdx = int(xStart[targetIdx])
      let fullWords = limitIdx shr 6
      let tailBits = limitIdx and 63
      var strictCnt = 0
      for wordIdx in 0 ..< fullWords:
        strictCnt += int(popcount64(seenBits[wordIdx]))
      if tailBits > 0:
        let tailMask = (1'u64 shl tailBits) - 1'u64
        strictCnt += int(popcount64(seenBits[fullWords] and tailMask))
      belowCount[rowBase + targetIdx] = uint16(strictCnt)
      onEdgeCount[rowBase + targetIdx] = uint16(pos - groupStart)
    for pos in groupStart ..< groupEnd:
      let targetIdx = int(slopeItems[pos].idx)
      let wordIdx = targetIdx shr 6
      seenBits[wordIdx] = seenBits[wordIdx] or (1'u64 shl (targetIdx and 63))
    groupStart = groupEnd

proc halfPlane(dx, dy: int64): int =
  if dy < 0 or (dy == 0 and dx > 0): 1 else: 0

proc countCoveredWeeds(polyLen, weedCount: int): int =
  var signedArea2: int64 = 0
  var prevVert = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let currVert = int(polyVerts[i])
    signedArea2 += int64(sortedX[prevVert]) * int64(sortedY[currVert]) -
                   int64(sortedY[prevVert]) * int64(sortedX[currVert])
    prevVert = currVert
  if signedArea2 < 0:
    var leftPos = 0
    var rightPos = polyLen - 1
    while leftPos < rightPos:
      let tempVert = polyVerts[leftPos]
      polyVerts[leftPos] = polyVerts[rightPos]
      polyVerts[rightPos] = tempVert
      inc leftPos
      dec rightPos

  var totalCovered = 0
  var edgeStart = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let edgeEnd = int(polyVerts[i])
    let startX = sortedX[edgeStart]
    let startY = sortedY[edgeStart]
    let endX = sortedX[edgeEnd]
    let endY = sortedY[edgeEnd]
    if startX < endX:
      ensureRow(edgeStart, weedCount)
      let flatIdx = edgeStart * weedCount + edgeEnd
      totalCovered -= int(sameXBelow[edgeStart]) + int(belowCount[flatIdx])
      if endY > startY:
        dec totalCovered
    elif startX > endX:
      ensureRow(edgeEnd, weedCount)
      let flatIdx = edgeEnd * weedCount + edgeStart
      totalCovered += int(sameXBelow[edgeEnd]) + int(belowCount[flatIdx]) + int(onEdgeCount[flatIdx])
      if startY > endY:
        inc totalCovered
    else:
      if endY > startY:
        totalCovered += edgeEnd - edgeStart - 1
    edgeStart = edgeEnd

  var backVert = int(polyVerts[polyLen - 2])
  var midVert = int(polyVerts[polyLen - 1])
  for i in 0 ..< polyLen:
    let fwdVert = int(polyVerts[i])
    let ax = int64(sortedX[backVert] - sortedX[midVert])
    let ay = int64(sortedY[backVert] - sortedY[midVert])
    let bx = int64(sortedX[fwdVert] - sortedX[midVert])
    let by = int64(sortedY[fwdVert] - sortedY[midVert])
    let halfA = halfPlane(ax, ay)
    let halfB = halfPlane(bx, by)
    let dInside = (halfB == 1 and halfA == 0) or
                  (halfB == halfA and (bx * ay - by * ax) < 0)
    if not dInside:
      inc totalCovered
    backVert = midVert
    midVert = fwdVert

  result = totalCovered

proc solve() =
  var testCount = 0
  if not nextInt(testCount):
    return
  for caseIdx in 1 .. testCount:
    var weedCount = 0
    if not nextInt(weedCount):
      break
    for idx in 0 ..< weedCount:
      var wx = 0
      var wy = 0
      discard nextInt(wx)
      discard nextInt(wy)
      rawPoints[idx] = PointRec(coordX: int32(wx), coordY: int32(wy), origIdx: int32(idx))
    sortPoints(weedCount)
    var runStart = 0
    for idx in 0 ..< weedCount:
      sortedX[idx] = rawPoints[idx].coordX
      sortedY[idx] = rawPoints[idx].coordY
      origToSorted[int(rawPoints[idx].origIdx)] = int32(idx)
      if idx > 0 and sortedX[idx] == sortedX[idx - 1]:
        sameXBelow[idx] = int32(idx - runStart)
        xStart[idx] = int32(runStart)
      else:
        runStart = idx
        sameXBelow[idx] = 0
        xStart[idx] = int32(idx)
    inc currentStamp
    var polyCount = 0
    discard nextInt(polyCount)
    writeCaseHeader(caseIdx)
    for polyIdx in 0 ..< polyCount:
      var polyLen = 0
      discard nextInt(polyLen)
      for vertPos in 0 ..< polyLen:
        var origVert = 0
        discard nextInt(origVert)
        polyVerts[vertPos] = origToSorted[origVert - 1]
      writeIntLine(countCoveredWeeds(polyLen, weedCount))
  flushOutput()

solve()
