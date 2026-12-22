{.push checks: off.}
{.passC: "-O3".}

const maxDigits = 500
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const lastDigitCode = 57
const baseTen = 10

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
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * baseTen + (code - firstDigitCode)
    inc scanPos
  result = value

proc precomputeSequences(fiveEndingText, sixEndingText: var string) =
  var fiveDigits: array[maxDigits, int]
  fiveDigits[0] = 5
  var runningCarry = 2
  for digitPos in 1 ..< maxDigits:
    var digitSum = runningCarry
    for leftPos in 1 ..< digitPos:
      digitSum = digitSum + fiveDigits[leftPos] * fiveDigits[digitPos - leftPos]
    let currentDigit = digitSum mod baseTen
    fiveDigits[digitPos] = currentDigit
    runningCarry = (digitSum div baseTen) + currentDigit
  fiveEndingText = newString(maxDigits)
  sixEndingText = newString(maxDigits)
  for digitPos in 0 ..< maxDigits:
    let writePos = maxDigits - 1 - digitPos
    let fiveDigit = fiveDigits[digitPos]
    fiveEndingText[writePos] = char(firstDigitCode + fiveDigit)
    let sixDigit = if digitPos == 0: 6 else: 9 - fiveDigit
    sixEndingText[writePos] = char(firstDigitCode + sixDigit)

proc flushOutput(outputBuffer: var string, bufferLen: var int) =
  var sentBytes = 0
  while sentBytes < bufferLen:
    let wroteNow = stdout.writeBuffer(addr outputBuffer[sentBytes], bufferLen - sentBytes)
    if wroteNow <= 0:
      break
    sentBytes = sentBytes + wroteNow
  bufferLen = 0

proc appendByte(outputBuffer: var string, bufferLen: var int, ch: char) =
  if bufferLen >= flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  outputBuffer[bufferLen] = ch
  inc bufferLen

proc appendLiteral(outputBuffer: var string, bufferLen: var int, text: string) =
  let textLen = text.len
  if bufferLen + textLen > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  for offset in 0 ..< textLen:
    outputBuffer[bufferLen + offset] = text[offset]
  bufferLen = bufferLen + textLen

proc appendSlice(outputBuffer: var string, bufferLen: var int,
                 sourceText: string, startPos, count: int) =
  if bufferLen + count > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  for offset in 0 ..< count:
    outputBuffer[bufferLen + offset] = sourceText[startPos + offset]
  bufferLen = bufferLen + count

proc appendInt(outputBuffer: var string, bufferLen: var int, value: int) =
  var reversedDigits: array[16, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    reversedDigits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      reversedDigits[digitCount] = char(firstDigitCode + (remaining mod baseTen))
      remaining = remaining div baseTen
      inc digitCount
  if bufferLen + digitCount > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  var pos = digitCount - 1
  while pos >= 0:
    outputBuffer[bufferLen] = reversedDigits[pos]
    inc bufferLen
    dec pos

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  if caseCount <= 0:
    return
  var fiveEndingText = ""
  var sixEndingText = ""
  precomputeSequences(fiveEndingText, sixEndingText)
  var outputBuffer = newString(flushBlockBytes)
  var bufferLen = 0
  for caseIndex in 1 .. caseCount:
    let digitCount = nextInt(inputData, scanPos)
    appendLiteral(outputBuffer, bufferLen, "Case #")
    appendInt(outputBuffer, bufferLen, caseIndex)
    appendLiteral(outputBuffer, bufferLen, ": ")
    if digitCount == 1:
      appendLiteral(outputBuffer, bufferLen, "0 1 5 6")
    else:
      let startPos = maxDigits - digitCount
      let fiveLead = fiveEndingText[startPos]
      let sixLead = sixEndingText[startPos]
      if fiveLead != '0' and sixLead != '0':
        if fiveLead < sixLead:
          appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
          appendByte(outputBuffer, bufferLen, ' ')
          appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
        else:
          appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
          appendByte(outputBuffer, bufferLen, ' ')
          appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
      elif fiveLead != '0':
        appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
      elif sixLead != '0':
        appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
      else:
        appendLiteral(outputBuffer, bufferLen, "Impossible")
    appendByte(outputBuffer, bufferLen, '\n')
  if bufferLen > 0:
    flushOutput(outputBuffer, bufferLen)

solve()
