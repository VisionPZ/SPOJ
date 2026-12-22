{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 17
const maxCols = 1000
const bitStride = 2000

var bit2D: array[bitStride * bitStride, int32]
var farHead: array[maxCols + 1, int32]
var farLiveStart: array[maxCols + 1, int32]
var farLiveEnd: array[maxCols + 1, int32]
var bestRowFirst: array[maxCols + 1, int]
var bestRowSecond: array[maxCols + 1, int]
var inconvFirst: array[maxCols + 1, int32]
var inconvSecond: array[maxCols + 1, int32]
var bitMax = 0

proc readStdinAll(): string =
  result = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead == result.len:
      result.setLen(result.len * 2)
    let got = stdin.readBuffer(addr result[totalRead], result.len - totalRead)
    if got <= 0:
      break
    totalRead += got
  result.setLen(totalRead)

proc nextEvent(data: string, pos: var int): char =
  while pos < data.len and data[pos] != 'E' and data[pos] != 'L' and data[pos] != 'S':
    inc pos
  if pos < data.len:
    result = data[pos]
    inc pos
  else:
    result = '\0'

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + (int(data[pos]) - firstDigitValue)
    inc pos
  result = value

proc appendInt(buffer: var string, value: int) =
  if value == 0:
    buffer.add '0'
    return
  var digits: array[32, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let nextRem = rem div 10
    digits[digitCount] = chr(firstDigitValue + (rem - nextRem * 10))
    rem = nextRem
    inc digitCount
  while digitCount > 0:
    dec digitCount
    buffer.add digits[digitCount]

proc flushOutput(buffer: var string, force: bool) =
  if buffer.len > 0 and (force or buffer.len >= flushBlockBytes):
    stdout.write buffer
    buffer.setLen 0

proc bit2DAdd(diffStart, sumStart: int, delta: int32) =
  var diffIndex = diffStart
  while diffIndex <= bitMax:
    let rowBase = diffIndex * bitStride
    var sumIndex = sumStart
    while sumIndex <= bitMax:
      bit2D[rowBase + sumIndex] += delta
      sumIndex += sumIndex and -sumIndex
    diffIndex += diffIndex and -diffIndex

proc bit2DSum(diffStart, sumStart: int): int32 =
  var total: int32 = 0
  var diffIndex = diffStart
  while diffIndex > 0:
    let rowBase = diffIndex * bitStride
    var sumIndex = sumStart
    while sumIndex > 0:
      total += bit2D[rowBase + sumIndex]
      sumIndex -= sumIndex and -sumIndex
    diffIndex -= diffIndex and -diffIndex
  result = total

proc bit1DAdd(tree: var seq[int32], limit, startIndex: int) =
  var idx = startIndex
  while idx <= limit:
    tree[idx] += 1
    idx += idx and -idx

proc bit1DSum(tree: seq[int32], startIndex: int): int32 =
  var total: int32 = 0
  var idx = startIndex
  while idx > 0:
    total += tree[idx]
    idx -= idx and -idx
  result = total

proc shellSort(values: var seq[int]) =
  var gap = values.len shr 1
  while gap > 0:
    for i in gap ..< values.len:
      let key = values[i]
      var j = i
      while j >= gap and values[j - gap] > key:
        values[j] = values[j - gap]
        j -= gap
      values[j] = key
    gap = gap shr 1

proc sortUnique(values: var seq[int]) =
  shellSort(values)
  if values.len == 0:
    return
  var writePos = 1
  for i in 1 ..< values.len:
    if values[i] != values[writePos - 1]:
      values[writePos] = values[i]
      inc writePos
  values.setLen(writePos)

proc lowerBound(values: seq[int], target: int): int =
  var low = 0
  var high = values.len
  while low < high:
    let mid = (low + high) shr 1
    if values[mid] < target:
      low = mid + 1
    else:
      high = mid
  result = low

proc solve() =
  let inputData = readStdinAll()
  var scanPos = 0
  let limitRow = nextInt(inputData, scanPos)
  let totalEvents = nextInt(inputData, scanPos)
  bitMax = limitRow + maxCols - 1
  let closeRowStride = limitRow + 1
  var closeOcc = newSeq[uint8]((maxCols + 1) * closeRowStride)
  for col in 1 .. maxCols:
    farHead[col] = -1
  let maxFarRow = limitRow + totalEvents + 2
  var farRowList: seq[int32] = @[]
  var farNextList: seq[int32] = @[]
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)

  for eventIndex in 0 ..< totalEvents:
    let eventKind = nextEvent(inputData, scanPos)
    let rowValue = nextInt(inputData, scanPos)
    let colValue = nextInt(inputData, scanPos)
    if eventKind == 'E':
      if rowValue <= limitRow:
        closeOcc[colValue * closeRowStride + rowValue] = 1
        if rowValue < limitRow:
          bit2DAdd(rowValue - colValue + maxCols, rowValue + colValue - 1, 1)
      elif rowValue <= maxFarRow:
        let nodeIndex = int32(farRowList.len)
        farRowList.add int32(rowValue)
        farNextList.add farHead[colValue]
        farHead[colValue] = nodeIndex
    elif eventKind == 'L':
      if rowValue <= limitRow:
        closeOcc[colValue * closeRowStride + rowValue] = 0
        if rowValue < limitRow:
          bit2DAdd(rowValue - colValue + maxCols, rowValue + colValue - 1, -1)
      elif rowValue <= maxFarRow:
        let nodeIndex = int32(farRowList.len)
        farRowList.add int32(rowValue)
        farNextList.add farHead[colValue]
        farHead[colValue] = nodeIndex
    else:
      let leftSeatOffset = colValue * closeRowStride + rowValue
      let rightSeatOffset = (colValue + 1) * closeRowStride + rowValue
      if closeOcc[leftSeatOffset] != 0 or closeOcc[rightSeatOffset] != 0:
        outputBuffer.add "No\n"
      else:
        let leftCount = bit2DSum(rowValue - colValue + maxCols, rowValue + colValue - 1)
        let rightCount = bit2DSum(rowValue - (colValue + 1) + maxCols, rowValue + colValue)
        appendInt(outputBuffer, int(leftCount) + int(rightCount))
        outputBuffer.add '\n'
      flushOutput(outputBuffer, false)

  var colState = newSeq[uint8](totalEvents + 4)
  var farLiveRows: seq[int32] = @[]
  var diffKeys = newSeq[int](maxCols * 2)
  var sumKeys = newSeq[int](maxCols * 2)
  var keyIndex = 0
  for col in 1 .. maxCols:
    var cursor = farHead[col]
    while cursor != -1:
      let rowOffset = int(farRowList[cursor]) - limitRow
      colState[rowOffset] = colState[rowOffset] xor 1
      cursor = farNextList[cursor]
    var firstRow = limitRow + 1
    while colState[firstRow - limitRow] != 0:
      inc firstRow
    var secondRow = firstRow + 1
    while colState[secondRow - limitRow] != 0:
      inc secondRow
    bestRowFirst[col] = firstRow
    bestRowSecond[col] = secondRow
    diffKeys[keyIndex] = firstRow - col
    sumKeys[keyIndex] = firstRow + col
    inc keyIndex
    diffKeys[keyIndex] = secondRow - col
    sumKeys[keyIndex] = secondRow + col
    inc keyIndex
    farLiveStart[col] = int32(farLiveRows.len)
    cursor = farHead[col]
    while cursor != -1:
      let rowValue = farRowList[cursor]
      let rowOffset = int(rowValue) - limitRow
      if colState[rowOffset] != 0:
        farLiveRows.add rowValue
        colState[rowOffset] = 0
      cursor = farNextList[cursor]
    farLiveEnd[col] = int32(farLiveRows.len)

  sortUnique(diffKeys)
  sortUnique(sumKeys)
  let diffLimit = diffKeys.len
  let sumLimit = sumKeys.len
  var bitDiff = newSeq[int32](diffLimit + 1)
  var bitSum = newSeq[int32](sumLimit + 1)

  for col in 1 .. maxCols:
    let colBase = col * closeRowStride
    for rowValue in 1 .. limitRow:
      if closeOcc[colBase + rowValue] != 0:
        let pos = lowerBound(diffKeys, rowValue - col)
        if pos < diffLimit:
          bit1DAdd(bitDiff, diffLimit, pos + 1)
    for liveIndex in int(farLiveStart[col]) ..< int(farLiveEnd[col]):
      let rowValue = int(farLiveRows[liveIndex])
      let pos = lowerBound(diffKeys, rowValue - col)
      if pos < diffLimit:
        bit1DAdd(bitDiff, diffLimit, pos + 1)
    let firstPos = lowerBound(diffKeys, bestRowFirst[col] - col)
    let secondPos = lowerBound(diffKeys, bestRowSecond[col] - col)
    inconvFirst[col] = bit1DSum(bitDiff, firstPos + 1)
    inconvSecond[col] = bit1DSum(bitDiff, secondPos + 1)

  for col in countdown(maxCols, 1):
    let firstPos = lowerBound(sumKeys, bestRowFirst[col] + col)
    let secondPos = lowerBound(sumKeys, bestRowSecond[col] + col)
    inconvFirst[col] += bit1DSum(bitSum, firstPos + 1)
    inconvSecond[col] += bit1DSum(bitSum, secondPos + 1)
    let colBase = col * closeRowStride
    for rowValue in 1 .. limitRow:
      if closeOcc[colBase + rowValue] != 0:
        let pos = lowerBound(sumKeys, rowValue + col)
        if pos < sumLimit:
          bit1DAdd(bitSum, sumLimit, pos + 1)
    for liveIndex in int(farLiveStart[col]) ..< int(farLiveEnd[col]):
      let rowValue = int(farLiveRows[liveIndex])
      let pos = lowerBound(sumKeys, rowValue + col)
      if pos < sumLimit:
        bit1DAdd(bitSum, sumLimit, pos + 1)

  var smallest = totalEvents + 1
  var secondSmallest = totalEvents + 1
  for col in 1 .. maxCols:
    let firstValue = int(inconvFirst[col])
    if firstValue < smallest:
      secondSmallest = smallest
      smallest = firstValue
    elif firstValue < secondSmallest:
      secondSmallest = firstValue
    let secondValue = int(inconvSecond[col])
    if secondValue < smallest:
      secondSmallest = smallest
      smallest = secondValue
    elif secondValue < secondSmallest:
      secondSmallest = secondValue

  appendInt(outputBuffer, smallest + secondSmallest)
  outputBuffer.add '\n'
  flushOutput(outputBuffer, true)

solve()
