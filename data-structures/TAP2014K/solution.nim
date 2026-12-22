{.push checks: off.}
{.passC: "-O3".}

const alphabetSize = 26'u8
const firstDigitValue = 48
const firstLetterValue = 97
const inputChunkBytes = 1 shl 20
const flushBlockBytes = 1 shl 18
const rebuildLimit = 400
const blockBufferCap = rebuildLimit + 16

type SegmentBlock = object
  startPos: int32
  length: int32
  shiftVal: uint8
  revFlag: uint8
  padZero: uint8
  padOne: uint8

proc readAllInput(): string =
  var inputBuffer = newString(inputChunkBytes)
  var totalRead = 0
  while true:
    let roomBytes = inputBuffer.len - totalRead
    let gotBytes = readBuffer(stdin, addr inputBuffer[totalRead], roomBytes)
    if gotBytes == 0:
      break
    totalRead += gotBytes
    if totalRead == inputBuffer.len:
      inputBuffer.setLen(totalRead * 2)
  inputBuffer.setLen(totalRead)
  result = inputBuffer

proc nextInt(inputData: string, scanPos: var int): int32 =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value: int32 = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i32 + int32(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc loadWord(inputData: string, scanPos: var int, targetBuf: var seq[uint8]): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  let wordStart = scanPos
  while scanPos < totalLen and inputData[scanPos] > ' ':
    inc scanPos
  let wordLen = scanPos - wordStart
  targetBuf.setLen(wordLen)
  for idx in 0..<wordLen:
    targetBuf[idx] = uint8(int(inputData[wordStart + idx]) - firstLetterValue)
  result = wordLen

proc rebuildText(sourceBuf: var seq[uint8], destBuf: var seq[uint8],
                 blocks: var seq[SegmentBlock], blockCount: int) =
  destBuf.setLen(0)
  for blockIdx in 0..<blockCount:
    let seg = blocks[blockIdx]
    let spanLen = int(seg.length)
    let shiftVal = seg.shiftVal
    let srcStart = int(seg.startPos)
    let dstStart = destBuf.len
    destBuf.setLen(dstStart + spanLen)
    if seg.revFlag == 0'u8:
      if shiftVal == 0'u8:
        copyMem(addr destBuf[dstStart], addr sourceBuf[srcStart], spanLen)
      else:
        for offset in 0..<spanLen:
          var shifted = sourceBuf[srcStart + offset] + shiftVal
          if shifted >= alphabetSize:
            shifted -= alphabetSize
          destBuf[dstStart + offset] = shifted
    else:
      let srcLast = srcStart + spanLen - 1
      if shiftVal == 0'u8:
        for offset in 0..<spanLen:
          destBuf[dstStart + offset] = sourceBuf[srcLast - offset]
      else:
        for offset in 0..<spanLen:
          var shifted = sourceBuf[srcLast - offset] + shiftVal
          if shifted >= alphabetSize:
            shifted -= alphabetSize
          destBuf[dstStart + offset] = shifted
  swap(sourceBuf, destBuf)

proc transformBlock(seg: SegmentBlock): SegmentBlock {.inline.} =
  var updated = seg
  updated.revFlag = updated.revFlag xor 1'u8
  inc updated.shiftVal
  if updated.shiftVal == alphabetSize:
    updated.shiftVal = 0'u8
  result = updated

proc appendLine(outputBuffer: var string, textBuf: var seq[uint8], wordLen: int) =
  if outputBuffer.len + wordLen + 1 >= flushBlockBytes and outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
  let writeStart = outputBuffer.len
  outputBuffer.setLen(writeStart + wordLen + 1)
  for idx in 0..<wordLen:
    outputBuffer[writeStart + idx] = char(int(textBuf[idx]) + firstLetterValue)
  outputBuffer[writeStart + wordLen] = '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt(inputData, scanPos))
  var sourceBuf: seq[uint8] = @[]
  var destBuf: seq[uint8] = @[]
  var blocks = newSeq[SegmentBlock](blockBufferCap)
  var scratch = newSeq[SegmentBlock](blockBufferCap)
  var outputBuffer = newStringOfCap(flushBlockBytes + 1024)
  for caseIdx in 0..<caseCount:
    let wordLen = loadWord(inputData, scanPos, sourceBuf)
    let opCount = int(nextInt(inputData, scanPos))
    var blockCount = 1
    blocks[0] = SegmentBlock(startPos: 0'i32, length: int32(wordLen), shiftVal: 0'u8, revFlag: 0'u8)
    for opIdx in 0..<opCount:
      let leftStart = nextInt(inputData, scanPos)
      let leftEnd = nextInt(inputData, scanPos)
      let rightStart = nextInt(inputData, scanPos)
      let rightEnd = nextInt(inputData, scanPos)
      let cutTargets = [leftStart - 1'i32, leftEnd, rightStart - 1'i32, rightEnd]
      var cutIndices = [0, 0, 0, 0]
      var cutNumber = 0
      var coveredLen: int32 = 0
      var scanBlock = 0
      while cutNumber < 4 and scanBlock < blockCount:
        let targetPos = cutTargets[cutNumber]
        let curLen = blocks[scanBlock].length
        if coveredLen == targetPos:
          cutIndices[cutNumber] = scanBlock
          inc cutNumber
        elif coveredLen + curLen > targetPos:
          let leftLen = targetPos - coveredLen
          let rightLen = curLen - leftLen
          let tailCount = blockCount - scanBlock - 1
          if tailCount > 0:
            moveMem(addr blocks[scanBlock + 2], addr blocks[scanBlock + 1],
                    tailCount * sizeof(SegmentBlock))
          inc blockCount
          let oldSeg = blocks[scanBlock]
          if oldSeg.revFlag == 0'u8:
            blocks[scanBlock] = SegmentBlock(
              startPos: oldSeg.startPos, length: leftLen,
              shiftVal: oldSeg.shiftVal, revFlag: 0'u8)
            blocks[scanBlock + 1] = SegmentBlock(
              startPos: oldSeg.startPos + leftLen, length: rightLen,
              shiftVal: oldSeg.shiftVal, revFlag: 0'u8)
          else:
            blocks[scanBlock] = SegmentBlock(
              startPos: oldSeg.startPos + rightLen, length: leftLen,
              shiftVal: oldSeg.shiftVal, revFlag: 1'u8)
            blocks[scanBlock + 1] = SegmentBlock(
              startPos: oldSeg.startPos, length: rightLen,
              shiftVal: oldSeg.shiftVal, revFlag: 1'u8)
          coveredLen += leftLen
          inc scanBlock
          cutIndices[cutNumber] = scanBlock
          inc cutNumber
        else:
          coveredLen += curLen
          inc scanBlock
      while cutNumber < 4:
        cutIndices[cutNumber] = blockCount
        inc cutNumber
      let firstCut = cutIndices[0]
      let secondCut = cutIndices[1]
      let thirdCut = cutIndices[2]
      let fourthCut = cutIndices[3]
      let middleCount = thirdCut - secondCut
      var writeIdx = 0
      for segIdx in countdown(fourthCut - 1, thirdCut):
        scratch[writeIdx] = transformBlock(blocks[segIdx])
        inc writeIdx
      if middleCount > 0:
        copyMem(addr scratch[writeIdx], addr blocks[secondCut],
                middleCount * sizeof(SegmentBlock))
        writeIdx += middleCount
      for segIdx in countdown(secondCut - 1, firstCut):
        scratch[writeIdx] = transformBlock(blocks[segIdx])
        inc writeIdx
      copyMem(addr blocks[firstCut], addr scratch[0],
              writeIdx * sizeof(SegmentBlock))
      if blockCount >= rebuildLimit:
        rebuildText(sourceBuf, destBuf, blocks, blockCount)
        blockCount = 1
        blocks[0] = SegmentBlock(startPos: 0'i32, length: int32(wordLen), shiftVal: 0'u8, revFlag: 0'u8)
    if blockCount > 1 or blocks[0].revFlag != 0'u8 or blocks[0].shiftVal != 0'u8:
      rebuildText(sourceBuf, destBuf, blocks, blockCount)
    appendLine(outputBuffer, sourceBuf, wordLen)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
