{.push checks: off.}
{.passC: "-O3".}

const
  Modulus = 1000000007'i64
  ChunkSize = 1 shl 18

proc readAllInput(): string =
  result = ""
  var chunk = newString(ChunkSize)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], ChunkSize)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr chunk[0], bytesRead)

proc parseNodeCount(inputData: string): int64 =
  var cursor = 0
  let totalLen = inputData.len
  while cursor < totalLen and inputData[cursor] <= ' ':
    inc cursor
  var nodeCount = 0'i64
  while cursor < totalLen and inputData[cursor] >= '0' and inputData[cursor] <= '9':
    nodeCount = nodeCount * 10'i64 + int64(ord(inputData[cursor]) - ord('0'))
    inc cursor
  result = nodeCount

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendValueLine(outputBuffer: var string, value: int64) =
  var digits: array[32, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0'i64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'i64:
      digits[digitCount] = char(ord('0') + int(remaining mod 10'i64))
      remaining = remaining div 10'i64
      inc digitCount
  if outputBuffer.len + digitCount + 1 >= ChunkSize:
    flushBuffer(outputBuffer)
  for index in countdown(digitCount - 1, 0):
    outputBuffer.add(digits[index])
  outputBuffer.add('\n')

proc countTopologies(nodeCount: int64): int64 =
  var factorial = 1'i64
  var factor = 2'i64
  while factor < nodeCount:
    factorial = (factorial * factor) mod Modulus
    inc factor
  result = (factorial * factorial) mod Modulus

proc main() =
  let inputData = readAllInput()
  let nodeCount = parseNodeCount(inputData)
  var outputBuffer = newStringOfCap(ChunkSize)
  appendValueLine(outputBuffer, countTopologies(nodeCount))
  flushBuffer(outputBuffer)

main()
