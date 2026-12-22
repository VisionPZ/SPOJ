{.push checks: off.}
{.passC: "-O3".}

const
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushMargin = 128
  zeroDigitCode = ord('0')
  scenarioPrefix = "Scenario #"
  winMiddle = ": Ronny wins in time "
  loseTail = ": Ronny will be annihilated\n"

var
  inputBuffer: array[inputBufferSize, char]
  inputPos: int
  inputLength: int
  outputBuffer: array[outputBufferSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLength = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLength > 0

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLength:
      if not refillInput():
        return false
    ch = inputBuffer[inputPos]
    inc inputPos

  var value = 0'i64
  while ch >= '0' and ch <= '9':
    value = value * 10'i64 + int64(ord(ch) - zeroDigitCode)
    if inputPos >= inputLength:
      if not refillInput():
        break
    ch = inputBuffer[inputPos]
    inc inputPos

  parsed = sign * value
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeText(text: string) =
  for i in 0 ..< text.len:
    outputBuffer[outputPos] = text[i]
    inc outputPos

proc writeUnsigned(value: int64) =
  var digits: array[24, char]
  var digitCount = 0
  var current = value
  if current == 0'i64:
    outputBuffer[outputPos] = '0'
    inc outputPos
    return
  while current > 0'i64:
    let quotient = current div 10'i64
    let digit = current - quotient * 10'i64
    digits[digitCount] = char(zeroDigitCode + int(digit))
    inc digitCount
    current = quotient
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputPos] = digits[digitCount]
    inc outputPos

proc distanceForRests(totalTime, restCount, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  let moveTime = totalTime - restCount
  let compoundBoosts = maxCompound + restCount * restoreRate
  let boostCount = if moveTime < compoundBoosts: moveTime else: compoundBoosts
  result = moveTime * normalSpeed + boostCount * boostGain

proc maxDistance(totalTime, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  if totalTime <= 0'i64:
    return 0'i64
  if totalTime <= maxCompound:
    return totalTime * (normalSpeed + boostGain)
  var bestDistance = distanceForRests(totalTime, 0'i64, normalSpeed, boostGain, maxCompound, restoreRate)
  if restoreRate * boostGain > normalSpeed:
    let restFloor = (totalTime - maxCompound) div (restoreRate + 1'i64)
    let floorDistance = distanceForRests(totalTime, restFloor, normalSpeed, boostGain, maxCompound, restoreRate)
    if floorDistance > bestDistance:
      bestDistance = floorDistance
    let restCeil = restFloor + 1'i64
    if restCeil <= totalTime:
      let ceilDistance = distanceForRests(totalTime, restCeil, normalSpeed, boostGain, maxCompound, restoreRate)
      if ceilDistance > bestDistance:
        bestDistance = ceilDistance
  result = bestDistance

proc findMinWinTime(rivalTime, finishDistance, normalSpeed, boostGain, maxCompound, restoreRate: int64): int64 =
  let maxAllowedTime = rivalTime - 1'i64
  if maxAllowedTime < 1'i64:
    return -1'i64
  if maxDistance(maxAllowedTime, normalSpeed, boostGain, maxCompound, restoreRate) < finishDistance:
    return -1'i64
  var lowTime = 1'i64
  var highTime = maxAllowedTime
  while lowTime < highTime:
    let midTime = lowTime + (highTime - lowTime) div 2'i64
    if maxDistance(midTime, normalSpeed, boostGain, maxCompound, restoreRate) >= finishDistance:
      highTime = midTime
    else:
      lowTime = midTime + 1'i64
  result = lowTime

proc solveAll() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  for caseIndex in 1'i64 .. caseCount:
    var rivalTime = 0'i64
    var finishDistance = 0'i64
    var normalSpeed = 0'i64
    var boostGain = 0'i64
    var maxCompound = 0'i64
    var restoreRate = 0'i64
    if not readNextInt64(rivalTime):
      break
    if not readNextInt64(finishDistance):
      break
    if not readNextInt64(normalSpeed):
      break
    if not readNextInt64(boostGain):
      break
    if not readNextInt64(maxCompound):
      break
    if not readNextInt64(restoreRate):
      break

    if outputPos + flushMargin >= outputBufferSize:
      flushOutput()

    let winTime = findMinWinTime(rivalTime, finishDistance, normalSpeed, boostGain, maxCompound, restoreRate)
    writeText(scenarioPrefix)
    writeUnsigned(caseIndex)
    if winTime < 0'i64:
      writeText(loseTail)
    else:
      writeText(winMiddle)
      writeUnsigned(winTime)
      outputBuffer[outputPos] = '\n'
      inc outputPos

  flushOutput()

solveAll()
