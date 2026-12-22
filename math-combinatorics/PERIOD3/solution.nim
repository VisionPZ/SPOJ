{.push checks: off.}
{.passC: "-O3".}

const primeFirst = 1000000007'i64
const primeSecond = 1000000009'i64
const invPrimeFirstModSecond = 500000004'i64
const primeProduct = primeFirst * primeSecond
const halfPrimeProduct = primeProduct div 2'i64
const inputChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

proc readAllInput(): string =
  var buffer = newString(inputChunkBytes)
  var collected = newStringOfCap(inputChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr buffer[0], inputChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = collected.len
    collected.setLen(prevLen + bytesRead)
    copyMem(addr collected[prevLen], addr buffer[0], bytesRead)
  result = collected

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if (ch >= '0' and ch <= '9') or ch == '-':
      break
    inc(scanPos)
  var isNegative = false
  if scanPos < totalLen and inputData[scanPos] == '-':
    isNegative = true
    inc(scanPos)
  var parsedValue = 0'i64
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsedValue = parsedValue * 10'i64 + int64(int(ch) - firstDigitValue)
    inc(scanPos)
  if isNegative:
    result = -parsedValue
  else:
    result = parsedValue

proc modPow(baseValue: int64, exponentValue: int64, modulus: int64): int64 =
  var powerBase = baseValue mod modulus
  if powerBase < 0'i64:
    powerBase += modulus
  var remainingExp = exponentValue
  var accumulator = 1'i64
  while remainingExp > 0'i64:
    if (remainingExp and 1'i64) != 0'i64:
      accumulator = (accumulator * powerBase) mod modulus
    powerBase = (powerBase * powerBase) mod modulus
    remainingExp = remainingExp shr 1
  result = accumulator

proc trimPoly(poly: var seq[int64]) =
  var lastIdx = poly.len - 1
  while lastIdx >= 0 and poly[lastIdx] == 0'i64:
    dec(lastIdx)
  poly.setLen(lastIdx + 1)

proc polyMul(leftPoly: seq[int64], rightPoly: seq[int64], modulus: int64): seq[int64] =
  let leftLen = leftPoly.len
  let rightLen = rightPoly.len
  if leftLen == 0 or rightLen == 0:
    return @[]
  var product = newSeq[int64](leftLen + rightLen - 1)
  for leftIdx in 0 ..< leftLen:
    let leftCoeff = leftPoly[leftIdx]
    if leftCoeff == 0'i64:
      continue
    for rightIdx in 0 ..< rightLen:
      let sumVal = product[leftIdx + rightIdx] + leftCoeff * rightPoly[rightIdx]
      product[leftIdx + rightIdx] = sumVal mod modulus
  trimPoly(product)
  result = product

proc polyDivMod(dividendInput: seq[int64], divisor: seq[int64], modulus: int64): tuple[quotient: seq[int64], remainder: seq[int64]] =
  var dividend = dividendInput
  trimPoly(dividend)
  let divisorLen = divisor.len
  if dividend.len < divisorLen:
    return (@[], dividend)
  let leadCoeff = divisor[divisorLen - 1]
  var invLead = 0'i64
  if leadCoeff == 1'i64:
    invLead = 1'i64
  elif leadCoeff == modulus - 1'i64:
    invLead = modulus - 1'i64
  else:
    invLead = modPow(leadCoeff, modulus - 2'i64, modulus)
  let quotientLen = dividend.len - divisorLen + 1
  var quotient = newSeq[int64](quotientLen)
  var shiftIdx = quotientLen - 1
  while shiftIdx >= 0:
    let topCoeff = dividend[shiftIdx + divisorLen - 1]
    if topCoeff != 0'i64:
      var stepCoeff = 0'i64
      if invLead == 1'i64:
        stepCoeff = topCoeff
      elif invLead == modulus - 1'i64:
        stepCoeff = modulus - topCoeff
      else:
        stepCoeff = (topCoeff * invLead) mod modulus
      quotient[shiftIdx] = stepCoeff
      for termIdx in 0 ..< divisorLen:
        let subVal = (stepCoeff * divisor[termIdx]) mod modulus
        var updatedVal = dividend[shiftIdx + termIdx] - subVal
        if updatedVal < 0'i64:
          updatedVal += modulus
        dividend[shiftIdx + termIdx] = updatedVal
    dec(shiftIdx)
  dividend.setLen(divisorLen - 1)
  trimPoly(dividend)
  trimPoly(quotient)
  result = (quotient, dividend)

proc polyMod(dividendInput: seq[int64], divisor: seq[int64], modulus: int64): seq[int64] =
  var dividend = dividendInput
  trimPoly(dividend)
  let divisorLen = divisor.len
  if dividend.len < divisorLen:
    return dividend
  let leadCoeff = divisor[divisorLen - 1]
  var invLead = 0'i64
  if leadCoeff == 1'i64:
    invLead = 1'i64
  elif leadCoeff == modulus - 1'i64:
    invLead = modulus - 1'i64
  else:
    invLead = modPow(leadCoeff, modulus - 2'i64, modulus)
  var shiftIdx = dividend.len - divisorLen
  while shiftIdx >= 0:
    let topCoeff = dividend[shiftIdx + divisorLen - 1]
    if topCoeff != 0'i64:
      var stepCoeff = 0'i64
      if invLead == 1'i64:
        stepCoeff = topCoeff
      elif invLead == modulus - 1'i64:
        stepCoeff = modulus - topCoeff
      else:
        stepCoeff = (topCoeff * invLead) mod modulus
      for termIdx in 0 ..< divisorLen:
        let subVal = (stepCoeff * divisor[termIdx]) mod modulus
        var updatedVal = dividend[shiftIdx + termIdx] - subVal
        if updatedVal < 0'i64:
          updatedVal += modulus
        dividend[shiftIdx + termIdx] = updatedVal
    dec(shiftIdx)
  dividend.setLen(divisorLen - 1)
  trimPoly(dividend)
  result = dividend

proc polySub(leftPoly: seq[int64], rightPoly: seq[int64], modulus: int64): seq[int64] =
  let leftLen = leftPoly.len
  let rightLen = rightPoly.len
  let outLen = if leftLen > rightLen: leftLen else: rightLen
  var diffPoly = newSeq[int64](outLen)
  for termIdx in 0 ..< leftLen:
    diffPoly[termIdx] = leftPoly[termIdx]
  for termIdx in 0 ..< rightLen:
    var updatedVal = diffPoly[termIdx] - rightPoly[termIdx]
    if updatedVal < 0'i64:
      updatedVal += modulus
    diffPoly[termIdx] = updatedVal
  trimPoly(diffPoly)
  result = diffPoly

proc polyInvMod(targetPoly: seq[int64], modPoly: seq[int64], modulus: int64): seq[int64] =
  var prevRem = modPoly
  var currRem = targetPoly
  var prevCoeff: seq[int64] = @[0'i64]
  var currCoeff: seq[int64] = @[1'i64]
  trimPoly(currRem)
  while currRem.len > 0:
    let divStep = polyDivMod(prevRem, currRem, modulus)
    let prodCoeff = polyMul(divStep.quotient, currCoeff, modulus)
    let nextCoeff = polySub(prevCoeff, prodCoeff, modulus)
    prevCoeff = currCoeff
    currCoeff = nextCoeff
    prevRem = currRem
    currRem = divStep.remainder
  let scalarInv = modPow(prevRem[0], modulus - 2'i64, modulus)
  for termIdx in 0 ..< prevCoeff.len:
    prevCoeff[termIdx] = (prevCoeff[termIdx] * scalarInv) mod modulus
  trimPoly(prevCoeff)
  result = prevCoeff

proc solveComponents(periodLimit: int, sampleValues: seq[int64], modulus: int64): seq[seq[int64]] =
  var cyclotomics = newSeq[seq[int64]](periodLimit + 1)
  for periodVal in 1 .. periodLimit:
    var divProduct: seq[int64] = @[1'i64]
    for factorVal in 1 ..< periodVal:
      if (periodVal mod factorVal) == 0:
        divProduct = polyMul(divProduct, cyclotomics[factorVal], modulus)
    var oneMinusPower = newSeq[int64](periodVal + 1)
    oneMinusPower[0] = 1'i64
    oneMinusPower[periodVal] = modulus - 1'i64
    let cycloStep = polyDivMod(oneMinusPower, divProduct, modulus)
    cyclotomics[periodVal] = cycloStep.quotient

  var fullPoly: seq[int64] = @[1'i64]
  for periodVal in 1 .. periodLimit:
    fullPoly = polyMul(fullPoly, cyclotomics[periodVal], modulus)
  let totalDegree = fullPoly.len - 1

  var reducedPrefix = newSeq[int64](totalDegree)
  for idx in 0 ..< totalDegree:
    var coeffVal = sampleValues[idx] mod modulus
    if coeffVal < 0'i64:
      coeffVal += modulus
    reducedPrefix[idx] = coeffVal

  var numeratorPoly = newSeq[int64](totalDegree)
  for leftIdx in 0 ..< totalDegree:
    let leftVal = reducedPrefix[leftIdx]
    if leftVal == 0'i64:
      continue
    let maxRight = totalDegree - 1 - leftIdx
    for rightIdx in 0 .. maxRight:
      let sumVal = numeratorPoly[leftIdx + rightIdx] + leftVal * fullPoly[rightIdx]
      numeratorPoly[leftIdx + rightIdx] = sumVal mod modulus

  var fullDeriv = newSeq[int64](totalDegree)
  for idx in 1 .. totalDegree:
    fullDeriv[idx - 1] = (fullPoly[idx] * int64(idx)) mod modulus

  var components = newSeq[seq[int64]](periodLimit + 1)
  for periodVal in 1 .. periodLimit:
    let cyclo = cyclotomics[periodVal]
    let cycloDegree = cyclo.len - 1
    var foldedNum = newSeq[int64](periodVal)
    var foldedDeriv = newSeq[int64](periodVal)
    var blockStart = 0
    while blockStart < totalDegree:
      let blockEnd = if blockStart + periodVal < totalDegree: blockStart + periodVal else: totalDegree
      let spanLen = blockEnd - blockStart
      for offsetIdx in 0 ..< spanLen:
        var sumNum = foldedNum[offsetIdx] + numeratorPoly[blockStart + offsetIdx]
        if sumNum >= modulus:
          sumNum -= modulus
        foldedNum[offsetIdx] = sumNum
        var sumDeriv = foldedDeriv[offsetIdx] + fullDeriv[blockStart + offsetIdx]
        if sumDeriv >= modulus:
          sumDeriv -= modulus
        foldedDeriv[offsetIdx] = sumDeriv
      blockStart += periodVal

    let remNum = polyMod(foldedNum, cyclo, modulus)
    let remDeriv = polyMod(foldedDeriv, cyclo, modulus)
    var cycloDeriv = newSeq[int64](cycloDegree)
    for idx in 1 .. cycloDegree:
      cycloDeriv[idx - 1] = (cyclo[idx] * int64(idx)) mod modulus
    trimPoly(cycloDeriv)

    let invDeriv = polyInvMod(remDeriv, cyclo, modulus)
    let scaledNum = polyMod(polyMul(remNum, cycloDeriv, modulus), cyclo, modulus)
    let partNum = polyMod(polyMul(scaledNum, invDeriv, modulus), cyclo, modulus)

    var oneMinusPower = newSeq[int64](periodVal + 1)
    oneMinusPower[0] = 1'i64
    oneMinusPower[periodVal] = modulus - 1'i64
    let repeatStep = polyDivMod(oneMinusPower, cyclo, modulus)
    var table = polyMul(partNum, repeatStep.quotient, modulus)
    table.setLen(periodVal)
    components[periodVal] = table

  result = components

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let periodLimit = int(nextInt64(inputData, scanPos))
  if periodLimit <= 0:
    return
  let sampleCount = periodLimit * periodLimit
  var sampleValues = newSeq[int64](sampleCount)
  for idx in 0 ..< sampleCount:
    sampleValues[idx] = nextInt64(inputData, scanPos)
  var queryPositions = newSeq[int64](sampleCount)
  for idx in 0 ..< sampleCount:
    queryPositions[idx] = nextInt64(inputData, scanPos)

  let componentsFirst = solveComponents(periodLimit, sampleValues, primeFirst)
  let componentsSecond = solveComponents(periodLimit, sampleValues, primeSecond)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  for queryIdx in 0 ..< sampleCount:
    let posVal = queryPositions[queryIdx]
    var sumFirst = 0'i64
    var sumSecond = 0'i64
    for periodVal in 1 .. periodLimit:
      let residueIdx = int(posVal mod int64(periodVal))
      sumFirst += componentsFirst[periodVal][residueIdx]
      sumSecond += componentsSecond[periodVal][residueIdx]
    let remFirst = sumFirst mod primeFirst
    let remSecond = sumSecond mod primeSecond
    var diffVal = remSecond - remFirst
    if diffVal < 0'i64:
      diffVal += primeSecond
    let liftCoeff = (diffVal * invPrimeFirstModSecond) mod primeSecond
    var answerValue = remFirst + liftCoeff * primeFirst
    if answerValue > halfPrimeProduct:
      answerValue -= primeProduct
    outputBuffer.add($answerValue)
    if queryIdx + 1 == sampleCount:
      outputBuffer.add('\n')
    else:
      outputBuffer.add(' ')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
