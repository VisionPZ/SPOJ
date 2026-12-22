{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const highestBitMask: int64 = 1'i64 shl 60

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

proc fibModulo(targetIndex: int64): int64 =
  var fibCurrent: int64 = 0
  var fibNext: int64 = 1
  var bitMask: int64 = highestBitMask
  while bitMask > 0 and (targetIndex and bitMask) == 0:
    bitMask = bitMask shr 1
  while bitMask > 0:
    let doubledPlus = (2'i64 * fibNext + modValue - fibCurrent) mod modValue
    let evenFib = (fibCurrent * doubledPlus) mod modValue
    let oddFib = (fibCurrent * fibCurrent + fibNext * fibNext) mod modValue
    if (targetIndex and bitMask) == 0:
      fibCurrent = evenFib
      fibNext = oddFib
    else:
      fibCurrent = oddFib
      fibNext = (evenFib + oddFib) mod modValue
    bitMask = bitMask shr 1
  result = fibCurrent

proc countArrangements(internCount: int64): int64 =
  let targetFib = fibModulo(internCount + 3'i64)
  result = (targetFib + modValue - 2'i64) mod modValue

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 0 ..< testCount:
    let internCount = readNextInt64(inputData, scanPos)
    let answer = countArrangements(internCount)
    outputBuffer.add $answer
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
