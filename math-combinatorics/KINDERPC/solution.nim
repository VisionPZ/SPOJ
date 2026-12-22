{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(chunk[0]), bytesRead)
  result = inputData

proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue

proc pow2Modulo(exponent: int64): int64 =
  var resultValue: int64 = 1
  var baseValue: int64 = 2
  var remaining = exponent
  while remaining > 0:
    if (remaining and 1'i64) != 0:
      resultValue = (resultValue * baseValue) mod modValue
    baseValue = (baseValue * baseValue) mod modValue
    remaining = remaining shr 1
  result = resultValue

proc expectedInferiorFloor(participantCount: int64): int64 =
  if participantCount <= 2:
    result = 0
  else:
    result = (participantCount - 2) div 3

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 0 ..< testCount:
    let participantCount = readNextInt64(inputData, scanPos)
    let safeSeatings = pow2Modulo(participantCount - 1)
    let inferiorFloor = expectedInferiorFloor(participantCount)
    outputBuffer.add $safeSeatings
    outputBuffer.add ' '
    outputBuffer.add $inferiorFloor
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
