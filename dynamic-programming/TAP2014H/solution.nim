{.push checks: off.}
{.passC: "-O3".}

const inputChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const maxServices = 100000

var inputBuffer: array[inputChunkBytes, char]
var inputPos = 0
var inputLen = 0
var inputDone = false

var tailValues: array[maxServices, int32]
var outputBuffer = newStringOfCap(flushBlockBytes + 32)

proc refillBuffer() =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
  inputPos = 0
  if inputLen <= 0:
    inputDone = true

proc nextInt(): int32 {.inline.} =
  var digitChar = '\0'
  while true:
    if inputPos >= inputLen:
      refillBuffer()
      if inputDone:
        return 0'i32
    digitChar = inputBuffer[inputPos]
    inputPos += 1
    if digitChar >= '0' and digitChar <= '9':
      break
  var parsedValue = int32(int(digitChar) - firstDigitValue)
  while true:
    if inputPos >= inputLen:
      refillBuffer()
      if inputDone:
        return parsedValue
    digitChar = inputBuffer[inputPos]
    if digitChar < '0' or digitChar > '9':
      inputPos += 1
      return parsedValue
    parsedValue = parsedValue * 10'i32 + int32(int(digitChar) - firstDigitValue)
    inputPos += 1

proc solve() =
  let testCaseCount = int(nextInt())
  if inputDone and testCaseCount == 0:
    return
  for caseIndex in 0 ..< testCaseCount:
    let serviceCount = int(nextInt())
    if inputDone and serviceCount == 0:
      break
    var tailCount = 0
    for serviceIndex in 0 ..< serviceCount:
      let eastStation = nextInt()
      if tailCount == 0 or eastStation < tailValues[tailCount - 1]:
        tailValues[tailCount] = eastStation
        tailCount += 1
      else:
        var lowIndex = 0
        var span = tailCount
        while span > 1:
          let halfStep = span shr 1
          let probeIndex = lowIndex + halfStep
          let isGreater = int(tailValues[probeIndex] > eastStation)
          lowIndex += halfStep * isGreater
          span -= halfStep
        lowIndex += int(tailValues[lowIndex] > eastStation)
        tailValues[lowIndex] = eastStation
    outputBuffer.add $tailCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
