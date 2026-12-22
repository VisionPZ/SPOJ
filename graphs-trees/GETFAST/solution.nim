{.push checks: off.}
{.passC: "-O3".}

import math

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 18
  firstDigitValue = 48
  maxSpeedCap = 100
  maxSpeedSqCap = maxSpeedCap * maxSpeedCap
  roundTieBias = 1e-10
  centsPerSecond = 100.0
  doubleCentsPerSecond = 200.0

proc readAllInput(): string =
  var inputBuffer = newStringOfCap(readChunkBytes)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputBuffer.len
    inputBuffer.setLen(previousLen + bytesRead)
    copyMem(addr inputBuffer[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputBuffer

proc readNextInt(inputData: string; scanPos: var int; value: var int64): bool =
  let dataLength = inputData.len
  while scanPos < dataLength and ord(inputData[scanPos]) <= 32:
    inc scanPos
  if scanPos >= dataLength:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var parsed: int64 = 0
  while scanPos < dataLength:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    parsed = parsed * 10 + int64(digit)
    inc scanPos
  if isNegative:
    value = -parsed
  else:
    value = parsed
  result = true

proc addCompensated(totalSum: var float64; totalComp: var float64; termValue: float64) {.inline.} =
  let nextSum = totalSum + termValue
  if totalSum >= termValue:
    totalComp += (totalSum - nextSum) + termValue
  else:
    totalComp += (termValue - nextSum) + totalSum
  totalSum = nextSum

proc appendCentiseconds(outputBuffer: var string; totalCents: int64) {.inline.} =
  let wholeSeconds = totalCents div 100
  let fracCents = totalCents mod 100
  outputBuffer.add($wholeSeconds)
  outputBuffer.add('.')
  if fracCents < 10:
    outputBuffer.add('0')
  outputBuffer.add($fracCents)
  outputBuffer.add('\n')

proc main() =
  var sqrtTable: array[maxSpeedSqCap + 1, float64]
  for squaredValue in 0 .. maxSpeedSqCap:
    sqrtTable[squaredValue] = sqrt(float64(squaredValue))

  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)

  var positions: seq[int32] = @[]
  var minSpeedSq: seq[int32] = @[]
  var upperSpeedSq: seq[int32] = @[]

  var checkpointCountRaw: int64 = 0
  var routeLenRaw: int64 = 0
  var maxAccelRaw: int64 = 0
  var maxDecelRaw: int64 = 0

  while readNextInt(inputData, scanPos, checkpointCountRaw):
    if not readNextInt(inputData, scanPos, routeLenRaw):
      break
    if not readNextInt(inputData, scanPos, maxAccelRaw):
      break
    if not readNextInt(inputData, scanPos, maxDecelRaw):
      break
    if checkpointCountRaw == -1 and routeLenRaw == -1 and maxAccelRaw == -1 and maxDecelRaw == -1:
      break

    let checkpointCount = int(checkpointCountRaw)
    let routeLen = routeLenRaw
    let maxAccel = maxAccelRaw
    let maxDecel = maxDecelRaw
    let requiredLen = checkpointCount + 1

    if requiredLen > positions.len:
      positions.setLen(requiredLen)
      minSpeedSq.setLen(requiredLen)
      upperSpeedSq.setLen(requiredLen)

    positions[0] = 0'i32
    minSpeedSq[0] = 0'i32
    upperSpeedSq[0] = 0'i32

    var feasible = true
    var prevPos: int64 = 0
    var prevUpper: int64 = 0
    var cpPosRaw: int64 = 0
    var cpMinRaw: int64 = 0
    var cpMaxRaw: int64 = 0

    for idx in 1 .. checkpointCount:
      discard readNextInt(inputData, scanPos, cpPosRaw)
      discard readNextInt(inputData, scanPos, cpMinRaw)
      discard readNextInt(inputData, scanPos, cpMaxRaw)
      positions[idx] = int32(cpPosRaw)
      let lowSq = cpMinRaw * cpMinRaw
      let highSq = cpMaxRaw * cpMaxRaw
      minSpeedSq[idx] = int32(lowSq)
      let segDist = cpPosRaw - prevPos
      let accelLimit = prevUpper + 2'i64 * maxAccel * segDist
      let clampedUpper = if highSq < accelLimit: highSq else: accelLimit
      upperSpeedSq[idx] = int32(clampedUpper)
      if clampedUpper < lowSq:
        feasible = false
      prevPos = cpPosRaw
      prevUpper = clampedUpper

    if feasible:
      var nextPos = int64(positions[checkpointCount])
      var nextUpper = int64(upperSpeedSq[checkpointCount])
      for idx in countdown(checkpointCount - 1, 1):
        let curPos = int64(positions[idx])
        let segDist = nextPos - curPos
        let decelLimit = nextUpper + 2'i64 * maxDecel * segDist
        var curUpper = int64(upperSpeedSq[idx])
        if decelLimit < curUpper:
          curUpper = decelLimit
          upperSpeedSq[idx] = int32(curUpper)
        if curUpper < int64(minSpeedSq[idx]):
          feasible = false
          break
        nextPos = curPos
        nextUpper = curUpper

    if not feasible:
      outputBuffer.add("*\n")
    else:
      let sumAccelDecel = maxAccel + maxDecel
      let sumAccelDecelFloat = float64(sumAccelDecel)
      let doubleAccel = 2'i64 * maxAccel
      let doubleDecel = 2'i64 * maxDecel
      let doubleAccelDecel = doubleAccel * maxDecel
      var totalCents = 0.0
      var totalComp = 0.0
      var curPos: int64 = 0
      var curSq: int64 = 0
      var curSpeed = 0.0

      for idx in 1 .. checkpointCount:
        let nextPos = int64(positions[idx])
        let nextSq = int64(upperSpeedSq[idx])
        let nextSpeed = sqrtTable[int(nextSq)]
        let segDist = nextPos - curPos
        let peakNumerator = doubleAccelDecel * segDist + maxDecel * curSq + maxAccel * nextSq
        let peakSpeed = sqrt(float64(peakNumerator) / sumAccelDecelFloat)
        let accelNumerator = doubleDecel * segDist + nextSq - curSq
        let decelNumerator = doubleAccel * segDist + curSq - nextSq
        let accelCents = (centsPerSecond * float64(accelNumerator)) / (sumAccelDecelFloat * (peakSpeed + curSpeed))
        let decelCents = (centsPerSecond * float64(decelNumerator)) / (sumAccelDecelFloat * (peakSpeed + nextSpeed))
        addCompensated(totalCents, totalComp, accelCents)
        addCompensated(totalCents, totalComp, decelCents)
        curPos = nextPos
        curSq = nextSq
        curSpeed = nextSpeed

      let lastDist = routeLen - curPos
      let finalSpeedSq = curSq + doubleAccel * lastDist
      let finalSpeed = sqrt(float64(finalSpeedSq))
      let lastCents = (doubleCentsPerSecond * float64(lastDist)) / (finalSpeed + curSpeed)
      addCompensated(totalCents, totalComp, lastCents)

      let roundedCents = int64(floor(totalCents + totalComp + 0.5 + roundTieBias))
      appendCentiseconds(outputBuffer, roundedCents)

    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
