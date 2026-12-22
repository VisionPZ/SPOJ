{.push checks: off.}
{.passC: "-O3".}

const
  MaxHalf = 13
  MaxHalfMasks = 1 shl MaxHalf
  MaxLowMasks = 1 shl (MaxHalf div 2)
  MaxHighMasks = 1 shl (MaxHalf - (MaxHalf div 2))
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18

type
  RightEntry = object
    lowPart: uint8
    highPart: uint8
    cutVal: int16

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  popcntTable: array[MaxHalfMasks, uint8]
  adjLeft: array[MaxHalf, int32]
  adjRight: array[MaxHalf, int32]
  adjLeftFromR: array[MaxHalf, int32]
  degRight: array[MaxHalf, int32]
  degLeftFromR: array[MaxHalf, int32]
  rightCut: array[MaxHalfMasks, int16]
  bucketCounts: array[MaxHalf + 1, int32]
  groupStart: array[MaxHalf + 1, int32]
  groupEnd: array[MaxHalf + 1, int32]
  bucketCursor: array[MaxHalf + 1, int32]
  rightEntries: array[MaxHalfMasks, RightEntry]
  weights: array[MaxHalf, int32]
  lowSums: array[MaxLowMasks, int32]
  highSums: array[MaxHighMasks, int32]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc appendInt(value: int) =
  var digits: array[16, char]
  var count = 0
  var rem = value
  if rem == 0:
    outputBuffer.add('0')
  else:
    while rem > 0:
      let nextRem = rem div 10
      digits[count] = char(ord('0') + (rem - nextRem * 10))
      inc count
      rem = nextRem
    for idx in countdown(count - 1, 0):
      outputBuffer.add(digits[idx])
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc solve() =
  inputData = readAllStdin()
  var vertexCount = 0
  var edgeCount = 0
  if not readNextInt(vertexCount):
    return
  if not readNextInt(edgeCount):
    return
  let halfCount = vertexCount div 2
  let lowCount = halfCount div 2
  let highCount = halfCount - lowCount
  let lowMaskLimit = (1 shl lowCount) - 1
  let halfMaskCount = 1 shl halfCount
  let fullHalfMask = int32(halfMaskCount - 1)
  for edgeIdx in 0 ..< edgeCount:
    var u = 0
    var v = 0
    discard readNextInt(u)
    discard readNextInt(v)
    dec u
    dec v
    if u < halfCount and v < halfCount:
      adjLeft[u] = adjLeft[u] or int32(1 shl v)
      adjLeft[v] = adjLeft[v] or int32(1 shl u)
    elif u >= halfCount and v >= halfCount:
      let ru = u - halfCount
      let rv = v - halfCount
      adjRight[ru] = adjRight[ru] or int32(1 shl rv)
      adjRight[rv] = adjRight[rv] or int32(1 shl ru)
    else:
      var lu = u
      var rv = v
      if lu > rv:
        let tmp = lu
        lu = rv
        rv = tmp
      let rLocal = rv - halfCount
      adjLeftFromR[rLocal] = adjLeftFromR[rLocal] or int32(1 shl lu)
      inc degRight[lu]
      inc degLeftFromR[rLocal]
  popcntTable[0] = 0'u8
  for mask in 1 ..< halfMaskCount:
    popcntTable[mask] = popcntTable[mask shr 1] + uint8(mask and 1)
  for rightMask in 0 ..< halfMaskCount:
    let compRight = fullHalfMask xor int32(rightMask)
    var cutHere = 0'i32
    var scanMask = rightMask
    var bitIdx = 0
    while scanMask != 0:
      if (scanMask and 1) != 0:
        cutHere += int32(popcntTable[int(adjRight[bitIdx] and compRight)])
      scanMask = scanMask shr 1
      inc bitIdx
    rightCut[rightMask] = int16(cutHere)
    inc bucketCounts[int(popcntTable[rightMask])]
  var runningOffset = 0'i32
  for size in 0 .. halfCount:
    groupStart[size] = runningOffset
    bucketCursor[size] = runningOffset
    runningOffset += bucketCounts[size]
    groupEnd[size] = runningOffset
  for rightMask in 0 ..< halfMaskCount:
    let size = int(popcntTable[rightMask])
    let pos = bucketCursor[size]
    rightEntries[pos] = RightEntry(
      lowPart: uint8(rightMask and lowMaskLimit),
      highPart: uint8(rightMask shr lowCount),
      cutVal: rightCut[rightMask]
    )
    inc bucketCursor[size]
  var bestCut = high(int32)
  var bestLeftMask = 1'i32
  var bestRightMask = 0'i32
  let subLeftCount = 1 shl (halfCount - 1)
  for subLeft in 0 ..< subLeftCount:
    let leftMask = int32((subLeft shl 1) or 1)
    let compLeft = fullHalfMask xor leftMask
    var baseLeft = 0'i32
    var scanLeft = int(leftMask)
    var leftIdx = 0
    while scanLeft != 0:
      if (scanLeft and 1) != 0:
        baseLeft += int32(popcntTable[int(adjLeft[leftIdx] and compLeft)]) + degRight[leftIdx]
      scanLeft = scanLeft shr 1
      inc leftIdx
    for rightIdx in 0 ..< halfCount:
      let shared = int32(popcntTable[int(adjLeftFromR[rightIdx] and leftMask)])
      weights[rightIdx] = degLeftFromR[rightIdx] - (shared shl 1)
    lowSums[0] = 0'i32
    for bitIdx in 0 ..< lowCount:
      let bitVal = 1 shl bitIdx
      let wVal = weights[bitIdx]
      for m in 0 ..< bitVal:
        lowSums[m or bitVal] = lowSums[m] + wVal
    highSums[0] = 0'i32
    for bitIdx in 0 ..< highCount:
      let bitVal = 1 shl bitIdx
      let wVal = weights[lowCount + bitIdx]
      for m in 0 ..< bitVal:
        highSums[m or bitVal] = highSums[m] + wVal
    let needRight = halfCount - int(popcntTable[int(leftMask)])
    let startIdx = groupStart[needRight]
    let stopIdx = groupEnd[needRight]
    for idx in startIdx ..< stopIdx:
      let entry = rightEntries[idx]
      let total = baseLeft + int32(entry.cutVal) + lowSums[int(entry.lowPart)] + highSums[int(entry.highPart)]
      if total < bestCut:
        bestCut = total
        bestLeftMask = leftMask
        bestRightMask = int32(entry.lowPart) or (int32(entry.highPart) shl lowCount)
  let bestFullMask = bestLeftMask or (bestRightMask shl halfCount)
  var firstOut = true
  for vertexIdx in 0 ..< vertexCount:
    if (bestFullMask and int32(1 shl vertexIdx)) != 0:
      if not firstOut:
        outputBuffer.add(' ')
      firstOut = false
      appendInt(vertexIdx + 1)
  outputBuffer.add('\n')
  flushOutput()

solve()
