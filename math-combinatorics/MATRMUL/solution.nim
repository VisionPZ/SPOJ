{.push checks: off, stackTrace: off, lineTrace: off.}
{.passC: "-O3".}

type
  Int32Array = ptr UncheckedArray[int32]
  Uint32Array = ptr UncheckedArray[uint32]
  Uint64Array = ptr UncheckedArray[uint64]
  SseVec {.importc: "__m128i", header: "<emmintrin.h>".} = object

proc mmSetZero(): SseVec {.importc: "_mm_setzero_si128", header: "<emmintrin.h>".}
proc mmLoadUnaligned(ptrAddr: pointer): SseVec {.importc: "_mm_loadu_si128", header: "<emmintrin.h>".}
proc mmStoreUnaligned(ptrAddr: pointer, vec: SseVec) {.importc: "_mm_storeu_si128", header: "<emmintrin.h>".}
proc mmMulEvenUint32(left, right: SseVec): SseVec {.importc: "_mm_mul_epu32", header: "<emmintrin.h>".}
proc mmAddUint64(left, right: SseVec): SseVec {.importc: "_mm_add_epi64", header: "<emmintrin.h>".}
proc mmBroadcastInt32(val: int32): SseVec {.importc: "_mm_set1_epi32", header: "<emmintrin.h>".}
proc mmShuffleInt32(vec: SseVec, mask: cint): SseVec {.importc: "_mm_shuffle_epi32", header: "<emmintrin.h>".}
proc mmUnpackLowUint64(left, right: SseVec): SseVec {.importc: "_mm_unpacklo_epi64", header: "<emmintrin.h>".}
proc mmUnpackHighUint64(left, right: SseVec): SseVec {.importc: "_mm_unpackhi_epi64", header: "<emmintrin.h>".}

const
  biasMask = 0x80000000'u32
  signedHalfLimit = 1'i64 shl 31
  leafMaxDim = 128
  baseMinDim = 64
  maxRecursionDepth = 7
  firstDigitCode = 48
  lastDigitCode = 57
  flushBlockBytes = 1 shl 17
  oddLaneShuffleMask = 0xF5.cint
  deepPadAlign = 64
  shallowPadAlign = 32
  deepBitCap = 25

var
  poolMatrixA: array[maxRecursionDepth, seq[int32]]
  poolMatrixB: array[maxRecursionDepth, seq[int32]]
  poolProduct: array[maxRecursionDepth, seq[uint64]]
  packedLeft: array[leafMaxDim * leafMaxDim, uint32]
  packedRight: array[leafMaxDim * leafMaxDim, uint32]
  rowSums: array[leafMaxDim, uint64]
  colSums: array[leafMaxDim, uint64]

