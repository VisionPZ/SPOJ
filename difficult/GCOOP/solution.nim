{.push checks: off.}
{.passC: "-O3".}

const
  inputBufferSize = 1 shl 18
  outputBufferSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  scaleInt = 10000'i64
  scaleFactor = 10000.0'f64
  halfStep = 0.5'f64
  sqrtThree = 1.7320508075688772935'f64

var
  inputBuffer: array[inputBufferSize, char]
  inputPos: int
  inputLen: int
  outputBuffer: array[outputBufferSize, char]
  outputPos: int

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputBufferSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuffer[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readNextFloat64(parsed: var float64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0.0'f64
  while ch >= '0' and ch <= '9':
    acc = acc * 10.0'f64 + float64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      parsed = acc
      return true
  if ch == '.':
    var place = 0.1'f64
    while nextByte(ch):
      if ch < '0' or ch > '9':
        break
      acc = acc + float64(ord(ch) - firstDigitCode) * place
      place = place * 0.1'f64
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeWholeInt(value: int64) =
  if value == 0'i64:
    outputBuffer[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[20, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeFourDigits(value: int64) =
  var digits: array[4, char]
  var rem = value
  for idx in countdown(3, 0):
    let quot = rem div 10'i64
    digits[idx] = char(firstDigitCode + int(rem - quot * 10'i64))
    rem = quot
  for idx in 0 .. 3:
    outputBuffer[outputPos] = digits[idx]
    inc outputPos

proc writeFixedFour(value: float64, trailing: char) =
  if outputPos + flushMargin > outputBufferSize:
    flushOutput()
  let scaled = int64(value * scaleFactor + halfStep)
  let wholePart = scaled div scaleInt
  let fracPart = scaled - wholePart * scaleInt
  writeWholeInt(wholePart)
  outputBuffer[outputPos] = '.'
  inc outputPos
  writeFourDigits(fracPart)
  outputBuffer[outputPos] = trailing
  inc outputPos

proc pairBox(triSide, triHeight, figWidth, figHeight: float64): float64 =
  let stackedWidth = max(triSide, figWidth)
  let stackedArea = stackedWidth * (triHeight + figHeight)
  let sideHeight = max(triHeight, figHeight)
  let sideArea = (triSide + figWidth) * sideHeight
  result = if stackedArea < sideArea: stackedArea else: sideArea
  if figHeight <= triHeight:
    let tuckedRight = triSide * halfStep + figWidth + figHeight / sqrtThree
    let tuckedArea = max(triSide, tuckedRight) * triHeight
    if tuckedArea < result:
      result = tuckedArea

proc solveCase(firstSide, squareSide, rectLength, rectBreadth, secondSide, circleRadius: float64) =
  let triHeight = firstSide * sqrtThree * halfStep
  let diameter = circleRadius * 2.0'f64

  let squareArea = pairBox(firstSide, triHeight, squareSide, squareSide)
  let rectFirst = pairBox(firstSide, triHeight, rectLength, rectBreadth)
  let rectSecond = pairBox(firstSide, triHeight, rectBreadth, rectLength)
  let rectArea = if rectFirst < rectSecond: rectFirst else: rectSecond
  let circleArea = pairBox(firstSide, triHeight, diameter, diameter)

  let bigSide = max(firstSide, secondSide)
  let smallSide = min(firstSide, secondSide)
  let triWidth = max(bigSide, bigSide * halfStep + smallSide)
  let triArea = triWidth * (bigSide * sqrtThree * halfStep)

  writeFixedFour(squareArea, ' ')
  writeFixedFour(rectArea, ' ')
  writeFixedFour(circleArea, ' ')
  writeFixedFour(triArea, '\n')

proc main() =
  var caseCount = 0'i64
  if not readNextInt64(caseCount):
    return
  var firstSide = 0.0'f64
  var squareSide = 0.0'f64
  var rectLength = 0.0'f64
  var rectBreadth = 0.0'f64
  var secondSide = 0.0'f64
  var circleRadius = 0.0'f64
  var remaining = caseCount
  while remaining > 0'i64:
    dec remaining
    if not readNextFloat64(firstSide):
      break
    if not readNextFloat64(squareSide):
      break
    if not readNextFloat64(rectLength):
      break
    if not readNextFloat64(rectBreadth):
      break
    if not readNextFloat64(secondSide):
      break
    if not readNextFloat64(circleRadius):
      break
    solveCase(firstSide, squareSide, rectLength, rectBreadth, secondSide, circleRadius)
  flushOutput()

main()
