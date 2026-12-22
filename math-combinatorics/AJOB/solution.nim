{.push checks: off.}
{.passC: "-O3".}

const
  maxPrimeLimit = 100001
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushSafetyBytes = 32
  firstDigitCode = 48

var
  inputBuffer: array[inputBufferSize, char]
  inputCursor: int
  inputLength: int
  outputBuffer: array[outputBufferSize, char]
  outputCursor: int
  factorialTable: array[maxPrimeLimit, int64]
  cachedPrime: int64
  cachedLimit: int

proc refillInput(): bool =
  inputCursor = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLength > 0

proc readNextByte(currentChar: var char): bool {.inline.} =
  if inputCursor >= inputLength:
    if not refillInput():
      return false
  currentChar = inputBuffer[inputCursor]
  inc inputCursor
  return true

proc readNextInt64(parsedValue: var int64): bool =
  var currentChar = '\0'
  while true:
    if not readNextByte(currentChar):
      return false
    if currentChar > ' ':
      break
  var accumulator = 0'i64
  while currentChar >= '0' and currentChar <= '9':
    accumulator = accumulator * 10'i64 + int64(int(currentChar) - firstDigitCode)
    if not readNextByte(currentChar):
      break
  parsedValue = accumulator
  return true

proc flushOutput() =
  if outputCursor > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputCursor)
    outputCursor = 0

proc writeAnswerLine(answerValue: int64) =
  if outputCursor + flushSafetyBytes > outputBufferSize:
    flushOutput()
  if answerValue == 0'i64:
    outputBuffer[outputCursor] = '0'
    inc outputCursor
  else:
    var digitStack: array[24, char]
    var digitCount = 0
    var remaining = answerValue
    while remaining > 0'i64:
      let quotient = remaining div 10'i64
      digitStack[digitCount] = char(firstDigitCode + int(remaining - quotient * 10'i64))
      inc digitCount
      remaining = quotient
    while digitCount > 0:
      dec digitCount
      outputBuffer[outputCursor] = digitStack[digitCount]
      inc outputCursor
  outputBuffer[outputCursor] = '\n'
  inc outputCursor

proc modPower(baseValue, exponentValue, primeMod: int64): int64 =
  var powerResult = 1'i64
  var baseFactor = baseValue mod primeMod
  var remainingExp = exponentValue
  while remainingExp > 0'i64:
    if (remainingExp and 1'i64) != 0'i64:
      powerResult = (powerResult * baseFactor) mod primeMod
    baseFactor = (baseFactor * baseFactor) mod primeMod
    remainingExp = remainingExp shr 1
  result = powerResult

proc ensureFactorials(targetLimit: int, primeMod: int64) =
  if cachedPrime != primeMod:
    cachedPrime = primeMod
    cachedLimit = 0
    factorialTable[0] = 1'i64
  if targetLimit > cachedLimit:
    var running = factorialTable[cachedLimit]
    for factorIdx in (cachedLimit + 1) .. targetLimit:
      running = (running * int64(factorIdx)) mod primeMod
      factorialTable[factorIdx] = running
    cachedLimit = targetLimit

proc smallBinomialMod(topDigit, chooseDigit: int, primeMod: int64): int64 =
  if chooseDigit > topDigit:
    return 0'i64
  var reducedChoose = chooseDigit
  if reducedChoose > topDigit - reducedChoose:
    reducedChoose = topDigit - reducedChoose
  if reducedChoose == 0:
    return 1'i64
  if reducedChoose == 1:
    return int64(topDigit)
  ensureFactorials(topDigit, primeMod)
  let denominator = (factorialTable[reducedChoose] * factorialTable[topDigit - reducedChoose]) mod primeMod
  result = (factorialTable[topDigit] * modPower(denominator, primeMod - 2'i64, primeMod)) mod primeMod

proc countSubsequencesMod(wordCount, dropCount, primeMod: int64): int64 =
  var topValue = wordCount + 1'i64
  var chooseValue = dropCount + 1'i64
  if chooseValue > topValue:
    return 0'i64
  if chooseValue > topValue - chooseValue:
    chooseValue = topValue - chooseValue
  var wayCount = 1'i64
  while chooseValue > 0'i64:
    let topDigit = int(topValue mod primeMod)
    let chooseDigit = int(chooseValue mod primeMod)
    if chooseDigit > topDigit:
      return 0'i64
    let digitWays = smallBinomialMod(topDigit, chooseDigit, primeMod)
    wayCount = (wayCount * digitWays) mod primeMod
    if wayCount == 0'i64:
      return 0'i64
    topValue = topValue div primeMod
    chooseValue = chooseValue div primeMod
  result = wayCount

proc main() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  var wordCount = 0'i64
  var dropCount = 0'i64
  var primeMod = 0'i64
  for caseIdx in 0'i64 ..< caseCount:
    if not readNextInt64(wordCount):
      break
    if not readNextInt64(dropCount):
      break
    if not readNextInt64(primeMod):
      break
    writeAnswerLine(countSubsequencesMod(wordCount, dropCount, primeMod))
  flushOutput()

main()
