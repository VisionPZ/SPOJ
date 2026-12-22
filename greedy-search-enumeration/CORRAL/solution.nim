{.push checks: off.}
{.passC: "-O3".}

import algorithm

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  endMask = 0xFFFFFFFF'i64
  noNode = -1'i32
  largeBest = 1_000_000_000

proc readAllStdin(): string =
  result = newStringOfCap(1 shl 20)
  var lineBuf = ""
  while stdin.readLine(lineBuf):
    result.add(lineBuf)
    result.add('\n')

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0'i64
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc solve() =
  let inputData = readAllStdin()
  var scanPos = 0
  let circumference = nextInt64(inputData, scanPos)
  let coverCount = int(nextInt64(inputData, scanPos))

  var outputBuffer = newStringOfCap(flushBlockBytes)
  var packedKeys = newSeq[int64](coverCount)
  for idx in 0..<coverCount:
    let startPos = nextInt64(inputData, scanPos)
    let lengthVal = nextInt64(inputData, scanPos)
    if lengthVal >= circumference:
      outputBuffer.add("1\n")
      stdout.write(outputBuffer)
      return
    let endPos = startPos + lengthVal
    packedKeys[idx] = (startPos shl 32) or (endMask - endPos)

  packedKeys.sort(system.cmp[int64])

  var origStart = newSeqOfCap[int64](coverCount)
  var origEnd = newSeqOfCap[int64](coverCount)
  var maxOrigEnd = -1'i64
  for idx in 0..<coverCount:
    let packed = packedKeys[idx]
    let startPos = packed shr 32
    let endPos = endMask - (packed and endMask)
    if endPos > maxOrigEnd:
      origStart.add(startPos)
      origEnd.add(endPos)
      maxOrigEnd = endPos

  let origCount = origStart.len
  var segStart = newSeqOfCap[int64](origCount * 2)
  var segEnd = newSeqOfCap[int64](origCount * 2)
  for idx in 0..<origCount:
    segStart.add(origStart[idx])
    segEnd.add(origEnd[idx])
  for idx in 0..<origCount:
    let wrappedEnd = origEnd[idx] + circumference
    if wrappedEnd > maxOrigEnd:
      segStart.add(origStart[idx] + circumference)
      segEnd.add(wrappedEnd)

  let segCount = segStart.len
  var nextIdx = newSeq[int32](segCount)
  for idx in 0..<segCount:
    nextIdx[idx] = noNode

  var reachPos = 0
  for idx in 0..<segCount:
    if reachPos < idx:
      reachPos = idx
    let curEnd = segEnd[idx]
    while reachPos + 1 < segCount and segStart[reachPos + 1] <= curEnd:
      inc reachPos
    if reachPos > idx:
      nextIdx[idx] = int32(reachPos)

  var headChild = newSeq[int32](segCount)
  var nextSibling = newSeq[int32](segCount)
  for idx in 0..<segCount:
    headChild[idx] = noNode
    nextSibling[idx] = noNode
  for idx in countdown(segCount - 1, 0):
    let parentIdx = nextIdx[idx]
    if parentIdx != noNode:
      nextSibling[idx] = headChild[parentIdx]
      headChild[parentIdx] = int32(idx)

  var pathEnd = newSeq[int64](segCount)
  var pathEdge = newSeq[int32](segCount)
  var pathMinAnc = newSeq[int32](segCount)
  var bestCount = largeBest

  for rootIdx in 0..<segCount:
    if nextIdx[rootIdx] == noNode:
      var top = 0
      pathEnd[0] = segEnd[rootIdx]
      pathEdge[0] = headChild[rootIdx]
      pathMinAnc[0] = 0'i32
      while top >= 0:
        let childIdx = pathEdge[top]
        if childIdx == noNode:
          dec top
        else:
          pathEdge[top] = nextSibling[childIdx]
          let childStart = segStart[childIdx]
          let newTop = top + 1
          var loBound = int(pathMinAnc[top])
          if childStart < circumference:
            let targetEnd = childStart + circumference
            if pathEnd[0] >= targetEnd:
              var leftIdx = loBound
              var rightIdx = top
              while leftIdx < rightIdx:
                let midIdx = (leftIdx + rightIdx + 1) shr 1
                if pathEnd[midIdx] >= targetEnd:
                  leftIdx = midIdx
                else:
                  rightIdx = midIdx - 1
              let neededCount = newTop - leftIdx + 1
              if neededCount < bestCount:
                bestCount = neededCount
              loBound = leftIdx
          pathEnd[newTop] = segEnd[childIdx]
          pathEdge[newTop] = headChild[childIdx]
          pathMinAnc[newTop] = int32(loBound)
          top = newTop

  outputBuffer.add($bestCount)
  outputBuffer.add('\n')
  stdout.write(outputBuffer)

solve()
