{.push checks: off.}
{.passC: "-O3".}

import math

const
  MaxCitizens = 100000
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  FlushMargin = 64
  Splitter = 134217729.0
  MicroScale = 1000000.0
  MicroMod = 1000000'i64

type
  Citizen = object
    dirX: int64
    dirY: int64
    pullForce: int64
    pushForce: int64

  DoubleDouble = object
    hi: float64
    lo: float64

var
  citizens: array[MaxCitizens, Citizen]
  scratch: array[MaxCitizens, Citizen]
  pushX: array[MaxCitizens, DoubleDouble]
  pushY: array[MaxCitizens, DoubleDouble]
  pullX: array[MaxCitizens, DoubleDouble]
  pullY: array[MaxCitizens, DoubleDouble]
  prefPushX: array[MaxCitizens + 1, DoubleDouble]
  prefPushY: array[MaxCitizens + 1, DoubleDouble]
  prefPullX: array[MaxCitizens + 1, DoubleDouble]
  prefPullY: array[MaxCitizens + 1, DoubleDouble]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

proc makeDD(hiVal, loVal: float64): DoubleDouble {.inline.} =
  result.hi = hiVal
  result.lo = loVal

proc ddZero(): DoubleDouble {.inline.} =
  result.hi = 0.0
  result.lo = 0.0

proc ddFromInt64(val: int64): DoubleDouble {.inline.} =
  let hiVal = float64(val)
  let loVal = float64(val - int64(hiVal))
  result.hi = hiVal
  result.lo = loVal

proc quickTwoSum(firstVal, secondVal: float64): DoubleDouble {.inline.} =
  let sumVal = firstVal + secondVal
  result.hi = sumVal
  result.lo = secondVal - (sumVal - firstVal)

proc twoSum(firstVal, secondVal: float64): DoubleDouble {.inline.} =
  let sumVal = firstVal + secondVal
  let virtualSecond = sumVal - firstVal
  result.hi = sumVal
  result.lo = (firstVal - (sumVal - virtualSecond)) + (secondVal - virtualSecond)

proc splitFloat(val: float64): DoubleDouble {.inline.} =
  let tempVal = Splitter * val
  let hiPart = tempVal - (tempVal - val)
  result.hi = hiPart
  result.lo = val - hiPart

proc twoProd(firstVal, secondVal: float64): DoubleDouble {.inline.} =
  let prodVal = firstVal * secondVal
  let firstParts = splitFloat(firstVal)
  let secondParts = splitFloat(secondVal)
  result.hi = prodVal
  result.lo = ((firstParts.hi * secondParts.hi - prodVal) +
    firstParts.hi * secondParts.lo +
    firstParts.lo * secondParts.hi) +
    firstParts.lo * secondParts.lo

proc ddAdd(firstVal, secondVal: DoubleDouble): DoubleDouble {.inline.} =
  let hiSum = twoSum(firstVal.hi, secondVal.hi)
  let loSum = twoSum(firstVal.lo, secondVal.lo)
  let carryVal = hiSum.lo + loSum.hi
  let midSum = quickTwoSum(hiSum.hi, carryVal)
  let tailVal = loSum.lo + midSum.lo
  result = quickTwoSum(midSum.hi, tailVal)

proc ddSub(firstVal, secondVal: DoubleDouble): DoubleDouble {.inline.} =
  result = ddAdd(firstVal, makeDD(-secondVal.hi, -secondVal.lo))

proc ddMul(firstVal, secondVal: DoubleDouble): DoubleDouble {.inline.} =
  let prod = twoProd(firstVal.hi, secondVal.hi)
  let crossErr = prod.lo + (firstVal.hi * secondVal.lo + firstVal.lo * secondVal.hi)
  result = quickTwoSum(prod.hi, crossErr)

proc ddDiv(numerator, denominator: DoubleDouble): DoubleDouble =
  let quot1 = numerator.hi / denominator.hi
  let rem1 = ddSub(numerator, ddMul(denominator, makeDD(quot1, 0.0)))
  let quot2 = rem1.hi / denominator.hi
  let rem2 = ddSub(rem1, ddMul(denominator, makeDD(quot2, 0.0)))
  let quot3 = rem2.hi / denominator.hi
  let partial = quickTwoSum(quot1, quot2)
  result = ddAdd(partial, makeDD(quot3, 0.0))

proc ddSqrt(val: DoubleDouble): DoubleDouble =
  if val.hi <= 0.0:
    return ddZero()
  let invRoot = 1.0 / sqrt(val.hi)
  let approx = makeDD(val.hi * invRoot, 0.0)
  let approxSq = ddMul(approx, approx)
  let diff = ddSub(val, approxSq)
  let correction = diff.hi * (invRoot * 0.5)
  result = ddAdd(approx, makeDD(correction, 0.0))

