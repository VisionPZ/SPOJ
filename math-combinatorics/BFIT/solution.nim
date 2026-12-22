{.push checks: off.}
{.passC: "-O3".}

const
  inputBufferSize = 1 shl 20
  outputFlushBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  minusSignCode = 45
  plusSignCode = 43
  scaleFactor = 10000'i64

var
  inputBuffer: array[inputBufferSize, char]
  inputPos = 0
  inputLen = 0
  reachedEof = false

proc refillInput() =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  inputPos = 0
  if inputLen == 0:
    reachedEof = true

proc readNextInt64(hasValue: var bool): int64 =
  var negative = false
  var byteCode = 0
  while true:
    if inputPos >= inputLen:
      refillInput()
      if reachedEof:
        hasValue = false
        return 0
    byteCode = int(inputBuffer[inputPos])
    inc inputPos
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    if byteCode == minusSignCode:
      negative = true
      byteCode = firstDigitCode
      break
    if byteCode == plusSignCode:
      byteCode = firstDigitCode
      break
  var parsedValue = int64(byteCode - firstDigitCode)
  while true:
    if inputPos >= inputLen:
      refillInput()
      if reachedEof:
        break
    byteCode = int(inputBuffer[inputPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    inc inputPos
    parsedValue = parsedValue * 10'i64 + int64(byteCode - firstDigitCode)
  hasValue = true
  if negative:
    return -parsedValue
  return parsedValue

proc appendRounded(outputBuffer: var string, numerator: int64, denominator: int64) =
  let isNegative = numerator < 0'i64
  let absNumerator = if isNegative: -numerator else: numerator
  var wholePart = absNumerator div denominator
  let remainder = absNumerator mod denominator
  let scaledRemainder = remainder * scaleFactor
  var fracPart = scaledRemainder div denominator
  let tieRemainder = scaledRemainder mod denominator
  let doubleTie = tieRemainder * 2'i64
  if doubleTie > denominator or (doubleTie == denominator and (fracPart and 1'i64) == 1'i64):
    inc fracPart
  if fracPart >= scaleFactor:
    fracPart = 0'i64
    inc wholePart
  if isNegative and (wholePart != 0'i64 or fracPart != 0'i64):
    outputBuffer.add '-'
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10'i64:
    outputBuffer.add "000"
  elif fracPart < 100'i64:
    outputBuffer.add "00"
  elif fracPart < 1000'i64:
    outputBuffer.add '0'
  outputBuffer.add $fracPart

proc solveAll() =
  var hasValue = false
  let caseCount = readNextInt64(hasValue)
  if not hasValue:
    return
  var outputBuffer = newStringOfCap(outputFlushBytes + 64)
  var caseIndex = 0'i64
  while caseIndex < caseCount:
    let sampleCount = readNextInt64(hasValue)
    if not hasValue:
      break
    if sampleCount <= 0'i64:
      outputBuffer.add "0.0000 0.0000\n"
    elif sampleCount == 1'i64:
      let singleValue = readNextInt64(hasValue)
      if not hasValue:
        break
      outputBuffer.add "0.0000 "
      outputBuffer.appendRounded(singleValue, 1'i64)
      outputBuffer.add '\n'
    else:
      var sumValues = 0'i64
      var sumWeighted = 0'i64
      var stepIndex = 1'i64
      while stepIndex <= sampleCount:
        let currentValue = readNextInt64(hasValue)
        if not hasValue:
          break
        sumValues += currentValue
        sumWeighted += stepIndex * currentValue
        inc stepIndex
      let slopeNumerator = 12'i64 * sumWeighted - 6'i64 * (sampleCount + 1'i64) * sumValues
      let slopeDenominator = sampleCount * (sampleCount + 1'i64) * (sampleCount - 1'i64)
      let interceptNumerator = (2'i64 * sampleCount + 1'i64) * sumValues - 3'i64 * sumWeighted
      let interceptDenominator = (sampleCount * (sampleCount - 1'i64)) div 2'i64
      outputBuffer.appendRounded(slopeNumerator, slopeDenominator)
      outputBuffer.add ' '
      outputBuffer.appendRounded(interceptNumerator, interceptDenominator)
      outputBuffer.add '\n'
    if outputBuffer.len >= outputFlushBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    inc caseIndex
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solveAll()
