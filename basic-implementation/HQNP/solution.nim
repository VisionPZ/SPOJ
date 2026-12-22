{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  fillerCommand = 'c'
  quineCommand = 'q'
  pruneEndCommand = 'o'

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

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value

proc nextDigitSpan(inputData: string, scanPos: var int, spanStart, spanEnd: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  spanStart = scanPos
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    inc scanPos
  spanEnd = scanPos
  while spanStart + 1 < spanEnd and inputData[spanStart] == '0':
    inc spanStart

proc isPrimeOrPowerOfTwo(distanceFromEnd: int): bool =
  if distanceFromEnd <= 0:
    return false
  if (distanceFromEnd and (distanceFromEnd - 1)) == 0:
    return true
  if distanceFromEnd mod 2 == 0:
    return false
  var divisor = 3
  while divisor * divisor <= distanceFromEnd:
    if distanceFromEnd mod divisor == 0:
      return false
    divisor = divisor + 2
  result = true

proc ensureKeptPositions(keptPositions: var seq[int], nextCandidate: var int, neededCount: int) =
  while keptPositions.len < neededCount:
    if not isPrimeOrPowerOfTwo(nextCandidate):
      keptPositions.add(nextCandidate)
    inc nextCandidate

proc flushOutput(outputBuffer: var string) =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendProgram(outputBuffer: var string, inputData: string, spanStart, spanEnd: int,
                   keptPositions: var seq[int], nextCandidate: var int) =
  let digitCount = spanEnd - spanStart
  ensureKeptPositions(keptPositions, nextCandidate, digitCount)
  let programLength = keptPositions[digitCount - 1]
  if outputBuffer.len + programLength + 1 > flushBlockBytes:
    flushOutput(outputBuffer)
  var digitOffset = 0
  var keptIndex = digitCount - 1
  for distanceFromEnd in countdown(programLength, 3):
    if keptIndex >= 0 and distanceFromEnd == keptPositions[keptIndex]:
      outputBuffer.add(inputData[spanStart + digitOffset])
      inc digitOffset
      dec keptIndex
    else:
      outputBuffer.add(fillerCommand)
  outputBuffer.add(quineCommand)
  outputBuffer.add(pruneEndCommand)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var keptPositions = newSeq[int](0)
  var nextCandidate = 1
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    var spanStart = 0
    var spanEnd = 0
    nextDigitSpan(inputData, scanPos, spanStart, spanEnd)
    if spanStart >= spanEnd:
      break
    appendProgram(outputBuffer, inputData, spanStart, spanEnd, keptPositions, nextCandidate)
  flushOutput(outputBuffer)

main()
