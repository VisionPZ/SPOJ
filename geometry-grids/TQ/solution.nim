{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const digitZeroCode = 48
const minusCharCode = 45
const plusCharCode = 43

type Point = object
  x: int64
  y: int64

type U128 = object
  hi: uint64
  lo: uint64

proc readAllStdin(): string =
  var line = ""
  while readLine(stdin, line):
    result.add line
    result.add '\n'

proc nextInt(inputData: string, scanPos: var int): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var negative = false
  if scanPos < dataLen:
    let firstCode = ord(inputData[scanPos])
    if firstCode == minusCharCode:
      negative = true
      inc scanPos
    elif firstCode == plusCharCode:
      inc scanPos
  var value: int64 = 0
  while scanPos < dataLen:
    let digitVal = ord(inputData[scanPos]) - digitZeroCode
    if digitVal < 0 or digitVal > 9:
      break
    value = value * 10 + int64(digitVal)
    inc scanPos
  if negative:
    return -value
  return value

proc mulU64(leftVal, rightVal: uint64): U128 =
  let leftLo = leftVal and 0xFFFFFFFF'u64
  let leftHi = leftVal shr 32
  let rightLo = rightVal and 0xFFFFFFFF'u64
  let rightHi = rightVal shr 32
  let part0 = leftLo * rightLo
  let part1 = leftLo * rightHi
  let part2 = leftHi * rightLo
  let part3 = leftHi * rightHi
  let mid = (part0 shr 32) + (part1 and 0xFFFFFFFF'u64) + (part2 and 0xFFFFFFFF'u64)
  result.lo = (part0 and 0xFFFFFFFF'u64) or (mid shl 32)
  result.hi = part3 + (part1 shr 32) + (part2 shr 32) + (mid shr 32)

proc addU128(leftVal, rightVal: U128): U128 =
  let lowSum = leftVal.lo + rightVal.lo
  let carry = if lowSum < leftVal.lo: 1'u64 else: 0'u64
  result.lo = lowSum
  result.hi = leftVal.hi + rightVal.hi + carry

proc lessU128(leftVal, rightVal: U128): bool =
  if leftVal.hi != rightVal.hi:
    return leftVal.hi < rightVal.hi
  return leftVal.lo < rightVal.lo

proc absInt64(val: int64): uint64 =
  if val < 0:
    return uint64(-val)
  return uint64(val)

proc sort3Int(values: var array[3, int64]) =
  if values[0] > values[1]:
    swap(values[0], values[1])
  if values[1] > values[2]:
    swap(values[1], values[2])
  if values[0] > values[1]:
    swap(values[0], values[1])

proc sort3U128(values: var array[3, U128]) =
  if lessU128(values[1], values[0]):
    swap(values[0], values[1])
  if lessU128(values[2], values[1]):
    swap(values[1], values[2])
  if lessU128(values[1], values[0]):
    swap(values[0], values[1])

proc crossVal(origin, firstPt, secondPt: Point): int64 =
  let firstDx = firstPt.x - origin.x
  let firstDy = firstPt.y - origin.y
  let secondDx = secondPt.x - origin.x
  let secondDy = secondPt.y - origin.y
  return firstDx * secondDy - firstDy * secondDx

proc dotVal(origin, firstPt, secondPt: Point): int64 =
  let firstDx = firstPt.x - origin.x
  let firstDy = firstPt.y - origin.y
  let secondDx = secondPt.x - origin.x
  let secondDy = secondPt.y - origin.y
  return firstDx * secondDx + firstDy * secondDy

proc distSq(firstPt, secondPt: Point): int64 =
  let diffX = firstPt.x - secondPt.x
  let diffY = firstPt.y - secondPt.y
  return diffX * diffX + diffY * diffY

proc triangleAreaTwice(tri: array[3, Point]): int64 =
  let twice = crossVal(tri[0], tri[1], tri[2])
  if twice < 0:
    return -twice
  return twice

proc triangleSidesSq(tri: array[3, Point]): array[3, int64] =
  result[0] = distSq(tri[0], tri[1])
  result[1] = distSq(tri[1], tri[2])
  result[2] = distSq(tri[2], tri[0])
  sort3Int(result)

proc samePair(firstSides, secondSides, targetA, targetB: array[3, int64]): bool =
  if firstSides == targetA and secondSides == targetB:
    return true
  if firstSides == targetB and secondSides == targetA:
    return true
  return false

proc sqrtSumEquals(firstSq, secondSq, targetSq: int64): bool =
  let firstU = uint64(firstSq)
  let secondU = uint64(secondSq)
  let targetU = uint64(targetSq)
  let partSum = firstU + secondU
  if targetU < partSum:
    return false
  let rem = targetU - partSum
  return rem * rem == 4'u64 * firstU * secondU

proc scaledDistSq(ptX, ptY: int64, corner: Point, denom: int64): U128 =
  let diffX = absInt64(ptX - corner.x * denom)
  let diffY = absInt64(ptY - corner.y * denom)
  return addU128(mulU64(diffX, diffX), mulU64(diffY, diffY))

proc scaledSidesFromCut(cutX, cutY, denom: int64, firstCorner, secondCorner: Point): array[3, U128] =
  let denomSq = uint64(denom) * uint64(denom)
  result[0] = mulU64(uint64(distSq(firstCorner, secondCorner)), denomSq)
  result[1] = scaledDistSq(cutX, cutY, firstCorner, denom)
  result[2] = scaledDistSq(cutX, cutY, secondCorner, denom)
  sort3U128(result)

proc scaleTriSides(sidesSq: array[3, int64], denomSq: uint64): array[3, U128] =
  result[0] = mulU64(uint64(sidesSq[0]), denomSq)
  result[1] = mulU64(uint64(sidesSq[1]), denomSq)
  result[2] = mulU64(uint64(sidesSq[2]), denomSq)

proc matchConcaveExtension(
  reflexPt, rayStart, segStart, segEnd: Point,
  firstSides, secondSides: array[3, int64]
): bool =
  let dirUx = reflexPt.x - rayStart.x
  let dirUy = reflexPt.y - rayStart.y
  let dirWx = segEnd.x - segStart.x
  let dirWy = segEnd.y - segStart.y
  var denom = dirWx * dirUy - dirWy * dirUx
  var numer = (rayStart.x - segStart.x) * dirUy - (rayStart.y - segStart.y) * dirUx
  if denom == 0:
    return false
  if denom < 0:
    denom = -denom
    numer = -numer
  if numer <= 0 or numer >= denom:
    return false
  let cutX = segStart.x * denom + dirWx * numer
  let cutY = segStart.y * denom + dirWy * numer
  let denomSq = uint64(denom) * uint64(denom)
  let pieceA = scaledSidesFromCut(cutX, cutY, denom, reflexPt, segEnd)
  let pieceB = scaledSidesFromCut(cutX, cutY, denom, rayStart, segStart)
  let scaledFirst = scaleTriSides(firstSides, denomSq)
  let scaledSecond = scaleTriSides(secondSides, denomSq)
  if scaledFirst == pieceA and scaledSecond == pieceB:
    return true
  if scaledFirst == pieceB and scaledSecond == pieceA:
    return true
  return false

proc angleSumStraight(firstDot, secondDot, firstAdjSq, secondAdjSq: int64): bool =
  if firstDot == 0 and secondDot == 0:
    return true
  let oppositeSigns = (firstDot > 0 and secondDot < 0) or (firstDot < 0 and secondDot > 0)
  if not oppositeSigns:
    return false
  let leftProd = mulU64(uint64(firstDot * firstDot), uint64(secondAdjSq))
  let rightProd = mulU64(uint64(secondDot * secondDot), uint64(firstAdjSq))
  return leftProd == rightProd

proc sidesMatchGluedTriangle(
  firstRemSq, secondRemSq, firstAdjSq, secondAdjSq: int64,
  targetSides: array[3, int64]
): bool =
  if firstRemSq == targetSides[0] and secondRemSq == targetSides[1] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[2]):
    return true
  if firstRemSq == targetSides[1] and secondRemSq == targetSides[0] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[2]):
    return true
  if firstRemSq == targetSides[0] and secondRemSq == targetSides[2] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[1]):
    return true
  if firstRemSq == targetSides[2] and secondRemSq == targetSides[0] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[1]):
    return true
  if firstRemSq == targetSides[1] and secondRemSq == targetSides[2] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[0]):
    return true
  if firstRemSq == targetSides[2] and secondRemSq == targetSides[1] and
      sqrtSumEquals(firstAdjSq, secondAdjSq, targetSides[0]):
    return true
  return false

