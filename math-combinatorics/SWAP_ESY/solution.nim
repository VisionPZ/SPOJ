{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const phiMod: int64 = 1000000006
const invThree: int64 = 333333336
const tableShift = 15
const tableSize = 1 shl tableShift
const tableMask = tableSize - 1
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57

var powTwoLow: array[tableSize, int32]
var powTwoHigh: array[tableSize + 1, int32]

proc initPowTwoTables() =
  var current: int64 = 1
  for step in 0 ..< tableSize:
    powTwoLow[step] = int32(current)
    current = current + current
    if current >= modValue:
      current -= modValue
  let stepMultiplier = current
  var blockValue: int64 = 1
  for blockIndex in 0 .. tableSize:
    powTwoHigh[blockIndex] = int32(blockValue)
    blockValue = (blockValue * stepMultiplier) mod modValue

proc powTwoMod(exponent: int64): int64 {.inline.} =
  var reduced = exponent
  if reduced >= phiMod:
    reduced = reduced mod phiMod
  let lowPart = int64(powTwoLow[int(reduced and tableMask)])
  let highPart = int64(powTwoHigh[int(reduced shr tableShift)])
  result = (lowPart * highPart) mod modValue

proc solvePair(seqLength, valueCount: int64): int64 {.inline.} =
  if seqLength == 1:
    let kMod = valueCount mod modValue
    return (kMod * kMod) mod modValue
  if valueCount == 1:
    return 1
  if seqLength == 2:
    let kMod = valueCount mod modValue
    let pairCount = ((kMod * (kMod + 1)) shr 1) mod modValue
    var secondFactor = 4 * pairCount - 1
    while secondFactor >= modValue:
      secondFactor -= modValue
    if secondFactor < 0:
      secondFactor += modValue
    return (((pairCount * secondFactor) mod modValue) * invThree) mod modValue
  let lengthMod = seqLength mod modValue
  var count = powTwoMod(seqLength + 2) - lengthMod - 3
  while count < 0:
    count += modValue
  result = count

proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int64): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + int64(byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc main() =
  initPowTwoTables()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount: int64 = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var seqLength: int64 = 0
  var valueCount: int64 = 0
  for caseIndex in 0 ..< caseCount:
    if not readNextInt(inputData, scanPos, seqLength):
      break
    if not readNextInt(inputData, scanPos, valueCount):
      break
    outputBuffer.add $solvePair(seqLength, valueCount)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