proc ddGreater(firstVal, secondVal: DoubleDouble): bool {.inline.} =
  if firstVal.hi != secondVal.hi:
    return firstVal.hi > secondVal.hi
  result = firstVal.lo > secondVal.lo

proc ddToInt64Floor(val: DoubleDouble): int64 =
  let wholeHi = floor(val.hi)
  let fracHi = val.hi - wholeHi
  var res = int64(wholeHi)
  if fracHi == 0.0:
    res += int64(floor(val.lo))
  else:
    let rem = fracHi + val.lo
    if rem < 0.0:
      dec res
    elif rem >= 1.0:
      inc res
  result = res

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1'i64
  if ch == '-':
    sign = -1'i64
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendFixedSix(value: DoubleDouble) =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  let scaled = ddAdd(ddMul(value, makeDD(MicroScale, 0.0)), makeDD(0.5, 0.0))
  let totalMicros = ddToInt64Floor(scaled)
  var intPart = totalMicros div MicroMod
  var fracPart = totalMicros mod MicroMod

  var intDigits: array[24, char]
  var digitCount = 0
  if intPart == 0'i64:
    intDigits[0] = '0'
    digitCount = 1
  else:
    while intPart > 0'i64:
      let quotient = intPart div 10'i64
      let digit = intPart - quotient * 10'i64
      intDigits[digitCount] = char(ord('0') + int(digit))
      inc digitCount
      intPart = quotient

  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = intDigits[digitCount]
    inc outputPos

  outputBuf[outputPos] = '.'
  inc outputPos

  var fracDigits: array[6, char]
  for pos in countdown(5, 0):
    let quotient = fracPart div 10'i64
    let digit = fracPart - quotient * 10'i64
    fracDigits[pos] = char(ord('0') + int(digit))
    fracPart = quotient

  for pos in 0 .. 5:
    outputBuf[outputPos] = fracDigits[pos]
    inc outputPos

  outputBuf[outputPos] = '\n'
  inc outputPos

proc angleLess(first, second: Citizen): bool {.inline.} =
  result = (first.dirX * second.dirY - first.dirY * second.dirX) > 0'i64

proc sortCitizens(count: int) =
  var width = 1
  var fromMain = true
  while width < count:
    let step = width shl 1
    var startIdx = 0
    while startIdx < count:
      let midIdx = min(startIdx + width, count)
      let endIdx = min(startIdx + step, count)
      if midIdx >= endIdx:
        if fromMain:
          for pos in startIdx ..< endIdx:
            scratch[pos] = citizens[pos]
        else:
          for pos in startIdx ..< endIdx:
            citizens[pos] = scratch[pos]
      elif fromMain:
        if not angleLess(citizens[midIdx], citizens[midIdx - 1]):
          for pos in startIdx ..< endIdx:
            scratch[pos] = citizens[pos]
        else:
          var leftIdx = startIdx
          var rightIdx = midIdx
          var outIdx = startIdx
          while leftIdx < midIdx and rightIdx < endIdx:
            if angleLess(citizens[rightIdx], citizens[leftIdx]):
              scratch[outIdx] = citizens[rightIdx]
              inc rightIdx
            else:
              scratch[outIdx] = citizens[leftIdx]
              inc leftIdx
            inc outIdx
          while leftIdx < midIdx:
            scratch[outIdx] = citizens[leftIdx]
            inc leftIdx
            inc outIdx
          while rightIdx < endIdx:
            scratch[outIdx] = citizens[rightIdx]
            inc rightIdx
            inc outIdx
      else:
        if not angleLess(scratch[midIdx], scratch[midIdx - 1]):
          for pos in startIdx ..< endIdx:
            citizens[pos] = scratch[pos]
        else:
          var leftIdx = startIdx
          var rightIdx = midIdx
          var outIdx = startIdx
          while leftIdx < midIdx and rightIdx < endIdx:
            if angleLess(scratch[rightIdx], scratch[leftIdx]):
              citizens[outIdx] = scratch[rightIdx]
              inc rightIdx
            else:
              citizens[outIdx] = scratch[leftIdx]
              inc leftIdx
            inc outIdx
          while leftIdx < midIdx:
            citizens[outIdx] = scratch[leftIdx]
            inc leftIdx
            inc outIdx
          while rightIdx < endIdx:
            citizens[outIdx] = scratch[rightIdx]
            inc rightIdx
            inc outIdx
      startIdx += step
    fromMain = not fromMain
    width = step

  if not fromMain:
    for pos in 0 ..< count:
      citizens[pos] = scratch[pos]

