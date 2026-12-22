{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxGifts = 20

proc readAllInput(): string =
  result = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add(lineBuffer)
    result.add(' ')

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc(scanPos)
  var parsedValue = 0
  while scanPos < dataLength:
    let digitValue = ord(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc(scanPos)
  result = parsedValue

proc greatestCommonDivisor(firstValue: int64, secondValue: int64): int64 =
  var leftValue = firstValue
  var rightValue = secondValue
  while rightValue != 0:
    let remainderValue = leftValue mod rightValue
    leftValue = rightValue
    rightValue = remainderValue
  result = leftValue

proc sortAscending(values: var array[maxGifts, int], count: int) =
  for i in 1 ..< count:
    let currentValue = values[i]
    var insertPos = i - 1
    while insertPos >= 0 and values[insertPos] > currentValue:
      values[insertPos + 1] = values[insertPos]
      dec(insertPos)
    values[insertPos + 1] = currentValue

proc solveCase(
  giftCount: int,
  quadCoeff: int64,
  linearCoeff: int64,
  constCoeff: int64,
  probs: var array[maxGifts, int],
  arranged: var array[maxGifts, int]
): tuple[numerator: int64, denominator: int64] =
  sortAscending(probs, giftCount)
  var leftSlot = 0
  var rightSlot = giftCount - 1
  for i in 0 ..< giftCount:
    if (i and 1) == 0:
      arranged[leftSlot] = probs[i]
      inc(leftSlot)
    else:
      arranged[rightSlot] = probs[i]
      dec(rightSlot)
  var totalProb: int64 = 0
  for i in 0 ..< giftCount:
    totalProb += int64(arranged[i])
  var weightedDistanceSum: int64 = 0
  for i in 0 ..< giftCount:
    let leftWeight = int64(arranged[i])
    for j in (i + 1) ..< giftCount:
      let floorGap = int64(j - i)
      let stepCost = quadCoeff * floorGap * floorGap + linearCoeff * floorGap
      weightedDistanceSum += leftWeight * int64(arranged[j]) * stepCost
  let denominatorRaw = totalProb * totalProb
  let numeratorRaw = constCoeff * denominatorRaw + 2'i64 * weightedDistanceSum
  let commonFactor = greatestCommonDivisor(numeratorRaw, denominatorRaw)
  result = (numeratorRaw div commonFactor, denominatorRaw div commonFactor)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var probs: array[maxGifts, int]
  var arranged: array[maxGifts, int]
  var outputBuffer = ""
  for _ in 0 ..< testCount:
    let giftCount = nextInt(inputData, scanPos)
    let quadCoeff = int64(nextInt(inputData, scanPos))
    let linearCoeff = int64(nextInt(inputData, scanPos))
    let constCoeff = int64(nextInt(inputData, scanPos))
    for i in 0 ..< giftCount:
      probs[i] = nextInt(inputData, scanPos)
    let reduced = solveCase(giftCount, quadCoeff, linearCoeff, constCoeff, probs, arranged)
    outputBuffer.add($reduced.numerator)
    outputBuffer.add('/')
    outputBuffer.add($reduced.denominator)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
