{.push checks: off.}
{.passC: "-O3".}
import algorithm, math, strutils

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  fastSpanLimit = 1_000_000_000'i64
  wideCoordLimit = 500_000_000_000_000_000'i64

type
  UInt128 = object
    highPart: uint64
    lowPart: uint64

  IntPoint = object
    x: int64
    y: int64

  IntEdge = object
    lowX: int64
    lowY: int64
    deltaX: int64
    deltaY: int64
    highY: int64

  IntInterval = object
    leftX: int64
    rightX: int64

  FloatPoint = object
    x: float64
    y: float64

  FloatEdge = object
    lowX: float64
    lowY: float64
    deltaX: float64
    deltaY: float64
    highY: float64
    length: float64

  ParsedNumber = object
    isFloat: bool
    intVal: int64
    floatVal: float64

proc mulU64(first, second: uint64): UInt128 =
  let
    firstLow = first and 0xFFFFFFFF'u64
    firstHigh = first shr 32
    secondLow = second and 0xFFFFFFFF'u64
    secondHigh = second shr 32
    lowProduct = firstLow * secondLow
    midFirst = firstHigh * secondLow
    midSecond = firstLow * secondHigh
    highProduct = firstHigh * secondHigh
    midSum = (lowProduct shr 32) + (midFirst and 0xFFFFFFFF'u64) + (midSecond and 0xFFFFFFFF'u64)
  result.lowPart = (lowProduct and 0xFFFFFFFF'u64) or (midSum shl 32)
  result.highPart = highProduct + (midFirst shr 32) + (midSecond shr 32) + (midSum shr 32)

proc absI64(value: int64): uint64 =
  if value < 0:
    result = (not uint64(value)) + 1'u64
  else:
    result = uint64(value)

proc addU128(target: var UInt128, delta: UInt128) =
  let
    sumLow = target.lowPart + delta.lowPart
    carry = if sumLow < target.lowPart: 1'u64 else: 0'u64
  target.lowPart = sumLow
  target.highPart = target.highPart + delta.highPart + carry

proc cmpU128(first, second: UInt128): int =
  if first.highPart != second.highPart:
    return (if first.highPart < second.highPart: -1 else: 1)
  if first.lowPart != second.lowPart:
    return (if first.lowPart < second.lowPart: -1 else: 1)
  result = 0

proc subU128(first, second: UInt128): UInt128 =
  let borrow = if first.lowPart < second.lowPart: 1'u64 else: 0'u64
  result.lowPart = first.lowPart - second.lowPart
  result.highPart = first.highPart - second.highPart - borrow

proc addSignedProduct(positiveSum, negativeSum: var UInt128, first, second: int64) =
  if first == 0 or second == 0:
    return
  let product = mulU64(absI64(first), absI64(second))
  if (first < 0) != (second < 0):
    addU128(negativeSum, product)
  else:
    addU128(positiveSum, product)

proc cmpSignedProducts(firstA, firstB, secondA, secondB: int64): int =
  let
    firstZero = (firstA == 0) or (firstB == 0)
    secondZero = (secondA == 0) or (secondB == 0)
  if firstZero and secondZero:
    return 0
  let
    firstNegative = (not firstZero) and ((firstA < 0) != (firstB < 0))
    secondNegative = (not secondZero) and ((secondA < 0) != (secondB < 0))
  if firstZero:
    return (if secondNegative: 1 else: -1)
  if secondZero:
    return (if firstNegative: -1 else: 1)
  if firstNegative != secondNegative:
    return (if firstNegative: -1 else: 1)
  let magCmp = cmpU128(mulU64(absI64(firstA), absI64(firstB)), mulU64(absI64(secondA), absI64(secondB)))
  result = if firstNegative: -magCmp else: magCmp

proc divModU128ByU64(numerator: UInt128, divisor: uint64): tuple[quotient: uint64, remainder: uint64] =
  var
    remainderHigh = 0'u64
    remainderLow = numerator.highPart
    quotient = 0'u64
  for bitShift in countdown(63, 0):
    let nextHigh = (remainderHigh shl 1) or (remainderLow shr 63)
    remainderLow = (remainderLow shl 1) or ((numerator.lowPart shr bitShift) and 1'u64)
    remainderHigh = nextHigh
    if remainderHigh != 0'u64 or remainderLow >= divisor:
      let borrow = if remainderLow < divisor: 1'u64 else: 0'u64
      remainderLow = remainderLow - divisor
      remainderHigh = remainderHigh - borrow
      quotient = quotient or (1'u64 shl bitShift)
  result = (quotient, remainderLow)

proc edgeMidRational(edge: IntEdge, midSumY: uint64): tuple[whole: uint64, rem: uint64, den: uint64] =
  let
    spanOffset = midSumY - 2'u64 * uint64(edge.lowY)
    denominator = 2'u64 * uint64(edge.deltaY)
  if edge.deltaX == 0:
    return (uint64(edge.lowX), 0'u64, denominator)
  let
    product = mulU64(absI64(edge.deltaX), spanOffset)
    division = divModU128ByU64(product, denominator)
  if edge.deltaX > 0:
    result = (uint64(edge.lowX) + division.quotient, division.remainder, denominator)
  elif division.remainder == 0'u64:
    result = (uint64(edge.lowX) - division.quotient, 0'u64, denominator)
  else:
    result = (uint64(edge.lowX) - division.quotient - 1'u64, denominator - division.remainder, denominator)

proc appendU128(outputBuffer: var string, value: UInt128) =
  if value.highPart == 0'u64:
    outputBuffer.add $value.lowPart
    return
  var
    remHigh = value.highPart
    remLow = value.lowPart
    digits = newStringOfCap(40)
  while remHigh != 0'u64 or remLow != 0'u64:
    var
      carry = 0'u64
      quotHigh = 0'u64
      quotLow = 0'u64
    for bitShift in countdown(63, 0):
      carry = (carry shl 1) or ((remHigh shr bitShift) and 1'u64)
      if carry >= 10'u64:
        carry = carry - 10'u64
        quotHigh = quotHigh or (1'u64 shl bitShift)
    for bitShift in countdown(63, 0):
      carry = (carry shl 1) or ((remLow shr bitShift) and 1'u64)
      if carry >= 10'u64:
        carry = carry - 10'u64
        quotLow = quotLow or (1'u64 shl bitShift)
    digits.add char(firstDigitValue + int(carry))
    remHigh = quotHigh
    remLow = quotLow
  for idx in countdown(digits.len - 1, 0):
    outputBuffer.add digits[idx]

proc readAllStdin(): string =
  result = newStringOfCap(1 shl 18)
  var chunk = newString(readChunkBytes)
  while true:
    let gotCount = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotCount <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + gotCount)
    copyMem(addr result[oldLen], addr chunk[0], gotCount)

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var negative = false
  if scanPos < totalLen:
    if inputData[scanPos] == '-':
      negative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var value = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  result = if negative: -value else: value

proc nextNumber(inputData: string, scanPos: var int): ParsedNumber =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  let tokenStart = scanPos
  var negative = false
  if scanPos < totalLen:
    if inputData[scanPos] == '-':
      negative = true
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var
    absValue = 0'u64
    overflowed = false
    hasDotOrExp = false
  let maxPositive = uint64(high(int64))
  let maxMagnitude = if negative: maxPositive + 1'u64 else: maxPositive
  while scanPos < totalLen and ord(inputData[scanPos]) > 32:
    let ch = inputData[scanPos]
    let digit = ord(ch) - firstDigitValue
    if digit >= 0 and digit <= 9:
      if not overflowed:
        let digitU = uint64(digit)
        if absValue > (maxMagnitude - digitU) div 10'u64:
          overflowed = true
        else:
          absValue = absValue * 10'u64 + digitU
    else:
      hasDotOrExp = true
    inc scanPos
  if hasDotOrExp or overflowed:
    result.isFloat = true
    result.floatVal = parseFloat(inputData[tokenStart ..< scanPos])
  else:
    result.isFloat = false
    if negative:
      if absValue == maxPositive + 1'u64:
        result.intVal = low(int64)
      else:
        result.intVal = -int64(absValue)
    else:
      result.intVal = int64(absValue)

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if forceFlush or outputBuffer.len >= flushBlockBytes:
    if outputBuffer.len > 0:
      stdout.write outputBuffer
      outputBuffer.setLen(0)

proc findSlabIndex(slabY: seq[int64], queryY: int64): int =
  var
    leftIndex = 0
    rightIndex = slabY.len - 2
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    if slabY[midIndex] <= queryY:
      if queryY < slabY[midIndex + 1]:
        return midIndex
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex - 1
  result = -1

proc isForbiddenOnLine(forbiddenList: seq[IntInterval], startIdx, count: int, queryX: int64): bool =
  var
    leftIndex = 0
    rightIndex = count - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let span = forbiddenList[startIdx + midIndex]
    if queryX < span.leftX:
      rightIndex = midIndex - 1
    elif queryX > span.rightX:
      leftIndex = midIndex + 1
    else:
      return true
  result = false

proc mergeIntervals(rawList: var seq[IntInterval]): seq[IntInterval] =
  result = @[]
  if rawList.len == 0:
    return
  rawList.sort(proc (first, second: IntInterval): int =
    if first.leftX != second.leftX:
      return (if first.leftX < second.leftX: -1 else: 1)
    if first.rightX != second.rightX:
      return (if first.rightX < second.rightX: -1 else: 1)
    return 0
  )
  var current = rawList[0]
  for idx in 1 ..< rawList.len:
    let nextSpan = rawList[idx]
    if nextSpan.leftX <= current.rightX:
      if nextSpan.rightX > current.rightX:
        current.rightX = nextSpan.rightX
    else:
      result.add current
      current = nextSpan
  result.add current

proc sortSlabEdgesFast(slabEdges: var seq[IntEdge], midSumY: int64) =
  slabEdges.sort(proc (first, second: IntEdge): int =
    let
      numFirst = uint64(2'i64 * first.lowX * first.deltaY + first.deltaX * (midSumY - 2'i64 * first.lowY))
      denFirst = uint64(2'i64 * first.deltaY)
      numSecond = uint64(2'i64 * second.lowX * second.deltaY + second.deltaX * (midSumY - 2'i64 * second.lowY))
      denSecond = uint64(2'i64 * second.deltaY)
    result = cmpU128(mulU64(numFirst, denSecond), mulU64(numSecond, denFirst))
  )

proc sortSlabEdgesWide(slabEdges: var seq[IntEdge], midSumY: uint64) =
  slabEdges.sort(proc (first, second: IntEdge): int =
    let
      firstPos = edgeMidRational(first, midSumY)
      secondPos = edgeMidRational(second, midSumY)
    if firstPos.whole != secondPos.whole:
      return (if firstPos.whole < secondPos.whole: -1 else: 1)
    result = cmpU128(mulU64(firstPos.rem, secondPos.den), mulU64(secondPos.rem, firstPos.den))
  )

proc isPointStrictlyInsideFast(
  queryX, queryY: int64,
  slabY: seq[int64],
  edgeFlat: seq[IntEdge],
  edgeOffsets, edgeCounts: seq[int],
  forbFlat: seq[IntInterval],
  forbOffsets, forbCounts: seq[int]
): bool =
  let slabIdx = findSlabIndex(slabY, queryY)
  if slabIdx < 0:
    return false
  if queryY == slabY[slabIdx] and forbCounts[slabIdx] > 0:
    if isForbiddenOnLine(forbFlat, forbOffsets[slabIdx], forbCounts[slabIdx], queryX):
      return false
  let
    startIdx = edgeOffsets[slabIdx]
    count = edgeCounts[slabIdx]
  if count == 0:
    return false
  var
    leftIndex = 0
    rightIndex = count - 1
    edgesToLeft = 0
  while leftIndex <= rightIndex:
    let
      midIndex = (leftIndex + rightIndex) shr 1
      edge = edgeFlat[startIdx + midIndex]
      side = edge.deltaX * (queryY - edge.lowY) - edge.deltaY * (queryX - edge.lowX)
    if side == 0:
      return false
    elif side < 0:
      edgesToLeft = midIndex + 1
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex - 1
  result = (edgesToLeft and 1) == 1

proc isPointStrictlyInsideWide(
  queryX, queryY: int64,
  slabY: seq[int64],
  edgeFlat: seq[IntEdge],
  edgeOffsets, edgeCounts: seq[int],
  forbFlat: seq[IntInterval],
  forbOffsets, forbCounts: seq[int]
): bool =
  let slabIdx = findSlabIndex(slabY, queryY)
  if slabIdx < 0:
    return false
  if queryY == slabY[slabIdx] and forbCounts[slabIdx] > 0:
    if isForbiddenOnLine(forbFlat, forbOffsets[slabIdx], forbCounts[slabIdx], queryX):
      return false
  let
    startIdx = edgeOffsets[slabIdx]
    count = edgeCounts[slabIdx]
  if count == 0:
    return false
  var
    leftIndex = 0
    rightIndex = count - 1
    edgesToLeft = 0
  while leftIndex <= rightIndex:
    let
      midIndex = (leftIndex + rightIndex) shr 1
      edge = edgeFlat[startIdx + midIndex]
      sideCmp = cmpSignedProducts(edge.deltaX, queryY - edge.lowY, edge.deltaY, queryX - edge.lowX)
    if sideCmp == 0:
      return false
    elif sideCmp < 0:
      edgesToLeft = midIndex + 1
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex - 1
  result = (edgesToLeft and 1) == 1

proc solveIntCase(
  vertices: seq[IntPoint],
  holes: seq[IntPoint],
  minX, maxX, minY, maxY: int64,
  outputBuffer: var string
) =
  let vertexCount = vertices.len
  var
    shifted = newSeq[IntPoint](vertexCount)
    doubleAreaPos: UInt128
    doubleAreaNeg: UInt128
    hasPositiveTurn = false
    hasNegativeTurn = false
  for idx in 0 ..< vertexCount:
    shifted[idx].x = vertices[idx].x - minX
    shifted[idx].y = vertices[idx].y - minY
  let useFastMode = (maxX - minX <= fastSpanLimit) and (maxY - minY <= fastSpanLimit)
  for idx in 0 ..< vertexCount:
    let
      first = shifted[idx]
      second = shifted[(idx + 1) mod vertexCount]
      third = shifted[(idx + 2) mod vertexCount]
    addSignedProduct(doubleAreaPos, doubleAreaNeg, first.x, second.y)
    addSignedProduct(doubleAreaPos, doubleAreaNeg, -second.x, first.y)
    if useFastMode:
      let turn = (second.x - first.x) * (third.y - second.y) - (second.y - first.y) * (third.x - second.x)
      if turn > 0:
        hasPositiveTurn = true
      elif turn < 0:
        hasNegativeTurn = true
    else:
      let turnCmp = cmpSignedProducts(second.x - first.x, third.y - second.y, second.y - first.y, third.x - second.x)
      if turnCmp > 0:
        hasPositiveTurn = true
      elif turnCmp < 0:
        hasNegativeTurn = true
  let absDoubleArea =
    if cmpU128(doubleAreaPos, doubleAreaNeg) >= 0:
      subU128(doubleAreaPos, doubleAreaNeg)
    else:
      subU128(doubleAreaNeg, doubleAreaPos)
  let convexDigit = if hasPositiveTurn and hasNegativeTurn: '0' else: '1'
  var insideCount = 0
  if holes.len > 0 and vertexCount >= 3 and (minX < maxX) and (minY < maxY):
    var slabY = newSeq[int64](vertexCount)
    for idx in 0 ..< vertexCount:
      slabY[idx] = shifted[idx].y
    slabY.sort(system.cmp[int64])
    var uniqueCount = 1
    for idx in 1 ..< vertexCount:
      if slabY[idx] != slabY[uniqueCount - 1]:
        slabY[uniqueCount] = slabY[idx]
        inc uniqueCount
    slabY.setLen(uniqueCount)
    let slabCount = uniqueCount - 1
    if slabCount > 0:
      var
        edges = newSeqOfCap[IntEdge](vertexCount)
        rawForbidden = newSeq[seq[IntInterval]](slabCount)
      for slabIdx in 0 ..< slabCount:
        rawForbidden[slabIdx] = @[]
      for idx in 0 ..< vertexCount:
        let vtx = shifted[idx]
        let yPos = slabY.binarySearch(vtx.y)
        if yPos >= 0 and yPos < slabCount:
          rawForbidden[yPos].add IntInterval(leftX: vtx.x, rightX: vtx.x)
      for idx in 0 ..< vertexCount:
        let
          startPt = shifted[idx]
          endPt = shifted[(idx + 1) mod vertexCount]
        if startPt.y == endPt.y:
          let yPos = slabY.binarySearch(startPt.y)
          if yPos >= 0 and yPos < slabCount:
            let loX = if startPt.x < endPt.x: startPt.x else: endPt.x
            let hiX = if startPt.x > endPt.x: startPt.x else: endPt.x
            rawForbidden[yPos].add IntInterval(leftX: loX, rightX: hiX)
        elif startPt.y < endPt.y:
          edges.add IntEdge(
            lowX: startPt.x,
            lowY: startPt.y,
            deltaX: endPt.x - startPt.x,
            deltaY: endPt.y - startPt.y,
            highY: endPt.y
          )
        else:
          edges.add IntEdge(
            lowX: endPt.x,
            lowY: endPt.y,
            deltaX: startPt.x - endPt.x,
            deltaY: startPt.y - endPt.y,
            highY: startPt.y
          )
      var
        edgeBuckets = newSeq[seq[IntEdge]](slabCount)
        forbFlat: seq[IntInterval] = @[]
        forbOffsets = newSeq[int](slabCount)
        forbCounts = newSeq[int](slabCount)
      for slabIdx in 0 ..< slabCount:
        edgeBuckets[slabIdx] = @[]
        let merged = mergeIntervals(rawForbidden[slabIdx])
        forbOffsets[slabIdx] = forbFlat.len
        forbCounts[slabIdx] = merged.len
        for span in merged:
          forbFlat.add span
      for edge in edges:
        let
          lowIdx = slabY.binarySearch(edge.lowY)
          highIdx = slabY.binarySearch(edge.highY)
        for slabIdx in lowIdx ..< highIdx:
          edgeBuckets[slabIdx].add edge
      var
        edgeFlat: seq[IntEdge] = @[]
        edgeOffsets = newSeq[int](slabCount)
        edgeCounts = newSeq[int](slabCount)
      for slabIdx in 0 ..< slabCount:
        if edgeBuckets[slabIdx].len > 1:
          if useFastMode:
            sortSlabEdgesFast(edgeBuckets[slabIdx], slabY[slabIdx] + slabY[slabIdx + 1])
          else:
            sortSlabEdgesWide(edgeBuckets[slabIdx], uint64(slabY[slabIdx]) + uint64(slabY[slabIdx + 1]))
        edgeOffsets[slabIdx] = edgeFlat.len
        edgeCounts[slabIdx] = edgeBuckets[slabIdx].len
        for edge in edgeBuckets[slabIdx]:
          edgeFlat.add edge
      if useFastMode:
        for hole in holes:
          if hole.x > minX and hole.x < maxX and hole.y > minY and hole.y < maxY:
            if isPointStrictlyInsideFast(
              hole.x - minX, hole.y - minY, slabY,
              edgeFlat, edgeOffsets, edgeCounts,
              forbFlat, forbOffsets, forbCounts
            ):
              inc insideCount
      else:
        for hole in holes:
          if hole.x > minX and hole.x < maxX and hole.y > minY and hole.y < maxY:
            if isPointStrictlyInsideWide(
              hole.x - minX, hole.y - minY, slabY,
              edgeFlat, edgeOffsets, edgeCounts,
              forbFlat, forbOffsets, forbCounts
            ):
              inc insideCount
  appendU128(outputBuffer, absDoubleArea)
  outputBuffer.add ".000 "
  outputBuffer.add $insideCount
  outputBuffer.add ' '
  outputBuffer.add convexDigit
  outputBuffer.add '\n'
  flushBuffer(outputBuffer, false)

proc isPointStrictlyInsideFloat(
  queryX, queryY: float64,
  edges: seq[FloatEdge],
  vertices: seq[FloatPoint],
  eps: float64
): bool =
  for vtx in vertices:
    let
      dx = queryX - vtx.x
      dy = queryY - vtx.y
    if dx * dx + dy * dy <= eps * eps:
      return false
  var inside = false
  for edge in edges:
    let side = edge.deltaX * (queryY - edge.lowY) - edge.deltaY * (queryX - edge.lowX)
    if edge.deltaY == 0.0:
      if abs(queryY - edge.lowY) <= eps:
        let loX = if edge.lowX < edge.lowX + edge.deltaX: edge.lowX else: edge.lowX + edge.deltaX
        let hiX = if edge.lowX > edge.lowX + edge.deltaX: edge.lowX else: edge.lowX + edge.deltaX
        if queryX >= loX - eps and queryX <= hiX + eps:
          return false
      continue
    if queryY >= edge.lowY - eps and queryY <= edge.highY + eps:
      if abs(side) <= eps * edge.length:
        let
          endX = edge.lowX + edge.deltaX
          loX = if edge.lowX < endX: edge.lowX else: endX
          hiX = if edge.lowX > endX: edge.lowX else: endX
        if queryX >= loX - eps and queryX <= hiX + eps:
          return false
    if (edge.lowY > queryY) != (edge.highY > queryY):
      if side > 0.0:
        inside = not inside
  result = inside

proc solveFloatCase(
  vertices: seq[FloatPoint],
  holes: seq[FloatPoint],
  outputBuffer: var string
) =
  let vertexCount = vertices.len
  var
    minX = vertices[0].x
    maxX = vertices[0].x
    minY = vertices[0].y
    maxY = vertices[0].y
  for idx in 1 ..< vertexCount:
    if vertices[idx].x < minX: minX = vertices[idx].x
    if vertices[idx].x > maxX: maxX = vertices[idx].x
    if vertices[idx].y < minY: minY = vertices[idx].y
    if vertices[idx].y > maxY: maxY = vertices[idx].y
  let span = max(maxX - minX, maxY - minY)
  let scale = max(span, max(max(abs(minX), abs(maxX)), max(abs(minY), abs(maxY))))
  let eps = 1e-12 * max(scale, 1e-12)
  var
    shifted = newSeq[FloatPoint](vertexCount)
    signedDoubleArea = 0.0
    areaCompensation = 0.0
    hasPositiveTurn = false
    hasNegativeTurn = false
  for idx in 0 ..< vertexCount:
    shifted[idx].x = vertices[idx].x - minX
    shifted[idx].y = vertices[idx].y - minY
  let originPt = vertices[0]
  for idx in 1 ..< vertexCount - 1:
    let
      first = vertices[idx]
      second = vertices[idx + 1]
      term = (first.x - originPt.x) * (second.y - originPt.y) - (first.y - originPt.y) * (second.x - originPt.x)
      updated = signedDoubleArea + term
    if abs(signedDoubleArea) >= abs(term):
      areaCompensation += (signedDoubleArea - updated) + term
    else:
      areaCompensation += (term - updated) + signedDoubleArea
    signedDoubleArea = updated
  signedDoubleArea += areaCompensation
  for idx in 0 ..< vertexCount:
    let
      first = shifted[idx]
      second = shifted[(idx + 1) mod vertexCount]
      third = shifted[(idx + 2) mod vertexCount]
      firstDx = second.x - first.x
      firstDy = second.y - first.y
      secondDx = third.x - second.x
      secondDy = third.y - second.y
      turn = firstDx * secondDy - firstDy * secondDx
      turnLen = sqrt(firstDx * firstDx + firstDy * firstDy) * sqrt(secondDx * secondDx + secondDy * secondDy)
    if turnLen > 0.0:
      let turnTol = 1e-12 * turnLen
      if turn > turnTol:
        hasPositiveTurn = true
      elif turn < -turnTol:
        hasNegativeTurn = true
  let absDoubleArea = abs(signedDoubleArea)
  let convexDigit = if hasPositiveTurn and hasNegativeTurn: '0' else: '1'
  var insideCount = 0
  if holes.len > 0 and vertexCount >= 3:
    var edges = newSeq[FloatEdge](vertexCount)
    for idx in 0 ..< vertexCount:
      let
        startPt = shifted[idx]
        endPt = shifted[(idx + 1) mod vertexCount]
      if startPt.y <= endPt.y:
        let dx = endPt.x - startPt.x
        let dy = endPt.y - startPt.y
        edges[idx] = FloatEdge(
          lowX: startPt.x,
          lowY: startPt.y,
          deltaX: dx,
          deltaY: dy,
          highY: endPt.y,
          length: sqrt(dx * dx + dy * dy)
        )
      else:
        let dx = startPt.x - endPt.x
        let dy = startPt.y - endPt.y
        edges[idx] = FloatEdge(
          lowX: endPt.x,
          lowY: endPt.y,
          deltaX: dx,
          deltaY: dy,
          highY: startPt.y,
          length: sqrt(dx * dx + dy * dy)
        )
    let boxMaxX = maxX - minX
    let boxMaxY = maxY - minY
    for hole in holes:
      let
        queryX = hole.x - minX
        queryY = hole.y - minY
      if queryX > eps and queryX < boxMaxX - eps and queryY > eps and queryY < boxMaxY - eps:
        if isPointStrictlyInsideFloat(queryX, queryY, edges, shifted, eps):
          inc insideCount
  outputBuffer.add formatFloat(absDoubleArea, ffDecimal, 3)
  outputBuffer.add ' '
  outputBuffer.add $insideCount
  outputBuffer.add ' '
  outputBuffer.add convexDigit
  outputBuffer.add '\n'
  flushBuffer(outputBuffer, false)

proc main() =
  let inputData = readAllStdin()
  if inputData.len == 0:
    return
  var
    scanPos = 0
    outputBuffer = newStringOfCap(flushBlockBytes)
  let caseCount = nextInt(inputData, scanPos)
  for caseIndex in 0 ..< caseCount:
    let vertexCount = nextInt(inputData, scanPos)
    var
      rawVertices = newSeq[ParsedNumber](vertexCount * 2)
      useFloat = false
      minIntX = high(int64)
      maxIntX = low(int64)
      minIntY = high(int64)
      maxIntY = low(int64)
    for idx in 0 ..< vertexCount:
      let
        coordX = nextNumber(inputData, scanPos)
        coordY = nextNumber(inputData, scanPos)
      rawVertices[idx * 2] = coordX
      rawVertices[idx * 2 + 1] = coordY
      if coordX.isFloat or coordY.isFloat:
        useFloat = true
      else:
        if coordX.intVal < -wideCoordLimit or coordX.intVal > wideCoordLimit or
           coordY.intVal < -wideCoordLimit or coordY.intVal > wideCoordLimit:
          useFloat = true
        else:
          if coordX.intVal < minIntX: minIntX = coordX.intVal
          if coordX.intVal > maxIntX: maxIntX = coordX.intVal
          if coordY.intVal < minIntY: minIntY = coordY.intVal
          if coordY.intVal > maxIntY: maxIntY = coordY.intVal
    let holeCount = nextInt(inputData, scanPos)
    var rawHoles = newSeq[ParsedNumber](holeCount * 2)
    for idx in 0 ..< holeCount:
      let
        coordX = nextNumber(inputData, scanPos)
        coordY = nextNumber(inputData, scanPos)
      rawHoles[idx * 2] = coordX
      rawHoles[idx * 2 + 1] = coordY
      if coordX.isFloat or coordY.isFloat:
        useFloat = true
    if vertexCount < 3:
      outputBuffer.add "0.000 0 1\n"
      flushBuffer(outputBuffer, false)
      continue
    if not useFloat:
      var intVertices = newSeq[IntPoint](vertexCount)
      var intHoles = newSeqOfCap[IntPoint](holeCount)
      for idx in 0 ..< vertexCount:
        intVertices[idx] = IntPoint(x: rawVertices[idx * 2].intVal, y: rawVertices[idx * 2 + 1].intVal)
      for idx in 0 ..< holeCount:
        let
          hx = rawHoles[idx * 2].intVal
          hy = rawHoles[idx * 2 + 1].intVal
        if hx > minIntX and hx < maxIntX and hy > minIntY and hy < maxIntY:
          intHoles.add IntPoint(x: hx, y: hy)
      solveIntCase(intVertices, intHoles, minIntX, maxIntX, minIntY, maxIntY, outputBuffer)
    else:
      var floatVertices = newSeq[FloatPoint](vertexCount)
      var floatHoles = newSeq[FloatPoint](holeCount)
      for idx in 0 ..< vertexCount:
        let
          vx = if rawVertices[idx * 2].isFloat: rawVertices[idx * 2].floatVal else: float64(rawVertices[idx * 2].intVal)
          vy = if rawVertices[idx * 2 + 1].isFloat: rawVertices[idx * 2 + 1].floatVal else: float64(rawVertices[idx * 2 + 1].intVal)
        floatVertices[idx] = FloatPoint(x: vx, y: vy)
      for idx in 0 ..< holeCount:
        let
          hx = if rawHoles[idx * 2].isFloat: rawHoles[idx * 2].floatVal else: float64(rawHoles[idx * 2].intVal)
          hy = if rawHoles[idx * 2 + 1].isFloat: rawHoles[idx * 2 + 1].floatVal else: float64(rawHoles[idx * 2 + 1].intVal)
        floatHoles[idx] = FloatPoint(x: hx, y: hy)
      solveFloatCase(floatVertices, floatHoles, outputBuffer)
  flushBuffer(outputBuffer, true)

main()
