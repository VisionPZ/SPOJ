{.push checks: off.}
{.passC: "-O3".}

import math

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  maxTanks = 100
  maxRootsPerPair = 200
  maxCollisions = 5000
  twoTo64Float = 18446744073709551616.0

type
  UInt128 = object
    highPart: uint64
    lowPart: uint64

  RootEntry = object
    timeVal: int64
    weight: int

  CollisionEvent = object
    timeVal: int64
    posX: int64
    posY: int64

  DirEntry = object
    dirX: int64
    dirY: int64
    weight: int

var
  tankX: array[maxTanks, int64]
  tankY: array[maxTanks, int64]
  tankVx: array[maxTanks, int64]
  tankVy: array[maxTanks, int64]
  tankWeight: array[maxTanks, int]
  rootList: array[maxRootsPerPair, RootEntry]
  collisionList: array[maxCollisions, CollisionEvent]
  dirList: array[maxTanks, DirEntry]

proc absToUint64(value: int64): uint64 {.inline.} =
  if value < 0:
    return uint64(-(value + 1)) + 1'u64
  return uint64(value)

proc mulUint64(leftVal, rightVal: uint64): UInt128 {.inline.} =
  const lowMask = 0xFFFFFFFF'u64
  let leftLow = leftVal and lowMask
  let leftHigh = leftVal shr 32
  let rightLow = rightVal and lowMask
  let rightHigh = rightVal shr 32
  let partLL = leftLow * rightLow
  let partLH = leftLow * rightHigh
  let partHL = leftHigh * rightLow
  let partHH = leftHigh * rightHigh
  let midSum = (partLL shr 32) + (partLH and lowMask) + (partHL and lowMask)
  result.lowPart = (midSum shl 32) or (partLL and lowMask)
  result.highPart = partHH + (partLH shr 32) + (partHL shr 32) + (midSum shr 32)

proc addUint128(leftVal, rightVal: UInt128): UInt128 {.inline.} =
  let lowSum = leftVal.lowPart + rightVal.lowPart
  var carry = 0'u64
  if lowSum < leftVal.lowPart:
    carry = 1'u64
  result.lowPart = lowSum
  result.highPart = leftVal.highPart + rightVal.highPart + carry

proc subUint128(leftVal, rightVal: UInt128): UInt128 {.inline.} =
  let lowDiff = leftVal.lowPart - rightVal.lowPart
  var borrow = 0'u64
  if leftVal.lowPart < rightVal.lowPart:
    borrow = 1'u64
  result.lowPart = lowDiff
  result.highPart = leftVal.highPart - rightVal.highPart - borrow

proc greaterUint128(leftVal, rightVal: UInt128): bool {.inline.} =
  if leftVal.highPart != rightVal.highPart:
    return leftVal.highPart > rightVal.highPart
  return leftVal.lowPart > rightVal.lowPart

proc equalUint128(leftVal, rightVal: UInt128): bool {.inline.} =
  return leftVal.highPart == rightVal.highPart and leftVal.lowPart == rightVal.lowPart

proc isqrtUint128(discriminant: UInt128): uint64 {.inline.} =
  let approx = float64(discriminant.highPart) * twoTo64Float + float64(discriminant.lowPart)
  var root = uint64(sqrt(approx))
  while greaterUint128(mulUint64(root, root), discriminant):
    dec root
  while true:
    let nextRoot = root + 1'u64
    if greaterUint128(mulUint64(nextRoot, nextRoot), discriminant):
      break
    root = nextRoot
  return root

proc gcdUint64(firstVal, secondVal: uint64): uint64 {.inline.} =
  var curA = firstVal
  var curB = secondVal
  while curB != 0'u64:
    let rem = curA mod curB
    curA = curB
    curB = rem
  return curA

proc collisionLess(leftEvt, rightEvt: CollisionEvent): bool {.inline.} =
  if leftEvt.timeVal != rightEvt.timeVal:
    return leftEvt.timeVal < rightEvt.timeVal
  if leftEvt.posX != rightEvt.posX:
    return leftEvt.posX < rightEvt.posX
  return leftEvt.posY < rightEvt.posY

proc dirLess(leftDir, rightDir: DirEntry): bool {.inline.} =
  if leftDir.dirX != rightDir.dirX:
    return leftDir.dirX < rightDir.dirX
  return leftDir.dirY < rightDir.dirY

proc sortRoots(count: int) =
  var gap = 1
  while gap < count div 3:
    gap = gap * 3 + 1
  while gap >= 1:
    for idx in gap ..< count:
      let curEntry = rootList[idx]
      var hole = idx
      while hole >= gap and rootList[hole - gap].timeVal > curEntry.timeVal:
        rootList[hole] = rootList[hole - gap]
        hole = hole - gap
      rootList[hole] = curEntry
    gap = gap div 3

