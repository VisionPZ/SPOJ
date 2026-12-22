{.push checks: off.}
{.passC: "-O3".}

const
  firstDigitValue = 48
  flushBlockBytes = 1 shl 18
  inputReserveBytes = 1 shl 18
  maxMulSteps = 32

proc appendPositiveInt(outputBuffer: var string, value: int64) =
  if value < 10:
    outputBuffer.add char(firstDigitValue + int(value))
    return
  var digits: array[20, char]
  var remaining = value
  var digitCount = 0
  while remaining > 0:
    digits[digitCount] = char(firstDigitValue + int(remaining mod 10))
    remaining = remaining div 10
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer.add digits[digitCount]

proc readNextInt(inputData: string, scanPos: var int, hasValue: var bool): int64 =
  let totalLength = inputData.len
  while scanPos < totalLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= totalLength:
    hasValue = false
    return 0
  var parsedValue: int64 = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  hasValue = true
  return parsedValue

proc appendProgram(outputBuffer: var string, counts: array[maxMulSteps, int64], mulCount: int) =
  var mulRun = 0
  var hasToken = false
  for slotIndex in 0..mulCount:
    if counts[slotIndex] > 0:
      if mulRun > 0:
        if hasToken:
          outputBuffer.add ' '
        appendPositiveInt(outputBuffer, int64(mulRun))
        outputBuffer.add 'M'
        hasToken = true
        mulRun = 0
      if hasToken:
        outputBuffer.add ' '
      appendPositiveInt(outputBuffer, counts[slotIndex])
      outputBuffer.add 'A'
      hasToken = true
    if slotIndex < mulCount:
      inc mulRun
  if mulRun > 0:
    if hasToken:
      outputBuffer.add ' '
    appendPositiveInt(outputBuffer, int64(mulRun))
    outputBuffer.add 'M'
  outputBuffer.add '\n'

proc solveCase(
  addStep: int64,
  mulFactor: int64,
  inputLow: int64,
  inputHigh: int64,
  targetLow: int64,
  targetHigh: int64,
  outputBuffer: var string
) =
  if inputLow >= targetLow and inputHigh <= targetHigh:
    outputBuffer.add "empty\n"
    return
  if inputHigh > targetHigh:
    outputBuffer.add "impossible\n"
    return
  if mulFactor == 1:
    let needAdds = (targetLow - inputLow + addStep - 1) div addStep
    let maxAdds = (targetHigh - inputHigh) div addStep
    if needAdds <= maxAdds:
      appendPositiveInt(outputBuffer, needAdds)
      outputBuffer.add "A\n"
    else:
      outputBuffer.add "impossible\n"
    return

  var maxPower = targetHigh div inputHigh
  if inputHigh > inputLow:
    let spreadLimit = (targetHigh - targetLow) div (inputHigh - inputLow)
    if spreadLimit < maxPower:
      maxPower = spreadLimit
  if maxPower < 1:
    outputBuffer.add "impossible\n"
    return

  var powers: array[maxMulSteps, int64]
  var maxMulCount = 0
  powers[0] = 1
  let stopBeforeMul = maxPower div mulFactor
  while powers[maxMulCount] <= stopBeforeMul:
    powers[maxMulCount + 1] = powers[maxMulCount] * mulFactor
    inc maxMulCount

  var currentCounts: array[maxMulSteps, int64]
  var bestCounts: array[maxMulSteps, int64]
  var bestLength: int64 = -1
  var bestMulCount = 0
  var mulCount = maxMulCount

  while mulCount >= 0:
    let powerValue = powers[mulCount]
    let scaledLow = powerValue * inputLow
    let scaledHigh = powerValue * inputHigh
    var lowTarget: int64 = 0
    if targetLow > scaledLow:
      lowTarget = (targetLow - scaledLow + addStep - 1) div addStep
    let highTarget = (targetHigh - scaledHigh) div addStep

    if lowTarget <= highTarget:
      let topQuot = lowTarget div powerValue
      if bestLength < 0 or int64(mulCount) + topQuot <= bestLength:
        var remLow = lowTarget
        var remHigh = highTarget
        var addTotal: int64 = 0
        var pruned = false
        for slotIndex in 0..mulCount:
          if remLow == 0:
            currentCounts[slotIndex] = 0
          else:
            let stepPower = powers[mulCount - slotIndex]
            let lowQuot = remLow div stepPower
            let highQuot = remHigh div stepPower
            if lowQuot < highQuot:
              var chosenCount = lowQuot
              if (remLow mod stepPower) != 0:
                chosenCount = lowQuot + 1
              currentCounts[slotIndex] = chosenCount
              addTotal = addTotal + chosenCount
              remLow = 0
            else:
              currentCounts[slotIndex] = lowQuot
              addTotal = addTotal + lowQuot
              remLow = remLow mod stepPower
              remHigh = remHigh mod stepPower
            if bestLength >= 0 and int64(mulCount) + addTotal > bestLength:
              pruned = true
              break
        if not pruned:
          let currentLength = int64(mulCount) + addTotal
          var takeCurrent = false
          if bestLength < 0 or currentLength < bestLength:
            takeCurrent = true
          elif currentLength == bestLength:
            let sharedMax = if mulCount < bestMulCount: mulCount else: bestMulCount
            for compareIndex in 0..sharedMax:
              if currentCounts[compareIndex] != bestCounts[compareIndex]:
                takeCurrent = currentCounts[compareIndex] > bestCounts[compareIndex]
                break
          if takeCurrent:
            bestLength = currentLength
            bestMulCount = mulCount
            for copyIndex in 0..mulCount:
              bestCounts[copyIndex] = currentCounts[copyIndex]
    dec mulCount

  if bestLength < 0:
    outputBuffer.add "impossible\n"
  elif bestLength == 0:
    outputBuffer.add "empty\n"
  else:
    appendProgram(outputBuffer, bestCounts, bestMulCount)

var inputData = newStringOfCap(inputReserveBytes)
var readChunk = newString(flushBlockBytes)
while true:
  let readCount = stdin.readBuffer(addr readChunk[0], flushBlockBytes)
  if readCount <= 0:
    break
  let oldLen = inputData.len
  inputData.setLen(oldLen + readCount)
  copyMem(addr inputData[oldLen], addr readChunk[0], readCount)

var outputBuffer = newStringOfCap(flushBlockBytes + 256)
var scanPos = 0
var hasValue = false
var caseNumber = 0

while true:
  let addStep = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let mulFactor = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let inputLow = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let inputHigh = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let targetLow = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let targetHigh = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  if addStep == 0 and mulFactor == 0 and inputLow == 0 and inputHigh == 0 and targetLow == 0 and targetHigh == 0:
    break
  inc caseNumber
  outputBuffer.add "Case "
  appendPositiveInt(outputBuffer, int64(caseNumber))
  outputBuffer.add ": "
  solveCase(addStep, mulFactor, inputLow, inputHigh, targetLow, targetHigh, outputBuffer)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
