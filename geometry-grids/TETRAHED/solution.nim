{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  pointCount = 5
  firstDigitCode = 48
  lastDigitCode = 57
  omittedQuadruples: array[pointCount, array[4, int]] = [
    [1, 2, 3, 4],
    [0, 2, 3, 4],
    [0, 1, 3, 4],
    [0, 1, 2, 4],
    [0, 1, 2, 3]
  ]

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + int64(ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc signedVolume(
  originX, originY, originZ,
  firstX, firstY, firstZ,
  secondX, secondY, secondZ,
  thirdX, thirdY, thirdZ: int64
): int64 =
  let edgeOneX = firstX - originX
  let edgeOneY = firstY - originY
  let edgeOneZ = firstZ - originZ
  let edgeTwoX = secondX - originX
  let edgeTwoY = secondY - originY
  let edgeTwoZ = secondZ - originZ
  let edgeThreeX = thirdX - originX
  let edgeThreeY = thirdY - originY
  let edgeThreeZ = thirdZ - originZ
  result =
    edgeOneX * (edgeTwoY * edgeThreeZ - edgeTwoZ * edgeThreeY) -
    edgeOneY * (edgeTwoX * edgeThreeZ - edgeTwoZ * edgeThreeX) +
    edgeOneZ * (edgeTwoX * edgeThreeY - edgeTwoY * edgeThreeX)

proc findInteriorPoint(
  coordX, coordY, coordZ: array[pointCount, int64]
): int =
  var positiveCount = 0
  var negativeCount = 0
  var positiveIndex = 0
  var negativeIndex = 0
  for skipIdx in 0 ..< pointCount:
    let firstIdx = omittedQuadruples[skipIdx][0]
    let secondIdx = omittedQuadruples[skipIdx][1]
    let thirdIdx = omittedQuadruples[skipIdx][2]
    let fourthIdx = omittedQuadruples[skipIdx][3]
    let rawVolume = signedVolume(
      coordX[firstIdx], coordY[firstIdx], coordZ[firstIdx],
      coordX[secondIdx], coordY[secondIdx], coordZ[secondIdx],
      coordX[thirdIdx], coordY[thirdIdx], coordZ[thirdIdx],
      coordX[fourthIdx], coordY[fourthIdx], coordZ[fourthIdx]
    )
    let cofactor = if (skipIdx and 1) == 0: rawVolume else: -rawVolume
    if cofactor > 0:
      inc positiveCount
      positiveIndex = skipIdx + 1
    elif cofactor < 0:
      inc negativeCount
      negativeIndex = skipIdx + 1
  if positiveCount == 1 and negativeCount >= 2:
    return positiveIndex
  if negativeCount == 1 and positiveCount >= 2:
    return negativeIndex
  result = 0

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt(inputData, scanPos))
  var outputBuffer = newStringOfCap(caseCount * 2 + 16)
  var coordX: array[pointCount, int64]
  var coordY: array[pointCount, int64]
  var coordZ: array[pointCount, int64]
  for caseIdx in 0 ..< caseCount:
    for pointIdx in 0 ..< pointCount:
      coordX[pointIdx] = nextInt(inputData, scanPos)
      coordY[pointIdx] = nextInt(inputData, scanPos)
      coordZ[pointIdx] = nextInt(inputData, scanPos)
    let answerIndex = findInteriorPoint(coordX, coordY, coordZ)
    outputBuffer.add(chr(firstDigitCode + answerIndex))
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
