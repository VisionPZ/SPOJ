{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const pow10 = [1'i64, 10'i64, 100'i64, 1000'i64, 10000'i64, 100000'i64, 1000000'i64, 10000000'i64]

type
  PlanePoint = object
    pointX: int64
    pointY: int64

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var maxDecimals = 0
var decimalIndex = 0
while decimalIndex < inputData.len:
  if inputData[decimalIndex] in {'0'..'9', '.'}:
    var decimals = 0
    var afterDot = false
    while decimalIndex < inputData.len and (inputData[decimalIndex] in {'0'..'9'} or inputData[decimalIndex] == '.'):
      if inputData[decimalIndex] == '.':
        afterDot = true
      elif afterDot:
        inc decimals
      inc decimalIndex
    if decimals > maxDecimals:
      maxDecimals = decimals
  else:
    inc decimalIndex
let decimalScale = if maxDecimals < 7: maxDecimals else: 7

var scanPos = 0

proc nextInteger(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (ord(inputData[scanPos]) - 48)
    inc scanPos
  value

proc nextScaled(): int64 =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '.', '-', '+'}:
    inc scanPos
  var negative = false
  if scanPos < inputData.len and inputData[scanPos] == '-':
    negative = true
    inc scanPos
  elif scanPos < inputData.len and inputData[scanPos] == '+':
    inc scanPos
  var wholePart: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    wholePart = wholePart * 10 + int64(ord(inputData[scanPos]) - 48)
    inc scanPos
  var fractionPart: int64 = 0
  var fractionDigits = 0
  if scanPos < inputData.len and inputData[scanPos] == '.':
    inc scanPos
    while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
      if fractionDigits < decimalScale:
        fractionPart = fractionPart * 10 + int64(ord(inputData[scanPos]) - 48)
        inc fractionDigits
      inc scanPos
  var value = (wholePart * pow10[fractionDigits] + fractionPart) * pow10[decimalScale - fractionDigits]
  if negative:
    value = -value
  value

proc crossProduct(origin, first, second: PlanePoint): int64 =
  (first.pointX - origin.pointX) * (second.pointY - origin.pointY) -
    (first.pointY - origin.pointY) * (second.pointX - origin.pointX)

proc pointBefore(first, second: PlanePoint): bool =
  if first.pointX != second.pointX:
    return first.pointX < second.pointX
  first.pointY < second.pointY

proc sortPoints(points: var seq[PlanePoint]) =
  for index in 1 .. points.len - 1:
    let carried = points[index]
    var prior = index - 1
    while prior >= 0 and pointBefore(carried, points[prior]):
      points[prior + 1] = points[prior]
      dec prior
    points[prior + 1] = carried

proc buildHull(points: var seq[PlanePoint]): seq[PlanePoint] =
  sortPoints(points)
  var uniquePoints = newSeq[PlanePoint]()
  for point in points:
    let last = uniquePoints.len - 1
    if uniquePoints.len == 0 or point.pointX != uniquePoints[last].pointX or
        point.pointY != uniquePoints[last].pointY:
      uniquePoints.add point
  let uniqueCount = uniquePoints.len
  if uniqueCount <= 2:
    return uniquePoints
  var lowerChain = newSeq[PlanePoint]()
  for point in uniquePoints:
    while lowerChain.len >= 2 and
        crossProduct(lowerChain[lowerChain.len - 2], lowerChain[lowerChain.len - 1], point) <= 0:
      lowerChain.setLen lowerChain.len - 1
    lowerChain.add point
  var upperChain = newSeq[PlanePoint]()
  for index in countdown(uniqueCount - 1, 0):
    let point = uniquePoints[index]
    while upperChain.len >= 2 and
        crossProduct(upperChain[upperChain.len - 2], upperChain[upperChain.len - 1], point) <= 0:
      upperChain.setLen upperChain.len - 1
    upperChain.add point
  lowerChain.setLen lowerChain.len - 1
  upperChain.setLen upperChain.len - 1
  result = lowerChain
  for point in upperChain:
    result.add point

proc hullContains(hull: seq[PlanePoint], query: PlanePoint): bool =
  let hullCount = hull.len
  if hullCount == 1:
    return query.pointX == hull[0].pointX and query.pointY == hull[0].pointY
  if hullCount == 2:
    if crossProduct(hull[0], hull[1], query) != 0:
      return false
    return min(hull[0].pointX, hull[1].pointX) <= query.pointX and
      query.pointX <= max(hull[0].pointX, hull[1].pointX) and
      min(hull[0].pointY, hull[1].pointY) <= query.pointY and
      query.pointY <= max(hull[0].pointY, hull[1].pointY)
  if crossProduct(hull[0], hull[1], query) < 0:
    return false
  if crossProduct(hull[0], hull[hullCount - 1], query) > 0:
    return false
  var lowIndex = 1
  var highIndex = hullCount - 1
  while highIndex - lowIndex > 1:
    let middleIndex = (lowIndex + highIndex) div 2
    if crossProduct(hull[0], hull[middleIndex], query) >= 0:
      lowIndex = middleIndex
    else:
      highIndex = middleIndex
  crossProduct(hull[lowIndex], hull[highIndex], query) >= 0

var outputBuffer = ""

proc appendAnswer(answerYes: bool) =
  if answerYes:
    outputBuffer.add "Yes\n"
  else:
    outputBuffer.add "No\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let testCount = nextInteger()
for testIndex in 0 ..< testCount:
  if testIndex > 0:
    outputBuffer.add '\n'
  let mixtureCount = nextInteger()
  var mixturePoints = newSeq[PlanePoint](mixtureCount)
  for mixtureIndex in 0 ..< mixtureCount:
    mixturePoints[mixtureIndex].pointX = nextScaled()
    mixturePoints[mixtureIndex].pointY = nextScaled()
  let hull = buildHull(mixturePoints)
  let queryCount = nextInteger()
  for queryIndex in 0 ..< queryCount:
    var queryPoint = PlanePoint()
    queryPoint.pointX = nextScaled()
    queryPoint.pointY = nextScaled()
    appendAnswer(hullContains(hull, queryPoint))
stdout.write outputBuffer
outputBuffer.setLen 0
