{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57
  limbBase = 1_000_000_000'i64
  maxLimbCount = 115
  pow10Table: array[10, int64] = [
    1'i64, 10'i64, 100'i64, 1_000'i64, 10_000'i64,
    100_000'i64, 1_000_000'i64, 10_000_000'i64, 100_000_000'i64, 1_000_000_000'i64
  ]
  pow5Table: array[4, int64] = [1'i64, 5'i64, 25'i64, 125'i64]

var quotLimbs: array[maxLimbCount, int64]

proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode >= firstDigitValue and chCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0'i64
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode < firstDigitValue or chCode > lastDigitValue:
      break
    value = value * 10'i64 + int64(chCode - firstDigitValue)
    inc scanPos
  result = value

proc computeGcd(firstVal, secondVal: int64): int64 =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0'i64:
    let remVal = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remVal
  result = leftVal

proc mulMod(leftVal, rightVal, modulus: int64): int64 =
  var baseVal = leftVal mod modulus
  var factor = rightVal
  var acc = 0'i64
  while factor > 0'i64:
    if (factor and 1'i64) != 0'i64:
      acc = acc + baseVal
      if acc >= modulus:
        acc = acc - modulus
    factor = factor shr 1
    baseVal = baseVal + baseVal
    if baseVal >= modulus:
      baseVal = baseVal - modulus
  result = acc

proc powMod(baseInit: int64, exponentInit: int, modulus: int64): int64 =
  var baseVal = baseInit mod modulus
  var exponent = exponentInit
  var acc = 1'i64 mod modulus
  while exponent > 0:
    if (exponent and 1) != 0:
      acc = mulMod(acc, baseVal, modulus)
    baseVal = mulMod(baseVal, baseVal, modulus)
    exponent = exponent shr 1
  result = acc

proc appendPaddedLimb(outputBuffer: var string, limbValue: int64) =
  var digits: array[9, char]
  var remaining = limbValue
  for idx in countdown(8, 0):
    digits[idx] = char(firstDigitValue + int(remaining mod 10'i64))
    remaining = remaining div 10'i64
  for idx in 0 .. 8:
    outputBuffer.add digits[idx]

proc solveCase(firstPos, secondPos, multiplier: int, outputBuffer: var string) =
  let diffLen = secondPos - firstPos
  let multMinusOne = int64(multiplier - 1)
  let tenModulus = multMinusOne * 10'i64
  let pow10ModTen = powMod(10'i64, diffLen, tenModulus)
  let repunitModTen = if pow10ModTen == 0'i64: tenModulus - 1'i64 else: pow10ModTen - 1'i64

  var chosenDelta = 0
  for delta in 1 .. 9:
    let delta64 = int64(delta)
    if firstPos == 1:
      let mult64 = int64(multiplier)
      let overflowTerm = mult64 * delta64 - tenModulus
      if overflowTerm > 0'i64:
        let shiftPow = secondPos - 1
        if shiftPow >= 10:
          continue
        if overflowTerm * pow10Table[shiftPow] >= mult64 * delta64:
          continue
    let quotInit = delta64 div multMinusOne
    let remInit = delta64 mod multMinusOne
    let firstDigit = if remInit > 0'i64: quotInit else: quotInit - 1'i64
    let secondDigit = ((delta64 * repunitModTen) mod tenModulus) div multMinusOne
    if secondDigit - firstDigit == delta64:
      chosenDelta = delta
      break

  if chosenDelta == 0:
    outputBuffer.add "NO SOLUTION\n"
    return

  let deltaGcd = computeGcd(int64(chosenDelta), multMinusOne)
  var numFactor = int64(chosenDelta) div deltaGcd
  let reducedDen = multMinusOne div deltaGcd
  let repunitModDen = repunitModTen mod reducedDen
  let repunitGcd = computeGcd(repunitModDen, reducedDen)
  let coreDen = reducedDen div repunitGcd

  var pow2Count = secondPos
  var pow5Count = secondPos
  while pow2Count > 0 and (numFactor mod 2'i64) == 0'i64:
    numFactor = numFactor div 2'i64
    dec pow2Count
  while pow5Count > 0 and (numFactor mod 5'i64) == 0'i64:
    numFactor = numFactor div 5'i64
    dec pow5Count

  let fullLimbs = diffLen div 9
  let topDigits = diffLen mod 9
  var limbCount = fullLimbs
  var writeIdx = 0
  var remVal = 0'i64
  if topDigits > 0:
    limbCount = fullLimbs + 1
    let topLimb = pow10Table[topDigits] - 1'i64
    quotLimbs[0] = topLimb div repunitGcd
    remVal = topLimb mod repunitGcd
    writeIdx = 1
  let nineLimb = limbBase - 1'i64
  while writeIdx < limbCount:
    let current = remVal * limbBase + nineLimb
    quotLimbs[writeIdx] = current div repunitGcd
    remVal = current mod repunitGcd
    inc writeIdx

  var carry = 0'i64
  for idx in countdown(limbCount - 1, 0):
    let prod = quotLimbs[idx] * numFactor + carry
    quotLimbs[idx] = prod mod limbBase
    carry = prod div limbBase

  if carry > 0'i64:
    outputBuffer.add $carry
    for idx in 0 ..< limbCount:
      appendPaddedLimb(outputBuffer, quotLimbs[idx])
  else:
    var startIdx = 0
    while startIdx < limbCount - 1 and quotLimbs[startIdx] == 0'i64:
      inc startIdx
    outputBuffer.add $quotLimbs[startIdx]
    for idx in (startIdx + 1) ..< limbCount:
      appendPaddedLimb(outputBuffer, quotLimbs[idx])

  let commonZeros = if pow2Count < pow5Count: pow2Count else: pow5Count
  let extra2 = pow2Count - commonZeros
  let extra5 = pow5Count - commonZeros
  let denPrefix = coreDen * (1'i64 shl extra2) * pow5Table[extra5]
  outputBuffer.add ' '
  outputBuffer.add $denPrefix
  for zeroIdx in 0 ..< commonZeros:
    outputBuffer.add '0'
  outputBuffer.add '\n'

proc main() =
  var inputData = newStringOfCap(1 shl 16)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'

  var scanPos = 0
  let testCount = int(nextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 4096)

  for caseIdx in 0 ..< testCount:
    let firstPos = int(nextInt(inputData, scanPos))
    let secondPos = int(nextInt(inputData, scanPos))
    let multiplier = int(nextInt(inputData, scanPos))
    solveCase(firstPos, secondPos, multiplier, outputBuffer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
