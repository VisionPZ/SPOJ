{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  maxPossibleValue = 100000
  maxInputItems = 30
  infQuotient = 1000000'i32

proc readAllInput(): string =
  result = newStringOfCap(1 shl 14)
  var inputLine = newStringOfCap(256)
  while readLine(stdin, inputLine):
    result.add inputLine
    result.add '\n'

proc readNextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteCode = int(inputData[scanPos])
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= dataLen:
    return -1
  var parsedValue = 0
  while scanPos < dataLen:
    let byteCode = int(inputData[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (byteCode - firstDigitCode)
    inc scanPos
  parsedValue

proc gcdInt(firstValue, secondValue: int): int =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let nextRem = leftValue mod rightValue
    leftValue = rightValue
    rightValue = nextRem
  leftValue

proc sortValues(values: var array[maxInputItems, int], itemCount: int) =
  for i in 1 ..< itemCount:
    let keyVal = values[i]
    var j = i - 1
    while j >= 0 and values[j] > keyVal:
      values[j + 1] = values[j]
      dec j
    values[j + 1] = keyVal

proc relaxCycle(
  quotTable: var seq[int32],
  baseMod: int,
  remWeight: int,
  quotWeight: int32,
  startPos: int,
  cycleLength: int
) =
  var currPos = startPos
  for step in 1 ..< cycleLength:
    let shiftedPos = currPos + remWeight
    if shiftedPos >= baseMod:
      let nextPos = shiftedPos - baseMod
      let candQuot = quotTable[currPos] + quotWeight + 1'i32
      if candQuot < quotTable[nextPos]:
        quotTable[nextPos] = candQuot
      currPos = nextPos
    else:
      let candQuot = quotTable[currPos] + quotWeight
      if candQuot < quotTable[shiftedPos]:
        quotTable[shiftedPos] = candQuot
      currPos = shiftedPos

proc solveCase(
  values: var array[maxInputItems, int],
  itemCount: int,
  quotTable: var seq[int32]
): int64 =
  sortValues(values, itemCount)
  let baseMod = values[0]
  if baseMod == 1:
    return 0'i64
  var totalGcd = baseMod
  for i in 1 ..< itemCount:
    totalGcd = gcdInt(totalGcd, values[i])
  if totalGcd > 1:
    return -1'i64
  quotTable[0] = 0'i32
  for i in 1 ..< baseMod:
    quotTable[i] = infQuotient
  var prevValue = baseMod
  for i in 1 ..< itemCount:
    let currValue = values[i]
    if currValue == prevValue:
      continue
    prevValue = currValue
    let remWeight = currValue mod baseMod
    if remWeight == 0:
      continue
    let quotWeight = int32(currValue div baseMod)
    if quotTable[remWeight] <= quotWeight:
      continue
    let cycleCount = gcdInt(baseMod, remWeight)
    let cycleLength = baseMod div cycleCount
    relaxCycle(quotTable, baseMod, remWeight, quotWeight, 0, cycleLength)
    for startRem in 1 ..< cycleCount:
      var bestPos = startRem
      var bestQuot = quotTable[startRem]
      var probePos = startRem + remWeight
      if probePos >= baseMod:
        probePos -= baseMod
      for step in 1 ..< cycleLength:
        let probeQuot = quotTable[probePos]
        if probeQuot < bestQuot:
          bestQuot = probeQuot
          bestPos = probePos
        probePos += remWeight
        if probePos >= baseMod:
          probePos -= baseMod
      if bestQuot < infQuotient:
        relaxCycle(quotTable, baseMod, remWeight, quotWeight, bestPos, cycleLength)
  var missingCount = 0'i64
  for i in 1 ..< baseMod:
    missingCount += int64(quotTable[i])
  missingCount

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = readNextInt(inputData, scanPos)
  if testCount <= 0:
    return
  var quotTable = newSeq[int32](maxPossibleValue + 1)
  var values: array[maxInputItems, int]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< testCount:
    let itemCount = readNextInt(inputData, scanPos)
    if itemCount <= 0:
      break
    for i in 0 ..< itemCount:
      values[i] = readNextInt(inputData, scanPos)
    let answer = solveCase(values, itemCount, quotTable)
    if answer < 0'i64:
      outputBuffer.add "Infinite\n"
    else:
      outputBuffer.add $answer
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