proc canFormTriangle(
  firstTri, secondTri: array[3, Point],
  targetSides: array[3, int64]
): bool =
  for firstOpp in 0..2:
    let firstA = firstTri[(firstOpp + 1) mod 3]
    let firstB = firstTri[(firstOpp + 2) mod 3]
    let firstP = firstTri[firstOpp]
    let firstEdgeSq = distSq(firstA, firstB)
    for secondOpp in 0..2:
      let secondA = secondTri[(secondOpp + 1) mod 3]
      let secondB = secondTri[(secondOpp + 2) mod 3]
      let secondQ = secondTri[secondOpp]
      if distSq(secondA, secondB) != firstEdgeSq:
        continue
      for firstFlip in 0..1:
        let u1 = if firstFlip == 0: firstA else: firstB
        let v1 = if firstFlip == 0: firstB else: firstA
        let firstDot = dotVal(u1, v1, firstP)
        let firstAdjSq = distSq(u1, firstP)
        let firstRemSq = distSq(v1, firstP)
        for secondFlip in 0..1:
          let u2 = if secondFlip == 0: secondA else: secondB
          let v2 = if secondFlip == 0: secondB else: secondA
          let secondDot = dotVal(u2, v2, secondQ)
          let secondAdjSq = distSq(u2, secondQ)
          let secondRemSq = distSq(v2, secondQ)
          if angleSumStraight(firstDot, secondDot, firstAdjSq, secondAdjSq):
            if sidesMatchGluedTriangle(firstRemSq, secondRemSq, firstAdjSq, secondAdjSq, targetSides):
              return true
  return false

