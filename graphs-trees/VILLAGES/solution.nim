{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  maxVillages = 1000
  bitsPerWord = 64
  wordShift = 6
  bitMask = bitsPerWord - 1
  wordsPerRow = (maxVillages + bitMask) shr wordShift
  pairMask = 0x5555555555555555'u64
  nibbleMask = 0x3333333333333333'u64
  byteMask = 0x0f0f0f0f0f0f0f0f'u64
  byteSumFactor = 0x0101010101010101'u64
  topByteShift = 56
  minEdgesForCycle = 4

proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalLen = 0
  while true:
    let freeBytes = inputBuffer.len - totalLen
    if freeBytes < readChunkBytes:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalLen], readChunkBytes)
    if bytesRead <= 0:
      break
    totalLen += bytesRead
  inputBuffer.setLen(totalLen)
  result = inputBuffer

proc nextInt(inputData: string, scanPos: var int): int {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc countSetBits(word: uint64): int {.inline.} =
  var bits = word
  bits = bits - ((bits shr 1) and pairMask)
  bits = (bits and nibbleMask) + ((bits shr 2) and nibbleMask)
  bits = (bits + (bits shr 4)) and byteMask
  result = int((bits * byteSumFactor) shr topByteShift)

proc flushOutput(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write outputBuffer
    outputBuffer.setLen 0

var adjacency: array[maxVillages * wordsPerRow, uint64]
var leftDegree: array[maxVillages, int]
var activeRows: array[maxVillages, int]

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let villageCount = nextInt(inputData, scanPos)
  let shipCount = nextInt(inputData, scanPos)
  var outputBuffer = newString(0)

  if villageCount < 2 or shipCount < minEdgesForCycle:
    outputBuffer.add "0\n"
    flushOutput(outputBuffer, true)
    return

  let wordCount = (villageCount + bitMask) shr wordShift
  for edgeIndex in 0 ..< shipCount:
    let leftZero = nextInt(inputData, scanPos) - 1
    let rightZero = nextInt(inputData, scanPos) - 1
    if leftZero >= 0 and leftZero < villageCount and rightZero >= 0 and rightZero < villageCount:
      let cellIndex = leftZero * wordCount + (rightZero shr wordShift)
      let prevWord = adjacency[cellIndex]
      let nextWord = prevWord or (1'u64 shl (rightZero and bitMask))
      if nextWord != prevWord:
        adjacency[cellIndex] = nextWord
        inc leftDegree[leftZero]

  var activeCount = 0
  for rowIndex in 0 ..< villageCount:
    if leftDegree[rowIndex] >= 2:
      activeRows[activeCount] = rowIndex * wordCount
      inc activeCount

  var totalWays: int64 = 0
  for firstPos in 0 ..< activeCount:
    let firstBase = activeRows[firstPos]
    for secondPos in (firstPos + 1) ..< activeCount:
      let secondBase = activeRows[secondPos]
      var sharedCount: int64 = 0
      for wordIndex in 0 ..< wordCount:
        sharedCount += countSetBits(adjacency[firstBase + wordIndex] and adjacency[secondBase + wordIndex])
      if sharedCount >= 2:
        totalWays += (sharedCount * (sharedCount - 1)) shr 1

  outputBuffer.add $totalWays
  outputBuffer.add '\n'
  flushOutput(outputBuffer, true)

main()