proc solveCase() =
  var rawCount = 0'i64
  if not readNextInt(rawCount):
    return
  let totalInput = int(rawCount)
  var citizenCount = 0
  for idx in 0 ..< totalInput:
    var dirX = 0'i64
    var dirY = 0'i64
    var pullForce = 0'i64
    var pushForce = 0'i64
    discard readNextInt(dirX)
    discard readNextInt(dirY)
    discard readNextInt(pullForce)
    discard readNextInt(pushForce)
    if dirX == 0'i64 and dirY == 0'i64:
      continue
    if dirY < 0'i64 or (dirY == 0'i64 and dirX < 0'i64):
      dirX = -dirX
      dirY = -dirY
      let savedPull = pullForce
      pullForce = pushForce
      pushForce = savedPull
    citizens[citizenCount] = Citizen(
      dirX: dirX,
      dirY: dirY,
      pullForce: pullForce,
      pushForce: pushForce
    )
    inc citizenCount

  if citizenCount == 0:
    appendFixedSix(ddZero())
    return

  sortCitizens(citizenCount)

  var lineCount = 0
  var scanIdx = 0
  prefPushX[0] = ddZero()
  prefPushY[0] = ddZero()
  prefPullX[0] = ddZero()
  prefPullY[0] = ddZero()

  while scanIdx < citizenCount:
    let repX = citizens[scanIdx].dirX
    let repY = citizens[scanIdx].dirY
    var groupPush = citizens[scanIdx].pushForce
    var groupPull = citizens[scanIdx].pullForce
    inc scanIdx
    while scanIdx < citizenCount and
        repX * citizens[scanIdx].dirY == repY * citizens[scanIdx].dirX:
      groupPush += citizens[scanIdx].pushForce
      groupPull += citizens[scanIdx].pullForce
      inc scanIdx

    let dirXDD = ddFromInt64(repX)
    let dirYDD = ddFromInt64(repY)
    let normSq = ddFromInt64(repX * repX + repY * repY)
    let normLen = ddSqrt(normSq)
    let unitX = ddDiv(dirXDD, normLen)
    let unitY = ddDiv(dirYDD, normLen)

    let pushMag = ddFromInt64(groupPush)
    let pullMag = ddFromInt64(-groupPull)

    let curPushX = ddMul(unitX, pushMag)
    let curPushY = ddMul(unitY, pushMag)
    let curPullX = ddMul(unitX, pullMag)
    let curPullY = ddMul(unitY, pullMag)

    pushX[lineCount] = curPushX
    pushY[lineCount] = curPushY
    pullX[lineCount] = curPullX
    pullY[lineCount] = curPullY

    let nextIdx = lineCount + 1
    prefPushX[nextIdx] = ddAdd(prefPushX[lineCount], curPushX)
    prefPushY[nextIdx] = ddAdd(prefPushY[lineCount], curPushY)
    prefPullX[nextIdx] = ddAdd(prefPullX[lineCount], curPullX)
    prefPullY[nextIdx] = ddAdd(prefPullY[lineCount], curPullY)
    lineCount = nextIdx

  var bestSq = ddAdd(
    ddMul(prefPushX[lineCount], prefPushX[lineCount]),
    ddMul(prefPushY[lineCount], prefPushY[lineCount])
  )
  let allPullSq = ddAdd(
    ddMul(prefPullX[lineCount], prefPullX[lineCount]),
    ddMul(prefPullY[lineCount], prefPullY[lineCount])
  )
  if ddGreater(allPullSq, bestSq):
    bestSq = allPullSq

  var suffPushX = ddZero()
  var suffPushY = ddZero()
  var suffPullX = ddZero()
  var suffPullY = ddZero()

  for idx in countdown(lineCount - 1, 0):
    suffPushX = ddAdd(suffPushX, pushX[idx])
    suffPushY = ddAdd(suffPushY, pushY[idx])
    suffPullX = ddAdd(suffPullX, pullX[idx])
    suffPullY = ddAdd(suffPullY, pullY[idx])

    let candAX = ddAdd(prefPullX[idx], suffPushX)
    let candAY = ddAdd(prefPullY[idx], suffPushY)
    let candASq = ddAdd(ddMul(candAX, candAX), ddMul(candAY, candAY))
    if ddGreater(candASq, bestSq):
      bestSq = candASq

    if idx > 0:
      let candBX = ddAdd(prefPushX[idx], suffPullX)
      let candBY = ddAdd(prefPushY[idx], suffPullY)
      let candBSq = ddAdd(ddMul(candBX, candBX), ddMul(candBY, candBY))
      if ddGreater(candBSq, bestSq):
        bestSq = candBSq

  appendFixedSix(ddSqrt(bestSq))

proc solveAll() =
  var testCount = 0'i64
  if not readNextInt(testCount):
    return
  for caseIdx in 0'i64 ..< testCount:
    solveCase()
  flushOutput()

solveAll()