proc canFormQuad(
  firstTri, secondTri: array[3, Point],
  quadInput: array[4, Point]
): bool =
  var quad = quadInput
  let signedTwice = crossVal(quad[0], quad[1], quad[2]) + crossVal(quad[0], quad[2], quad[3])
  let quadAreaTwice = if signedTwice < 0: -signedTwice else: signedTwice
  if triangleAreaTwice(firstTri) + triangleAreaTwice(secondTri) != quadAreaTwice:
    return false
  if signedTwice < 0:
    swap(quad[1], quad[3])
  var corners: array[4, Point]
  var cornerCount = 0
  for idx in 0..3:
    let prevPt = quad[(idx + 3) mod 4]
    let currPt = quad[idx]
    let nextPt = quad[(idx + 1) mod 4]
    if crossVal(prevPt, currPt, nextPt) != 0:
      corners[cornerCount] = currPt
      inc cornerCount
  let firstSides = triangleSidesSq(firstTri)
  let secondSides = triangleSidesSq(secondTri)
  if cornerCount == 3:
    var targetTri: array[3, Point]
    targetTri[0] = corners[0]
    targetTri[1] = corners[1]
    targetTri[2] = corners[2]
    let targetSides = triangleSidesSq(targetTri)
    return canFormTriangle(firstTri, secondTri, targetSides)
  var reflexIndex = -1
  for idx in 0..3:
    let prevPt = corners[(idx + 3) mod 4]
    let currPt = corners[idx]
    let nextPt = corners[(idx + 1) mod 4]
    if crossVal(prevPt, currPt, nextPt) < 0:
      reflexIndex = idx
      break
  if reflexIndex == -1:
    let diag0A = triangleSidesSq([corners[0], corners[1], corners[2]])
    let diag0B = triangleSidesSq([corners[0], corners[2], corners[3]])
    if samePair(firstSides, secondSides, diag0A, diag0B):
      return true
    let diag1A = triangleSidesSq([corners[1], corners[2], corners[3]])
    let diag1B = triangleSidesSq([corners[1], corners[3], corners[0]])
    return samePair(firstSides, secondSides, diag1A, diag1B)
  let v0 = corners[reflexIndex]
  let v1 = corners[(reflexIndex + 1) mod 4]
  let v2 = corners[(reflexIndex + 2) mod 4]
  let v3 = corners[(reflexIndex + 3) mod 4]
  let diagA = triangleSidesSq([v0, v1, v2])
  let diagB = triangleSidesSq([v0, v2, v3])
  if samePair(firstSides, secondSides, diagA, diagB):
    return true
  if matchConcaveExtension(v0, v1, v2, v3, firstSides, secondSides):
    return true
  if matchConcaveExtension(v0, v3, v2, v1, firstSides, secondSides):
    return true
  return false

proc main() =
  let inputData = readAllStdin()
  var scanPos = 0
  let caseCount = int(nextInt(inputData, scanPos))
  var outputBuffer = ""
  var firstTri: array[3, Point]
  var secondTri: array[3, Point]
  var quad: array[4, Point]
  for caseIndex in 1..caseCount:
    for vertexIndex in 0..2:
      firstTri[vertexIndex].x = nextInt(inputData, scanPos)
      firstTri[vertexIndex].y = nextInt(inputData, scanPos)
    for vertexIndex in 0..2:
      secondTri[vertexIndex].x = nextInt(inputData, scanPos)
      secondTri[vertexIndex].y = nextInt(inputData, scanPos)
    for vertexIndex in 0..3:
      quad[vertexIndex].x = nextInt(inputData, scanPos)
      quad[vertexIndex].y = nextInt(inputData, scanPos)
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    if canFormQuad(firstTri, secondTri, quad):
      outputBuffer.add ": Yes\n"
    else:
      outputBuffer.add ": No\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
