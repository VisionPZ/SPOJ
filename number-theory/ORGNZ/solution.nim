{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const maxClubSize = 2000000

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

proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen(0)

proc appendOutputLine(outputBuffer: var string, value: int64) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var clubCount = 0
  if not readNextInt(inputData, scanPos, clubCount):
    return
  var clubCountBySize = newSeq[int32](maxClubSize + 1)
  var maxSize = 0
  var bestFinalists: int64 = int64(clubCount)
  for _ in 0 ..< clubCount:
    var clubSize = 0
    if not readNextInt(inputData, scanPos, clubSize):
      break
    inc clubCountBySize[clubSize]
    let sameSizeCount = int64(clubCountBySize[clubSize])
    if sameSizeCount >= 2:
      let candidateFinalists = int64(clubSize) * sameSizeCount
      if candidateFinalists > bestFinalists:
        bestFinalists = candidateFinalists
    if clubSize > maxSize:
      maxSize = clubSize
  let halfLimit = maxSize shr 1
  for teamSize in 2 .. halfLimit:
    var matchingClubs: int64 = 0
    var multiple = teamSize
    while multiple <= maxSize:
      matchingClubs += int64(clubCountBySize[multiple])
      multiple += teamSize
    if matchingClubs >= 2:
      let candidateFinalists = int64(teamSize) * matchingClubs
      if candidateFinalists > bestFinalists:
        bestFinalists = candidateFinalists
  var outputBuffer = newStringOfCap(flushBlockBytes)
  appendOutputLine(outputBuffer, bestFinalists)
  flushOutput(outputBuffer)

main()
