{.push checks: off.}
{.passC: "-O3".}

import strutils

const maxEntries = 200
const maxStateCount = maxEntries + 1
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
const secondsPerMinute = 60
const secondsPerHour = 3600
const matchShift = 21
const matchUnit: int32 = 1 shl matchShift
const costMask: int32 = matchUnit - 1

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

proc readNextTimestamp(inputData: string, scanPos: var int, totalSeconds: var int32): bool =
  var hours = 0
  var minutes = 0
  var seconds = 0
  if not readNextInt(inputData, scanPos, hours):
    return false
  if not readNextInt(inputData, scanPos, minutes):
    return false
  if not readNextInt(inputData, scanPos, seconds):
    return false
  totalSeconds = int32(hours * secondsPerHour + minutes * secondsPerMinute + seconds)
  result = true

proc sortTimestamps(values: var array[maxEntries, int32], entryCount: int) =
  for rightIndex in 1 ..< entryCount:
    let currentValue = values[rightIndex]
    var insertIndex = rightIndex
    while insertIndex > 0 and values[insertIndex - 1] > currentValue:
      values[insertIndex] = values[insertIndex - 1]
      dec insertIndex
    values[insertIndex] = currentValue

proc solveSchedule(
  timesA: array[maxEntries, int32],
  countA: int,
  timesB: array[maxEntries, int32],
  countB: int,
  tolerance: int32,
  prevRow: var seq[int32],
  currRow: var seq[int32]
): tuple[matchCount: int32, totalCost: int32] =
  for colIndex in 0 .. countB:
    prevRow[colIndex] = costMask
  for rowIndex in 1 .. countA:
    let timeA = timesA[rowIndex - 1]
    currRow[0] = costMask
    for colIndex in 1 .. countB:
      var bestScore = prevRow[colIndex]
      let skipBScore = currRow[colIndex - 1]
      if skipBScore > bestScore:
        bestScore = skipBScore
      var diff = timeA - timesB[colIndex - 1]
      if diff < 0:
        diff = -diff
      if diff <= tolerance:
        let matchScore = prevRow[colIndex - 1] + matchUnit - diff
        if matchScore > bestScore:
          bestScore = matchScore
      currRow[colIndex] = bestScore
    swap(prevRow, currRow)
  let finalScore = prevRow[countB]
  let matchCount = finalScore shr matchShift
  let totalCost = costMask - (finalScore and costMask)
  result = (matchCount, totalCost)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  var countA = 0
  var countB = 0
  var toleranceInt = 0
  var timesA: array[maxEntries, int32]
  var timesB: array[maxEntries, int32]
  var prevRow = newSeq[int32](maxStateCount)
  var currRow = newSeq[int32](maxStateCount)
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  while readNextInt(inputData, scanPos, countA):
    if not readNextInt(inputData, scanPos, countB):
      break
    if not readNextInt(inputData, scanPos, toleranceInt):
      break
    if countA == 0 and countB == 0 and toleranceInt == 0:
      break
    for indexA in 0 ..< countA:
      discard readNextTimestamp(inputData, scanPos, timesA[indexA])
    for indexB in 0 ..< countB:
      discard readNextTimestamp(inputData, scanPos, timesB[indexB])
    sortTimestamps(timesA, countA)
    sortTimestamps(timesB, countB)
    let outcome = solveSchedule(
      timesA,
      countA,
      timesB,
      countB,
      int32(toleranceInt),
      prevRow,
      currRow
    )
    if outcome.matchCount == 0:
      outputBuffer.add "No matches\n"
    else:
      let averageDiff = float64(outcome.totalCost) / float64(outcome.matchCount)
      outputBuffer.add $outcome.matchCount
      outputBuffer.add ' '
      outputBuffer.add formatFloat(averageDiff, ffDecimal, 1)
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
