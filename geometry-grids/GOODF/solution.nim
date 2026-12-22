{.push checks: off.}
{.passC: "-O3".}

const
  InputBufSize = 1 shl 20
  OutputBufSize = 1 shl 18
  FlushMargin = 32
  FirstDigitCode = 48
  CoordBias = 1_000_000'i64
  RadixBits = 8
  RadixBuckets = 1 shl RadixBits
  RadixMask = int64(RadixBuckets - 1)
  PassCount = 8

var
  inputBuffer: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuffer: array[OutputBufSize, char]
  outputPos: int
  digitBuffer: array[24, char]

proc refillInput(): bool {.inline.} =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuffer[0], InputBufSize)
  result = inputLen > 0

proc nextInt32(): int32 {.inline.} =
  var nextChar = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0
    nextChar = inputBuffer[inputPos]
    inc inputPos
    if nextChar > ' ':
      break
  var parsedValue = 0'i32
  while nextChar >= '0' and nextChar <= '9':
    parsedValue = parsedValue * 10'i32 + int32(ord(nextChar) - FirstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    nextChar = inputBuffer[inputPos]
    inc inputPos
  result = parsedValue

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeInt64Line(value: int64) {.inline.} =
  if outputPos + FlushMargin >= OutputBufSize:
    flushOutput()
  var remaining = value
  var digitCount = 0
  if remaining == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
    outputBuffer[outputPos] = '\n'
    inc outputPos
    return
  while remaining > 0:
    let nextRemaining = remaining div 10
    digitBuffer[digitCount] = char(FirstDigitCode + int(remaining - nextRemaining * 10))
    remaining = nextRemaining
    inc digitCount
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputPos] = digitBuffer[digitCount]
    inc outputPos
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc computeGcd(firstVal, secondVal: int32): int32 {.inline.} =
  var leftVal = firstVal
  var rightVal = secondVal
  while rightVal != 0:
    let remainder = leftVal mod rightVal
    leftVal = rightVal
    rightVal = remainder
  result = leftVal

proc sortTeamsByRay(teamCount: int; teamKeys: var seq[int64]; teamOrder: var seq[int32]) =
  var scratchKeys = newSeq[int64](teamCount)
  var scratchOrder = newSeq[int32](teamCount)
  var bucketCounts: array[PassCount, array[RadixBuckets, int32]]
  for i in 0 ..< teamCount:
    let keyVal = teamKeys[i]
    for passIdx in 0 ..< PassCount:
      let bucketIndex = int((keyVal shr (passIdx * RadixBits)) and RadixMask)
      inc bucketCounts[passIdx][bucketIndex]
  let firstKey = teamKeys[0]
  var inMain = true
  for passIdx in 0 ..< PassCount:
    let shiftAmount = passIdx * RadixBits
    let firstBucket = int((firstKey shr shiftAmount) and RadixMask)
    if bucketCounts[passIdx][firstBucket] == int32(teamCount):
      continue
    var runningOffset = 0'i32
    for bucketIndex in 0 ..< RadixBuckets:
      let freq = bucketCounts[passIdx][bucketIndex]
      bucketCounts[passIdx][bucketIndex] = runningOffset
      runningOffset += freq
    if inMain:
      for i in 0 ..< teamCount:
        let keyVal = teamKeys[i]
        let bucketIndex = int((keyVal shr shiftAmount) and RadixMask)
        let destination = int(bucketCounts[passIdx][bucketIndex])
        bucketCounts[passIdx][bucketIndex] = int32(destination + 1)
        scratchKeys[destination] = keyVal
        scratchOrder[destination] = teamOrder[i]
    else:
      for i in 0 ..< teamCount:
        let keyVal = scratchKeys[i]
        let bucketIndex = int((keyVal shr shiftAmount) and RadixMask)
        let destination = int(bucketCounts[passIdx][bucketIndex])
        bucketCounts[passIdx][bucketIndex] = int32(destination + 1)
        teamKeys[destination] = keyVal
        teamOrder[destination] = scratchOrder[i]
    inMain = not inMain
  if not inMain:
    swap(teamKeys, scratchKeys)
    swap(teamOrder, scratchOrder)

proc main() =
  let teamCount = int(nextInt32())
  let queryCount = int(nextInt32())
  let originX = nextInt32()
  let originY = nextInt32()
  var teamKeys = newSeq[int64](teamCount)
  var teamOrder = newSeq[int32](teamCount)
  var teamMembers = newSeq[int32](teamCount)
  for i in 0 ..< teamCount:
    let deltaX = nextInt32() - originX
    let deltaY = nextInt32() - originY
    teamMembers[i] = nextInt32()
    let absDeltaX = if deltaX < 0: -deltaX else: deltaX
    let absDeltaY = if deltaY < 0: -deltaY else: deltaY
    let stepGcd = computeGcd(absDeltaX, absDeltaY)
    let shiftedUnitX = int64(deltaX div stepGcd) + CoordBias
    let shiftedUnitY = int64(deltaY div stepGcd) + CoordBias
    teamKeys[i] = (shiftedUnitX shl 41) or (shiftedUnitY shl 20) or int64(stepGcd)
    teamOrder[i] = int32(i)
  if teamCount > 1:
    sortTeamsByRay(teamCount, teamKeys, teamOrder)
  var teamAnswers = newSeq[int64](teamCount)
  var previousDir = -1'i64
  var runningTotal = 0'i64
  for i in 0 ..< teamCount:
    let currentDir = teamKeys[i] shr 20
    if currentDir != previousDir:
      previousDir = currentDir
      runningTotal = 0'i64
    let teamIndex = int(teamOrder[i])
    runningTotal += int64(teamMembers[teamIndex])
    teamAnswers[teamIndex] = runningTotal
  for i in 0 ..< queryCount:
    let targetIndex = int(nextInt32()) - 1
    writeInt64Line(teamAnswers[targetIndex])
  flushOutput()

main()
