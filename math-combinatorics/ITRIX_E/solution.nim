{.push checks: off.}
{.passC: "-O3".}

const
  limbBase = 1000000000'u64
  limbDigits = 9
  maxLimbs = 12
  inputChunkBytes = 1 shl 16
  flushBlockBytes = 1 shl 18
  zeroDigitCode = ord('0')

type
  BigUint = object
    limbs: array[maxLimbs, uint32]
    limbCount: int

proc readInput(): string =
  var chunk = newString(inputChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], inputChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunk[0], bytesRead)

proc nextUint64(buffer: string, scanPos: var int): uint64 =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0'u64
  while scanPos < totalLength:
    let digitCode = ord(buffer[scanPos]) - zeroDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10'u64 + uint64(digitCode)
    inc scanPos
  result = value

proc fromUint64(value: uint64): BigUint =
  var remaining = value
  while remaining > 0'u64:
    result.limbs[result.limbCount] = uint32(remaining mod limbBase)
    remaining = remaining div limbBase
    inc result.limbCount

proc addSmall(value: BigUint, addend: uint64): BigUint =
  result = value
  var carry = addend
  var limbIndex = 0
  while carry > 0'u64:
    let combined = uint64(result.limbs[limbIndex]) + carry
    result.limbs[limbIndex] = uint32(combined mod limbBase)
    carry = combined div limbBase
    inc limbIndex
  if limbIndex > result.limbCount:
    result.limbCount = limbIndex

proc addBig(left, right: BigUint): BigUint =
  let limit = if left.limbCount > right.limbCount: left.limbCount else: right.limbCount
  var carry = 0'u64
  var limbIndex = 0
  while limbIndex < limit or carry > 0'u64:
    let combined = uint64(left.limbs[limbIndex]) + uint64(right.limbs[limbIndex]) + carry
    if combined >= limbBase:
      result.limbs[limbIndex] = uint32(combined - limbBase)
      carry = 1'u64
    else:
      result.limbs[limbIndex] = uint32(combined)
      carry = 0'u64
    inc limbIndex
  result.limbCount = limbIndex

proc mulSmall(value: BigUint, factor: uint64): BigUint =
  if value.limbCount == 0 or factor == 0'u64:
    return
  var carry = 0'u64
  for limbIndex in 0 ..< value.limbCount:
    let product = uint64(value.limbs[limbIndex]) * factor + carry
    result.limbs[limbIndex] = uint32(product mod limbBase)
    carry = product div limbBase
  var totalLimbs = value.limbCount
  while carry > 0'u64:
    result.limbs[totalLimbs] = uint32(carry mod limbBase)
    carry = carry div limbBase
    inc totalLimbs
  result.limbCount = totalLimbs

proc mulBig(left, right: BigUint): BigUint =
  if left.limbCount == 0 or right.limbCount == 0:
    return
  var accum: array[maxLimbs, uint64]
  for leftIndex in 0 ..< left.limbCount:
    let leftDigit = uint64(left.limbs[leftIndex])
    if leftDigit == 0'u64:
      continue
    for rightIndex in 0 ..< right.limbCount:
      accum[leftIndex + rightIndex] += leftDigit * uint64(right.limbs[rightIndex])
  let upperBound = left.limbCount + right.limbCount - 1
  var carry = 0'u64
  var limbIndex = 0
  while limbIndex < upperBound or carry > 0'u64:
    let combined = accum[limbIndex] + carry
    result.limbs[limbIndex] = uint32(combined mod limbBase)
    carry = combined div limbBase
    inc limbIndex
  while limbIndex > 0 and result.limbs[limbIndex - 1] == 0'u32:
    dec limbIndex
  result.limbCount = limbIndex

proc solveCase(rowInput, colInput: uint64): BigUint =
  var shortSide = rowInput
  var longSide = colInput
  if shortSide > longSide:
    let savedSide = shortSide
    shortSide = longSide
    longSide = savedSide
  if shortSide <= 1'u64 or longSide <= 2'u64:
    return
  let longMinusThree = fromUint64(longSide - 3'u64)
  let longProduct = mulBig(fromUint64(longSide), longMinusThree)
  let shortRem = shortSide mod 3'u64
  if shortRem == 2'u64:
    let factorOne = fromUint64(shortSide)
    let factorTwo = fromUint64(shortSide - 1'u64)
    let thirdPlus = (shortSide div 3'u64) + 1'u64
    let tail = mulSmall(fromUint64(thirdPlus), 2'u64)
    let factorThree = addBig(longProduct, tail)
    return mulBig(mulBig(factorOne, factorTwo), factorThree)
  let factorOne = if shortRem == 0'u64: fromUint64(shortSide div 3'u64) else: fromUint64(shortSide)
  let factorTwo = if shortRem == 0'u64: fromUint64(shortSide - 1'u64) else: fromUint64((shortSide - 1'u64) div 3'u64)
  let tail = addSmall(mulSmall(fromUint64(shortSide), 2'u64), 2'u64)
  let factorThree = addBig(mulSmall(longProduct, 3'u64), tail)
  result = mulBig(mulBig(factorOne, factorTwo), factorThree)

proc appendBigUint(outputBuffer: var string, outputPos: var int, value: BigUint) =
  if value.limbCount == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
    return
  var digitStack: array[limbDigits, char]
  var topLimb = value.limbs[value.limbCount - 1]
  var topLen = 0
  while topLimb > 0'u32:
    digitStack[topLen] = char(zeroDigitCode + int(topLimb mod 10'u32))
    topLimb = topLimb div 10'u32
    inc topLen
  while topLen > 0:
    dec topLen
    outputBuffer[outputPos] = digitStack[topLen]
    inc outputPos
  for limbIndex in countdown(value.limbCount - 2, 0):
    var chunk = value.limbs[limbIndex]
    for slot in countdown(limbDigits - 1, 0):
      digitStack[slot] = char(zeroDigitCode + int(chunk mod 10'u32))
      chunk = chunk div 10'u32
    for slot in 0 ..< limbDigits:
      outputBuffer[outputPos] = digitStack[slot]
      inc outputPos

proc main() =
  let inputData = readInput()
  var scanPos = 0
  let caseCount = int(nextUint64(inputData, scanPos))
  var outputBuffer = newString(flushBlockBytes + 128)
  var outputPos = 0
  for caseIndex in 0 ..< caseCount:
    let rowCount = nextUint64(inputData, scanPos)
    let colCount = nextUint64(inputData, scanPos)
    let answer = solveCase(rowCount, colCount)
    appendBigUint(outputBuffer, outputPos, answer)
    outputBuffer[outputPos] = '\n'
    inc outputPos
    if outputPos >= flushBlockBytes:
      discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
      outputPos = 0
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)

main()
