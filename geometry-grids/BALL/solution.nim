{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  maxCoordLimit = 1000000000'i32
  firstDigitCode = 48
  radixBits = 10
  radixSize = 1 shl radixBits
  radixMask = radixSize - 1

proc readAllStdin(): string =
  result = newStringOfCap(1 shl 20)
  var readBuf = newString(readChunkBytes)
  while true:
    let gotBytes = stdin.readBuffer(addr readBuf[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + gotBytes)
    copyMem(addr result[prevLen], addr readBuf[0], gotBytes)

proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var isNegative = false
  if scanPos < inputLen and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value = 0
  while scanPos < inputLen:
    let digit = ord(inputData[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc radixSortValues(values: var seq[int32], count: int) =
  if count <= 1:
    return
  var scratch = newSeq[int32](count)
  var bucketOffset = newSeq[int](radixSize)
  var shift = 0
  while shift < 30:
    for i in 0 ..< radixSize:
      bucketOffset[i] = 0
    for i in 0 ..< count:
      let key = (int(values[i]) shr shift) and radixMask
      inc bucketOffset[key]
    var runningSum = 0
    for i in 0 ..< radixSize:
      let freq = bucketOffset[i]
      bucketOffset[i] = runningSum
      runningSum += freq
    for i in 0 ..< count:
      let currentValue = values[i]
      let key = (int(currentValue) shr shift) and radixMask
      let destIdx = bucketOffset[key]
      scratch[destIdx] = currentValue
      bucketOffset[key] = destIdx + 1
    swap(values, scratch)
    shift += radixBits

proc radixSortOrderByHeight(order: var seq[int32], heights: seq[int32], count: int) =
  if count <= 1:
    return
  var scratch = newSeq[int32](count)
  var bucketOffset = newSeq[int](radixSize)
  var shift = 0
  while shift < 30:
    for i in 0 ..< radixSize:
      bucketOffset[i] = 0
    for i in 0 ..< count:
      let beltIdx = order[i]
      let key = (int(heights[beltIdx]) shr shift) and radixMask
      inc bucketOffset[key]
    var runningSum = 0
    for i in 0 ..< radixSize:
      let freq = bucketOffset[i]
      bucketOffset[i] = runningSum
      runningSum += freq
    for i in 0 ..< count:
      let beltIdx = order[i]
      let key = (int(heights[beltIdx]) shr shift) and radixMask
      let destIdx = bucketOffset[key]
      scratch[destIdx] = beltIdx
      bucketOffset[key] = destIdx + 1
    swap(order, scratch)
    shift += radixBits

proc lowerBound(values: seq[int32], count: int, target: int32): int =
  var lowIdx = 0
  var highIdx = count
  while lowIdx < highIdx:
    let midIdx = (lowIdx + highIdx) shr 1
    if values[midIdx] < target:
      lowIdx = midIdx + 1
    else:
      highIdx = midIdx
  result = lowIdx

proc upperBound(values: seq[int32], count: int, target: int32): int =
  var lowIdx = 0
  var highIdx = count
  while lowIdx < highIdx:
    let midIdx = (lowIdx + highIdx) shr 1
    if values[midIdx] <= target:
      lowIdx = midIdx + 1
    else:
      highIdx = midIdx
  result = lowIdx

proc solve() =
  let inputData = readAllStdin()
  let inputLen = inputData.len
  var scanPos = 0

  let beltCount = nextInt(inputData, scanPos, inputLen)
  var beltLeft = newSeq[int32](beltCount)
  var beltRight = newSeq[int32](beltCount)
  var beltHeight = newSeq[int32](beltCount)
  var beltOrder = newSeq[int32](beltCount)

  for i in 0 ..< beltCount:
    beltLeft[i] = int32(nextInt(inputData, scanPos, inputLen))
    beltRight[i] = int32(nextInt(inputData, scanPos, inputLen))
    beltHeight[i] = int32(nextInt(inputData, scanPos, inputLen))
    beltOrder[i] = int32(i)

  let queryCount = nextInt(inputData, scanPos, inputLen)
  var queryX = newSeq[int](queryCount)
  var coordPoints = newSeq[int32](2 * beltCount + queryCount)
  var coordCount = 0

  for i in 0 ..< beltCount:
    let leftDrop = beltLeft[i] - 1'i32
    let rightDrop = beltRight[i] + 1'i32
    coordPoints[coordCount] = leftDrop
    inc coordCount
    coordPoints[coordCount] = rightDrop
    inc coordCount

  for i in 0 ..< queryCount:
    let dropX = nextInt(inputData, scanPos, inputLen)
    queryX[i] = dropX
    if dropX > 0 and dropX < int(maxCoordLimit):
      coordPoints[coordCount] = int32(dropX)
      inc coordCount

  radixSortValues(coordPoints, coordCount)

  var uniqueCount = 0
  if coordCount > 0:
    uniqueCount = 1
    for i in 1 ..< coordCount:
      if coordPoints[i] != coordPoints[uniqueCount - 1]:
        coordPoints[uniqueCount] = coordPoints[i]
        inc uniqueCount

  radixSortOrderByHeight(beltOrder, beltHeight, beltCount)

  var treeBase = 1
  while treeBase < uniqueCount:
    treeBase = treeBase shl 1
  var treeNodes = newSeq[int32](treeBase shl 1)
  var bestFromBelt = newSeq[int32](beltCount + 1)

  var groupStart = 0
  while groupStart < beltCount:
    let currentHeight = beltHeight[beltOrder[groupStart]]
    var groupEnd = groupStart
    while groupEnd < beltCount and beltHeight[beltOrder[groupEnd]] == currentHeight:
      inc groupEnd

    for posIdx in groupStart ..< groupEnd:
      let beltIdx = beltOrder[posIdx]
      let leftDropIdx = lowerBound(coordPoints, uniqueCount, beltLeft[beltIdx] - 1'i32)
      var leftHit = 0'i32
      var nodeIdx = leftDropIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > leftHit:
          leftHit = storedBelt
        nodeIdx = nodeIdx shr 1

      let rightDropIdx = lowerBound(coordPoints, uniqueCount, beltRight[beltIdx] + 1'i32)
      var rightHit = 0'i32
      nodeIdx = rightDropIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > rightHit:
          rightHit = storedBelt
        nodeIdx = nodeIdx shr 1

      let leftScore = bestFromBelt[leftHit]
      let rightScore = bestFromBelt[rightHit]
      if leftScore >= rightScore:
        bestFromBelt[posIdx + 1] = leftScore + 1'i32
      else:
        bestFromBelt[posIdx + 1] = rightScore + 1'i32

    for posIdx in groupStart ..< groupEnd:
      let beltIdx = beltOrder[posIdx]
      let leftCoordIdx = lowerBound(coordPoints, uniqueCount, beltLeft[beltIdx])
      let rightCoordIdx = upperBound(coordPoints, uniqueCount, beltRight[beltIdx]) - 1
      if leftCoordIdx <= rightCoordIdx:
        let beltRank = int32(posIdx + 1)
        var leftNode = leftCoordIdx + treeBase
        var rightNode = rightCoordIdx + treeBase
        while leftNode <= rightNode:
          if (leftNode and 1) == 1:
            treeNodes[leftNode] = beltRank
            inc leftNode
          if (rightNode and 1) == 0:
            treeNodes[rightNode] = beltRank
            dec rightNode
          leftNode = leftNode shr 1
          rightNode = rightNode shr 1

    groupStart = groupEnd

  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for i in 0 ..< queryCount:
    let dropX = queryX[i]
    var answerValue = 0'i32
    if dropX > 0 and dropX < int(maxCoordLimit):
      let pointIdx = lowerBound(coordPoints, uniqueCount, int32(dropX))
      var hitBelt = 0'i32
      var nodeIdx = pointIdx + treeBase
      while nodeIdx > 0:
        let storedBelt = treeNodes[nodeIdx]
        if storedBelt > hitBelt:
          hitBelt = storedBelt
        nodeIdx = nodeIdx shr 1
      answerValue = bestFromBelt[hitBelt]
    outputBuffer.add $answerValue
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
