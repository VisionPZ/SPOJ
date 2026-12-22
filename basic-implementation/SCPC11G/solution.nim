{.push checks: off.}
{.passC: "-O3".}

const maxPeople = 50
const maxStock = 50
const scaleFactor: uint64 = 10000000'u64
const fracBase: uint64 = 100000'u64
const fracDigits = 5
const topQuotientBit = 23
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const zeroPercent = "0.00000\n"
const fullPercent = "100.00000\n"

type BigUint = object
  highWord: uint64
  lowWord: uint64

proc addBig(leftVal: BigUint, rightVal: BigUint): BigUint =
  let lowSum = leftVal.lowWord + rightVal.lowWord
  let carry: uint64 = if lowSum < leftVal.lowWord: 1'u64 else: 0'u64
  result.lowWord = lowSum
  result.highWord = leftVal.highWord + rightVal.highWord + carry

proc subBig(leftVal: BigUint, rightVal: BigUint): BigUint =
  let borrow: uint64 = if leftVal.lowWord < rightVal.lowWord: 1'u64 else: 0'u64
  result.lowWord = leftVal.lowWord - rightVal.lowWord
  result.highWord = leftVal.highWord - rightVal.highWord - borrow

proc atLeastBig(leftVal: BigUint, rightVal: BigUint): bool =
  if leftVal.highWord != rightVal.highWord:
    result = leftVal.highWord > rightVal.highWord
  else:
    result = leftVal.lowWord >= rightVal.lowWord

proc shiftLeftBig(value: BigUint, shiftCount: int): BigUint =
  if shiftCount == 0:
    result = value
  else:
    result.highWord = (value.highWord shl shiftCount) or (value.lowWord shr (64 - shiftCount))
    result.lowWord = value.lowWord shl shiftCount

proc multiplySmall(value: BigUint, factor: uint64): BigUint =
  var current = value
  var remaining = factor
  while remaining > 0'u64:
    if (remaining and 1'u64) == 1'u64:
      result = addBig(result, current)
    current = addBig(current, current)
    remaining = remaining shr 1

proc roundRatioScaled(numerator: BigUint, denominator: BigUint): uint64 =
  var remainder = multiplySmall(numerator, scaleFactor)
  var quotient: uint64 = 0'u64
  for bitIndex in countdown(topQuotientBit, 0):
    let shiftedDenominator = shiftLeftBig(denominator, bitIndex)
    if atLeastBig(remainder, shiftedDenominator):
      remainder = subBig(remainder, shiftedDenominator)
      quotient = quotient or (1'u64 shl bitIndex)
  if atLeastBig(addBig(remainder, remainder), denominator):
    quotient += 1'u64
  result = quotient

proc formatPercent(scaledValue: uint64): string =
  let wholePart = scaledValue div fracBase
  var fracRemaining = scaledValue mod fracBase
  var fracText = newString(fracDigits)
  for digitPos in countdown(fracDigits - 1, 0):
    fracText[digitPos] = char(firstDigitValue + int(fracRemaining mod 10'u64))
    fracRemaining = fracRemaining div 10'u64
  result = $wholePart & "." & fracText & "\n"

proc buildAnswerTable(): array[maxPeople + 1, array[maxStock + 1, string]] =
  var countTable: array[maxPeople + 1, array[maxStock + 1, BigUint]]
  countTable[0][0] = BigUint(highWord: 0'u64, lowWord: 1'u64)
  for peopleCount in 1 .. maxPeople:
    let prevFirst = countTable[peopleCount - 1][0]
    countTable[peopleCount][0] = addBig(prevFirst, prevFirst)
    for takenCount in 1 .. peopleCount:
      let pickIndomie = countTable[peopleCount - 1][takenCount - 1]
      let pickOther = countTable[peopleCount - 1][takenCount]
      countTable[peopleCount][takenCount] = addBig(pickIndomie, addBig(pickOther, pickOther))

  for peopleCount in 1 .. maxPeople:
    var prefixSum: array[maxStock + 1, BigUint]
    prefixSum[0] = countTable[peopleCount][0]
    for takenCount in 1 .. peopleCount:
      prefixSum[takenCount] = addBig(prefixSum[takenCount - 1], countTable[peopleCount][takenCount])
    result[peopleCount][0] = zeroPercent
    for stockCount in 1 .. peopleCount:
      let scaled = roundRatioScaled(prefixSum[stockCount - 1], prefixSum[stockCount])
      result[peopleCount][stockCount] = formatPercent(scaled)

proc nextInt(inputData: string, scanPos: var int, hasValue: var bool): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit >= 0 and digit <= 9:
      break
    scanPos += 1
  if scanPos >= totalLen:
    hasValue = false
    return 0
  hasValue = true
  var value = 0
  while scanPos < totalLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    scanPos += 1
  result = value

proc main() =
  let answerTable = buildAnswerTable()
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  var scanPos = 0
  var outputBuffer = ""
  var hasPeople = false
  var hasStock = false
  while true:
    let peopleCount = nextInt(inputData, scanPos, hasPeople)
    if not hasPeople:
      break
    let stockCount = nextInt(inputData, scanPos, hasStock)
    if not hasStock:
      break
    if stockCount <= 0:
      outputBuffer.add(zeroPercent)
    elif stockCount > peopleCount:
      outputBuffer.add(fullPercent)
    else:
      outputBuffer.add(answerTable[peopleCount][stockCount])
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
