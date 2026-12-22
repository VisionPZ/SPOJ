{.push checks: off.}
{.passC: "-O3".}
import math, algorithm

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  degToRad = PI / 180.0
  halfDegToRad = PI / 360.0
  horizonTolerance = 1e-12
  fullCircleDeg = 360.0
  halfCircleDeg = 180.0
  rightAngleDeg = 90.0

type
  NameSlice = object
    startIndex: int
    nameLength: int

proc cStrtod(text: cstring, endPtr: ptr cstring): cdouble {.importc: "strtod", header: "<stdlib.h>".}

var inputData: string

proc readAllStdin(): string =
  var buffer = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > buffer.len:
      buffer.setLen(buffer.len * 2)
    let bytesRead = stdin.readBuffer(addr buffer[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes += bytesRead
  buffer.setLen(totalBytes)
  return buffer

proc isSpaceOrTab(character: char): bool =
  return character == ' ' or character == '\t'

proc isWhitespace(character: char): bool =
  return character == ' ' or character == '\t' or character == '\r' or character == '\n'

proc skipWhitespace(text: string, scanPos: var int) =
  while scanPos < text.len and isWhitespace(text[scanPos]):
    inc scanPos

proc skipHorizontalSpace(text: string, scanPos: var int) =
  while scanPos < text.len and isSpaceOrTab(text[scanPos]):
    inc scanPos

proc readFloat(text: string, scanPos: var int, ok: var bool): float64 =
  skipWhitespace(text, scanPos)
  if scanPos >= text.len:
    ok = false
    return 0.0
  var endPtr: cstring = nil
  let startPtr = cast[cstring](unsafeAddr text[scanPos])
  let parsedValue = cStrtod(startPtr, addr endPtr)
  let consumed = cast[int](cast[uint](endPtr) - cast[uint](startPtr))
  if consumed <= 0:
    ok = false
    return 0.0
  scanPos += consumed
  ok = true
  return float64(parsedValue)

proc readNameSlice(text: string, scanPos: var int): NameSlice =
  skipHorizontalSpace(text, scanPos)
  let startIndex = scanPos
  while scanPos < text.len and text[scanPos] != '\n' and text[scanPos] != '\r':
    inc scanPos
  var endIndex = scanPos
  while endIndex > startIndex and isSpaceOrTab(text[endIndex - 1]):
    dec endIndex
  if scanPos < text.len and text[scanPos] == '\r':
    inc scanPos
  if scanPos < text.len and text[scanPos] == '\n':
    inc scanPos
  result.startIndex = startIndex
  result.nameLength = endIndex - startIndex

proc computeHorizonAngle(height, radius: float64): float64 =
  if height <= 0.0:
    return 0.0
  if radius <= 0.0:
    return PI * 0.5
  if height <= radius:
    let heightRatio = height / radius
    return arctan(sqrt(heightRatio * (2.0 + heightRatio)))
  let invRatio = radius / height
  return arccos(invRatio / (1.0 + invRatio))

proc normalizeDeltaLon(firstLon, secondLon: float64): float64 =
  var deltaLon = abs(firstLon - secondLon)
  if deltaLon >= fullCircleDeg:
    deltaLon = deltaLon - floor(deltaLon / fullCircleDeg) * fullCircleDeg
  if deltaLon > halfCircleDeg:
    deltaLon = fullCircleDeg - deltaLon
  return deltaLon

proc computeHalfCentralAngle(
  throneLat, throneLon, throneCosLat, objectLat, objectLon: float64
): float64 =
  let objectCosLat = if abs(objectLat) == rightAngleDeg: 0.0 else: cos(objectLat * degToRad)
  let deltaLat = abs(objectLat - throneLat)
  let sinHalfLat = if deltaLat == halfCircleDeg: 1.0 else: sin(deltaLat * halfDegToRad)
  let sumLat = abs(throneLat + objectLat)
  let sinSumHalfLat = if sumLat == halfCircleDeg: 1.0 else: sin(sumLat * halfDegToRad)
  let deltaLon = normalizeDeltaLon(throneLon, objectLon)
  let sinHalfLon = if deltaLon == halfCircleDeg: 1.0 else: sin(deltaLon * halfDegToRad)
  let cosHalfLon = if deltaLon == halfCircleDeg: 0.0 else: cos(deltaLon * halfDegToRad)
  let cosProduct = throneCosLat * objectCosLat
  let sinHalfSq = sinHalfLat * sinHalfLat + cosProduct * sinHalfLon * sinHalfLon
  let cosHalfSq = sinSumHalfLat * sinSumHalfLat + cosProduct * cosHalfLon * cosHalfLon
  return arctan2(sqrt(sinHalfSq), sqrt(cosHalfSq))

proc compareSlices(leftSlice, rightSlice: NameSlice): int =
  let sharedLen = min(leftSlice.nameLength, rightSlice.nameLength)
  for offset in 0 ..< sharedLen:
    let leftByte = ord(inputData[leftSlice.startIndex + offset])
    let rightByte = ord(inputData[rightSlice.startIndex + offset])
    if leftByte != rightByte:
      return leftByte - rightByte
  return leftSlice.nameLength - rightSlice.nameLength

proc appendSliceLine(outputBuffer: var string, slice: NameSlice) =
  let prevLen = outputBuffer.len
  outputBuffer.setLen(prevLen + slice.nameLength + 1)
  if slice.nameLength > 0:
    copyMem(addr outputBuffer[prevLen], addr inputData[slice.startIndex], slice.nameLength)
  outputBuffer[prevLen + slice.nameLength] = '\n'

proc flushIfNeeded(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc solve() =
  inputData = readAllStdin()
  var scanPos = 0
  var ok = false
  let planetDiameter = readFloat(inputData, scanPos, ok)
  if not ok:
    return
  let throneHeight = readFloat(inputData, scanPos, ok)
  if not ok:
    return
  let throneLat = readFloat(inputData, scanPos, ok)
  if not ok:
    return
  let throneLon = readFloat(inputData, scanPos, ok)
  if not ok:
    return
  let planetRadius = planetDiameter * 0.5
  let throneHorizon = computeHorizonAngle(throneHeight, planetRadius)
  let throneCosLat = if abs(throneLat) == rightAngleDeg: 0.0 else: cos(throneLat * degToRad)
  var visibleSlices: seq[NameSlice] = @[]
  while true:
    let objectHeight = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let objectLat = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let objectLon = readFloat(inputData, scanPos, ok)
    if not ok:
      break
    let nameSlice = readNameSlice(inputData, scanPos)
    let objectHorizon = computeHorizonAngle(objectHeight, planetRadius)
    let halfHorizonSum = (throneHorizon + objectHorizon) * 0.5
    let halfCentralAngle = computeHalfCentralAngle(
      throneLat, throneLon, throneCosLat, objectLat, objectLon
    )
    if halfCentralAngle <= halfHorizonSum * (1.0 + horizonTolerance):
      visibleSlices.add(nameSlice)
  if visibleSlices.len > 1:
    visibleSlices.sort(compareSlices)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for idx in 0 ..< visibleSlices.len:
    appendSliceLine(outputBuffer, visibleSlices[idx])
    flushIfNeeded(outputBuffer, false)
  flushIfNeeded(outputBuffer, true)

solve()
