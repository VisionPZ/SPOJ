{.push checks: off.}
{.passC: "-O3".}

const
  InputBufferSize = 1 shl 18
  OutputBufferSize = 1 shl 18
  OutputFlushLimit = OutputBufferSize - 512
  MaxSegments = 10005
  Pow10Table: array[19, float64] = [
    1.0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9,
    1e10, 1e11, 1e12, 1e13, 1e14, 1e15, 1e16, 1e17, 1e18
  ]

proc cSqrt(value: float64): float64 {.importc: "sqrt", header: "<math.h>".}
proc cStrtod(startPtr: cstring; endPtr: ptr cstring): float64 {.importc: "strtod", header: "<stdlib.h>".}
when declared(csize_t):
  proc cSnprintf(dest: cstring; maxLen: csize_t; fmt: cstring; value: float64): cint {.importc: "snprintf", header: "<stdio.h>".}
else:
  proc cSnprintf(dest: cstring; maxLen: csize; fmt: cstring; value: float64): cint {.importc: "snprintf", header: "<stdio.h>".}

var
  inputBuffer: array[InputBufferSize + 64, char]
  inputPos = 0
  inputEnd = 0
  inputEof = false
  outputBuffer: array[OutputBufferSize, char]
  outputLen = 0
  segSlopeSpeed: array[MaxSegments, float64]
  segDistMeters: array[MaxSegments, float64]

proc refillInput() =
  let remaining = inputEnd - inputPos
  if remaining > 0 and inputPos > 0:
    moveMem(addr inputBuffer[0], addr inputBuffer[inputPos], remaining)
  inputPos = 0
  inputEnd = remaining
  if not inputEof:
    let space = InputBufferSize - inputEnd
    if space > 0:
      let got = stdin.readBuffer(addr inputBuffer[inputEnd], space)
      if got <= 0:
        inputEof = true
      else:
        inputEnd += got
  inputBuffer[inputEnd] = '\0'

proc peekChar(ch: var char): bool =
  if inputPos >= inputEnd:
    if inputEof:
      return false
    refillInput()
    if inputPos >= inputEnd:
      return false
  ch = inputBuffer[inputPos]
  return true

proc skipWhitespace(): bool =
  while true:
    while inputPos < inputEnd and ord(inputBuffer[inputPos]) <= 32:
      inc inputPos
    if inputPos < inputEnd:
      return true
    if inputEof:
      return false
    refillInput()
    if inputPos >= inputEnd:
      return false

proc readNextInt(value: var int): bool =
  if not skipWhitespace():
    return false
  if inputEnd - inputPos < 32 and not inputEof:
    refillInput()
  var isNeg = false
  var ch = inputBuffer[inputPos]
  if ch == '-':
    isNeg = true
    inc inputPos
  elif ch == '+':
    inc inputPos
  var sawDigit = false
  var acc = 0
  while true:
    if inputPos >= inputEnd:
      if inputEof:
        break
      refillInput()
      if inputPos >= inputEnd:
        break
    let digit = ord(inputBuffer[inputPos]) - ord('0')
    if digit < 0 or digit > 9:
      break
    sawDigit = true
    if acc < 100000000:
      acc = acc * 10 + digit
    inc inputPos
  if not sawDigit:
    return false
  value = (if isNeg: -acc else: acc)
  return true

proc readNextFloatFast(value: var float64): bool =
  let startPos = inputPos
  var curPos = startPos
  var isNeg = false
  var ch = inputBuffer[curPos]
  if ch == '-':
    isNeg = true
    inc curPos
  elif ch == '+':
    inc curPos
  var sawDigit = false
  var mantissa = 0'u64
  var sigDigits = 0
  while true:
    let digit = ord(inputBuffer[curPos]) - ord('0')
    if digit < 0 or digit > 9:
      break
    sawDigit = true
    if digit != 0 or sigDigits > 0:
      inc sigDigits
      if sigDigits <= 15:
        mantissa = mantissa * 10'u64 + uint64(digit)
      else:
        return false
    inc curPos
  var fracDigits = 0
  if inputBuffer[curPos] == '.':
    inc curPos
    while true:
      let digit = ord(inputBuffer[curPos]) - ord('0')
      if digit < 0 or digit > 9:
        break
      sawDigit = true
      inc fracDigits
      if digit != 0 or sigDigits > 0:
        inc sigDigits
        if sigDigits <= 15 and fracDigits <= 18:
          mantissa = mantissa * 10'u64 + uint64(digit)
        else:
          return false
      elif fracDigits > 18:
        return false
      inc curPos
  if not sawDigit:
    return false
  let term = inputBuffer[curPos]
  if ord(term) > 32 or (curPos == inputEnd and not inputEof):
    return false
  inputPos = curPos
  var parsed = float64(mantissa)
  if fracDigits > 0:
    if sigDigits > 0:
      parsed = parsed / Pow10Table[fracDigits]
  value = (if isNeg: -parsed else: parsed)
  return true

