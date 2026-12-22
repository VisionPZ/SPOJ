{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  MaxDigitCount = 1000
  DigitZeroCode = ord('0')
  DigitValues = [1, 3, 7, 9]
  PackedLastDigits = "3bwtY5EwPESULDZ5mW7+Ol/NxHz8H3zY/cvthit/jRRN95NGUc6SILhfb8nDZeKPWvQpHtw3ycyoLoH1h94ZQ5VC08DNcNtpjQSyEzlKyjj0vTp4AHe6cFyLovbFjzx0NZfyC+MLeaq8vjMiyUl7VV1gv9kaC+aSQWp+OoGLav0pbP395LuQOyBxepBWFEps4plwkxd1HC9OVf92KzRldLFD+tSAT7LfArwCNc+qdhZyZ+CR8XN0FW5VssLaiRWZDvP+mCDCCox53Ce9bH15cyyjEXY90/e1hhHKTpCtUBFn4f6DEtIk6BKl+lgo4lSGYFfI4ESYuMX5g"

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  prefixSums: array[MaxDigitCount + 1, int]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc readNextInt(value: var int): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10 + (ord(inputData[scanPos]) - DigitZeroCode)
    inc scanPos
  value = acc
  return true

proc decodeCode(symbol: char): int =
  if symbol >= '0' and symbol <= '9':
    return ord(symbol) - ord('0')
  if symbol >= 'A' and symbol <= 'Z':
    return ord(symbol) - ord('A') + 10
  if symbol >= 'a' and symbol <= 'z':
    return ord(symbol) - ord('a') + 36
  if symbol == '+':
    return 62
  return 63

proc buildPrefixSums() =
  prefixSums[0] = 0
  prefixSums[1] = 2
  var digitIndex = 2
  for charIndex in 0..<PackedLastDigits.len:
    let packedValue = decodeCode(PackedLastDigits[charIndex])
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[(packedValue shr 4) and 3]
    inc digitIndex
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[(packedValue shr 2) and 3]
    inc digitIndex
    prefixSums[digitIndex] = prefixSums[digitIndex - 1] + DigitValues[packedValue and 3]
    inc digitIndex

proc solve() =
  buildPrefixSums()
  inputData = readAllStdin()
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1..testCaseCount:
    var leftBound = 0
    var rightBound = 0
    if not readNextInt(leftBound) or not readNextInt(rightBound):
      break
    outputBuffer.add($(prefixSums[rightBound] - prefixSums[leftBound - 1]))
    outputBuffer.add('\n')
    if outputBuffer.len >= FlushBlockBytes:
      flushOutput()
  flushOutput()

solve()
