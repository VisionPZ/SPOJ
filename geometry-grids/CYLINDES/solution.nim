{.push checks: off.}
{.passC: "-O3".}

import math

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  DegToRad = PI / 180.0
  HalfPi = PI * 0.5
  BranchGridSteps = 96
  BisectSteps = 60
  MaxValidSin = 1.0 - 1e-15

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc appendFixedTwo(value: float64) =
  let scaled = value * 100.0
  var rounded = int64(floor(scaled + 0.5))
  if scaled + 0.5 == float64(rounded) and (rounded and 1'i64) == 1'i64:
    dec rounded
  let wholePart = rounded div 100'i64
  let fracPart = rounded - wholePart * 100'i64
  var digits: array[32, char]
  var digitCount = 0
  var remaining = wholePart
  if remaining == 0'i64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'i64:
      let nextRemaining = remaining div 10'i64
      digits[digitCount] = char(ord('0') + int(remaining - nextRemaining * 10'i64))
      inc digitCount
      remaining = nextRemaining
  for idx in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[idx])
  outputBuffer.add('.')
  let tensDigit = fracPart div 10'i64
  let onesDigit = fracPart - tensDigit * 10'i64
  outputBuffer.add(char(ord('0') + int(tensDigit)))
  outputBuffer.add(char(ord('0') + int(onesDigit)))
  outputBuffer.add('\n')
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc diskDistance(radiusOne, radiusTwo, deltaAngle: float64): float64 {.inline.} =
  let halfSin = sin(deltaAngle * 0.5)
  let radialDiff = radiusOne - radiusTwo
  sqrt(radialDiff * radialDiff + 4.0 * radiusOne * radiusTwo * halfSin * halfSin)

proc clampUnit(ratio: float64): float64 {.inline.} =
  if ratio <= 0.0:
    return 0.0
  if ratio >= 1.0:
    return 1.0
  return ratio

proc branchChordLength(cylRadius, pointRadius: float64; branchSign: int; clairautSin: float64): float64 {.inline.} =
  let perpDist = cylRadius * clairautSin
  let rimLeg = sqrt(max(0.0, (cylRadius - perpDist) * (cylRadius + perpDist)))
  let pointLeg = sqrt(max(0.0, (pointRadius - perpDist) * (pointRadius + perpDist)))
  if branchSign < 0:
    let legSum = rimLeg + pointLeg
    if legSum <= 0.0:
      return 0.0
    return ((cylRadius - pointRadius) * (cylRadius + pointRadius)) / legSum
  return rimLeg + pointLeg

proc branchAngle(invPointRadius: float64; branchSign: int; clairautSin: float64): float64 {.inline.} =
  let pointArc = arcsin(clampUnit(clairautSin * invPointRadius))
  let rimArc = arcsin(clampUnit(clairautSin))
  if branchSign < 0:
    return pointArc - rimArc
  return PI - pointArc - rimArc

proc sideCosine(clairautSin: float64): float64 {.inline.} =
  sqrt(max(1e-30, (1.0 - clairautSin) * (1.0 + clairautSin)))

proc mapAngleToSin(param, upperSin: float64): float64 {.inline.} =
  let mapped = upperSin * sin(param * HalfPi)
  if mapped > MaxValidSin:
    return MaxValidSin
  return mapped

proc mapSideToSin(param, cylRadius, sideHeight, maxSideAngle: float64): float64 {.inline.} =
  let arcLen = cylRadius * param * maxSideAngle
  let mapped = arcLen / hypot(sideHeight, arcLen)
  if mapped > MaxValidSin:
    return MaxValidSin
  return mapped

proc diskToSideResidual(invPointRadius, heightRatio, targetAngle: float64;
                        branchSign: int; clairautSin: float64): float64 {.inline.} =
  let diskAng = branchAngle(invPointRadius, branchSign, clairautSin)
  let sideAng = heightRatio * clairautSin / sideCosine(clairautSin)
  diskAng + sideAng - targetAngle

proc diskToSideLength(cylRadius, pointRadius, sideHeight: float64;
                      branchSign: int; clairautSin: float64): float64 {.inline.} =
  branchChordLength(cylRadius, pointRadius, branchSign, clairautSin) +
    sideHeight / sideCosine(clairautSin)

proc diskToSideDistance(cylRadius, pointRadius, sideHeight, targetAngle: float64): float64 =
  if targetAngle <= 0.0:
    return (cylRadius - pointRadius) + sideHeight
  if sideHeight <= 0.0:
    return diskDistance(pointRadius, cylRadius, targetAngle)
  if pointRadius <= 0.0:
    return cylRadius + sideHeight
  var bestLen = min((cylRadius - pointRadius) + hypot(sideHeight, cylRadius * targetAngle),
                    diskDistance(pointRadius, cylRadius, targetAngle) + sideHeight)
  let sideUpperSin = (cylRadius * targetAngle) / hypot(sideHeight, cylRadius * targetAngle)
  var upperSin = min(pointRadius / cylRadius, sideUpperSin)
  if upperSin > MaxValidSin:
    upperSin = MaxValidSin
  if upperSin <= 0.0:
    return bestLen
  let invPointRadius = cylRadius / pointRadius
  let heightRatio = sideHeight / cylRadius

  let monoLow = diskToSideResidual(invPointRadius, heightRatio, targetAngle, -1, 0.0)
  let monoHigh = diskToSideResidual(invPointRadius, heightRatio, targetAngle, -1, upperSin)
  if monoLow <= 0.0 and monoHigh >= 0.0:
    var lowSin = 0.0
    var highSin = upperSin
    for _ in 0..<BisectSteps:
      let midSin = 0.5 * (lowSin + highSin)
      if diskToSideResidual(invPointRadius, heightRatio, targetAngle, -1, midSin) <= 0.0:
        lowSin = midSin
      else:
        highSin = midSin
    let rootLen = diskToSideLength(cylRadius, pointRadius, sideHeight, -1, 0.5 * (lowSin + highSin))
    if rootLen < bestLen:
      bestLen = rootLen

  let maxSideAngle = heightRatio * upperSin / sideCosine(upperSin)
  for mode in 0..1:
    var prevParam = 0.0
    var prevSin = if mode == 0: mapAngleToSin(0.0, upperSin)
                  else: mapSideToSin(0.0, cylRadius, sideHeight, maxSideAngle)
    var prevRes = diskToSideResidual(invPointRadius, heightRatio, targetAngle, 1, prevSin)
    for stepIdx in 1..BranchGridSteps:
      let curParam = float64(stepIdx) / float64(BranchGridSteps)
      let curSin = if mode == 0: mapAngleToSin(curParam, upperSin)
                   else: mapSideToSin(curParam, cylRadius, sideHeight, maxSideAngle)
      let curRes = diskToSideResidual(invPointRadius, heightRatio, targetAngle, 1, curSin)
      if prevRes == 0.0:
        let rootLen = diskToSideLength(cylRadius, pointRadius, sideHeight, 1, prevSin)
        if rootLen < bestLen:
          bestLen = rootLen
      elif (prevRes < 0.0 and curRes >= 0.0) or (prevRes > 0.0 and curRes <= 0.0):
        var lowParam = prevParam
        var highParam = curParam
        var lowRes = prevRes
        for _ in 0..<BisectSteps:
          let midParam = 0.5 * (lowParam + highParam)
          let midSin = if mode == 0: mapAngleToSin(midParam, upperSin)
                       else: mapSideToSin(midParam, cylRadius, sideHeight, maxSideAngle)
          let midRes = diskToSideResidual(invPointRadius, heightRatio, targetAngle, 1, midSin)
          if (lowRes <= 0.0 and midRes >= 0.0) or (lowRes >= 0.0 and midRes <= 0.0):
            highParam = midParam
          else:
            lowParam = midParam
            lowRes = midRes
        let finalParam = 0.5 * (lowParam + highParam)
        let finalSin = if mode == 0: mapAngleToSin(finalParam, upperSin)
                       else: mapSideToSin(finalParam, cylRadius, sideHeight, maxSideAngle)
        let rootLen = diskToSideLength(cylRadius, pointRadius, sideHeight, 1, finalSin)
        if rootLen < bestLen:
          bestLen = rootLen
      prevParam = curParam
      prevSin = curSin
      prevRes = curRes
  return bestLen

proc twoDiskZeroSideDistance(cylRadius, radiusOne, radiusTwo, targetAngle: float64): float64 =
  if targetAngle <= 0.0:
    return (cylRadius - radiusOne) + (cylRadius - radiusTwo)
  var bestLen = min((cylRadius - radiusOne) + diskDistance(radiusTwo, cylRadius, targetAngle),
                    (cylRadius - radiusTwo) + diskDistance(radiusOne, cylRadius, targetAngle))
  if radiusOne <= 0.0 or radiusTwo <= 0.0:
    return (cylRadius - radiusOne) + (cylRadius - radiusTwo)
  var upperSin = min(radiusOne, radiusTwo) / cylRadius
  if upperSin > 1.0:
    upperSin = 1.0
  let invRadiusOne = cylRadius / radiusOne
  let invRadiusTwo = cylRadius / radiusTwo
  for signOne in [-1, 1]:
    for signTwo in [-1, 1]:
      var prevParam = 0.0
      var prevSin = 0.0
      var prevRes = branchAngle(invRadiusOne, signOne, 0.0) +
                    branchAngle(invRadiusTwo, signTwo, 0.0) - targetAngle
      for stepIdx in 1..BranchGridSteps:
        let curParam = float64(stepIdx) / float64(BranchGridSteps)
        let curSin = upperSin * sin(curParam * HalfPi)
        let curRes = branchAngle(invRadiusOne, signOne, curSin) +
                      branchAngle(invRadiusTwo, signTwo, curSin) - targetAngle
        if prevRes == 0.0:
          let rootLen = branchChordLength(cylRadius, radiusOne, signOne, prevSin) +
                        branchChordLength(cylRadius, radiusTwo, signTwo, prevSin)
          if rootLen < bestLen:
            bestLen = rootLen
        elif (prevRes < 0.0 and curRes >= 0.0) or (prevRes > 0.0 and curRes <= 0.0):
          var lowParam = prevParam
          var highParam = curParam
          var lowRes = prevRes
          for _ in 0..<BisectSteps:
            let midParam = 0.5 * (lowParam + highParam)
            let midSin = upperSin * sin(midParam * HalfPi)
            let midRes = branchAngle(invRadiusOne, signOne, midSin) +
                         branchAngle(invRadiusTwo, signTwo, midSin) - targetAngle
            if (lowRes <= 0.0 and midRes >= 0.0) or (lowRes >= 0.0 and midRes <= 0.0):
              highParam = midParam
            else:
              lowParam = midParam
              lowRes = midRes
          let finalSin = upperSin * sin(0.5 * (lowParam + highParam) * HalfPi)
          let rootLen = branchChordLength(cylRadius, radiusOne, signOne, finalSin) +
                        branchChordLength(cylRadius, radiusTwo, signTwo, finalSin)
          if rootLen < bestLen:
            bestLen = rootLen
        prevParam = curParam
        prevSin = curSin
        prevRes = curRes
  return bestLen

proc topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle: float64;
                         signOne, signTwo: int; clairautSin: float64): float64 {.inline.} =
  let angOne = branchAngle(invRadiusOne, signOne, clairautSin)
  let angTwo = branchAngle(invRadiusTwo, signTwo, clairautSin)
  let sideAng = heightRatio * clairautSin / sideCosine(clairautSin)
  angOne + angTwo + sideAng - targetAngle

proc topToBottomLength(cylRadius, cylHeight, radiusOne, radiusTwo: float64;
                       signOne, signTwo: int; clairautSin: float64): float64 {.inline.} =
  branchChordLength(cylRadius, radiusOne, signOne, clairautSin) +
    branchChordLength(cylRadius, radiusTwo, signTwo, clairautSin) +
    cylHeight / sideCosine(clairautSin)

proc topToBottomDistance(cylRadius, cylHeight, radiusOne, radiusTwo, targetAngle: float64): float64 =
  if targetAngle <= 0.0:
    return (cylRadius - radiusOne) + cylHeight + (cylRadius - radiusTwo)
  if cylHeight <= 0.0:
    return diskDistance(radiusOne, radiusTwo, targetAngle)
  if radiusOne <= 0.0 or radiusTwo <= 0.0:
    return (cylRadius - radiusOne) + cylHeight + (cylRadius - radiusTwo)
  var bestLen = (cylRadius - radiusOne) + diskToSideDistance(cylRadius, radiusTwo, cylHeight, targetAngle)
  let altSide = (cylRadius - radiusTwo) + diskToSideDistance(cylRadius, radiusOne, cylHeight, targetAngle)
  if altSide < bestLen:
    bestLen = altSide
  let zeroSide = cylHeight + twoDiskZeroSideDistance(cylRadius, radiusOne, radiusTwo, targetAngle)
  if zeroSide < bestLen:
    bestLen = zeroSide
  let sideUpperSin = (cylRadius * targetAngle) / hypot(cylHeight, cylRadius * targetAngle)
  var upperSin = min(min(radiusOne, radiusTwo) / cylRadius, sideUpperSin)
  if upperSin > MaxValidSin:
    upperSin = MaxValidSin
  if upperSin <= 0.0:
    return bestLen
  let invRadiusOne = cylRadius / radiusOne
  let invRadiusTwo = cylRadius / radiusTwo
  let heightRatio = cylHeight / cylRadius

  let monoLow = topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle, -1, -1, 0.0)
  let monoHigh = topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle, -1, -1, upperSin)
  if monoLow <= 0.0 and monoHigh >= 0.0:
    var lowSin = 0.0
    var highSin = upperSin
    for _ in 0..<BisectSteps:
      let midSin = 0.5 * (lowSin + highSin)
      if topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle, -1, -1, midSin) <= 0.0:
        lowSin = midSin
      else:
        highSin = midSin
    let rootLen = topToBottomLength(cylRadius, cylHeight, radiusOne, radiusTwo, -1, -1, 0.5 * (lowSin + highSin))
    if rootLen < bestLen:
      bestLen = rootLen

  let maxSideAngle = heightRatio * upperSin / sideCosine(upperSin)
  let pairCount = 3
  const signOnes = [-1, 1, 1]
  const signTwos = [1, -1, 1]
  for pairIdx in 0..<pairCount:
    let signOne = signOnes[pairIdx]
    let signTwo = signTwos[pairIdx]
    for mode in 0..1:
      var prevParam = 0.0
      var prevSin = if mode == 0: mapAngleToSin(0.0, upperSin)
                    else: mapSideToSin(0.0, cylRadius, cylHeight, maxSideAngle)
      var prevRes = topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle,
                                        signOne, signTwo, prevSin)
      for stepIdx in 1..BranchGridSteps:
        let curParam = float64(stepIdx) / float64(BranchGridSteps)
        let curSin = if mode == 0: mapAngleToSin(curParam, upperSin)
                     else: mapSideToSin(curParam, cylRadius, cylHeight, maxSideAngle)
        let curRes = topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle,
                                         signOne, signTwo, curSin)
        if prevRes == 0.0:
          let rootLen = topToBottomLength(cylRadius, cylHeight, radiusOne, radiusTwo,
                                          signOne, signTwo, prevSin)
          if rootLen < bestLen:
            bestLen = rootLen
        elif (prevRes < 0.0 and curRes >= 0.0) or (prevRes > 0.0 and curRes <= 0.0):
          var lowParam = prevParam
          var highParam = curParam
          var lowRes = prevRes
          for _ in 0..<BisectSteps:
            let midParam = 0.5 * (lowParam + highParam)
            let midSin = if mode == 0: mapAngleToSin(midParam, upperSin)
                         else: mapSideToSin(midParam, cylRadius, cylHeight, maxSideAngle)
            let midRes = topToBottomResidual(invRadiusOne, invRadiusTwo, heightRatio, targetAngle,
                                             signOne, signTwo, midSin)
            if (lowRes <= 0.0 and midRes >= 0.0) or (lowRes >= 0.0 and midRes <= 0.0):
              highParam = midParam
            else:
              lowParam = midParam
              lowRes = midRes
          let finalParam = 0.5 * (lowParam + highParam)
          let finalSin = if mode == 0: mapAngleToSin(finalParam, upperSin)
                         else: mapSideToSin(finalParam, cylRadius, cylHeight, maxSideAngle)
          let rootLen = topToBottomLength(cylRadius, cylHeight, radiusOne, radiusTwo,
                                          signOne, signTwo, finalSin)
          if rootLen < bestLen:
            bestLen = rootLen
        prevParam = curParam
        prevSin = curSin
        prevRes = curRes
  return bestLen

