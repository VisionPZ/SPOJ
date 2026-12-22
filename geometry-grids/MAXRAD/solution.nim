{.push checks: off.}
{.passC: "-O3".}

import math

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48
  maxPoints = 1005
  minAllowedDistSq = 4'i64
  largeDistSq = 1_000_000_000_000_000_000'i64
  microScale = 1_000_000'i64
  microScaleFloat = 1_000_000.0
  impossibleLine = "-1.000000\n"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  coordX: array[maxPoints, int64]
  coordY: array[maxPoints, int64]
  nearestDistSq: array[maxPoints, int64]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt64(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNegative = false
  if ch == '-':
    isNegative = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if isNegative:
    parsed = -acc
  else:
    parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeImpossible() =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< impossibleLine.len:
    outputBuf[outputPos] = impossibleLine[idx]
    inc outputPos

proc writePlainInt(value: int64) =
  if value == 0'i64:
    outputBuf[outputPos] = '0'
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
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeSixDigits(value: int64) =
  var digits: array[6, char]
  var rem = value
  for idx in countdown(5, 0):
    let quot = rem div 10'i64
    digits[idx] = char(firstDigitCode + int(rem - quot * 10'i64))
    rem = quot
  for idx in 0 .. 5:
    outputBuf[outputPos] = digits[idx]
    inc outputPos

proc writeRadius(bestNearestSq: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  let radius = sqrt(float64(bestNearestSq)) - 1.0
  let scaledMicros = int64(radius * microScaleFloat + 0.5)
  let wholePart = scaledMicros div microScale
  let fracPart = scaledMicros - wholePart * microScale
  writePlainInt(wholePart)
  outputBuf[outputPos] = '.'
  inc outputPos
  writeSixDigits(fracPart)
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveCase() =
  var pointCountRaw = 0'i64
  if not readNextInt64(pointCountRaw):
    return
  let pointCount = int(pointCountRaw)
  for idx in 0 ..< pointCount:
    discard readNextInt64(coordX[idx])
    discard readNextInt64(coordY[idx])
    nearestDistSq[idx] = largeDistSq
  var impossible = false
  for firstIdx in 0 ..< pointCount:
    let baseX = coordX[firstIdx]
    let baseY = coordY[firstIdx]
    var bestFirst = nearestDistSq[firstIdx]
    for secondIdx in firstIdx + 1 ..< pointCount:
      let diffX = baseX - coordX[secondIdx]
      let diffY = baseY - coordY[secondIdx]
      let distSq = diffX * diffX + diffY * diffY
      if distSq < minAllowedDistSq:
        impossible = true
        break
      if distSq < bestFirst:
        bestFirst = distSq
      if distSq < nearestDistSq[secondIdx]:
        nearestDistSq[secondIdx] = distSq
    if impossible:
      break
    nearestDistSq[firstIdx] = bestFirst
  if impossible:
    writeImpossible()
    return
  var bestNearestSq = 0'i64
  for idx in 0 ..< pointCount:
    if nearestDistSq[idx] > bestNearestSq:
      bestNearestSq = nearestDistSq[idx]
  writeRadius(bestNearestSq)

proc main() =
  var caseCountRaw = 0'i64
  if not readNextInt64(caseCountRaw):
    return
  let caseCount = int(caseCountRaw)
  for idx in 0 ..< caseCount:
    solveCase()
  flushOutput()

main()
