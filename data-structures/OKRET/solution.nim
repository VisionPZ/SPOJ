{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  spaceCode = 32

proc readAllInput(): string =
  var inputData = newString(readChunkBytes)
  var usedBytes = 0
  var capacity = readChunkBytes
  while true:
    if capacity - usedBytes < readChunkBytes:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[usedBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    usedBytes = usedBytes + bytesRead
  inputData.setLen(usedBytes)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc readTextBounds(inputData: string, scanPos: var int, textStart, textLen: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  textStart = scanPos
  while scanPos < totalLen and ord(inputData[scanPos]) > spaceCode:
    inc scanPos
  textLen = scanPos - textStart

proc splitAt(segStart, segLen: var seq[int32], segReversed: var seq[bool],
             segCount: var int, startSeg, startPos, cutPos, textLen: int): int =
  if cutPos <= 0:
    return 0
  if cutPos >= textLen:
    return segCount
  var segIdx = startSeg
  var curPos = startPos
  while segIdx < segCount:
    let length = int(segLen[segIdx])
    if curPos == cutPos:
      return segIdx
    if curPos + length > cutPos:
      let leftLen = cutPos - curPos
      let rightLen = length - leftLen
      for moveIdx in countdown(segCount - 1, segIdx + 1):
        segStart[moveIdx + 1] = segStart[moveIdx]
        segLen[moveIdx + 1] = segLen[moveIdx]
        segReversed[moveIdx + 1] = segReversed[moveIdx]
      let origStart = int(segStart[segIdx])
      let isRev = segReversed[segIdx]
      if isRev:
        segStart[segIdx] = int32(origStart + rightLen)
        segStart[segIdx + 1] = int32(origStart)
      else:
        segStart[segIdx] = int32(origStart)
        segStart[segIdx + 1] = int32(origStart + leftLen)
      segLen[segIdx] = int32(leftLen)
      segLen[segIdx + 1] = int32(rightLen)
      segReversed[segIdx + 1] = isRev
      inc segCount
      return segIdx + 1
    curPos = curPos + length
    inc segIdx
  result = segCount

proc reverseSegmentRange(segStart, segLen: var seq[int32], segReversed: var seq[bool],
                         firstSeg, endSeg: int) =
  var swapLeft = firstSeg
  var swapRight = endSeg - 1
  while swapLeft < swapRight:
    let holdStart = segStart[swapLeft]
    let holdLen = segLen[swapLeft]
    let holdRev = segReversed[swapLeft]
    segStart[swapLeft] = segStart[swapRight]
    segLen[swapLeft] = segLen[swapRight]
    segReversed[swapLeft] = not segReversed[swapRight]
    segStart[swapRight] = holdStart
    segLen[swapRight] = holdLen
    segReversed[swapRight] = not holdRev
    inc swapLeft
    dec swapRight
  if swapLeft == swapRight:
    segReversed[swapLeft] = not segReversed[swapLeft]

proc writeFinalText(inputData: var string, textStart: int,
                    segStart, segLen: seq[int32], segReversed: seq[bool],
                    segCount: int) =
  var outputBuffer = newString(flushBlockBytes)
  var outPos = 0
  for segIdx in 0 ..< segCount:
    let baseOffset = textStart + int(segStart[segIdx])
    let length = int(segLen[segIdx])
    if segReversed[segIdx]:
      var readPos = baseOffset + length - 1
      var remaining = length
      while remaining > 0:
        let spaceLeft = flushBlockBytes - outPos
        let chunkLen = if remaining < spaceLeft: remaining else: spaceLeft
        for step in 0 ..< chunkLen:
          outputBuffer[outPos + step] = inputData[readPos - step]
        outPos = outPos + chunkLen
        readPos = readPos - chunkLen
        remaining = remaining - chunkLen
        if outPos == flushBlockBytes:
          stdout.write(outputBuffer)
          outPos = 0
    else:
      var readPos = baseOffset
      var remaining = length
      while remaining > 0:
        let spaceLeft = flushBlockBytes - outPos
        let chunkLen = if remaining < spaceLeft: remaining else: spaceLeft
        copyMem(addr outputBuffer[outPos], addr inputData[readPos], chunkLen)
        outPos = outPos + chunkLen
        readPos = readPos + chunkLen
        remaining = remaining - chunkLen
        if outPos == flushBlockBytes:
          stdout.write(outputBuffer)
          outPos = 0
  outputBuffer[outPos] = '\n'
  inc outPos
  outputBuffer.setLen(outPos)
  stdout.write(outputBuffer)

proc solve() =
  var inputData = readAllInput()
  var scanPos = 0
  var textStart = 0
  var textLen = 0
  readTextBounds(inputData, scanPos, textStart, textLen)
  let stepCount = nextInt(inputData, scanPos)
  let maxSegments = stepCount * 2 + 2
  var segStart = newSeq[int32](maxSegments)
  var segLen = newSeq[int32](maxSegments)
  var segReversed = newSeq[bool](maxSegments)
  segStart[0] = 0
  segLen[0] = int32(textLen)
  segReversed[0] = false
  var segCount = 1
  for stepIdx in 0 ..< stepCount:
    let leftPos = nextInt(inputData, scanPos) - 1
    let rightPos = nextInt(inputData, scanPos) - 1
    if leftPos < rightPos:
      let firstSeg = splitAt(segStart, segLen, segReversed, segCount, 0, 0, leftPos, textLen)
      let endSeg = splitAt(segStart, segLen, segReversed, segCount, firstSeg, leftPos, rightPos + 1, textLen)
      reverseSegmentRange(segStart, segLen, segReversed, firstSeg, endSeg)
  writeFinalText(inputData, textStart, segStart, segLen, segReversed, segCount)

solve()
