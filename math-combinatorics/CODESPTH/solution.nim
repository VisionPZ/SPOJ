{.push checks: off.}
{.passC: "-O3".}

const primeMod = 1000003
const primeMod64 = 1000003'i64
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

var factorials = newSeq[int32](primeMod)
var inverseFactorials = newSeq[int32](primeMod)

proc modPow(baseValue: int64, exponentValue: int64): int64 =
  var powerResult: int64 = 1
  var currentBase = baseValue mod primeMod64
  var remainingExp = exponentValue
  while remainingExp > 0:
    if (remainingExp and 1) != 0:
      powerResult = (powerResult * currentBase) mod primeMod64
    currentBase = (currentBase * currentBase) mod primeMod64
    remainingExp = remainingExp shr 1
  result = powerResult

proc buildFactorialTables() =
  factorials[0] = 1
  for idx in 1 .. primeMod - 1:
    factorials[idx] = int32((int64(factorials[idx - 1]) * int64(idx)) mod primeMod64)
  inverseFactorials[primeMod - 1] = int32(modPow(int64(factorials[primeMod - 1]), primeMod64 - 2))
  for idx in countdown(primeMod - 2, 0):
    inverseFactorials[idx] = int32((int64(inverseFactorials[idx + 1]) * int64(idx + 1)) mod primeMod64)

proc modInverseSmall(residueValue: int64): int64 =
  let smallIdx = int(residueValue)
  result = (int64(factorials[smallIdx - 1]) * int64(inverseFactorials[smallIdx])) mod primeMod64

proc binomMod(topValue: int64, pickValue: int64): int64 =
  if pickValue < 0 or pickValue > topValue:
    return 0
  var ways: int64 = 1
  var remTop = topValue
  var remPick = pickValue
  while remPick > 0:
    let topDigit = int(remTop mod primeMod64)
    let pickDigit = int(remPick mod primeMod64)
    if pickDigit > topDigit:
      return 0
    ways = (ways * int64(factorials[topDigit])) mod primeMod64
    ways = (ways * int64(inverseFactorials[pickDigit])) mod primeMod64
    ways = (ways * int64(inverseFactorials[topDigit - pickDigit])) mod primeMod64
    remTop = remTop div primeMod64
    remPick = remPick div primeMod64
  result = ways

proc countPolygonDiagonals(sideCount: int64, diagCount: int64): int64 =
  if diagCount == 0:
    return 1
  if diagCount < 0 or diagCount > sideCount - 3:
    return 0
  let diagPlusOneMod = (diagCount + 1) mod primeMod64
  let sideMinusTwoMod = (sideCount - 2) mod primeMod64
  if diagPlusOneMod != 0:
    let firstTerm = (modInverseSmall(diagPlusOneMod) * binomMod(sideCount - 3, diagCount)) mod primeMod64
    result = (firstTerm * binomMod(sideCount + diagCount - 1, diagCount)) mod primeMod64
  elif sideMinusTwoMod != 0:
    let firstTerm = (modInverseSmall(sideMinusTwoMod) * binomMod(sideCount - 2, diagCount + 1)) mod primeMod64
    result = (firstTerm * binomMod(sideCount + diagCount - 1, diagCount)) mod primeMod64
  else:
    result = (binomMod(sideCount - 3, diagCount) * binomMod(sideCount + diagCount, diagCount + 1)) mod primeMod64

proc readAllInput(): string =
  var inputData = newStringOfCap(flushBlockBytes)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add(' ')
  result = inputData

proc readNextInt(inputData: string, scanPos: var int): int64 =
  let inputLen = inputData.len
  while scanPos < inputLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsedValue

proc main() =
  buildFactorialTables()
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(readNextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 .. caseCount - 1:
    let sideCount = readNextInt(inputData, scanPos)
    let diagCount = readNextInt(inputData, scanPos)
    let answerValue = countPolygonDiagonals(sideCount, diagCount)
    outputBuffer.add($answerValue)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
