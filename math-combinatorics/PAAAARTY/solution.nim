{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  maxInputBytes = 1234567
  stateNone = 0'u8
  stateRed = 1'u8
  stateGreen = 2'u8
  stateBlue = 3'u8

var
  readChunk = newString(readChunkBytes)
  outputBuffer = newStringOfCap(flushBlockBytes)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc appendOutput(text: string) =
  outputBuffer.add(text)
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc readAllStdin(): string =
  result = newStringOfCap(maxInputBytes + 64)
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr readChunk[0], bytesRead)

proc extractBulbs(rawInput: string): seq[uint8] =
  result = newSeqOfCap[uint8](rawInput.len)
  var scanPos = 0
  let totalBytes = rawInput.len
  while scanPos < totalBytes:
    case rawInput[scanPos]
    of 'N':
      result.add(stateNone)
    of 'R':
      result.add(stateRed)
    of 'G':
      result.add(stateGreen)
    of 'B':
      result.add(stateBlue)
    else:
      discard
    scanPos += 1

proc lowestPowerOfTwo(value: int): int =
  result = value and (-value)

proc isPeriodicWithStride(bulbs: seq[uint8], stride: int): bool =
  let checkLimit = bulbs.len - stride
  var idx = 0
  while idx < checkLimit:
    if bulbs[idx] != bulbs[idx + stride]:
      return false
    idx += 1
  return true

proc hasGlowingBulb(bulbs: seq[uint8], length: int): bool =
  var idx = 0
  while idx < length:
    if bulbs[idx] != stateNone:
      return true
    idx += 1
  return false

proc computeTwinkleSeconds(bulbs: var seq[uint8]): int =
  let bulbCount = bulbs.len
  if bulbCount == 0:
    return 0
  let period = lowestPowerOfTwo(bulbCount)
  if not isPeriodicWithStride(bulbs, period):
    return -1
  if not hasGlowingBulb(bulbs, period):
    return 0
  var elapsed = 0
  var activeLength = period
  while activeLength > 1:
    let halfLength = activeLength shr 1
    var hasDifference = false
    var idx = 0
    while idx < halfLength:
      if bulbs[idx] != bulbs[idx + halfLength]:
        hasDifference = true
        break
      idx += 1
    if hasDifference:
      idx = 0
      while idx < halfLength:
        bulbs[idx] = bulbs[idx] xor bulbs[idx + halfLength]
        idx += 1
      elapsed += halfLength
    activeLength = halfLength
  return elapsed + 1

proc main() =
  let rawInput = readAllStdin()
  var bulbs = extractBulbs(rawInput)
  let answer = computeTwinkleSeconds(bulbs)
  if answer < 0:
    appendOutput("Party!\n")
  else:
    appendOutput($answer)
    appendOutput("\n")
  flushOutput()

main()
