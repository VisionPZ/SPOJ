{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  indexBits = 20
  indexMask = (1'u64 shl indexBits) - 1'u64
  radixBits = 11
  radixSize = 1 shl radixBits
  radixMask = uint64(radixSize - 1)
  topRadixSize = 1 shl (32 - 2 * radixBits)
  topRadixMask = uint64(topRadixSize - 1)
  coordOffset = 2147483648'i64
  minCoord32 = -2147483648'i64
  maxCoord32 = 2147483647'i64
  asciiZero = 48

var inputData = ""
var readChunk = newString(flushBlockBytes)
while true:
  let bytesRead = stdin.readBuffer(addr readChunk[0], flushBlockBytes)
  if bytesRead <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + bytesRead)
  copyMem(addr inputData[oldLen], addr readChunk[0], bytesRead)

var scanPos = 0

proc readNextInt64(data: string, pos: var int, ok: var bool): int64 =
  let dataLen = data.len
  while pos < dataLen:
    let ch = data[pos]
    if (ch >= '0' and ch <= '9') or ch == '-' or ch == '+':
      break
    pos += 1
  if pos >= dataLen:
    ok = false
    return 0
  var sign = 1'i64
  if data[pos] == '-':
    sign = -1'i64
    pos += 1
  elif data[pos] == '+':
    pos += 1
  var value = 0'i64
  while pos < dataLen:
    let ch = data[pos]
    if ch < '0' or ch > '9':
      break
    value = value * 10 + int64(ord(ch) - asciiZero)
    pos += 1
  ok = true
  return value * sign

var outputBuffer = ""
var digitScratch: array[24, char]

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendIntLine(value: int32) =
  var num = int(value)
  if num == 0:
    outputBuffer.add '0'
  else:
    var digitCount = 0
    while num > 0:
      let q = num div 10
      digitScratch[digitCount] = char(asciiZero + (num - q * 10))
      num = q
      digitCount += 1
    while digitCount > 0:
      digitCount -= 1
      outputBuffer.add digitScratch[digitCount]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendBlankLine() =
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

var radixBuckets: array[radixSize, int]
var radixScratch: seq[uint64] = @[]

proc sortByCoord(items: var seq[uint64]) =
  let count = items.len
  if count <= 1:
    return
  if count <= 64:
    for rightIndex in 1..<count:
      let current = items[rightIndex]
      let currentKey = current shr indexBits
      var leftIndex = rightIndex - 1
      while leftIndex >= 0 and (items[leftIndex] shr indexBits) > currentKey:
        items[leftIndex + 1] = items[leftIndex]
        leftIndex -= 1
      items[leftIndex + 1] = current
    return
  if radixScratch.len < count:
    radixScratch.setLen(count)

  for bucketIndex in 0..<radixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((items[itemIndex] shr indexBits) and radixMask)
    radixBuckets[keyPart] += 1
  var runningSum = 0
  for bucketIndex in 0..<radixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = items[itemIndex]
    let keyPart = int((entry shr indexBits) and radixMask)
    radixScratch[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  let shiftMid = indexBits + radixBits
  for bucketIndex in 0..<radixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((radixScratch[itemIndex] shr shiftMid) and radixMask)
    radixBuckets[keyPart] += 1
  runningSum = 0
  for bucketIndex in 0..<radixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = radixScratch[itemIndex]
    let keyPart = int((entry shr shiftMid) and radixMask)
    items[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  let shiftTop = indexBits + 2 * radixBits
  for bucketIndex in 0..<topRadixSize:
    radixBuckets[bucketIndex] = 0
  for itemIndex in 0..<count:
    let keyPart = int((items[itemIndex] shr shiftTop) and topRadixMask)
    radixBuckets[keyPart] += 1
  runningSum = 0
  for bucketIndex in 0..<topRadixSize:
    let bucketCount = radixBuckets[bucketIndex]
    radixBuckets[bucketIndex] = runningSum
    runningSum += bucketCount
  for itemIndex in 0..<count:
    let entry = items[itemIndex]
    let keyPart = int((entry shr shiftTop) and topRadixMask)
    radixScratch[radixBuckets[keyPart]] = entry
    radixBuckets[keyPart] += 1

  for itemIndex in 0..<count:
    items[itemIndex] = radixScratch[itemIndex]

proc keepEarliestPerCoord(queries: var seq[uint64]) =
  let count = queries.len
  if count <= 1:
    return
  var writeIndex = 0
  var readIndex = 0
  while readIndex < count:
    let currentKey = queries[readIndex] shr indexBits
    var earliestBomber = queries[readIndex] and indexMask
    readIndex += 1
    while readIndex < count and (queries[readIndex] shr indexBits) == currentKey:
      let candidate = queries[readIndex] and indexMask
      if candidate < earliestBomber:
        earliestBomber = candidate
      readIndex += 1
    queries[writeIndex] = (currentKey shl indexBits) or earliestBomber
    writeIndex += 1
  queries.setLen(writeIndex)

proc applyAxisBombs(bases: var seq[uint64], queries: var seq[uint64],
                    firstHit: var seq[int32]) =
  if bases.len == 0 or queries.len == 0:
    return
  sortByCoord(bases)
  sortByCoord(queries)
  keepEarliestPerCoord(queries)
  let queryCount = queries.len
  var queryIndex = 0
  for basePos in 0..<bases.len:
    let baseEntry = bases[basePos]
    let baseCoord = baseEntry shr indexBits
    while queryIndex < queryCount and
        (queries[queryIndex] shr indexBits) < baseCoord:
      queryIndex += 1
    if queryIndex < queryCount and
        (queries[queryIndex] shr indexBits) == baseCoord:
      let bomberIndex = int32(queries[queryIndex] and indexMask)
      let baseId = int(baseEntry and indexMask)
      if bomberIndex < firstHit[baseId]:
        firstHit[baseId] = bomberIndex

var baseXEntries: seq[uint64] = @[]
var baseYEntries: seq[uint64] = @[]
var queryXEntries: seq[uint64] = @[]
var queryYEntries: seq[uint64] = @[]
var firstHitBomber: seq[int32] = @[]
var destroyedCount: seq[int32] = @[]

var parseOk = false
while true:
  let baseCountVal = readNextInt64(inputData, scanPos, parseOk)
  if not parseOk:
    break
  let bomberCountVal = readNextInt64(inputData, scanPos, parseOk)
  if not parseOk:
    break
  let baseCount = int(baseCountVal)
  let bomberCount = int(bomberCountVal)
  if baseCount == 0 and bomberCount == 0:
    break

  baseXEntries.setLen(0)
  baseYEntries.setLen(0)
  for baseId in 0..<baseCount:
    let xCoord = readNextInt64(inputData, scanPos, parseOk)
    let yCoord = readNextInt64(inputData, scanPos, parseOk)
    if xCoord >= minCoord32 and xCoord <= maxCoord32:
      let packedX = (uint64(xCoord + coordOffset) shl indexBits) or uint64(baseId)
      baseXEntries.add packedX
    if yCoord >= minCoord32 and yCoord <= maxCoord32:
      let packedY = (uint64(yCoord + coordOffset) shl indexBits) or uint64(baseId)
      baseYEntries.add packedY

  queryXEntries.setLen(0)
  queryYEntries.setLen(0)
  for bomberIndex in 0..<bomberCount:
    let axisType = readNextInt64(inputData, scanPos, parseOk)
    let lineCoord = readNextInt64(inputData, scanPos, parseOk)
    if lineCoord >= minCoord32 and lineCoord <= maxCoord32:
      let packedQuery = (uint64(lineCoord + coordOffset) shl indexBits) or
                        uint64(bomberIndex)
      if axisType == 0:
        queryXEntries.add packedQuery
      else:
        queryYEntries.add packedQuery

  if bomberCount > 0:
    destroyedCount.setLen(bomberCount)
    for bomberIndex in 0..<bomberCount:
      destroyedCount[bomberIndex] = 0

    if baseCount > 0:
      let sentinel = int32(bomberCount)
      firstHitBomber.setLen(baseCount)
      for baseId in 0..<baseCount:
        firstHitBomber[baseId] = sentinel

      applyAxisBombs(baseXEntries, queryXEntries, firstHitBomber)
      applyAxisBombs(baseYEntries, queryYEntries, firstHitBomber)

      for baseId in 0..<baseCount:
        let hit = firstHitBomber[baseId]
        if hit < sentinel:
          destroyedCount[int(hit)] += 1

    for bomberIndex in 0..<bomberCount:
      appendIntLine(destroyedCount[bomberIndex])
  appendBlankLine()

flushOutput()
