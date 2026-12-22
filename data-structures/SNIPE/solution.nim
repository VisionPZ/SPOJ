{.push checks: off.}
{.passC: "-O3".}

import algorithm

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxCoordValue = 10000
  maxPlaces = 1000
  eastShift = 16
  zeroDigit = 48
  nineDigit = 57

proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > result.len:
      result.setLen(result.len * 2)
    let gotBytes = stdin.readBuffer(addr result[totalRead], readChunkBytes)
    if gotBytes == 0:
      break
    totalRead += gotBytes
  result.setLen(totalRead)

proc nextInt(inputData: string, scanPos: var int, inputLen: int): int =
  while scanPos < inputLen:
    let byteVal = int(inputData[scanPos])
    if byteVal >= zeroDigit and byteVal <= nineDigit:
      break
    inc scanPos
  if scanPos >= inputLen:
    return -1
  var parsedVal = 0
  while scanPos < inputLen:
    let byteVal = int(inputData[scanPos])
    if byteVal < zeroDigit or byteVal > nineDigit:
      break
    parsedVal = parsedVal * 10 + (byteVal - zeroDigit)
    inc scanPos
  return parsedVal

proc minSnipeCount(
  points: var seq[int],
  tails: var array[maxPlaces, int],
  placeCount: int
): int =
  points.setLen(placeCount)
  sort(points, system.cmp[int])
  var tailsLen = 0
  for i in 0 ..< placeCount:
    let northCoord = points[i] and 65535
    let invertedNorth = maxCoordValue - northCoord
    var leftIndex = 0
    var rightIndex = tailsLen
    while leftIndex < rightIndex:
      let midIndex = (leftIndex + rightIndex) shr 1
      if tails[midIndex] < invertedNorth:
        leftIndex = midIndex + 1
      else:
        rightIndex = midIndex
    tails[leftIndex] = invertedNorth
    if leftIndex == tailsLen:
      inc tailsLen
  return tailsLen

proc main() =
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var points = newSeq[int](maxPlaces)
  var tails: array[maxPlaces, int]
  while true:
    let placeCount = nextInt(inputData, scanPos, inputLen)
    if placeCount <= 0:
      break
    points.setLen(placeCount)
    for i in 0 ..< placeCount:
      let eastCoord = nextInt(inputData, scanPos, inputLen)
      let northCoord = nextInt(inputData, scanPos, inputLen)
      points[i] = (eastCoord shl eastShift) or northCoord
    let snipeCount = minSnipeCount(points, tails, placeCount)
    outputBuffer.add $snipeCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

main()