proc sortDirs(count: int) =
  var gap = 1
  while gap < count div 3:
    gap = gap * 3 + 1
  while gap >= 1:
    for idx in gap ..< count:
      let curEntry = dirList[idx]
      var hole = idx
      while hole >= gap and dirLess(curEntry, dirList[hole - gap]):
        dirList[hole] = dirList[hole - gap]
        hole = hole - gap
      dirList[hole] = curEntry
    gap = gap div 3

proc siftDownCollision(heapSize, rootIdx: int) =
  var parentIdx = rootIdx
  let savedEvt = collisionList[parentIdx]
  while true:
    var childIdx = parentIdx * 2 + 1
    if childIdx >= heapSize:
      break
    if childIdx + 1 < heapSize and collisionLess(collisionList[childIdx], collisionList[childIdx + 1]):
      inc childIdx
    if not collisionLess(savedEvt, collisionList[childIdx]):
      break
    collisionList[parentIdx] = collisionList[childIdx]
    parentIdx = childIdx
  collisionList[parentIdx] = savedEvt

proc sortCollisions(count: int) =
  var buildIdx = count div 2 - 1
  while buildIdx >= 0:
    siftDownCollision(count, buildIdx)
    dec buildIdx
  var endIdx = count - 1
  while endIdx > 0:
    let topEvt = collisionList[0]
    collisionList[0] = collisionList[endIdx]
    collisionList[endIdx] = topEvt
    siftDownCollision(endIdx, 0)
    dec endIdx

proc nextInt64(inputData: string; scanPos: var int; value: var int64): bool =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLen:
    return false
  var isNegative = false
  if inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  elif inputData[scanPos] == '+':
    inc scanPos
  var parsed: int64 = 0
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + int64(int(ch) - firstDigitValue)
    inc scanPos
  if isNegative:
    value = -parsed
  else:
    value = parsed
  return true

proc maxThroughEvent(uniqueCount: int; eventTime, eventX, eventY: int64): int =
  var sameWeight = 0
  var dirCount = 0
  for idx in 0 ..< uniqueCount:
    var relX = tankX[idx] + eventTime * tankVx[idx] - eventX
    var relY = tankY[idx] + eventTime * tankVy[idx] - eventY
    if relX == 0 and relY == 0:
      sameWeight += tankWeight[idx]
    else:
      let divisor = int64(gcdUint64(absToUint64(relX), absToUint64(relY)))
      relX = relX div divisor
      relY = relY div divisor
      if relX < 0 or (relX == 0 and relY < 0):
        relX = -relX
        relY = -relY
      dirList[dirCount] = DirEntry(dirX: relX, dirY: relY, weight: tankWeight[idx])
      inc dirCount
  var bestAtEvent = sameWeight
  if dirCount > 0:
    sortDirs(dirCount)
    var pos = 0
    while pos < dirCount:
      var runWeight = dirList[pos].weight
      var nextPos = pos + 1
      while nextPos < dirCount and
            dirList[nextPos].dirX == dirList[pos].dirX and
            dirList[nextPos].dirY == dirList[pos].dirY:
        runWeight += dirList[nextPos].weight
        inc nextPos
      if sameWeight + runWeight > bestAtEvent:
        bestAtEvent = sameWeight + runWeight
      pos = nextPos
  return bestAtEvent

