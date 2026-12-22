{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 18
  initialInputCap = 1 shl 20
  firstDigitValue = 48
  farMessage = "The pair of cities are not connected or too far away.\n"

type
  NeighborStamp = object
    stamp: int32
    weight: int32

  CacheEntry = object
    stamp: int32
    dist: int32
    count: int64

  WeightedEdge = object
    target: int32
    weight: int32

proc readAllStdin(): string =
  result = newStringOfCap(initialInputCap)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value

proc solveAll() =
  let inputData = readAllStdin()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 1024)

  var rawLow = newSeq[int32](0)
  var rawHigh = newSeq[int32](0)
  var bucketHead = newSeq[int32](0)
  var bucketPos = newSeq[int32](0)
  var bucketTargets = newSeq[int32](0)
  var seenStamp = newSeq[int32](0)
  var seenEdgeIdx = newSeq[int32](0)
  var uniqLeft = newSeq[int32](0)
  var uniqRight = newSeq[int32](0)
  var uniqWeight = newSeq[int32](0)
  var degree = newSeq[int32](0)
  var degRank = newSeq[int32](0)
  var degBucket = newSeq[int32](0)
  var adjHead = newSeq[int32](0)
  var adjPos = newSeq[int32](0)
  var adjEdges = newSeq[WeightedEdge](0)
  var queryLeft = newSeq[int32](0)
  var queryRight = newSeq[int32](0)
  var queryAnsDist = newSeq[int32](0)
  var queryAnsCount = newSeq[int64](0)
  var qBucketHead = newSeq[int32](0)
  var qBucketPos = newSeq[int32](0)
  var qBucketIds = newSeq[int32](0)
  var nbrState = newSeq[NeighborStamp](0)
  var pairCache = newSeq[CacheEntry](0)
  var maxSeenCities = 0

  for caseIdx in 1 .. caseCount:
    let cityCount = nextInt(inputData, scanPos)
    let edgeCount = nextInt(inputData, scanPos)
    if cityCount + 1 > maxSeenCities:
      maxSeenCities = cityCount + 1
      bucketHead.setLen(maxSeenCities + 1)
      bucketPos.setLen(maxSeenCities + 1)
      seenStamp.setLen(maxSeenCities + 1)
      seenEdgeIdx.setLen(maxSeenCities + 1)
      degree.setLen(maxSeenCities + 1)
      degRank.setLen(maxSeenCities + 1)
      degBucket.setLen(maxSeenCities + 2)
      adjHead.setLen(maxSeenCities + 1)
      adjPos.setLen(maxSeenCities + 1)
      qBucketHead.setLen(maxSeenCities + 1)
      qBucketPos.setLen(maxSeenCities + 1)
      nbrState.setLen(maxSeenCities + 1)
      pairCache.setLen(maxSeenCities + 1)

    if edgeCount > rawLow.len:
      rawLow.setLen(edgeCount)
      rawHigh.setLen(edgeCount)
      bucketTargets.setLen(edgeCount)
      uniqLeft.setLen(edgeCount)
      uniqRight.setLen(edgeCount)
      uniqWeight.setLen(edgeCount)
    if edgeCount * 2 > adjEdges.len:
      adjEdges.setLen(edgeCount * 2)

    for city in 0 .. cityCount:
      bucketHead[city] = 0
      seenStamp[city] = 0
      degree[city] = 0
      qBucketHead[city] = 0

    var keptEdges = 0
    for edgeIdx in 0 ..< edgeCount:
      var firstCity = nextInt(inputData, scanPos)
      var secondCity = nextInt(inputData, scanPos)
      if firstCity == secondCity:
        continue
      if firstCity > secondCity:
        swap(firstCity, secondCity)
      rawLow[keptEdges] = int32(firstCity)
      rawHigh[keptEdges] = int32(secondCity)
      inc bucketHead[firstCity]
      inc keptEdges

    var prefix = 0'i32
    for city in 1 .. cityCount:
      let bucketLen = bucketHead[city]
      bucketHead[city] = prefix
      bucketPos[city] = prefix
      prefix += bucketLen
    bucketHead[cityCount + 1] = prefix

    for edgeIdx in 0 ..< keptEdges:
      let lowCity = int(rawLow[edgeIdx])
      let writePos = int(bucketPos[lowCity])
      bucketTargets[writePos] = rawHigh[edgeIdx]
      bucketPos[lowCity] = int32(writePos + 1)

    var uniqCount = 0
    for lowCity in 1 .. cityCount:
      let startPos = int(bucketHead[lowCity])
      let endPos = int(bucketHead[lowCity + 1])
      for scanIdx in startPos ..< endPos:
        let highCity = int(bucketTargets[scanIdx])
        if seenStamp[highCity] != int32(lowCity):
          seenStamp[highCity] = int32(lowCity)
          seenEdgeIdx[highCity] = int32(uniqCount)
          uniqLeft[uniqCount] = int32(lowCity)
          uniqRight[uniqCount] = int32(highCity)
          uniqWeight[uniqCount] = 1
          inc degree[lowCity]
          inc degree[highCity]
          inc uniqCount
        else:
          inc uniqWeight[int(seenEdgeIdx[highCity])]

    var maxDeg = 0
    for city in 1 .. cityCount:
      if int(degree[city]) > maxDeg:
        maxDeg = int(degree[city])
    if maxDeg + 2 > degBucket.len:
      degBucket.setLen(maxDeg + 2)
    for degVal in 0 .. maxDeg + 1:
      degBucket[degVal] = 0
    for city in 1 .. cityCount:
      inc degBucket[int(degree[city])]

    var rankCursor = 0'i32
    for degVal in countdown(maxDeg, 0):
      let bucketLen = degBucket[degVal]
      degBucket[degVal] = rankCursor
      rankCursor += bucketLen

    for city in 1 .. cityCount:
      let cityDeg = int(degree[city])
      degRank[city] = degBucket[cityDeg]
      inc degBucket[cityDeg]

    for rank in 0 .. cityCount:
      adjHead[rank] = 0
    for edgeIdx in 0 ..< uniqCount:
      let leftRank = int(degRank[int(uniqLeft[edgeIdx])])
      let rightRank = int(degRank[int(uniqRight[edgeIdx])])
      inc adjHead[leftRank]
      inc adjHead[rightRank]

    prefix = 0'i32
    for rank in 0 ..< cityCount:
      let bucketLen = adjHead[rank]
      adjHead[rank] = prefix
      adjPos[rank] = prefix
      prefix += bucketLen
    adjHead[cityCount] = prefix

    for edgeIdx in 0 ..< uniqCount:
      let leftRank = degRank[int(uniqLeft[edgeIdx])]
      let rightRank = degRank[int(uniqRight[edgeIdx])]
      let edgeWeight = uniqWeight[edgeIdx]
      let leftWrite = int(adjPos[int(leftRank)])
      adjEdges[leftWrite] = WeightedEdge(target: rightRank, weight: edgeWeight)
      adjPos[int(leftRank)] = int32(leftWrite + 1)
      let rightWrite = int(adjPos[int(rightRank)])
      adjEdges[rightWrite] = WeightedEdge(target: leftRank, weight: edgeWeight)
      adjPos[int(rightRank)] = int32(rightWrite + 1)

    let queryCount = nextInt(inputData, scanPos)
    if queryCount > queryLeft.len:
      queryLeft.setLen(queryCount)
      queryRight.setLen(queryCount)
      queryAnsDist.setLen(queryCount)
      queryAnsCount.setLen(queryCount)
      qBucketIds.setLen(queryCount)

    for rank in 0 .. cityCount:
      qBucketHead[rank] = 0
      nbrState[rank].stamp = 0
      pairCache[rank].stamp = 0

    for qIdx in 0 ..< queryCount:
      let rawFirst = nextInt(inputData, scanPos)
      let rawSecond = nextInt(inputData, scanPos)
      if rawFirst == rawSecond:
        queryAnsDist[qIdx] = 0
        queryAnsCount[qIdx] = 1
        queryRight[qIdx] = -1
      else:
        var lowDegRank = degRank[rawFirst]
        var highDegRank = degRank[rawSecond]
        if lowDegRank < highDegRank:
          swap(lowDegRank, highDegRank)
        queryLeft[qIdx] = lowDegRank
        queryRight[qIdx] = highDegRank
        inc qBucketHead[int(highDegRank)]

    prefix = 0'i32
    for rank in 0 ..< cityCount:
      let bucketLen = qBucketHead[rank]
      qBucketHead[rank] = prefix
      qBucketPos[rank] = prefix
      prefix += bucketLen
    qBucketHead[cityCount] = prefix

    for qIdx in 0 ..< queryCount:
      let highDegRank = int(queryRight[qIdx])
      if highDegRank >= 0:
        let writePos = int(qBucketPos[highDegRank])
        qBucketIds[writePos] = int32(qIdx)
        qBucketPos[highDegRank] = int32(writePos + 1)

    for highDegRank in 0 ..< cityCount:
      let qStart = int(qBucketHead[highDegRank])
      let qEnd = int(qBucketHead[highDegRank + 1])
      if qStart == qEnd:
        continue
      let activeStamp = int32(highDegRank + 1)
      let highStart = int(adjHead[highDegRank])
      let highEnd = int(adjHead[highDegRank + 1])
      for edgePos in highStart ..< highEnd:
        let edge = adjEdges[edgePos]
        nbrState[int(edge.target)] = NeighborStamp(stamp: activeStamp, weight: edge.weight)
      for qPos in qStart ..< qEnd:
        let qIdx = int(qBucketIds[qPos])
        let lowDegRank = int(queryLeft[qIdx])
        if pairCache[lowDegRank].stamp == activeStamp:
          queryAnsDist[qIdx] = pairCache[lowDegRank].dist
          queryAnsCount[qIdx] = pairCache[lowDegRank].count
        elif nbrState[lowDegRank].stamp == activeStamp:
          let directCount = int64(nbrState[lowDegRank].weight)
          pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: 1, count: directCount)
          queryAnsDist[qIdx] = 1
          queryAnsCount[qIdx] = directCount
        else:
          var routeTotal = 0'i64
          let lowStart = int(adjHead[lowDegRank])
          let lowEnd = int(adjHead[lowDegRank + 1])
          for edgePos in lowStart ..< lowEnd:
            let edge = adjEdges[edgePos]
            let neighborEntry = nbrState[int(edge.target)]
            let matchFlag = int64(ord(neighborEntry.stamp == activeStamp))
            routeTotal += matchFlag * int64(edge.weight) * int64(neighborEntry.weight)
          if routeTotal > 0:
            pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: 2, count: routeTotal)
            queryAnsDist[qIdx] = 2
            queryAnsCount[qIdx] = routeTotal
          else:
            pairCache[lowDegRank] = CacheEntry(stamp: activeStamp, dist: -1, count: 0)
            queryAnsDist[qIdx] = -1
            queryAnsCount[qIdx] = 0

    outputBuffer.add("Case #")
    outputBuffer.add($caseIdx)
    outputBuffer.add(":\n")
    for qIdx in 0 ..< queryCount:
      let shortestDist = queryAnsDist[qIdx]
      if shortestDist >= 0:
        outputBuffer.add($shortestDist)
        outputBuffer.add(' ')
        outputBuffer.add($queryAnsCount[qIdx])
        outputBuffer.add('\n')
      else:
        outputBuffer.add(farMessage)
      if outputBuffer.len >= flushBlockBytes:
        stdout.write(outputBuffer)
        outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solveAll()