proc readNextFloat(value: var float64): bool =
  if not skipWhitespace():
    return false
  if inputEnd - inputPos >= 40:
    if readNextFloatFast(value):
      return true
  if inputEnd - inputPos < 40 and not inputEof:
    refillInput()
    if inputEnd - inputPos >= 40:
      if readNextFloatFast(value):
        return true
  var isNeg = false
  var ch = '\0'
  if not peekChar(ch):
    return false
  if ch == '-':
    isNeg = true
    inc inputPos
  elif ch == '+':
    inc inputPos
  var sawZero = false
  while peekChar(ch) and ch == '0':
    sawZero = true
    inc inputPos
  var prefix = ""
  if isNeg:
    prefix.add('-')
  var sawAfterZero = false
  while peekChar(ch) and ord(ch) > 32:
    sawAfterZero = true
    prefix.add(ch)
    inc inputPos
  if not sawAfterZero:
    if sawZero:
      value = 0.0
      return true
    return false
  if prefix.len == 1 and prefix[0] == '.' and sawZero:
    value = 0.0
    return true
  if prefix.len == 2 and prefix[0] == '-' and prefix[1] == '.' and sawZero:
    value = 0.0
    return true
  if sawZero and (prefix[0] == '.' or (isNeg and prefix.len > 1 and prefix[1] == '.')):
    var rebuilt = (if isNeg: "-0" else: "0")
    if isNeg:
      for idx in 1 ..< prefix.len:
        rebuilt.add(prefix[idx])
    else:
      rebuilt.add(prefix)
    prefix = rebuilt
  elif sawZero and (prefix[0] == 'e' or prefix[0] == 'E' or (isNeg and prefix.len > 1 and (prefix[1] == 'e' or prefix[1] == 'E'))):
    value = 0.0
    return true
  var endPtr: cstring = nil
  let startPtr = cast[cstring](unsafeAddr prefix[0])
  value = cStrtod(startPtr, addr endPtr)
  return cast[int](endPtr) != cast[int](startPtr)

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLen)
    outputLen = 0

proc appendImpossible() =
  const msg = "IMPOSSIBLE\n"
  if outputLen >= OutputFlushLimit:
    flushOutput()
  for idx in 0 ..< msg.len:
    outputBuffer[outputLen] = msg[idx]
    inc outputLen

proc appendAnswer(hours: float64) =
  if outputLen >= OutputFlushLimit:
    flushOutput()
  let safeHours = (if hours < 0.0: 0.0 else: hours)
  let maxLen = OutputBufferSize - outputLen
  let written = when declared(csize_t):
    cSnprintf(
      cast[cstring](addr outputBuffer[outputLen]),
      csize_t(maxLen),
      "%.10f\n",
      safeHours
    )
  else:
    cSnprintf(
      cast[cstring](addr outputBuffer[outputLen]),
      csize(maxLen),
      "%.10f\n",
      safeHours
    )
  if written > 0 and int(written) < maxLen:
    outputLen += int(written)

