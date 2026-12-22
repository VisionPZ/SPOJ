{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  maxModulus = 1005

var freqCount: array[maxModulus, int]

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitCode)
    scanPos = scanPos + 1
  result = value

proc computeGcd(firstVal, secondVal: int): int =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainderVal = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainderVal
  result = leftVal

proc solveCase(ballCount, mulFactor, offsetVal, modulus: int): int =
  for i in 0 ..< modulus:
    freqCount[i] = 0
  let stepVal = mulFactor mod modulus
  let commonDiv = if stepVal == 0: modulus else: computeGcd(stepVal, modulus)
  let periodLen = modulus div commonDiv
  let fullCycles = ballCount div periodLen
  let extraCount = ballCount mod periodLen
  var currentMass = offsetVal mod modulus
  for i in 1 .. periodLen:
    currentMass = currentMass + stepVal
    if currentMass >= modulus:
      currentMass = currentMass - modulus
    let repeats = if i <= extraCount: fullCycles + 1 else: fullCycles
    freqCount[currentMass] = freqCount[currentMass] + repeats
  var balance = 0
  for i in 0 ..< modulus:
    if freqCount[i] > 0:
      balance = i
      freqCount[i] = freqCount[i] - 1
      break
  var takePositive = true
  for i in countdown(modulus - 1, 0):
    if (freqCount[i] and 1) != 0:
      if takePositive:
        balance = balance + i
      else:
        balance = balance - i
      takePositive = not takePositive
  result = balance

proc main() =
  var inputData = newStringOfCap(1 shl 16)
  var lineBuf = ""
  while readLine(stdin, lineBuf):
    inputData.add(lineBuf)
    inputData.add('\n')
  var scanPos = 0
  if inputData.len == 0:
    return
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for i in 0 ..< caseCount:
    let ballCount = nextInt(inputData, scanPos)
    let mulFactor = nextInt(inputData, scanPos)
    let offsetVal = nextInt(inputData, scanPos)
    let modulus = nextInt(inputData, scanPos)
    outputBuffer.add($solveCase(ballCount, mulFactor, offsetVal, modulus))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
