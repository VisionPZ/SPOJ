{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

type
  HullLine = object
    slope: int64
    intercept: int64

proc nextInt(buffer: string, scanPos: var int): int =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLength and buffer[scanPos] >= '0' and buffer[scanPos] <= '9':
    value = value * 10 + (int(buffer[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc floorDiv(numerator, denominator: int64): int64 =
  var quotient = numerator div denominator
  if (numerator mod denominator) < 0'i64:
    dec quotient
  result = quotient

proc isRedundant(firstLine, secondLine, thirdLine: HullLine): bool =
  let leftNum = firstLine.intercept - secondLine.intercept
  let leftDen = secondLine.slope - firstLine.slope
  let rightNum = secondLine.intercept - thirdLine.intercept
  let rightDen = thirdLine.slope - secondLine.slope
  let leftQuot = floorDiv(leftNum, leftDen)
  let rightQuot = floorDiv(rightNum, rightDen)
  if leftQuot != rightQuot:
    return leftQuot > rightQuot
  let leftRem = leftNum - leftQuot * leftDen
  let rightRem = rightNum - rightQuot * rightDen
  result = leftRem * rightDen >= rightRem * leftDen

proc appendLine(
  lines: var seq[HullLine],
  baseOffset: int,
  headPos: int,
  tailPos: var int,
  newSlope: int64,
  newIntercept: int64
) =
  let candidate = HullLine(slope: newSlope, intercept: newIntercept)
  if tailPos > headPos and lines[baseOffset + tailPos - 1].slope == newSlope:
    if newIntercept <= lines[baseOffset + tailPos - 1].intercept:
      return
    dec tailPos
  while tailPos - headPos >= 2:
    let prevFirst = lines[baseOffset + tailPos - 2]
    let prevSecond = lines[baseOffset + tailPos - 1]
    if isRedundant(prevFirst, prevSecond, candidate):
      dec tailPos
    else:
      break
  lines[baseOffset + tailPos] = candidate
  inc tailPos

proc queryHull(
  lines: seq[HullLine],
  baseOffset: int,
  headPos: var int,
  tailPos: int,
  queryPoint: int64
): int64 =
  while headPos + 1 < tailPos:
    let currLine = lines[baseOffset + headPos]
    let nextLine = lines[baseOffset + headPos + 1]
    let currVal = currLine.slope * queryPoint + currLine.intercept
    let nextVal = nextLine.slope * queryPoint + nextLine.intercept
    if nextVal >= currVal:
      inc headPos
    else:
      break
  let bestLine = lines[baseOffset + headPos]
  result = bestLine.slope * queryPoint + bestLine.intercept

proc solve() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add(inputLine)
    inputData.add('\n')

  var scanPos = 0
  let cowCount = nextInt(inputData, scanPos)

  var accordionTalent = newSeq[int64](cowCount + 1)
  var banjoTalent = newSeq[int64](cowCount + 1)
  var accordionPrefix = newSeq[int64](cowCount + 1)
  var banjoPrefix = newSeq[int64](cowCount + 1)

  for idx in 1 .. cowCount:
    let talent = int64(nextInt(inputData, scanPos))
    accordionTalent[idx] = talent
    accordionPrefix[idx] = accordionPrefix[idx - 1] + talent

  for idx in 1 .. cowCount:
    let talent = int64(nextInt(inputData, scanPos))
    banjoTalent[idx] = talent
    banjoPrefix[idx] = banjoPrefix[idx - 1] + talent

  let totalAccordion = accordionPrefix[cowCount]
  let totalBanjo = banjoPrefix[cowCount]
  let hullStride = cowCount + 1

  var colLines = newSeq[HullLine]((cowCount + 1) * hullStride)
  var colHead = newSeq[int](cowCount + 1)
  var colTail = newSeq[int](cowCount + 1)
  var rowLines = newSeq[HullLine](hullStride)
  var rowValues = newSeq[int64](cowCount + 1)

  var bestProfit = low(int64)

  for rowIdx in 1 .. cowCount:
    let prevAccordion = accordionPrefix[rowIdx - 1]
    let prevAccordionSq = prevAccordion * prevAccordion
    let remAccordion = totalAccordion - accordionPrefix[rowIdx]
    let remAccordionSq = remAccordion * remAccordion
    let currAccordion = accordionTalent[rowIdx]

    var rowHead = 0
    var rowTail = 0
    appendLine(rowLines, 0, rowHead, rowTail, 0'i64, -prevAccordionSq)

    for colIdx in 1 .. cowCount:
      let prevBanjo = banjoPrefix[colIdx - 1]
      let prevBanjoSq = prevBanjo * prevBanjo
      let bestPrev = queryHull(rowLines, 0, rowHead, rowTail, prevBanjo)
      let pairProfit = currAccordion * banjoTalent[colIdx] - prevBanjoSq + bestPrev
      rowValues[colIdx] = pairProfit

      let remBanjo = totalBanjo - banjoPrefix[colIdx]
      let totalProfit = pairProfit - remAccordionSq - remBanjo * remBanjo
      if totalProfit > bestProfit:
        bestProfit = totalProfit

      if rowIdx > 1:
        let colBase = colIdx * hullStride
        let colBest = queryHull(colLines, colBase, colHead[colIdx], colTail[colIdx], prevAccordion) - prevAccordionSq
        let currBanjoSum = banjoPrefix[colIdx]
        appendLine(rowLines, 0, rowHead, rowTail, 2'i64 * currBanjoSum, colBest - currBanjoSum * currBanjoSum)

    let currAccordionSum = accordionPrefix[rowIdx]
    let currAccordionSlope = 2'i64 * currAccordionSum
    let currAccordionSq = currAccordionSum * currAccordionSum
    for colIdx in 1 .. cowCount:
      let colBase = colIdx * hullStride
      appendLine(colLines, colBase, colHead[colIdx], colTail[colIdx], currAccordionSlope, rowValues[colIdx] - currAccordionSq)

  var outputBuffer = ""
  outputBuffer.add($bestProfit)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
