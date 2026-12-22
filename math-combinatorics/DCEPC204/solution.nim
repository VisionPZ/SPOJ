{.push checks: off.}
{.passC: "-O3".}

const
  modTwo = 512'i64
  modFive = 1953125'i64
  phiTwo = 256'i64
  phiFive = 1562500'i64
  invTwoNineModFiveNine = 1537323'i64
  valueCap = 9'i64
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  cacheMask = 2047
  maxPairMult = 5'i64

type
  FactorState = object
    remTwo: int64
    remFive: int64
    expTwo: int64
    expFive: int64
    cappedValue: int64

var
  cacheKey: array[2048, int64]
  cacheState: array[2048, FactorState]

proc initCache() =
  for slot in 0..cacheMask:
    cacheKey[slot] = -1'i64

proc gcdValue(leftVal, rightVal: int64): int64 =
  var currLeft = leftVal
  var currRight = rightVal
  while currRight != 0'i64:
    let nextRem = currLeft mod currRight
    currLeft = currRight
    currRight = nextRem
  currLeft

proc powMod(baseVal, expVal, modulus: int64): int64 =
  var resultVal = 1'i64 mod modulus
  var factorVal = baseVal mod modulus
  var remExp = expVal
  while remExp > 0'i64:
    if (remExp and 1'i64) != 0'i64:
      resultVal = (resultVal * factorVal) mod modulus
    factorVal = (factorVal * factorVal) mod modulus
    remExp = remExp shr 1
  resultVal

proc makeSmallState(smallVal: int64): FactorState =
  let capped = if smallVal >= valueCap: valueCap else: smallVal
  result.remTwo = smallVal mod modTwo
  result.remFive = smallVal mod modFive
  result.expTwo = smallVal mod phiTwo
  result.expFive = smallVal mod phiFive
  result.cappedValue = capped

proc evalFactorState(limitVal: int64): FactorState =
  if limitVal <= 2'i64:
    return makeSmallState(1'i64)
  if limitVal <= 4'i64:
    return makeSmallState(3'i64)
  if limitVal <= 6'i64:
    return makeSmallState(15'i64)
  if limitVal <= 10'i64:
    return makeSmallState(105'i64)
  let slot = int((limitVal * 2654435761'i64) and cacheMask)
  if cacheKey[slot] == limitVal:
    return cacheState[slot]
  let twoExp = (limitVal + 3'i64) div 4'i64
  let fifthState = evalFactorState((limitVal + 4'i64) div 5'i64)
  let tenthState = evalFactorState((limitVal + 9'i64) div 10'i64)
  var combined: FactorState
  combined.remTwo = ((powMod(2'i64, twoExp, modTwo) * fifthState.remTwo) mod modTwo * tenthState.remTwo) mod modTwo
  combined.remFive = ((powMod(2'i64, twoExp, modFive) * fifthState.remFive) mod modFive * tenthState.remFive) mod modFive
  combined.expTwo = ((powMod(2'i64, twoExp, phiTwo) * fifthState.expTwo) mod phiTwo * tenthState.expTwo) mod phiTwo
  combined.expFive = ((powMod(2'i64, twoExp, phiFive) * fifthState.expFive) mod phiFive * tenthState.expFive) mod phiFive
  combined.cappedValue = valueCap
  cacheKey[slot] = limitVal
  cacheState[slot] = combined
  combined

proc powerModBillion(state: FactorState, baseMult, expMult: int64): int64 =
  let cappedExp = expMult * state.cappedValue
  let baseTwo = (baseMult * state.remTwo) mod modTwo
  var partTwo: int64
  if (baseTwo and 1'i64) == 0'i64:
    if cappedExp >= valueCap:
      partTwo = 0'i64
    else:
      partTwo = powMod(baseTwo, expMult * state.remTwo, modTwo)
  else:
    let reducedExpTwo = (expMult * state.expTwo) mod phiTwo
    partTwo = powMod(baseTwo, reducedExpTwo, modTwo)
  let baseFive = (baseMult * state.remFive) mod modFive
  var partFive: int64
  if (baseFive mod 5'i64) == 0'i64:
    if cappedExp >= valueCap:
      partFive = 0'i64
    else:
      partFive = powMod(baseFive, expMult * state.remFive, modFive)
  else:
    let reducedExpFive = (expMult * state.expFive) mod phiFive
    partFive = powMod(baseFive, reducedExpFive, modFive)
  var diffFive = (partFive - partTwo) mod modFive
  if diffFive < 0'i64:
    diffFive = diffFive + modFive
  let liftFactor = (diffFive * invTwoNineModFiveNine) mod modFive
  partTwo + modTwo * liftFactor

proc solveCase(limitVal: int64): int64 =
  let state = evalFactorState(limitVal)
  var bestAnswer = 0'i64
  for baseMult in 1'i64..maxPairMult:
    for expMult in 1'i64..maxPairMult:
      if gcdValue(baseMult, expMult) == 1'i64:
        let candidate = powerModBillion(state, baseMult, expMult)
        if candidate > bestAnswer:
          bestAnswer = candidate
  bestAnswer

proc readAllInput(): string =
  var inputData = ""
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add lineBuf
    inputData.add '\n'
  inputData

proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode >= firstDigitValue and chCode <= firstDigitValue + 9:
      break
    inc scanPos
  var parsedVal = 0'i64
  while scanPos < totalLen:
    let chCode = int(inputData[scanPos])
    if chCode < firstDigitValue or chCode > firstDigitValue + 9:
      break
    parsedVal = parsedVal * 10'i64 + int64(chCode - firstDigitValue)
    inc scanPos
  parsedVal

proc main() =
  initCache()
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIdx in 0'i64..<testCount:
    let limitVal = nextInt(inputData, scanPos)
    let answerVal = solveCase(limitVal)
    outputBuffer.add $answerVal
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
