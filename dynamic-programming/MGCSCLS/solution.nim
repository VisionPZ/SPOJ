{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxBricksPerTower = 50
  maxTowersPerArm = 25
  maxSingleTowerSpan = 2500
  maxArmWeightSpan = 62500
  infinityMoves: int16 = 10000

var
  leftBricks: array[maxTowersPerArm, array[maxBricksPerTower, int]]
  rightBricks: array[maxTowersPerArm, array[maxBricksPerTower, int]]
  prefixWeights: array[maxBricksPerTower + 1, int]
  towerOptionWeights: array[maxTowersPerArm, array[maxBricksPerTower + 1, int]]
  towerOptionCosts: array[maxTowersPerArm, array[maxBricksPerTower + 1, int16]]
  towerOptionCounts: array[maxTowersPerArm, int]
  towerSpans: array[maxTowersPerArm, int]
  towerOrder: array[maxTowersPerArm, int]
  seenStamp: array[maxSingleTowerSpan + 1, int]
  leftMinMoves: array[maxArmWeightSpan + 1, int16]
  rightMinMoves: array[maxArmWeightSpan + 1, int16]
  currentMinMoves: array[maxArmWeightSpan + 1, int16]
  nextMinMoves: array[maxArmWeightSpan + 1, int16]
  stampCounter = 0

proc readAllInput(): string =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    scanPos += 1
  var sign = 1
  if scanPos < inputLength and inputData[scanPos] == '-':
    sign = -1
    scanPos += 1
  elif scanPos < inputLength and inputData[scanPos] == '+':
    scanPos += 1
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  result = sign * value

proc computeGcd(firstValue: int, secondValue: int): int =
  var leftValue = abs(firstValue)
  var rightValue = abs(secondValue)
  while rightValue != 0:
    let remainder = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainder
  result = leftValue

proc solveArm(
  bricks: var array[maxTowersPerArm, array[maxBricksPerTower, int]],
  towerCount: int,
  brickCount: int,
  weightGcd: int,
  targetMinMoves: var array[maxArmWeightSpan + 1, int16],
  totalShift: var int,
  totalSpan: var int
) =
  totalShift = 0
  for towerIndex in 0..<towerCount:
    prefixWeights[0] = 0
    var minPrefix = 0
    var maxPrefix = 0
    for brickIndex in 0..<brickCount:
      let scaledWeight = bricks[towerIndex][brickIndex] div weightGcd
      let runningSum = prefixWeights[brickIndex] + scaledWeight
      prefixWeights[brickIndex + 1] = runningSum
      if runningSum < minPrefix:
        minPrefix = runningSum
      if runningSum > maxPrefix:
        maxPrefix = runningSum
    totalShift += minPrefix
    towerSpans[towerIndex] = maxPrefix - minPrefix
    stampCounter += 1
    var optionCount = 0
    for keptCount in countdown(brickCount, 0):
      let shiftedWeight = prefixWeights[keptCount] - minPrefix
      if seenStamp[shiftedWeight] != stampCounter:
        seenStamp[shiftedWeight] = stampCounter
        towerOptionWeights[towerIndex][optionCount] = shiftedWeight
        towerOptionCosts[towerIndex][optionCount] = int16(brickCount - keptCount)
        optionCount += 1
    towerOptionCounts[towerIndex] = optionCount
    towerOrder[towerIndex] = towerIndex

  for orderPos in 1..<towerCount:
    let chosenTower = towerOrder[orderPos]
    let chosenSpan = towerSpans[chosenTower]
    var insertPos = orderPos - 1
    while insertPos >= 0 and towerSpans[towerOrder[insertPos]] > chosenSpan:
      towerOrder[insertPos + 1] = towerOrder[insertPos]
      insertPos -= 1
    towerOrder[insertPos + 1] = chosenTower

  var currentSpan = 0
  currentMinMoves[0] = 0
  for orderPos in 0..<towerCount:
    let towerIndex = towerOrder[orderPos]
    let spanDelta = towerSpans[towerIndex]
    if spanDelta == 0:
      continue
    let nextSpan = currentSpan + spanDelta
    for sumIndex in 0..nextSpan:
      nextMinMoves[sumIndex] = infinityMoves
    let optionCount = towerOptionCounts[towerIndex]
    for optionIndex in 0..<optionCount:
      let shiftedWeight = towerOptionWeights[towerIndex][optionIndex]
      let moveCost = towerOptionCosts[towerIndex][optionIndex]
      for sumIndex in 0..currentSpan:
        let candidateMoves = currentMinMoves[sumIndex] + moveCost
        let targetIndex = sumIndex + shiftedWeight
        if candidateMoves < nextMinMoves[targetIndex]:
          nextMinMoves[targetIndex] = candidateMoves
    for sumIndex in 0..nextSpan:
      currentMinMoves[sumIndex] = nextMinMoves[sumIndex]
    currentSpan = nextSpan

  totalSpan = currentSpan
  for sumIndex in 0..currentSpan:
    targetMinMoves[sumIndex] = currentMinMoves[sumIndex]

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let brickCount = nextInt(inputData, scanPos)
  let leftTowerCount = nextInt(inputData, scanPos)
  let rightTowerCount = nextInt(inputData, scanPos)

  var weightGcd = 0
  for towerIndex in 0..<leftTowerCount:
    for brickIndex in 0..<brickCount:
      let brickWeight = nextInt(inputData, scanPos)
      leftBricks[towerIndex][brickIndex] = brickWeight
      weightGcd = computeGcd(weightGcd, brickWeight)

  for towerIndex in 0..<rightTowerCount:
    for brickIndex in 0..<brickCount:
      let brickWeight = nextInt(inputData, scanPos)
      rightBricks[towerIndex][brickIndex] = brickWeight
      weightGcd = computeGcd(weightGcd, brickWeight)

  var bestMoves: int16 = 0
  if weightGcd != 0:
    var leftShift = 0
    var leftSpan = 0
    var rightShift = 0
    var rightSpan = 0
    solveArm(leftBricks, leftTowerCount, brickCount, weightGcd, leftMinMoves, leftShift, leftSpan)
    solveArm(rightBricks, rightTowerCount, brickCount, weightGcd, rightMinMoves, rightShift, rightSpan)
    let overlapLow = max(leftShift, rightShift)
    let overlapHigh = min(leftShift + leftSpan, rightShift + rightSpan)
    bestMoves = infinityMoves
    for actualSum in overlapLow..overlapHigh:
      let combinedMoves = leftMinMoves[actualSum - leftShift] + rightMinMoves[actualSum - rightShift]
      if combinedMoves < bestMoves:
        bestMoves = combinedMoves

  var outputBuffer = ""
  outputBuffer.add $bestMoves
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