proc solveCase(tankCount: int; inputData: string; scanPos: var int): int =
  var uniqueCount = 0
  for rawIdx in 0 ..< tankCount:
    var curX: int64 = 0
    var curY: int64 = 0
    var curVx: int64 = 0
    var curVy: int64 = 0
    discard nextInt64(inputData, scanPos, curX)
    discard nextInt64(inputData, scanPos, curY)
    discard nextInt64(inputData, scanPos, curVx)
    discard nextInt64(inputData, scanPos, curVy)
    var matchedIdx = -1
    for prevIdx in 0 ..< uniqueCount:
      if tankX[prevIdx] == curX and tankY[prevIdx] == curY and
         tankVx[prevIdx] == curVx and tankVy[prevIdx] == curVy:
        matchedIdx = prevIdx
        break
    if matchedIdx >= 0:
      inc tankWeight[matchedIdx]
    else:
      tankX[uniqueCount] = curX
      tankY[uniqueCount] = curY
      tankVx[uniqueCount] = curVx
      tankVy[uniqueCount] = curVy
      tankWeight[uniqueCount] = 1
      inc uniqueCount
  if uniqueCount <= 2:
    return tankCount
  var bestCount = 2
  var collisionCount = 0
  for firstIdx in 0 ..< uniqueCount:
    let baseWeight = tankWeight[firstIdx]
    if baseWeight > bestCount:
      bestCount = baseWeight
    let baseX = tankX[firstIdx]
    let baseY = tankY[firstIdx]
    let baseVx = tankVx[firstIdx]
    let baseVy = tankVy[firstIdx]
    for secondIdx in firstIdx + 1 ..< uniqueCount:
      let dxPair = tankX[secondIdx] - baseX
      let dyPair = tankY[secondIdx] - baseY
      let dvxPair = tankVx[secondIdx] - baseVx
      let dvyPair = tankVy[secondIdx] - baseVy
      var hasMeet = false
      var meetTime: int64 = 0
      if dvxPair != 0:
        if (-dxPair) mod dvxPair == 0:
          let candTime = (-dxPair) div dvxPair
          if candTime >= 0:
            if dvyPair != 0:
              if candTime * dvyPair + dyPair == 0:
                hasMeet = true
                meetTime = candTime
            elif dyPair == 0:
              hasMeet = true
              meetTime = candTime
      elif dvyPair != 0:
        if dxPair == 0 and (-dyPair) mod dvyPair == 0:
          let candTime = (-dyPair) div dvyPair
          if candTime >= 0:
            hasMeet = true
            meetTime = candTime
      if hasMeet:
        collisionList[collisionCount] = CollisionEvent(
          timeVal: meetTime,
          posX: baseX + meetTime * baseVx,
          posY: baseY + meetTime * baseVy
        )
        inc collisionCount
      var alwaysWeight = baseWeight + tankWeight[secondIdx]
      var rootCount = 0
      for thirdIdx in secondIdx + 1 ..< uniqueCount:
        let dxThird = tankX[thirdIdx] - baseX
        let dyThird = tankY[thirdIdx] - baseY
        let dvxThird = tankVx[thirdIdx] - baseVx
        let dvyThird = tankVy[thirdIdx] - baseVy
        let coeffA = dvxPair * dvyThird - dvyPair * dvxThird
        let coeffB = (dxPair * dvyThird - dyPair * dvxThird) +
                     (dvxPair * dyThird - dvyPair * dxThird)
        let coeffC = dxPair * dyThird - dyPair * dxThird
        let thirdWeight = tankWeight[thirdIdx]
        if coeffA == 0:
          if coeffB == 0:
            if coeffC == 0:
              alwaysWeight += thirdWeight
          else:
            if (-coeffC) mod coeffB == 0:
              let linTime = (-coeffC) div coeffB
              if linTime >= 0 and (not hasMeet or linTime != meetTime):
                rootList[rootCount] = RootEntry(timeVal: linTime, weight: thirdWeight)
                inc rootCount
        else:
          let absB = absToUint64(coeffB)
          let bSquared = mulUint64(absB, absB)
          let absFourA = absToUint64(coeffA * 4)
          let absC = absToUint64(coeffC)
          let fourAC = mulUint64(absFourA, absC)
          var hasReal = true
          var discriminant: UInt128
          if (coeffA > 0 and coeffC > 0) or (coeffA < 0 and coeffC < 0):
            if greaterUint128(fourAC, bSquared):
              hasReal = false
            else:
              discriminant = subUint128(bSquared, fourAC)
          else:
            discriminant = addUint128(bSquared, fourAC)
          if hasReal:
            let rootSq = isqrtUint128(discriminant)
            if equalUint128(mulUint64(rootSq, rootSq), discriminant):
              let denom = coeffA * 2
              let signedRoot = int64(rootSq)
              let numPlus = -coeffB + signedRoot
              if numPlus mod denom == 0:
                let quadTime = numPlus div denom
                if quadTime >= 0 and (not hasMeet or quadTime != meetTime):
                  rootList[rootCount] = RootEntry(timeVal: quadTime, weight: thirdWeight)
                  inc rootCount
              if signedRoot != 0:
                let numMinus = -coeffB - signedRoot
                if numMinus mod denom == 0:
                  let quadTime = numMinus div denom
                  if quadTime >= 0 and (not hasMeet or quadTime != meetTime):
                    rootList[rootCount] = RootEntry(timeVal: quadTime, weight: thirdWeight)
                    inc rootCount
      if alwaysWeight > bestCount:
        bestCount = alwaysWeight
      if rootCount > 0:
        sortRoots(rootCount)
        var pos = 0
        while pos < rootCount:
          var runWeight = rootList[pos].weight
          var nextPos = pos + 1
          while nextPos < rootCount and rootList[nextPos].timeVal == rootList[pos].timeVal:
            runWeight += rootList[nextPos].weight
            inc nextPos
          if alwaysWeight + runWeight > bestCount:
            bestCount = alwaysWeight + runWeight
          pos = nextPos
  if collisionCount > 0:
    sortCollisions(collisionCount)
    var pos = 0
    while pos < collisionCount:
      let curEvt = collisionList[pos]
      let eventScore = maxThroughEvent(uniqueCount, curEvt.timeVal, curEvt.posX, curEvt.posY)
      if eventScore > bestCount:
        bestCount = eventScore
      inc pos
      while pos < collisionCount and
            collisionList[pos].timeVal == curEvt.timeVal and
            collisionList[pos].posX == curEvt.posX and
            collisionList[pos].posY == curEvt.posY:
        inc pos
  return bestCount

proc main() =
  var inputData = newStringOfCap(1 shl 16)
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var tankCountValue: int64 = 0
  while nextInt64(inputData, scanPos, tankCountValue):
    if tankCountValue <= 0:
      break
    let answer = solveCase(int(tankCountValue), inputData, scanPos)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
