{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  zeroDigitCode = 48

proc readAllInput(): string =
  result = newStringOfCap(flushBlockBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + bytesRead)
    copyMem(addr result[oldLength], addr readChunk[0], bytesRead)

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let currentChar = inputData[scanPos]
    if (currentChar >= '0' and currentChar <= '9') or currentChar == '-':
      break
    inc scanPos
  var isNegative = false
  if scanPos < dataLength and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - zeroDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit.int64
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos).int
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    let bookCount = nextInt64(inputData, scanPos).int
    let targetRank = nextInt64(inputData, scanPos)
    let wantEvenIndex = (bookCount and 1) == 0
    var previousPos: int64 = 1
    var nimXor: int64 = 0
    for bookIndex in 0 ..< bookCount:
      let currentPos = nextInt64(inputData, scanPos)
      if bookIndex < bookCount - 1:
        let indexIsEven = (bookIndex and 1) == 0
        if indexIsEven == wantEvenIndex:
          nimXor = nimXor xor (currentPos - previousPos)
      previousPos = currentPos
    var firstGap = targetRank
    if nimXor > 0 and targetRank >= nimXor:
      firstGap = targetRank + 1
    let secondGap = firstGap xor nimXor
    outputBuffer.add($firstGap)
    outputBuffer.add(' ')
    outputBuffer.add($secondGap)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
