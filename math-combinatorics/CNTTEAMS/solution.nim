{.push checks: off.}
{.passC: "-O3".}
import math, strutils

const
  eulerGamma = 0.57721566490153286060651209
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  smallTableLimit = 64
  correctionLimit = 20
  tailDepth = 25
  decimalPlaces = 6
  coeffSecond = 1.0 / 12.0
  coeffFourth = 1.0 / 120.0
  coeffSixth = 1.0 / 252.0
  coeffEighth = 1.0 / 240.0

proc readInputBuffer(): string =
  var lineText = ""
  while readLine(stdin, lineText):
    result.add(lineText)
    result.add('\n')

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let charCode = int(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc(scanPos)
  var parsedValue: int64 = 0
  while scanPos < totalLen:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + int64(digitValue)
    inc(scanPos)
  result = parsedValue

proc buildTables(
    derangementRatio: var array[0..smallTableLimit, float64],
    tailCorrection: var array[0..correctionLimit, float64]
) =
  derangementRatio[0] = 1.0
  var signedInvFact = 1.0
  for termIdx in 1..smallTableLimit:
    signedInvFact = -signedInvFact / float64(termIdx)
    derangementRatio[termIdx] = derangementRatio[termIdx - 1] + signedInvFact
  for remCount in 0..correctionLimit:
    var startTerm = 1.0
    for factIdx in 1..remCount:
      startTerm = startTerm / float64(factIdx)
    if (remCount and 1) == 1:
      startTerm = -startTerm
    var tailSum = 0.0
    var currTerm = startTerm
    for stepIdx in (remCount + 1)..(remCount + tailDepth):
      currTerm = -currTerm / float64(stepIdx)
      tailSum = tailSum + currTerm
    tailCorrection[remCount] = -E * tailSum

proc expectedTeamCount(
    studentCount: int64,
    derangementRatio: array[0..smallTableLimit, float64],
    tailCorrection: array[0..correctionLimit, float64]
): float64 =
  if studentCount <= smallTableLimit:
    let totalIndex = int(studentCount)
    let baseRatio = derangementRatio[totalIndex]
    var totalSum = 0.0
    for cycleLen in 2..totalIndex:
      let ratioTerm = derangementRatio[totalIndex - cycleLen] / baseRatio
      totalSum = totalSum + ratioTerm / float64(cycleLen)
    return totalSum
  let countFloat = float64(studentCount)
  let invCount = 1.0 / countFloat
  let invSquare = invCount * invCount
  var harmonicValue = ln(countFloat) + eulerGamma + 0.5 * invCount
  let highOrder = coeffSixth - invSquare * coeffEighth
  let midOrder = coeffFourth - invSquare * highOrder
  harmonicValue = harmonicValue - invSquare * (coeffSecond - invSquare * midOrder)
  var expectedValue = harmonicValue - 1.0
  for remCount in 0..correctionLimit:
    expectedValue = expectedValue + tailCorrection[remCount] / (countFloat - float64(remCount))
  result = expectedValue

proc solve() =
  var derangementRatio: array[0..smallTableLimit, float64]
  var tailCorrection: array[0..correctionLimit, float64]
  buildTables(derangementRatio, tailCorrection)
  let inputData = readInputBuffer()
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = ""
  for caseIndex in 0..<caseCount:
    let studentCount = nextInt64(inputData, scanPos)
    let expectedTeams = expectedTeamCount(studentCount, derangementRatio, tailCorrection)
    outputBuffer.add(formatFloat(expectedTeams, ffDecimal, decimalPlaces))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