proc solveCase(flatRate, slopeFactor, maxSpeed, fuelLimit: float64; segCount: int) =
  let ratioSlopeToFlat = slopeFactor / flatRate
  let targetFuelMeters = (fuelLimit * 1000.0) / flatRate
  var slopeAtZero = 0.0
  var fuelAtZeroMeters = 0.0
  var fuelAtZeroComp = 0.0
  var fuelAtMaxMeters = 0.0
  var totalDistMeters = 0.0
  var fixedTimeMeters = 0.0
  var hasNonPosFreeSpeed = false
  var activeCount = 0
  for _ in 0 ..< segCount:
    var horizDist = 0.0
    var heightDiff = 0.0
    if not readNextFloat(horizDist):
      return
    if not readNextFloat(heightDiff):
      return
    let rawDist = cSqrt(horizDist * horizDist + heightDiff * heightDiff)
    totalDistMeters += rawDist
    if heightDiff >= 0.0:
      hasNonPosFreeSpeed = true
      slopeAtZero += rawDist
      if heightDiff > 0.0:
        let negFreeSpeed = (ratioSlopeToFlat * heightDiff) / horizDist
        let fuelTerm = rawDist * negFreeSpeed
        let adjusted = fuelTerm - fuelAtZeroComp
        let nextSum = fuelAtZeroMeters + adjusted
        fuelAtZeroComp = (nextSum - fuelAtZeroMeters) - adjusted
        fuelAtZeroMeters = nextSum
        fuelAtMaxMeters += rawDist * (maxSpeed + negFreeSpeed)
      else:
        fuelAtMaxMeters += rawDist * maxSpeed
    else:
      let freeSpeed = (ratioSlopeToFlat * (-heightDiff)) / horizDist
      if freeSpeed <= 0.0:
        hasNonPosFreeSpeed = true
        slopeAtZero += rawDist
        fuelAtMaxMeters += rawDist * maxSpeed
      elif freeSpeed >= maxSpeed:
        fixedTimeMeters += rawDist / maxSpeed
      else:
        fuelAtMaxMeters += rawDist * (maxSpeed - freeSpeed)
        segSlopeSpeed[activeCount] = freeSpeed
        segDistMeters[activeCount] = rawDist
        inc activeCount
  let minFuelLiters = (fuelAtZeroMeters * flatRate) / 1000.0
  let zeroTol = 1e-12 * (if fuelLimit > 1.0: fuelLimit else: 1.0)
  if hasNonPosFreeSpeed and (fuelLimit - minFuelLiters) <= zeroTol:
    appendImpossible()
    return
  if fuelAtMaxMeters <= targetFuelMeters:
    let maxHours = totalDistMeters / (maxSpeed * 1000.0)
    if not (maxHours <= 24.0 + 1e-6):
      appendImpossible()
    else:
      appendAnswer(maxHours)
    return
  var lowSpeed = 0.0
  var highSpeed = maxSpeed
  var curSlope = slopeAtZero
  var curFuelMeters = fuelAtZeroMeters
  var timeDistMeters = slopeAtZero
  var leftBound = 0
  var rightBound = activeCount
  var rngState = 2463534242'u32
  while leftBound < rightBound:
    rngState = rngState xor (rngState shl 13)
    rngState = rngState xor (rngState shr 17)
    rngState = rngState xor (rngState shl 5)
    let span = rightBound - leftBound
    let pivotIdx = leftBound + int(rngState mod uint32(span))
    let pivotSpeed = segSlopeSpeed[pivotIdx]
    var ltIdx = leftBound
    var scanIdx = leftBound
    var gtIdx = rightBound - 1
    while scanIdx <= gtIdx:
      let curVal = segSlopeSpeed[scanIdx]
      if curVal < pivotSpeed:
        swap(segSlopeSpeed[ltIdx], segSlopeSpeed[scanIdx])
        swap(segDistMeters[ltIdx], segDistMeters[scanIdx])
        inc ltIdx
        inc scanIdx
      elif curVal > pivotSpeed:
        swap(segSlopeSpeed[scanIdx], segSlopeSpeed[gtIdx])
        swap(segDistMeters[scanIdx], segDistMeters[gtIdx])
        dec gtIdx
      else:
        inc scanIdx
    var deltaFuel = 0.0
    var leftDistSum = 0.0
    for idx in leftBound ..< ltIdx:
      let distVal = segDistMeters[idx]
      leftDistSum += distVal
      deltaFuel += distVal * (pivotSpeed - segSlopeSpeed[idx])
    let fuelAtPivot = curFuelMeters + curSlope * (pivotSpeed - lowSpeed) + deltaFuel
    if fuelAtPivot <= targetFuelMeters:
      var eqDistSum = 0.0
      for idx in ltIdx .. gtIdx:
        eqDistSum += segDistMeters[idx]
      curFuelMeters = fuelAtPivot
      curSlope += leftDistSum + eqDistSum
      timeDistMeters += leftDistSum + eqDistSum
      lowSpeed = pivotSpeed
      leftBound = gtIdx + 1
    else:
      for idx in ltIdx ..< rightBound:
        fixedTimeMeters += segDistMeters[idx] / segSlopeSpeed[idx]
      highSpeed = pivotSpeed
      rightBound = ltIdx
  var optSpeed = highSpeed
  if curSlope > 0.0:
    optSpeed = lowSpeed + (targetFuelMeters - curFuelMeters) / curSlope
    if optSpeed < lowSpeed:
      optSpeed = lowSpeed
    if optSpeed > highSpeed:
      optSpeed = highSpeed
  if optSpeed <= 0.0:
    appendImpossible()
    return
  let totalHours = (fixedTimeMeters + timeDistMeters / optSpeed) / 1000.0
  if not (totalHours <= 24.0 + 1e-6):
    appendImpossible()
    return
  appendAnswer(totalHours)

proc main() =
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for _ in 0 ..< caseCount:
    var flatRate = 0.0
    var slopeFactor = 0.0
    var maxSpeed = 0.0
    var fuelLimit = 0.0
    var segCount = 0
    if not readNextFloat(flatRate):
      break
    if not readNextFloat(slopeFactor):
      break
    if not readNextFloat(maxSpeed):
      break
    if not readNextFloat(fuelLimit):
      break
    if not readNextInt(segCount):
      break
    solveCase(flatRate, slopeFactor, maxSpeed, fuelLimit, segCount)
  flushOutput()

main()
{.pop.}