proc nextUint64(inputData: string, scanPos: var int): uint64 =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value = 0'u64
  while scanPos < dataLen:
    let code = int(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10'u64 + uint64(code - firstDigitCode)
    inc scanPos
  result = value

proc multiplyLeaf(
  dim: int,
  matrixA: Int32Array, strideA: int,
  matrixB: Int32Array, strideB: int,
  matrixC: Uint64Array, strideC: int
) =
  let constTerm = uint64(dim) shl 62
  for row in 0 ..< dim:
    var sumRow = 0'u64
    let srcRow = row * strideA
    let dstRow = row * dim
    for k in 0 ..< dim:
      let biasedVal = uint32(matrixA[srcRow + k]) xor biasMask
      packedLeft[dstRow + k] = biasedVal
      sumRow += uint64(biasedVal)
    rowSums[row] = sumRow

  for col in 0 ..< dim:
    colSums[col] = 0'u64

  let alignedCols = (dim shr 3) shl 3
  var colBlock = 0
  var packPos = 0
  while colBlock < alignedCols:
    for k in 0 ..< dim:
      let srcBase = k * strideB + colBlock
      let b0 = uint32(matrixB[srcBase + 0]) xor biasMask
      let b1 = uint32(matrixB[srcBase + 1]) xor biasMask
      let b2 = uint32(matrixB[srcBase + 2]) xor biasMask
      let b3 = uint32(matrixB[srcBase + 3]) xor biasMask
      let b4 = uint32(matrixB[srcBase + 4]) xor biasMask
      let b5 = uint32(matrixB[srcBase + 5]) xor biasMask
      let b6 = uint32(matrixB[srcBase + 6]) xor biasMask
      let b7 = uint32(matrixB[srcBase + 7]) xor biasMask
      packedRight[packPos + 0] = b0
      packedRight[packPos + 1] = b1
      packedRight[packPos + 2] = b2
      packedRight[packPos + 3] = b3
      packedRight[packPos + 4] = b4
      packedRight[packPos + 5] = b5
      packedRight[packPos + 6] = b6
      packedRight[packPos + 7] = b7
      colSums[colBlock + 0] += uint64(b0)
      colSums[colBlock + 1] += uint64(b1)
      colSums[colBlock + 2] += uint64(b2)
      colSums[colBlock + 3] += uint64(b3)
      colSums[colBlock + 4] += uint64(b4)
      colSums[colBlock + 5] += uint64(b5)
      colSums[colBlock + 6] += uint64(b6)
      colSums[colBlock + 7] += uint64(b7)
      packPos += 8
    colBlock += 8

  for col in alignedCols ..< dim:
    var sumCol = 0'u64
    var srcIdx = col
    for k in 0 ..< dim:
      let biasedVal = uint32(matrixB[srcIdx]) xor biasMask
      sumCol += uint64(biasedVal)
      srcIdx += strideB
    colSums[col] = sumCol

  var lanePair0: array[2, uint64]
  var lanePair1: array[2, uint64]
  template flushBlockRow(
    rowIdx: int,
    colStart: int,
    even0, odd0, even1, odd1: SseVec,
    rowBiasSum: uint64
  ) =
    let dstBase = rowIdx * strideC + colStart
    mmStoreUnaligned(addr lanePair0[0], mmUnpackLowUint64(even0, odd0))
    mmStoreUnaligned(addr lanePair1[0], mmUnpackHighUint64(even0, odd0))
    matrixC[dstBase + 0] = lanePair0[0] - ((rowBiasSum + colSums[colStart + 0]) shl 31) + constTerm
    matrixC[dstBase + 1] = lanePair0[1] - ((rowBiasSum + colSums[colStart + 1]) shl 31) + constTerm
    matrixC[dstBase + 2] = lanePair1[0] - ((rowBiasSum + colSums[colStart + 2]) shl 31) + constTerm
    matrixC[dstBase + 3] = lanePair1[1] - ((rowBiasSum + colSums[colStart + 3]) shl 31) + constTerm
    mmStoreUnaligned(addr lanePair0[0], mmUnpackLowUint64(even1, odd1))
    mmStoreUnaligned(addr lanePair1[0], mmUnpackHighUint64(even1, odd1))
    matrixC[dstBase + 4] = lanePair0[0] - ((rowBiasSum + colSums[colStart + 4]) shl 31) + constTerm
    matrixC[dstBase + 5] = lanePair0[1] - ((rowBiasSum + colSums[colStart + 5]) shl 31) + constTerm
    matrixC[dstBase + 6] = lanePair1[0] - ((rowBiasSum + colSums[colStart + 6]) shl 31) + constTerm
    matrixC[dstBase + 7] = lanePair1[1] - ((rowBiasSum + colSums[colStart + 7]) shl 31) + constTerm

  var col = 0
  var panelBase = 0
  while col < alignedCols:
    var row = 0
    while row + 2 <= dim:
      let leftBase0 = row * dim
      let leftBase1 = leftBase0 + dim
      let rowBias0 = rowSums[row]
      let rowBias1 = rowSums[row + 1]
      var acc00 = mmSetZero()
      var acc01 = mmSetZero()
      var acc02 = mmSetZero()
      var acc03 = mmSetZero()
      var acc10 = mmSetZero()
      var acc11 = mmSetZero()
      var acc12 = mmSetZero()
      var acc13 = mmSetZero()
      var rightPos = panelBase
      for k in 0 ..< dim:
        let rightEven0 = mmLoadUnaligned(addr packedRight[rightPos])
        let rightOdd0 = mmShuffleInt32(rightEven0, oddLaneShuffleMask)
        let rightEven1 = mmLoadUnaligned(addr packedRight[rightPos + 4])
        let rightOdd1 = mmShuffleInt32(rightEven1, oddLaneShuffleMask)
        let leftVec0 = mmBroadcastInt32(cast[int32](packedLeft[leftBase0 + k]))
        let leftVec1 = mmBroadcastInt32(cast[int32](packedLeft[leftBase1 + k]))
        acc00 = mmAddUint64(acc00, mmMulEvenUint32(leftVec0, rightEven0))
        acc01 = mmAddUint64(acc01, mmMulEvenUint32(leftVec0, rightOdd0))
        acc02 = mmAddUint64(acc02, mmMulEvenUint32(leftVec0, rightEven1))
        acc03 = mmAddUint64(acc03, mmMulEvenUint32(leftVec0, rightOdd1))
        acc10 = mmAddUint64(acc10, mmMulEvenUint32(leftVec1, rightEven0))
        acc11 = mmAddUint64(acc11, mmMulEvenUint32(leftVec1, rightOdd0))
        acc12 = mmAddUint64(acc12, mmMulEvenUint32(leftVec1, rightEven1))
        acc13 = mmAddUint64(acc13, mmMulEvenUint32(leftVec1, rightOdd1))
        rightPos += 8
      flushBlockRow(row, col, acc00, acc01, acc02, acc03, rowBias0)
      flushBlockRow(row + 1, col, acc10, acc11, acc12, acc13, rowBias1)
      row += 2
    if row < dim:
      let leftBase = row * dim
      let rowBias = rowSums[row]
      let dstBase = row * strideC + col
      for offset in 0 ..< 8:
        var acc = 0'u64
        var rightPos = panelBase + offset
        for k in 0 ..< dim:
          acc += uint64(packedLeft[leftBase + k]) * uint64(packedRight[rightPos])
          rightPos += 8
        matrixC[dstBase + offset] = acc - ((rowBias + colSums[col + offset]) shl 31) + constTerm
    panelBase += dim * 8
    col += 8

  for tailCol in alignedCols ..< dim:
    let colBias = colSums[tailCol]
    for row in 0 ..< dim:
      let leftBase = row * dim
      var acc = 0'u64
      var srcIdx = tailCol
      for k in 0 ..< dim:
        let biasedRight = uint32(matrixB[srcIdx]) xor biasMask
        acc += uint64(packedLeft[leftBase + k]) * uint64(biasedRight)
        srcIdx += strideB
      matrixC[row * strideC + tailCol] = acc - ((rowSums[row] + colBias) shl 31) + constTerm

proc combineInt32(
  half: int,
  first: Int32Array, firstStride: int,
  second: Int32Array, secondStride: int,
  dest: Int32Array,
  subtract: bool
) =
  for row in 0 ..< half:
    let firstBase = row * firstStride
    let secondBase = row * secondStride
    let destBase = row * half
    if subtract:
      for col in 0 ..< half:
        dest[destBase + col] = first[firstBase + col] - second[secondBase + col]
    else:
      for col in 0 ..< half:
        dest[destBase + col] = first[firstBase + col] + second[secondBase + col]

proc strassenMultiply(
  dim, depth: int, maxAbs: int64,
  matrixA: Int32Array, strideA: int,
  matrixB: Int32Array, strideB: int,
  matrixC: Uint64Array, strideC: int
) =
  if dim <= baseMinDim or (dim and 1) != 0 or (dim <= leafMaxDim and maxAbs * 2 >= signedHalfLimit):
    multiplyLeaf(dim, matrixA, strideA, matrixB, strideB, matrixC, strideC)
    return

  let half = dim shr 1
  let cells = half * half
  if poolMatrixA[depth].len < cells:
    poolMatrixA[depth].setLen(cells)
    poolMatrixB[depth].setLen(cells)
    poolProduct[depth].setLen(cells)

  let scratchA = cast[Int32Array](addr poolMatrixA[depth][0])
  let scratchB = cast[Int32Array](addr poolMatrixB[depth][0])
  let scratchM = cast[Uint64Array](addr poolProduct[depth][0])

  let a11 = matrixA
  let a12 = cast[Int32Array](addr matrixA[half])
  let a21 = cast[Int32Array](addr matrixA[half * strideA])
  let a22 = cast[Int32Array](addr matrixA[half * strideA + half])

  let b11 = matrixB
  let b12 = cast[Int32Array](addr matrixB[half])
  let b21 = cast[Int32Array](addr matrixB[half * strideB])
  let b22 = cast[Int32Array](addr matrixB[half * strideB + half])

  let c11 = matrixC
  let c12 = cast[Uint64Array](addr matrixC[half])
  let c21 = cast[Uint64Array](addr matrixC[half * strideC])
  let c22 = cast[Uint64Array](addr matrixC[half * strideC + half])

  let nextAbs = maxAbs * 2

  combineInt32(half, a11, strideA, a22, strideA, scratchA, false)
  combineInt32(half, b11, strideB, b22, strideB, scratchB, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c11[dstBase + col] = val
      c22[dstBase + col] = val

  combineInt32(half, a21, strideA, a22, strideA, scratchA, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, b11, strideB, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c21[dstBase + col] = val
      c22[dstBase + col] -= val

  combineInt32(half, b12, strideB, b22, strideB, scratchB, true)
  strassenMultiply(half, depth + 1, nextAbs, a11, strideA, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c12[dstBase + col] = val
      c22[dstBase + col] += val

  combineInt32(half, b21, strideB, b11, strideB, scratchB, true)
  strassenMultiply(half, depth + 1, nextAbs, a22, strideA, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c11[dstBase + col] += val
      c21[dstBase + col] += val

  combineInt32(half, a11, strideA, a12, strideA, scratchA, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, b22, strideB, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      let val = scratchM[srcBase + col]
      c11[dstBase + col] -= val
      c12[dstBase + col] += val

  combineInt32(half, a21, strideA, a11, strideA, scratchA, true)
  combineInt32(half, b11, strideB, b12, strideB, scratchB, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      c22[dstBase + col] += scratchM[srcBase + col]

  combineInt32(half, a12, strideA, a22, strideA, scratchA, true)
  combineInt32(half, b21, strideB, b22, strideB, scratchB, false)
  strassenMultiply(half, depth + 1, nextAbs, scratchA, half, scratchB, half, scratchM, half)
  for row in 0 ..< half:
    let dstBase = row * strideC
    let srcBase = row * half
    for col in 0 ..< half:
      c11[dstBase + col] += scratchM[srcBase + col]

proc main() =
  var inputData = ""
  var line = ""
  while readLine(stdin, line):
    inputData.add(line)
    inputData.add('\n')

  var scanPos = 0
  let size = int(nextUint64(inputData, scanPos))
  let multA = uint32(nextUint64(inputData, scanPos))
  var seedA = uint32(nextUint64(inputData, scanPos))
  let incA = uint32(nextUint64(inputData, scanPos))
  let bitsA = int(nextUint64(inputData, scanPos))
  let multB = uint32(nextUint64(inputData, scanPos))
  var seedB = uint32(nextUint64(inputData, scanPos))
  let incB = uint32(nextUint64(inputData, scanPos))
  let bitsB = int(nextUint64(inputData, scanPos))

  let shiftA = 32 - bitsA
  let shiftB = 32 - bitsB
  let maxBits = if bitsA > bitsB: bitsA else: bitsB
  let paddedSize =
    if size <= leafMaxDim:
      size
    elif maxBits <= deepBitCap:
      ((size + deepPadAlign - 1) div deepPadAlign) * deepPadAlign
    else:
      ((size + shallowPadAlign - 1) div shallowPadAlign) * shallowPadAlign

  var matrixA = newSeq[int32](paddedSize * paddedSize)
  var matrixB = newSeq[int32](paddedSize * paddedSize)
  var matrixC = newSeq[uint64](paddedSize * paddedSize)

  for row in 0 ..< size:
    let rowBase = row * paddedSize
    for col in 0 ..< size:
      seedA = seedA * multA + incA
      seedB = seedB * multB + incB
      matrixA[rowBase + col] = int32(seedA shr shiftA)
      matrixB[rowBase + col] = int32(seedB shr shiftB)

  let initialMaxAbs = (1'i64 shl maxBits) - 1
  strassenMultiply(
    paddedSize, 0, initialMaxAbs,
    cast[Int32Array](addr matrixA[0]), paddedSize,
    cast[Int32Array](addr matrixB[0]), paddedSize,
    cast[Uint64Array](addr matrixC[0]), paddedSize
  )

  var outputBuffer = ""
  for row in 0 ..< size:
    var rowXor = 0'u64
    let rowBase = row * paddedSize
    for col in 0 ..< size:
      rowXor = rowXor xor matrixC[rowBase + col]
    if row > 0:
      outputBuffer.add(' ')
    outputBuffer.add($rowXor)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  outputBuffer.add('\n')
  stdout.write(outputBuffer)

main()
