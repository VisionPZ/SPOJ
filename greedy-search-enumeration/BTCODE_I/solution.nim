{.push checks: off.}
{.passC: "-O3".}

const
  modValue = 1000000007'i64
  phiMod = 1000000006'i64
  phiMod32 = 1000000006'i32
  maxLength = 500
  digitKinds = 9
  asciiZero = 48
  flushBlockBytes = 1 shl 18

var
  pascalPhi: array[maxLength + 1, array[maxLength + 1, int32]]
  factMod: array[maxLength + 1, int64]
  invFactMod: array[maxLength + 1, int64]
  invMod: array[maxLength + 1, int64]
  powTen: array[maxLength + 1, int64]
  repunitMod: array[maxLength + 1, int64]

proc modPow(baseInput: int64, exponentInput: int64): int64 =
  var baseVal = baseInput mod modValue
  var exponentVal = exponentInput
  var acc = 1'i64
  while exponentVal > 0'i64:
    if (exponentVal and 1'i64) != 0'i64:
      acc = (acc * baseVal) mod modValue
    baseVal = (baseVal * baseVal) mod modValue
    exponentVal = exponentVal shr 1
  result = acc

proc initTables() =
  for row in 0..maxLength:
    pascalPhi[row][0] = 1'i32
    pascalPhi[row][row] = 1'i32
    for col in 1..<row:
      var cell = pascalPhi[row - 1][col - 1] + pascalPhi[row - 1][col]
      if cell >= phiMod32:
        cell -= phiMod32
      pascalPhi[row][col] = cell

  factMod[0] = 1'i64
  powTen[0] = 1'i64
  repunitMod[0] = 0'i64
  for idx in 1..maxLength:
    factMod[idx] = (factMod[idx - 1] * int64(idx)) mod modValue
    powTen[idx] = (powTen[idx - 1] * 10'i64) mod modValue
    repunitMod[idx] = (repunitMod[idx - 1] * 10'i64 + 1'i64) mod modValue

  invFactMod[maxLength] = modPow(factMod[maxLength], modValue - 2'i64)
  for idx in countdown(maxLength - 1, 0):
    invFactMod[idx] = (invFactMod[idx + 1] * int64(idx + 1)) mod modValue

  for idx in 1..maxLength:
    invMod[idx] = (invFactMod[idx] * factMod[idx - 1]) mod modValue

proc multinomialPhi(remainingLen: int, counts: array[digitKinds + 1, int]): int64 =
  var ways = 1'i64
  var slotsLeft = remainingLen
  for digit in 1..digitKinds:
    let cnt = counts[digit]
    if cnt > 0:
      ways = (ways * int64(pascalPhi[slotsLeft][cnt])) mod phiMod
      slotsLeft -= cnt
  result = ways

proc evalPrefixStats(
    digits: array[maxLength, int],
    totalLen: int,
    initialCounts: array[digitKinds + 1, int],
    initialPermMod: int64
): tuple[rankPhi: int64, prefixSumMod: int64, numMod: int64] =
  var counts = initialCounts
  var totalWaysMod = initialPermMod
  var prefixMod = 0'i64
  var remDigitSum = 0'i64
  for digit in 1..digitKinds:
    remDigitSum += int64(digit * counts[digit])
  var rankPhi = 0'i64
  var prefixSumMod = 0'i64

  for pos in 0..<totalLen:
    let curDigit = digits[pos]
    let remLen = totalLen - pos
    let suffixLen = remLen - 1
    let invRemLen = invMod[remLen]
    let suffixPow = powTen[suffixLen]
    let suffixOnes = repunitMod[suffixLen]
    let basePrefixShift = (prefixMod * 10'i64) mod modValue

    for lowerDigit in 1..<curDigit:
      let avail = counts[lowerDigit]
      if avail > 0:
        let waysMod = (((totalWaysMod * int64(avail)) mod modValue) * invRemLen) mod modValue
        var placedPrefix = basePrefixShift + int64(lowerDigit)
        if placedPrefix >= modValue:
          placedPrefix -= modValue
        let headContrib = (((waysMod * placedPrefix) mod modValue) * suffixPow) mod modValue
        prefixSumMod += headContrib
        if prefixSumMod >= modValue:
          prefixSumMod -= modValue
        if suffixLen > 0:
          let subDigitSum = remDigitSum - int64(lowerDigit)
          let tailPerPos = (((waysMod * invMod[suffixLen]) mod modValue) * subDigitSum) mod modValue
          let tailContrib = (tailPerPos * suffixOnes) mod modValue
          prefixSumMod += tailContrib
          if prefixSumMod >= modValue:
            prefixSumMod -= modValue
        counts[lowerDigit] = avail - 1
        rankPhi += multinomialPhi(suffixLen, counts)
        if rankPhi >= phiMod:
          rankPhi -= phiMod
        counts[lowerDigit] = avail

    let curAvail = counts[curDigit]
    totalWaysMod = (((totalWaysMod * int64(curAvail)) mod modValue) * invRemLen) mod modValue
    counts[curDigit] = curAvail - 1
    remDigitSum -= int64(curDigit)
    prefixMod = basePrefixShift + int64(curDigit)
    if prefixMod >= modValue:
      prefixMod -= modValue

  result = (rankPhi, prefixSumMod, prefixMod)

proc readAllInput(): string =
  result = newStringOfCap(32768)
  var lineBuf = newStringOfCap(2048)
  while readLine(stdin, lineBuf):
    result.add(lineBuf)
    result.add(' ')

proc skipWhitespace(inputData: string, scanPos: var int) =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc(scanPos)

proc nextInt(inputData: string, scanPos: var int): int =
  skipWhitespace(inputData, scanPos)
  let dataLen = inputData.len
  var value = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - asciiZero
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + digitVal
    inc(scanPos)
  result = value

proc nextDigits(inputData: string, scanPos: var int, targetDigits: var array[maxLength, int]): int =
  skipWhitespace(inputData, scanPos)
  let dataLen = inputData.len
  var length = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - asciiZero
    if digitVal < 0 or digitVal > 9:
      break
    targetDigits[length] = digitVal
    inc(length)
    inc(scanPos)
  result = length

proc main() =
  initTables()
  let inputData = readAllInput()
  var scanPos = 0
  var initialCounts: array[digitKinds + 1, int]
  var totalLen = 0
  for digit in 1..digitKinds:
    let cnt = nextInt(inputData, scanPos)
    initialCounts[digit] = cnt
    totalLen += cnt

  var initialPermMod = factMod[totalLen]
  for digit in 1..digitKinds:
    initialPermMod = (initialPermMod * invFactMod[initialCounts[digit]]) mod modValue

  let queryCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var upperDigits: array[maxLength, int]
  var lowerDigits: array[maxLength, int]

  for queryIdx in 0..<queryCount:
    let upperLen = nextDigits(inputData, scanPos, upperDigits)
    let lowerLen = nextDigits(inputData, scanPos, lowerDigits)
    let upperStats = evalPrefixStats(upperDigits, upperLen, initialCounts, initialPermMod)
    let lowerStats = evalPrefixStats(lowerDigits, lowerLen, initialCounts, initialPermMod)

    let betweenPhi = (upperStats.rankPhi - lowerStats.rankPhi - 1'i64 + 2'i64 * phiMod) mod phiMod
    let pathCount = modPow(2'i64, betweenPhi)
    var nodeSum = upperStats.prefixSumMod - lowerStats.prefixSumMod + upperStats.numMod
    nodeSum = ((nodeSum mod modValue) + modValue) mod modValue
    let totalWeight = (pathCount * nodeSum) mod modValue

    outputBuffer.add($pathCount)
    outputBuffer.add(' ')
    outputBuffer.add($totalWeight)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
