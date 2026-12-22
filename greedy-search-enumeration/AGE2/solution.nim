{.push checks: off.}
{.passC: "-O3".}

const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const maxExtraVillagers: uint64 = 3000000000'u64
const searchRadius: uint64 = 32'u64
const maskLow32: uint64 = 0xffffffff'u64
const maxUint64: uint64 = 0xffffffffffffffff'u64

type
  WideUint = object
    high: uint64
    low: uint64

proc toWide(value: uint64): WideUint =
  WideUint(high: 0'u64, low: value)

proc addWide(leftVal, rightVal: WideUint): WideUint =
  let lowSum = leftVal.low + rightVal.low
  let carry = if lowSum < leftVal.low: 1'u64 else: 0'u64
  WideUint(high: leftVal.high + rightVal.high + carry, low: lowSum)

proc addScalar(leftVal: WideUint, rightVal: uint64): WideUint =
  let lowSum = leftVal.low + rightVal
  let carry = if lowSum < leftVal.low: 1'u64 else: 0'u64
  WideUint(high: leftVal.high + carry, low: lowSum)

proc subWide(leftVal, rightVal: WideUint): WideUint =
  let borrow = if leftVal.low < rightVal.low: 1'u64 else: 0'u64
  WideUint(high: leftVal.high - rightVal.high - borrow, low: leftVal.low - rightVal.low)

proc compareWide(leftVal, rightVal: WideUint): int =
  if leftVal.high < rightVal.high:
    return -1
  if leftVal.high > rightVal.high:
    return 1
  if leftVal.low < rightVal.low:
    return -1
  if leftVal.low > rightVal.low:
    return 1
  return 0

proc multiplyUint64(leftVal, rightVal: uint64): WideUint =
  let leftLow = leftVal and maskLow32
  let leftHigh = leftVal shr 32
  let rightLow = rightVal and maskLow32
  let rightHigh = rightVal shr 32
  let partLow = leftLow * rightLow
  let partMidOne = leftHigh * rightLow
  let partMidTwo = leftLow * rightHigh
  let partHigh = leftHigh * rightHigh
  let midSum = (partLow shr 32) + (partMidOne and maskLow32) + (partMidTwo and maskLow32)
  let lowPart = (partLow and maskLow32) or (midSum shl 32)
  let highPart = partHigh + (partMidOne shr 32) + (partMidTwo shr 32) + (midSum shr 32)
  WideUint(high: highPart, low: lowPart)

proc ceilDivUint64(numerator, denominator: uint64): uint64 =
  if numerator == 0'u64:
    return 0'u64
  result = (numerator - 1'u64) div denominator + 1'u64

proc ceilDivWide(dividend: WideUint, divisor: uint64): uint64 =
  if dividend.high == 0'u64:
    return ceilDivUint64(dividend.low, divisor)
  if dividend.high >= divisor:
    return maxUint64
  var remainder = dividend.high mod divisor
  var quotient: uint64 = 0'u64
  for bitIndex in countdown(63, 0):
    let nextBit = (dividend.low shr bitIndex) and 1'u64
    let overflowFlag = (remainder shr 63) != 0'u64
    remainder = (remainder shl 1) or nextBit
    if overflowFlag or remainder >= divisor:
      remainder -= divisor
      quotient = quotient or (1'u64 shl bitIndex)
  if remainder != 0'u64:
    quotient += 1'u64
  result = quotient

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = inputData.len
    inputData.setLen(previousLength + bytesRead)
    copyMem(addr(inputData[previousLength]), addr(chunk[0]), bytesRead)
  result = inputData

proc readNextUint64(inputData: string, scanPos: var int, found: var bool): uint64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    found = false
    return 0'u64
  var parsedValue: uint64 = 0'u64
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'u64 + uint64(byteValue - firstDigitValue)
    inc scanPos
  found = true
  result = parsedValue

proc evaluateSaturated(
    extraCount, baseTrained, initialWorkers, baseReadyTime, baseFinishSum: uint64,
    foodRate, foodGoal, otherSeconds, trainCost, trainTime: uint64): uint64 =
  let totalTrained = baseTrained + extraCount
  let totalWorkers = initialWorkers + totalTrained
  let foodNeeded = addScalar(multiplyUint64(totalTrained, trainCost), foodGoal)
  let foodSeconds = ceilDivWide(foodNeeded, foodRate)
  let halfPairs = if (extraCount and 1'u64) == 0'u64:
      (extraCount shr 1) * (extraCount + 1'u64)
    else:
      extraCount * ((extraCount + 1'u64) shr 1)
  let seriesSum = multiplyUint64(halfPairs, trainTime)
  let baseSum = multiplyUint64(extraCount, baseReadyTime)
  var totalSeconds = addScalar(addWide(baseSum, seriesSum), baseFinishSum)
  totalSeconds = addScalar(totalSeconds, otherSeconds)
  totalSeconds = addScalar(totalSeconds, foodSeconds)
  result = ceilDivWide(totalSeconds, totalWorkers)

proc solveCase(
    foodRate, woodRate, stoneRate, goldRate: uint64,
    foodGoal, woodGoal, stoneGoal, goldGoal: uint64,
    initialWorkers, trainCost, trainTime: uint64): uint64 =
  let otherSeconds = ceilDivUint64(woodGoal, woodRate) +
    ceilDivUint64(stoneGoal, stoneRate) +
    ceilDivUint64(goldGoal, goldRate)
  let zeroFoodSeconds = ceilDivUint64(foodGoal, foodRate)
  var bestAnswer = ceilDivUint64(otherSeconds + zeroFoodSeconds, initialWorkers)
  if bestAnswer == 0'u64:
    return 0'u64
  let costPerTrainStep = ceilDivUint64(trainCost, trainTime)
  let satWorkers = ceilDivUint64(costPerTrainStep, foodRate)
  var trainedCount: uint64 = 0'u64
  var workingCount = initialWorkers
  var currentTime: uint64 = 0'u64
  var gatheredSeconds: uint64 = 0'u64
  var finishTimeSum: uint64 = 0'u64
  var spentFood: uint64 = 0'u64
  var reachedSaturation = false
  while true:
    let nextSpentFood = spentFood + trainCost
    let requiredSeconds = ceilDivUint64(nextSpentFood, foodRate)
    if gatheredSeconds < requiredSeconds:
      let waitSeconds = ceilDivUint64(requiredSeconds - gatheredSeconds, workingCount)
      currentTime += waitSeconds
      gatheredSeconds += waitSeconds * workingCount
    let readyTime = currentTime + trainTime
    if readyTime >= bestAnswer:
      break
    spentFood = nextSpentFood
    trainedCount += 1'u64
    finishTimeSum += readyTime
    let foodSeconds = ceilDivUint64(foodGoal + spentFood, foodRate)
    let totalWorkers = initialWorkers + trainedCount
    let candidate = ceilDivUint64(finishTimeSum + otherSeconds + foodSeconds, totalWorkers)
    if candidate < bestAnswer:
      bestAnswer = candidate
    let workersBeforeFinish = workingCount
    currentTime = readyTime
    gatheredSeconds += workersBeforeFinish * trainTime
    workingCount += 1'u64
    if workersBeforeFinish >= satWorkers:
      reachedSaturation = true
      break
  if not reachedSaturation:
    return bestAnswer
  let baseWorkers = workingCount
  let baseReadyTime = currentTime
  var positiveSide = multiplyUint64(2'u64 * (baseReadyTime + trainTime), baseWorkers)
  var negativeSide = addWide(toWide(2'u64 * finishTimeSum), toWide(2'u64 * otherSeconds))
  let baseFoodTerm = 2'u64 * trainCost * initialWorkers
  let doubledFoodGoal = multiplyUint64(2'u64, foodGoal)
  let baseFoodWide = toWide(baseFoodTerm)
  if compareWide(baseFoodWide, doubledFoodGoal) >= 0:
    let surplus = subWide(baseFoodWide, doubledFoodGoal)
    positiveSide = addScalar(positiveSide, surplus.low div foodRate)
  else:
    let deficit = subWide(doubledFoodGoal, baseFoodWide)
    negativeSide = addScalar(negativeSide, ceilDivWide(deficit, foodRate))
  var centerExtra: uint64 = 0'u64
  if compareWide(positiveSide, negativeSide) < 0:
    let gap = subWide(negativeSide, positiveSide)
    let scaledGap = ceilDivWide(gap, trainTime)
    var lowBound: uint64 = 0'u64
    var highBound: uint64 = maxExtraVillagers
    let linearTerm = 2'u64 * baseWorkers + 1'u64
    while lowBound < highBound:
      let midBound = lowBound + ((highBound - lowBound) shr 1)
      let requiredLeft = ceilDivUint64(scaledGap, midBound + linearTerm)
      if midBound >= requiredLeft:
        highBound = midBound
      else:
        lowBound = midBound + 1'u64
    centerExtra = lowBound
  let startExtra = if centerExtra > searchRadius: centerExtra - searchRadius else: 0'u64
  let endExtra = centerExtra + searchRadius
  var extraIndex = startExtra
  while extraIndex <= endExtra:
    let candidate = evaluateSaturated(
      extraIndex, trainedCount, initialWorkers, baseReadyTime, finishTimeSum,
      foodRate, foodGoal, otherSeconds, trainCost, trainTime)
    if candidate < bestAnswer:
      bestAnswer = candidate
    extraIndex += 1'u64
  result = bestAnswer

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var caseNumber: uint64 = 0'u64
  var hasToken = false
  while true:
    let foodRate = readNextUint64(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let woodRate = readNextUint64(inputData, scanPos, hasToken)
    let stoneRate = readNextUint64(inputData, scanPos, hasToken)
    let goldRate = readNextUint64(inputData, scanPos, hasToken)
    let foodGoal = readNextUint64(inputData, scanPos, hasToken)
    let woodGoal = readNextUint64(inputData, scanPos, hasToken)
    let stoneGoal = readNextUint64(inputData, scanPos, hasToken)
    let goldGoal = readNextUint64(inputData, scanPos, hasToken)
    let initialWorkers = readNextUint64(inputData, scanPos, hasToken)
    let trainCost = readNextUint64(inputData, scanPos, hasToken)
    let trainTime = readNextUint64(inputData, scanPos, hasToken)
    let answer = solveCase(
      foodRate, woodRate, stoneRate, goldRate,
      foodGoal, woodGoal, stoneGoal, goldGoal,
      initialWorkers, trainCost, trainTime)
    caseNumber += 1'u64
    outputBuffer.add "Case "
    outputBuffer.add $caseNumber
    outputBuffer.add ": "
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