proc solveCase(cylRadiusInt, cylHeightInt, hOne, aOne, rOne, hTwo, aTwo, rTwo: int): float64 =
  if cylRadiusInt == 0:
    return float64(abs(hOne - hTwo))
  var degDiff = abs(aOne - aTwo)
  if degDiff > 180:
    degDiff = 360 - degDiff
  let targetAngle = float64(degDiff) * DegToRad
  let cylRadius = float64(cylRadiusInt)
  let cylHeight = float64(cylHeightInt)
  let radiusOne = float64(rOne)
  let radiusTwo = float64(rTwo)
  if cylHeightInt == 0:
    return diskDistance(radiusOne, radiusTwo, targetAngle)
  let onBotOne = hOne == 0
  let onTopOne = hOne == cylHeightInt
  let onSideOne = rOne == cylRadiusInt
  let onBotTwo = hTwo == 0
  let onTopTwo = hTwo == cylHeightInt
  let onSideTwo = rTwo == cylRadiusInt
  var bestLen = Inf
  if (onBotOne and onBotTwo) or (onTopOne and onTopTwo):
    let cand = diskDistance(radiusOne, radiusTwo, targetAngle)
    if cand < bestLen:
      bestLen = cand
  if onTopOne and onSideTwo:
    let cand = diskToSideDistance(cylRadius, radiusOne, float64(cylHeightInt - hTwo), targetAngle)
    if cand < bestLen:
      bestLen = cand
  if onBotOne and onSideTwo:
    let cand = diskToSideDistance(cylRadius, radiusOne, float64(hTwo), targetAngle)
    if cand < bestLen:
      bestLen = cand
  if onSideOne and onTopTwo:
    let cand = diskToSideDistance(cylRadius, radiusTwo, float64(cylHeightInt - hOne), targetAngle)
    if cand < bestLen:
      bestLen = cand
  if onSideOne and onBotTwo:
    let cand = diskToSideDistance(cylRadius, radiusTwo, float64(hOne), targetAngle)
    if cand < bestLen:
      bestLen = cand
  if onSideOne and onSideTwo:
    let directSide = hypot(float64(hOne - hTwo), cylRadius * targetAngle)
    if directSide < bestLen:
      bestLen = directSide
    let minCapHeight = float64(min(hOne + hTwo, 2 * cylHeightInt - hOne - hTwo))
    let viaDisk = diskToSideDistance(cylRadius, cylRadius, minCapHeight, targetAngle)
    if viaDisk < bestLen:
      bestLen = viaDisk
  if (onTopOne and onBotTwo) or (onBotOne and onTopTwo):
    let cand = topToBottomDistance(cylRadius, cylHeight, radiusOne, radiusTwo, targetAngle)
    if cand < bestLen:
      bestLen = cand
  return bestLen

proc main() =
  inputData = readAllStdin()
  var caseCount = 0
  if not readNextInt(caseCount):
    return
  for _ in 0..<caseCount:
    var cylRadius, cylHeight, hOne, aOne, rOne, hTwo, aTwo, rTwo = 0
    if not readNextInt(cylRadius):
      break
    if not readNextInt(cylHeight):
      break
    if not readNextInt(hOne):
      break
    if not readNextInt(aOne):
      break
    if not readNextInt(rOne):
      break
    if not readNextInt(hTwo):
      break
    if not readNextInt(aTwo):
      break
    if not readNextInt(rTwo):
      break
    appendFixedTwo(solveCase(cylRadius, cylHeight, hOne, aOne, rOne, hTwo, aTwo, rTwo))
  flushOutput()

main()
{.pop.}
