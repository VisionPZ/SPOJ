{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 17
  inputChunkBytes = 1 shl 16
  zeroDigitCode = 48

type
  UInt128 = object
    high: uint64
    low: uint64

  SeriesAnswer = tuple[termCount: uint64, firstTerm: uint64, commonRatio: uint64]

proc fromUInt64(value: uint64): UInt128 =
  UInt128(high: 0'u64, low: value)

proc isZero128(value: UInt128): bool =
  value.high == 0'u64 and value.low == 0'u64

proc compare128(leftValue, rightValue: UInt128): int =
  if leftValue.high < rightValue.high: return -1
  if leftValue.high > rightValue.high: return 1
  if leftValue.low < rightValue.low: return -1
  if leftValue.low > rightValue.low: return 1
  0

proc add128(leftValue, rightValue: UInt128): UInt128 =
  let lowSum = leftValue.low + rightValue.low
  let carryValue = if lowSum < leftValue.low: 1'u64 else: 0'u64
  UInt128(high: leftValue.high + rightValue.high + carryValue, low: lowSum)

proc sub128(leftValue, rightValue: UInt128): UInt128 =
  let lowDifference = leftValue.low - rightValue.low
  let borrowValue = if leftValue.low < rightValue.low: 1'u64 else: 0'u64
  UInt128(high: leftValue.high - rightValue.high - borrowValue, low: lowDifference)

proc mul64To128(leftValue, rightValue: uint64): UInt128 =
  const limbMask = 0xFFFF_FFFF'u64
  let leftLow = leftValue and limbMask
  let leftHigh = leftValue shr 32
  let rightLow = rightValue and limbMask
  let rightHigh = rightValue shr 32
  let lowLow = leftLow * rightLow
  let crossHigh = leftLow * rightHigh
  let crossLow = leftHigh * rightLow
  let highHigh = leftHigh * rightHigh
  let middleValue = (lowLow shr 32) + (crossHigh and limbMask) + (crossLow and limbMask)
  let lowResult = (lowLow and limbMask) or ((middleValue and limbMask) shl 32)
  let highResult = highHigh + (crossHigh shr 32) + (crossLow shr 32) + (middleValue shr 32)
  UInt128(high: highResult, low: lowResult)

proc mul128By64Checked(factor: UInt128, multiplier: uint64): tuple[value: UInt128, overflow: bool] =
  let lowProduct = mul64To128(factor.low, multiplier)
  if factor.high == 0'u64:
    return (lowProduct, false)
  let highProduct = mul64To128(factor.high, multiplier)
  if highProduct.high != 0'u64:
    return (fromUInt64(0'u64), true)
  let combinedHigh = lowProduct.high + highProduct.low
  if combinedHigh < lowProduct.high:
    return (fromUInt64(0'u64), true)
  (UInt128(high: combinedHigh, low: lowProduct.low), false)

proc divMod128(dividend, divisor: UInt128): tuple[quotient, remainder: UInt128] =
  var quotientValue = fromUInt64(0'u64)
  var remainderValue = fromUInt64(0'u64)
  var bitIndex = 127
  while bitIndex >= 0:
    let overflowCarry = remainderValue.high shr 63
    let shiftedHigh = (remainderValue.high shl 1) or (remainderValue.low shr 63)
    let shiftedLow = remainderValue.low shl 1
    let incomingBit =
      if bitIndex >= 64: (dividend.high shr (bitIndex - 64)) and 1'u64
      else: (dividend.low shr bitIndex) and 1'u64
    let shiftedValue = UInt128(high: shiftedHigh, low: shiftedLow or incomingBit)
    var subtractNeeded = overflowCarry == 1'u64
    if not subtractNeeded:
      subtractNeeded = compare128(shiftedValue, divisor) >= 0
    if subtractNeeded:
      remainderValue = sub128(shiftedValue, divisor)
      if bitIndex >= 64:
        quotientValue.high = quotientValue.high or (1'u64 shl (bitIndex - 64))
      else:
        quotientValue.low = quotientValue.low or (1'u64 shl bitIndex)
    else:
      remainderValue = shiftedValue
    bitIndex -= 1
  (quotientValue, remainderValue)

proc integerSqrt128(value: UInt128): uint64 =
  var lowBound = 0'u64
  var highBound = 0xFFFF_FFFF_FFFF_FFFF'u64
  while lowBound < highBound:
    let midValue = highBound - ((highBound - lowBound) shr 1)
    if compare128(mul64To128(midValue, midValue), value) <= 0:
      lowBound = midValue
    else:
      highBound = midValue - 1'u64
  lowBound

proc solveSeries(third, thirdLast, seriesSum: UInt128): SeriesAnswer =
  if isZero128(third) and isZero128(thirdLast):
    return (6'u64, seriesSum.low, 0'u64)
  if compare128(third, thirdLast) == 0:
    let divisionSum =
      if isZero128(seriesSum):
        UInt128(high: 1'u64, low: 0'u64)
      else:
        seriesSum
    let quotientDivision = divMod128(divisionSum, third)
    if isZero128(quotientDivision.remainder) and
        quotientDivision.quotient.high == 0'u64 and
        quotientDivision.quotient.low >= 1'u64:
      return (quotientDivision.quotient.low, third.low, 1'u64)
  if not isZero128(third) and not isZero128(thirdLast):
    let effectiveSum =
      if isZero128(seriesSum):
        UInt128(high: 0'u64, low: 0xFFFF_FFFF_FFFF_FFFF'u64)
      else:
        seriesSum
    let ratioDivision = divMod128(effectiveSum, thirdLast)
    let quotientFloor = ratioDivision.quotient
    if compare128(quotientFloor, fromUInt64(7'u64)) >= 0:
      let doubledFloor = add128(quotientFloor, quotientFloor)
      let quadrupledFloor = add128(doubledFloor, doubledFloor)
      let discriminant = sub128(quadrupledFloor, fromUInt64(3'u64))
      let oddRoot = integerSqrt128(discriminant)
      let baseRatio = (oddRoot - 1'u64) div 2'u64
      var candidateRatio = baseRatio - 1'u64
      var attempt = 0
      while attempt < 3:
        let ratioGuess = candidateRatio
        candidateRatio += 1'u64
        attempt += 1
        if ratioGuess < 2'u64:
          continue
        let ratioSquare = mul64To128(ratioGuess, ratioGuess)
        let squareDivision = divMod128(third, ratioSquare)
        if not isZero128(squareDivision.remainder):
          continue
        if squareDivision.quotient.high != 0'u64:
          continue
        let firstCandidate = squareDivision.quotient.low
        if firstCandidate == 0'u64:
          continue
        var currentTerm = fromUInt64(firstCandidate)
        var runningSum = fromUInt64(0'u64)
        var matchedStep = -1
        var stepIndex = 0
        while stepIndex <= 128:
          if currentTerm.high != 0'u64:
            break
          runningSum = add128(runningSum, currentTerm)
          if compare128(runningSum, effectiveSum) > 0:
            break
          if compare128(currentTerm, thirdLast) == 0:
            matchedStep = stepIndex
          if matchedStep >= 0 and
              matchedStep + 2 == stepIndex and
              compare128(runningSum, effectiveSum) == 0:
            return (uint64(stepIndex + 1), firstCandidate, ratioGuess)
          let nextProduct = mul128By64Checked(currentTerm, ratioGuess)
          if nextProduct.overflow:
            break
          currentTerm = nextProduct.value
          stepIndex += 1
  (6'u64, third.low, 1'u64)

proc nextUInt128(inputData: string, scanPos: var int, foundToken: var bool): UInt128 =
  while scanPos < inputData.len and
      (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    foundToken = false
    return fromUInt64(0'u64)
  foundToken = true
  var value = fromUInt64(0'u64)
  while scanPos < inputData.len and
      inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    let digitValue = uint64(int(inputData[scanPos]) - zeroDigitCode)
    let multiplied = mul128By64Checked(value, 10'u64)
    value = add128(multiplied.value, fromUInt64(digitValue))
    scanPos += 1
  value

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc main() =
  var inputData = ""
  var chunk = newString(inputChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], inputChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = inputData.len
    inputData.setLen(previousLength + bytesRead)
    copyMem(addr inputData[previousLength], addr chunk[0], bytesRead)
  var scanPos = 0
  var foundToken = false
  let caseCountValue = nextUInt128(inputData, scanPos, foundToken)
  if not foundToken:
    return
  let caseCount = caseCountValue.low
  var outputBuffer = ""
  var caseIndex = 0'u64
  while caseIndex < caseCount:
    let third = nextUInt128(inputData, scanPos, foundToken)
    let thirdLast = nextUInt128(inputData, scanPos, foundToken)
    let seriesSum = nextUInt128(inputData, scanPos, foundToken)
    let answer = solveSeries(third, thirdLast, seriesSum)
    outputBuffer.add $answer.termCount
    outputBuffer.add '\n'
    if answer.commonRatio == 1'u64:
      let repeatedTerm = " " & $answer.firstTerm
      outputBuffer.add $answer.firstTerm
      if outputBuffer.len >= flushBlockBytes:
        flushOutput(outputBuffer)
      var termIndex = 1'u64
      while termIndex < answer.termCount:
        outputBuffer.add repeatedTerm
        if outputBuffer.len >= flushBlockBytes:
          flushOutput(outputBuffer)
        termIndex += 1
    else:
      var currentTerm = answer.firstTerm
      var termIndex = 0'u64
      while termIndex < answer.termCount:
        if termIndex > 0'u64:
          outputBuffer.add ' '
        outputBuffer.add $currentTerm
        if outputBuffer.len >= flushBlockBytes:
          flushOutput(outputBuffer)
        if termIndex + 1'u64 < answer.termCount:
          currentTerm = currentTerm * answer.commonRatio
        termIndex += 1
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      flushOutput(outputBuffer)
    caseIndex += 1
  flushOutput(outputBuffer)

main()
