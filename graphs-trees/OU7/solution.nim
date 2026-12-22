{.push checks: off.}
{.passC: "-O3".}

const
  maxTowers = 12
  nearRadius = 20'i64
  nearRadiusSq = 400'i64
  maxExactScale = 8
  maxExactWhole = 100_000_000_000_000_000'i64
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 96
  firstDigitCode = 48
  linePrefix = "The towers in case "
  lineMiddle = " can be covered in "
  lineSuffix = " frequencies.\n"
  pow10Table: array[9, int64] = [
    1'i64,
    10'i64,
    100'i64,
    1_000'i64,
    10_000'i64,
    100_000'i64,
    1_000_000'i64,
    10_000_000'i64,
    100_000_000'i64
  ]

type
  TowerCoord = object
    wholeX: int64
    fracX: int64
    scaleX: int
    wholeY: int64
    fracY: int64
    scaleY: int
    floatX: float64
    floatY: float64
    exactOk: bool

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  towers: array[maxTowers, TowerCoord]
  neighbors: array[maxTowers, array[maxTowers, int]]
  towerDegree: array[maxTowers, int]
  towerColor: array[maxTowers, int]
  neighborColorMask: array[maxTowers, int]
  bfsQueue: array[maxTowers, int]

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

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeAnswer(caseIdx, freqCount: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< linePrefix.len:
    outputBuf[outputPos] = linePrefix[idx]
    inc outputPos
  appendInt(caseIdx)
  for idx in 0 ..< lineMiddle.len:
    outputBuf[outputPos] = lineMiddle[idx]
    inc outputPos
  appendInt(freqCount)
  for idx in 0 ..< lineSuffix.len:
    outputBuf[outputPos] = lineSuffix[idx]
    inc outputPos

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  var hasCh = false
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      hasCh = true
      break
  var negative = false
  if ch == '-':
    negative = true
    hasCh = nextByte(ch)
  elif ch == '+':
    hasCh = nextByte(ch)
  var acc = 0
  while hasCh and ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    hasCh = nextByte(ch)
  if negative:
    acc = -acc
  parsed = acc
  return true

proc scaleFloatPow10(baseValue: float64; expValue: int): float64 =
  if expValue == 0:
    return baseValue
  var absExp = if expValue < 0: -expValue else: expValue
  if absExp > 308:
    return if expValue < 0: 0.0 else: baseValue * 1e308
  var factor = 1.0
  var chunk = 10.0
  while absExp > 0:
    if (absExp and 1) != 0:
      factor = factor * chunk
    absExp = absExp shr 1
    if absExp > 0:
      chunk = chunk * chunk
  if expValue < 0:
    return baseValue / factor
  return baseValue * factor

proc readNextCoord(wholeOut, fracOut: var int64; scaleOut: var int; floatOut: var float64; exactOut: var bool): bool =
  var ch = '\0'
  var hasCh = false
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      hasCh = true
      break
  var negative = false
  if ch == '-':
    negative = true
    hasCh = nextByte(ch)
  elif ch == '+':
    hasCh = nextByte(ch)
  var wholeVal = 0'i64
  var fracVal = 0'i64
  var fracScale = 0
  var pendingZeros = 0
  var floatVal = 0.0
  var exactOk = true
  while hasCh and ch >= '0' and ch <= '9':
    let digit = ord(ch) - firstDigitCode
    floatVal = floatVal * 10.0 + float64(digit)
    if exactOk and wholeVal <= maxExactWhole:
      wholeVal = wholeVal * 10'i64 + int64(digit)
    else:
      exactOk = false
    hasCh = nextByte(ch)
  if hasCh and ch == '.':
    hasCh = nextByte(ch)
    var fracWeight = 0.1
    while hasCh and ch >= '0' and ch <= '9':
      let digit = ord(ch) - firstDigitCode
      floatVal = floatVal + float64(digit) * fracWeight
      fracWeight = fracWeight * 0.1
      if digit != 0:
        if exactOk and fracScale + pendingZeros + 1 <= maxExactScale:
          fracVal = fracVal * pow10Table[pendingZeros + 1] + int64(digit)
          fracScale = fracScale + pendingZeros + 1
          pendingZeros = 0
        else:
          exactOk = false
      else:
        inc pendingZeros
      hasCh = nextByte(ch)
  if hasCh and (ch == 'e' or ch == 'E'):
    exactOk = false
    hasCh = nextByte(ch)
    var expNegative = false
    if hasCh and ch == '-':
      expNegative = true
      hasCh = nextByte(ch)
    elif hasCh and ch == '+':
      hasCh = nextByte(ch)
    var expVal = 0
    while hasCh and ch >= '0' and ch <= '9':
      if expVal < 10000:
        expVal = expVal * 10 + (ord(ch) - firstDigitCode)
      hasCh = nextByte(ch)
    if expNegative:
      expVal = -expVal
    floatVal = scaleFloatPow10(floatVal, expVal)
  if negative:
    floatVal = -floatVal
    if exactOk:
      if fracScale == 0:
        wholeVal = -wholeVal
      else:
        wholeVal = -wholeVal - 1'i64
        fracVal = pow10Table[fracScale] - fracVal
  wholeOut = wholeVal
  fracOut = fracVal
  scaleOut = fracScale
  floatOut = floatVal
  exactOut = exactOk
  return true

proc diffWithinLimit(firstVal, secondVal: int64; diffOut: var int64): bool =
  if firstVal >= secondVal:
    let gap = cast[uint64](firstVal) - cast[uint64](secondVal)
    if gap > 21'u64:
      return false
    diffOut = int64(gap)
  else:
    let gap = cast[uint64](secondVal) - cast[uint64](firstVal)
    if gap > 21'u64:
      return false
    diffOut = -int64(gap)
  return true

proc isNear(firstTower, secondTower: TowerCoord): bool =
  if firstTower.exactOk and secondTower.exactOk:
    var wholeDiffX = 0'i64
    var wholeDiffY = 0'i64
    if not diffWithinLimit(firstTower.wholeX, secondTower.wholeX, wholeDiffX):
      return false
    if not diffWithinLimit(firstTower.wholeY, secondTower.wholeY, wholeDiffY):
      return false
    let scaleX = if firstTower.scaleX > secondTower.scaleX: firstTower.scaleX else: secondTower.scaleX
    let scaleY = if firstTower.scaleY > secondTower.scaleY: firstTower.scaleY else: secondTower.scaleY
    let commonScale = if scaleX > scaleY: scaleX else: scaleY
    let scaleFactor = pow10Table[commonScale]
    let firstFracX = firstTower.fracX * pow10Table[commonScale - firstTower.scaleX]
    let secondFracX = secondTower.fracX * pow10Table[commonScale - secondTower.scaleX]
    let firstFracY = firstTower.fracY * pow10Table[commonScale - firstTower.scaleY]
    let secondFracY = secondTower.fracY * pow10Table[commonScale - secondTower.scaleY]
    let diffX = wholeDiffX * scaleFactor + (firstFracX - secondFracX)
    let diffY = wholeDiffY * scaleFactor + (firstFracY - secondFracY)
    let maxCoordDiff = nearRadius * scaleFactor
    if diffX > maxCoordDiff or diffX < -maxCoordDiff:
      return false
    if diffY > maxCoordDiff or diffY < -maxCoordDiff:
      return false
    let distSq = diffX * diffX + diffY * diffY
    let limitSq = nearRadiusSq * scaleFactor * scaleFactor
    return distSq <= limitSq
  let diffX = firstTower.floatX - secondTower.floatX
  let diffY = firstTower.floatY - secondTower.floatY
  return diffX * diffX + diffY * diffY <= float64(nearRadiusSq)

proc countBits(mask: int): int =
  var rem = mask
  var total = 0
  while rem != 0:
    rem = rem and (rem - 1)
    inc total
  return total

proc isTwoColorable(towerCount: int): bool =
  for towerIdx in 0 ..< towerCount:
    towerColor[towerIdx] = -1
  for startIdx in 0 ..< towerCount:
    if towerColor[startIdx] >= 0:
      continue
    var headIdx = 0
    var tailIdx = 0
    towerColor[startIdx] = 0
    bfsQueue[tailIdx] = startIdx
    inc tailIdx
    while headIdx < tailIdx:
      let curIdx = bfsQueue[headIdx]
      inc headIdx
      let nextColor = towerColor[curIdx] xor 1
      for adjIdx in 0 ..< towerDegree[curIdx]:
        let otherIdx = neighbors[curIdx][adjIdx]
        if towerColor[otherIdx] < 0:
          towerColor[otherIdx] = nextColor
          bfsQueue[tailIdx] = otherIdx
          inc tailIdx
        elif towerColor[otherIdx] != nextColor:
          return false
  return true

proc canColorWithLimit(towerCount, colorLimit, coloredCount, usedColors: int): bool =
  if coloredCount == towerCount:
    return true
  let fullColorMask = (1 shl colorLimit) - 1
  var chosenIdx = -1
  var chosenAvailMask = 0
  var minOptionCount = colorLimit + 1
  var chosenDegree = -1
  for towerIdx in 0 ..< towerCount:
    if towerColor[towerIdx] >= 0:
      continue
    let availMask = fullColorMask and (not neighborColorMask[towerIdx])
    let optionCount = countBits(availMask)
    if optionCount == 0:
      return false
    if optionCount < minOptionCount or
       (optionCount == minOptionCount and towerDegree[towerIdx] > chosenDegree):
      minOptionCount = optionCount
      chosenDegree = towerDegree[towerIdx]
      chosenIdx = towerIdx
      chosenAvailMask = availMask
      if optionCount == 1:
        break
  let maxTryColor = if usedColors < colorLimit: usedColors else: colorLimit - 1
  let deg = towerDegree[chosenIdx]
  var savedMasks: array[maxTowers, int]
  for colorVal in 0 .. maxTryColor:
    let colorBit = 1 shl colorVal
    if (chosenAvailMask and colorBit) == 0:
      continue
    towerColor[chosenIdx] = colorVal
    for adjIdx in 0 ..< deg:
      let otherIdx = neighbors[chosenIdx][adjIdx]
      savedMasks[adjIdx] = neighborColorMask[otherIdx]
      neighborColorMask[otherIdx] = neighborColorMask[otherIdx] or colorBit
    let nextUsed = if colorVal == usedColors: usedColors + 1 else: usedColors
    if canColorWithLimit(towerCount, colorLimit, coloredCount + 1, nextUsed):
      return true
    for adjIdx in 0 ..< deg:
      let otherIdx = neighbors[chosenIdx][adjIdx]
      neighborColorMask[otherIdx] = savedMasks[adjIdx]
    towerColor[chosenIdx] = -1
  return false

proc solveCase(towerCount: int): int =
  for towerIdx in 0 ..< towerCount:
    towerDegree[towerIdx] = 0
  var edgeCount = 0
  for firstIdx in 0 ..< towerCount:
    for secondIdx in firstIdx + 1 ..< towerCount:
      if isNear(towers[firstIdx], towers[secondIdx]):
        neighbors[firstIdx][towerDegree[firstIdx]] = secondIdx
        inc towerDegree[firstIdx]
        neighbors[secondIdx][towerDegree[secondIdx]] = firstIdx
        inc towerDegree[secondIdx]
        inc edgeCount
  if edgeCount == 0:
    return 1
  if isTwoColorable(towerCount):
    return 2
  for colorLimit in 3 ..< towerCount:
    for towerIdx in 0 ..< towerCount:
      towerColor[towerIdx] = -1
      neighborColorMask[towerIdx] = 0
    if canColorWithLimit(towerCount, colorLimit, 0, 0):
      return colorLimit
  return towerCount

var caseIdx = 0
while true:
  var towerCount = 0
  if not readNextInt(towerCount):
    break
  if towerCount == 0:
    break
  for towerIdx in 0 ..< towerCount:
    var coord: TowerCoord
    var exactX = false
    var exactY = false
    discard readNextCoord(coord.wholeX, coord.fracX, coord.scaleX, coord.floatX, exactX)
    discard readNextCoord(coord.wholeY, coord.fracY, coord.scaleY, coord.floatY, exactY)
    coord.exactOk = exactX and exactY
    towers[towerIdx] = coord
  inc caseIdx
  let freqCount = solveCase(towerCount)
  writeAnswer(caseIdx, freqCount)

flushOutput()
