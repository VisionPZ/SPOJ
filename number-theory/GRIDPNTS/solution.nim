{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  lastDigitValue = 57

proc readAllInput(): string =
  var inputBuffer = ""
  var currentLine = ""
  while readLine(stdin, currentLine):
    inputBuffer.add currentLine
    inputBuffer.add ' '
  result = inputBuffer

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    scanPos += 1
  var parsedValue: int64 = 0
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10 + int64(byteValue - firstDigitValue)
    scanPos += 1
  result = parsedValue

proc modInverse(value: int64, modulus: int64): int64 =
  if modulus == 1:
    return 0
  var remainderOld = value mod modulus
  var remainderNew = modulus
  var coeffOld: int64 = 1
  var coeffNew: int64 = 0
  while remainderNew != 0:
    let quotient = remainderOld div remainderNew
    let nextRemainder = remainderOld - quotient * remainderNew
    remainderOld = remainderNew
    remainderNew = nextRemainder
    let nextCoeff = coeffOld - quotient * coeffNew
    coeffOld = coeffNew
    coeffNew = nextCoeff
  if coeffOld < 0:
    coeffOld += modulus
  result = coeffOld

proc nextClockwisePoint(gridLimit: int64, startX: int64, startY: int64): tuple[nextX: int64, nextY: int64] =
  if startX == 0:
    return (1'i64, gridLimit)
  let baseX = modInverse(startY, startX)
  let baseY = (baseX * startY - 1) div startX
  let stepLimitX = (gridLimit - baseX) div startX
  let stepLimitY = (gridLimit - baseY) div startY
  let stepCount =
    if stepLimitX < stepLimitY:
      stepLimitX
    else:
      stepLimitY
  result = (baseX + stepCount * startX, baseY + stepCount * startY)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos)
  var outputBuffer = ""
  var caseIdx: int64 = 0
  while caseIdx < caseCount:
    let gridLimit = nextInt64(inputData, scanPos)
    let startX = nextInt64(inputData, scanPos)
    let startY = nextInt64(inputData, scanPos)
    let answer = nextClockwisePoint(gridLimit, startX, startY)
    outputBuffer.add $answer.nextX
    outputBuffer.add ' '
    outputBuffer.add $answer.nextY
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    caseIdx += 1
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
