{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
  whitespaceCeiling = 32

proc readAllInput(): string =
  result = newString(readChunkBytes)
  var totalBytes = 0
  while true:
    if totalBytes == result.len:
      result.setLen(result.len * 2)
    let spaceLeft = result.len - totalBytes
    let bytesRead = stdin.readBuffer(addr result[totalBytes], spaceLeft)
    if bytesRead == 0:
      break
    totalBytes += bytesRead
  result.setLen(totalBytes)

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength and int(inputData[scanPos]) <= whitespaceCeiling:
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    inc scanPos
  value

proc minCliqueSize(nodeCount, edgeCount: int64): int64 =
  let doubleMissing = nodeCount * (nodeCount - 1) - 2 * edgeCount
  let groupSize = doubleMissing div nodeCount + 1
  let denominator = groupSize * (groupSize + 1)
  let numerator = 2 * groupSize * nodeCount - doubleMissing
  (numerator + denominator - 1) div denominator

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 1..caseCount:
    let nodeCount = nextInt64(inputData, scanPos)
    let edgeCount = nextInt64(inputData, scanPos)
    let cliqueSize = minCliqueSize(nodeCount, edgeCount)
    outputBuffer.add($cliqueSize)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
