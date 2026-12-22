{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

import strutils

const coordinateEpsilon = 1e-9
const areaEpsilon = 1e-7
const flushBlockBytes = 1 shl 16

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'

var scanPos = 0

proc nextToken(): string =
  while scanPos < inputData.len and inputData[scanPos] in {' ', '\t', '\n', '\r'}:
    inc scanPos
  let start = scanPos
  while scanPos < inputData.len and inputData[scanPos] notin {' ', '\t', '\n', '\r'}:
    inc scanPos
  inputData[start ..< scanPos]

proc nextInt(): int =
  let token = nextToken()
  if token.len == 0:
    0
  else:
    parseInt(token)

proc nextCoordinate(): float64 =
  parseFloat(nextToken())

type
  Point = tuple[x, y: float64]
  Polygon = seq[Point]

proc signedArea2(polygon: Polygon): float64 =
  for index in 0 ..< polygon.len:
    let current = polygon[index]
    let following = polygon[(index + 1) mod polygon.len]
    result += current.x * following.y - following.x * current.y

proc oriented(polygon: Polygon): Polygon =
  if signedArea2(polygon) < 0:
    result = newSeq[Point](polygon.len)
    for index in 0 ..< polygon.len:
      result[index] = polygon[polygon.len - 1 - index]
  else:
    result = polygon

proc cross(origin, first, second: Point): float64 =
  (first.x - origin.x) * (second.y - origin.y) -
    (first.y - origin.y) * (second.x - origin.x)

proc lineIntersection(first, second, edgeStart, edgeEnd: Point): Point =
  let firstSide = cross(edgeStart, edgeEnd, first)
  let secondSide = cross(edgeStart, edgeEnd, second)
  let ratio = firstSide / (firstSide - secondSide)
  (first.x + ratio * (second.x - first.x), first.y + ratio * (second.y - first.y))

proc clipPolygon(subject, clipper: Polygon): Polygon =
  result = subject
  for edgeIndex in 0 ..< clipper.len:
    if result.len == 0:
      return
    let edgeStart = clipper[edgeIndex]
    let edgeEnd = clipper[(edgeIndex + 1) mod clipper.len]
    let previousInput = result
    result = @[]
    var previous = previousInput[^1]
    var previousInside = cross(edgeStart, edgeEnd, previous) >= -coordinateEpsilon
    for current in previousInput:
      let currentInside = cross(edgeStart, edgeEnd, current) >= -coordinateEpsilon
      if currentInside:
        if not previousInside:
          result.add lineIntersection(previous, current, edgeStart, edgeEnd)
        result.add current
      elif previousInside:
        result.add lineIntersection(previous, current, edgeStart, edgeEnd)
      previous = current
      previousInside = currentInside

proc hasPositiveArea(polygon: Polygon): bool =
  polygon.len >= 3 and abs(signedArea2(polygon)) > areaEpsilon

proc bitCount(value: int): int =
  var bits = value
  while bits != 0:
    bits = bits and (bits - 1)
    inc result

proc propagateSupersets(forbidden: var seq[bool], size: int) =
  var bit = 1
  while bit < size:
    var base = 0
    while base < size:
      for offset in 0 ..< bit:
        if forbidden[base + offset]:
          forbidden[base + offset + bit] = true
      base += bit shl 1
    bit = bit shl 1

var speciesCount = 0
var maximalSets: seq[seq[int]] = @[]
var compatibleMask: seq[int] = @[]
var seenDepth: seq[int16] = @[]
var bestAnswer = 0

proc lowerBound(remaining: int): int =
  var assigned = 0
  for element in 0 ..< speciesCount:
    if ((remaining shr element) and 1) == 1 and ((assigned shr element) and 1) == 0:
      inc result
      assigned = assigned or compatibleMask[element]

proc search(remaining, depth: int) =
  if remaining == 0:
    if depth < bestAnswer:
      bestAnswer = depth
    return
  if depth + lowerBound(remaining) >= bestAnswer:
    return
  if depth >= int(seenDepth[remaining]):
    return
  seenDepth[remaining] = int16(depth)
  var chosenElement = -1
  var fewestOptions = high(int)
  for element in 0 ..< speciesCount:
    if ((remaining shr element) and 1) == 1 and maximalSets[element].len < fewestOptions:
      fewestOptions = maximalSets[element].len
      chosenElement = element
  for candidate in maximalSets[chosenElement]:
    let next = remaining and not candidate
    if next != remaining:
      search(next, depth + 1)

proc solveCase(polygons: seq[Polygon]): int =
  speciesCount = polygons.len
  if speciesCount == 0:
    return 0
  let size = 1 shl speciesCount
  var pairGood = newSeq[int](speciesCount)
  var pairPolygon = newSeq[Polygon](speciesCount * speciesCount)
  for first in 0 ..< speciesCount:
    pairGood[first] = 1 shl first
    for second in first + 1 ..< speciesCount:
      let intersection = clipPolygon(polygons[first], polygons[second])
      if hasPositiveArea(intersection):
        pairGood[first] = pairGood[first] or (1 shl second)
        pairGood[second] = pairGood[second] or (1 shl first)
        pairPolygon[first * speciesCount + second] = intersection
  let fullMask = size - 1
  var badPair = newSeq[bool](size)
  var badTriple = newSeq[bool](size)
  for first in 0 ..< speciesCount:
    for second in first + 1 ..< speciesCount:
      if ((pairGood[first] shr second) and 1) == 0:
        badPair[(1 shl first) or (1 shl second)] = true
      else:
        let pairIntersection = pairPolygon[first * speciesCount + second]
        for third in second + 1 ..< speciesCount:
          if not hasPositiveArea(clipPolygon(pairIntersection, polygons[third])):
            badTriple[(1 shl first) or (1 shl second) or (1 shl third)] = true
  propagateSupersets(badPair, size)
  propagateSupersets(badTriple, size)
  var hittable = newSeq[bool](size)
  for mask in 0 ..< size:
    hittable[mask] = not badPair[mask] and not badTriple[mask]
  if hittable[fullMask]:
    return 1
  maximalSets = newSeq[seq[int]](speciesCount)
  for mask in 0 ..< size:
    if hittable[mask]:
      var maximal = true
      var bit = 1
      while bit < size:
        if (mask and bit) == 0 and hittable[mask or bit]:
          maximal = false
          break
        bit = bit shl 1
      if maximal:
        for element in 0 ..< speciesCount:
          if ((mask shr element) and 1) == 1:
            maximalSets[element].add mask
  compatibleMask = pairGood
  var remaining = fullMask
  bestAnswer = 0
  while remaining != 0:
    var element = 0
    while ((remaining shr element) and 1) == 0:
      inc element
    var chosenSet = 0
    var chosenCover = -1
    for candidate in maximalSets[element]:
      let cover = bitCount(candidate and remaining)
      if cover > chosenCover:
        chosenCover = cover
        chosenSet = candidate
    remaining = remaining and not chosenSet
    inc bestAnswer
  seenDepth = newSeq[int16](size)
  for index in 0 ..< size:
    seenDepth[index] = 1000
  search(fullMask, 0)
  bestAnswer

var outputBuffer = ""
while true:
  let currentSpecies = nextInt()
  if currentSpecies == 0:
    break
  var polygons = newSeq[Polygon](currentSpecies)
  for index in 0 ..< currentSpecies:
    let vertexCount = nextInt()
    var polygon = newSeq[Point](vertexCount)
    for vertex in 0 ..< vertexCount:
      let x = nextCoordinate()
      let y = nextCoordinate()
      polygon[vertex] = (x, y)
    polygons[index] = oriented(polygon)
  outputBuffer.add $solveCase(polygons)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen(0)
stdout.write outputBuffer
