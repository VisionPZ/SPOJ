{.push checks: off.}
{.passC: "-O3".}

const bitWidth = 16
const fullMask = (1 shl bitWidth) - 1
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxHalfBits = 8

var rightCount = 0
var rightUp: array[maxHalfBits, int]
var rightDown: array[maxHalfBits, int]
var allowWhenZero: array[maxHalfBits, array[4, uint64]]
var allowWhenOne: array[maxHalfBits, array[4, uint64]]

proc readNextInt(inputText: string, scanPos: var int): int =
  let textLen = inputText.len
  while scanPos < textLen and (inputText[scanPos] < '0' or inputText[scanPos] > '9'):
    inc scanPos
  var parsedValue = 0
  while scanPos < textLen and inputText[scanPos] >= '0' and inputText[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputText[scanPos]) - firstDigitValue)
    inc scanPos
  parsedValue

proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  int((bits * 0x0101010101010101'u64) shr 56)

proc countRightAssignments(
  rightIdx: int,
  forcedZeroMask: int,
  forcedOneMask: int,
  maskWord0: uint64,
  maskWord1: uint64,
  maskWord2: uint64,
  maskWord3: uint64
): int =
  if (maskWord0 or maskWord1 or maskWord2 or maskWord3) == 0'u64:
    return 0
  if rightIdx == rightCount:
    return popcount64(maskWord0) + popcount64(maskWord1) + popcount64(maskWord2) + popcount64(maskWord3)
  var subtotal = 0
  let selfBit = 1 shl rightIdx
  if (forcedOneMask and selfBit) == 0:
    subtotal = subtotal + countRightAssignments(
      rightIdx + 1,
      forcedZeroMask or rightDown[rightIdx],
      forcedOneMask,
      maskWord0 and allowWhenZero[rightIdx][0],
      maskWord1 and allowWhenZero[rightIdx][1],
      maskWord2 and allowWhenZero[rightIdx][2],
      maskWord3 and allowWhenZero[rightIdx][3]
    )
  if (forcedZeroMask and selfBit) == 0:
    subtotal = subtotal + countRightAssignments(
      rightIdx + 1,
      forcedZeroMask,
      forcedOneMask or rightUp[rightIdx],
      maskWord0 and allowWhenOne[rightIdx][0],
      maskWord1 and allowWhenOne[rightIdx][1],
      maskWord2 and allowWhenOne[rightIdx][2],
      maskWord3 and allowWhenOne[rightIdx][3]
    )
  subtotal

proc countUpperSets(
  varyingMask: int,
  andWhenBitSet: array[bitWidth, int]
): int =
  var classCount = 0
  var classRawMask: array[bitWidth, int]
  var bitToClass: array[bitWidth, int]
  for bitIndex in 0..<bitWidth:
    bitToClass[bitIndex] = -1
    if (varyingMask and (1 shl bitIndex)) != 0:
      let rawImplied = andWhenBitSet[bitIndex] and varyingMask
      var foundClass = -1
      for prevClass in 0..<classCount:
        if classRawMask[prevClass] == rawImplied:
          foundClass = prevClass
          break
      if foundClass == -1:
        foundClass = classCount
        classRawMask[classCount] = rawImplied
        inc classCount
      bitToClass[bitIndex] = foundClass

  var upMask: array[bitWidth, int]
  var downMask: array[bitWidth, int]
  for srcClass in 0..<classCount:
    let rawImplied = classRawMask[srcClass]
    for bitIndex in 0..<bitWidth:
      if (rawImplied and (1 shl bitIndex)) != 0:
        let dstClass = bitToClass[bitIndex]
        upMask[srcClass] = upMask[srcClass] or (1 shl dstClass)
        downMask[dstClass] = downMask[dstClass] or (1 shl srcClass)

  var isolatedCount = 0
  var activeCount = 0
  var classToActive: array[bitWidth, int]
  var activeOriginal: array[bitWidth, int]
  for classIndex in 0..<classCount:
    let selfBit = 1 shl classIndex
    if upMask[classIndex] == selfBit and downMask[classIndex] == selfBit:
      inc isolatedCount
      classToActive[classIndex] = -1
    else:
      classToActive[classIndex] = activeCount
      activeOriginal[activeCount] = classIndex
      inc activeCount

  if activeCount == 0:
    return 1 shl isolatedCount

  var activeUp: array[bitWidth, int]
  var activeDown: array[bitWidth, int]
  for activeIdx in 0..<activeCount:
    let origIdx = activeOriginal[activeIdx]
    for dstClass in 0..<classCount:
      if (upMask[origIdx] and (1 shl dstClass)) != 0:
        let dstActive = classToActive[dstClass]
        if dstActive != -1:
          activeUp[activeIdx] = activeUp[activeIdx] or (1 shl dstActive)
      if (downMask[origIdx] and (1 shl dstClass)) != 0:
        let dstActive = classToActive[dstClass]
        if dstActive != -1:
          activeDown[activeIdx] = activeDown[activeIdx] or (1 shl dstActive)

  let leftCount = activeCount div 2
  rightCount = activeCount - leftCount
  let leftFullMask = (1 shl leftCount) - 1
  let leftStateCount = 1 shl leftCount

  var validLeft: array[4, uint64]
  for leftState in 0..<leftStateCount:
    var isValid = true
    for leftIdx in 0..<leftCount:
      if (leftState and (1 shl leftIdx)) != 0:
        let requiredBits = activeUp[leftIdx] and leftFullMask
        if (leftState and requiredBits) != requiredBits:
          isValid = false
          break
    if isValid:
      let wordIdx = leftState shr 6
      validLeft[wordIdx] = validLeft[wordIdx] or (1'u64 shl (leftState and 63))

  for rightIdx in 0..<rightCount:
    let globalIdx = leftCount + rightIdx
    rightUp[rightIdx] = activeUp[globalIdx] shr leftCount
    rightDown[rightIdx] = activeDown[globalIdx] shr leftCount
    let forcedOneInLeft = activeUp[globalIdx] and leftFullMask
    let forcedZeroInLeft = activeDown[globalIdx] and leftFullMask
    for wordIdx in 0..3:
      allowWhenZero[rightIdx][wordIdx] = 0'u64
      allowWhenOne[rightIdx][wordIdx] = 0'u64
    for leftState in 0..<leftStateCount:
      let wordIdx = leftState shr 6
      let stateBit = 1'u64 shl (leftState and 63)
      if (leftState and forcedZeroInLeft) == 0:
        allowWhenZero[rightIdx][wordIdx] = allowWhenZero[rightIdx][wordIdx] or stateBit
      if (leftState and forcedOneInLeft) == forcedOneInLeft:
        allowWhenOne[rightIdx][wordIdx] = allowWhenOne[rightIdx][wordIdx] or stateBit

  let activeTotal = countRightAssignments(
    0,
    0,
    0,
    validLeft[0],
    validLeft[1],
    validLeft[2],
    validLeft[3]
  )
  activeTotal shl isolatedCount

proc solve() =
  var inputData = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputData.add currentLine
    inputData.add ' '

  var scanPos = 0
  let caseCount = readNextInt(inputData, scanPos)
  var outputBuffer = ""
  var andWhenBitSet: array[bitWidth, int]

  for caseIndex in 1..caseCount:
    let elementCount = readNextInt(inputData, scanPos)
    for bitIndex in 0..<bitWidth:
      andWhenBitSet[bitIndex] = fullMask
    var commonOnes = fullMask
    var unionBits = 0
    for itemIndex in 0..<elementCount:
      let elementValue = readNextInt(inputData, scanPos)
      commonOnes = commonOnes and elementValue
      unionBits = unionBits or elementValue
      var bitValue = 1
      for bitIndex in 0..<bitWidth:
        if (elementValue and bitValue) != 0:
          andWhenBitSet[bitIndex] = andWhenBitSet[bitIndex] and elementValue
        bitValue = bitValue shl 1
    let varyingMask = unionBits xor commonOnes
    let completeSize = countUpperSets(varyingMask, andWhenBitSet)
    let missingCount = completeSize - elementCount
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    outputBuffer.add $missingCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
