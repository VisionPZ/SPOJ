{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 20
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  maxCubeSide = 1_000_000'i64
  maxCubeVolume = 1_000_000_000_000_000_000'i64
  beforeLastDigitLimit = 100_000_000_000_000_000'i64
  overflowSentinel = maxCubeVolume + 1'i64
  possibleLine = "Possible\n"
  impossibleLine = "Impossible\n"

proc readAllInput(): string =
  result = ""
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)

proc readNextClampedInt(inputData: string, scanPos: var int, hasToken: var bool): int64 =
  let totalBytes = inputData.len
  while scanPos < totalBytes:
    let charCode = ord(inputData[scanPos])
    if charCode >= firstDigitCode and charCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= totalBytes:
    hasToken = false
    return 0'i64
  hasToken = true
  var parsedValue = 0'i64
  while scanPos < totalBytes:
    let digitValue = ord(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    if parsedValue < overflowSentinel:
      if parsedValue < beforeLastDigitLimit or (parsedValue == beforeLastDigitLimit and digitValue == 0):
        parsedValue = parsedValue * 10'i64 + int64(digitValue)
      else:
        parsedValue = overflowSentinel
    inc scanPos
  return parsedValue

proc canCutCube(cubeSide, rawZero, rawOne, rawTwo, rawThree: int64): bool =
  if cubeSide < 2'i64 or cubeSide > maxCubeSide:
    return false
  let squareSide = cubeSide * cubeSide
  let cubeVolume = squareSide * cubeSide
  var remainingVolume = cubeVolume
  if rawZero < 1'i64 or rawZero > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawZero
  if rawOne < 1'i64 or rawOne > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawOne
  if rawTwo < 1'i64 or rawTwo > remainingVolume:
    return false
  remainingVolume = remainingVolume - rawTwo
  if rawThree != remainingVolume:
    return false
  var pieceZero = rawZero
  var pieceOne = rawOne
  var pieceTwo = rawTwo
  var pieceThree = rawThree
  if pieceZero > pieceOne:
    swap(pieceZero, pieceOne)
  if pieceTwo > pieceThree:
    swap(pieceTwo, pieceThree)
  if pieceZero > pieceTwo:
    swap(pieceZero, pieceTwo)
  if pieceOne > pieceThree:
    swap(pieceOne, pieceThree)
  if pieceOne > pieceTwo:
    swap(pieceOne, pieceTwo)
  let firstSum = pieceZero + pieceOne
  if (firstSum mod squareSide) != 0'i64:
    return false
  let secondSum = pieceZero + pieceTwo
  if (secondSum mod squareSide) != 0'i64:
    return false
  let cutOne = firstSum div squareSide
  let cutTwo = secondSum div squareSide
  if cutOne < 1'i64 or cutOne >= cubeSide or cutTwo < 1'i64 or cutTwo >= cubeSide:
    return false
  return cubeSide * cutOne * cutTwo == pieceZero

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while true:
    var hasToken = false
    let cubeSide = readNextClampedInt(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let rawZero = readNextClampedInt(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let rawOne = readNextClampedInt(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let rawTwo = readNextClampedInt(inputData, scanPos, hasToken)
    if not hasToken:
      break
    let rawThree = readNextClampedInt(inputData, scanPos, hasToken)
    if not hasToken:
      break
    if cubeSide == 0'i64 and rawZero == 0'i64 and rawOne == 0'i64 and rawTwo == 0'i64 and rawThree == 0'i64:
      break
    if canCutCube(cubeSide, rawZero, rawOne, rawTwo, rawThree):
      outputBuffer.add(possibleLine)
    else:
      outputBuffer.add(impossibleLine)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
