{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  minUsernameLength = 5
  asciiCarriage = '\r'
  asciiNewline = '\n'
  asciiAt = '@'
  asciiDot = '.'
  asciiUnderscore = '_'
  asciiSpace = ' '
  asciiTab = '\t'

proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = newStringOfCap(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead == 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)

proc isAlphaNum(currentChar: char): bool {.inline.} =
  (currentChar >= 'a' and currentChar <= 'z') or
    (currentChar >= 'A' and currentChar <= 'Z') or
    (currentChar >= '0' and currentChar <= '9')

proc isUsernameChar(currentChar: char): bool {.inline.} =
  isAlphaNum(currentChar) or currentChar == asciiDot or currentChar == asciiUnderscore

proc matchSuffixLength(text: string, startPos: int, lineEnd: int): int {.inline.} =
  let remaining = lineEnd - startPos
  if remaining >= 4 and text[startPos] == asciiDot:
    let firstLetter = text[startPos + 1]
    if firstLetter == 'c':
      if text[startPos + 2] == 'o' and text[startPos + 3] == 'm':
        return 4
      if remaining >= 6 and
          text[startPos + 2] == 'o' and
          text[startPos + 3] == asciiDot and
          text[startPos + 4] == 'i' and
          text[startPos + 5] == 'n':
        return 6
    elif firstLetter == 'o':
      if text[startPos + 2] == 'r' and text[startPos + 3] == 'g':
        return 4
    elif firstLetter == 'e':
      if text[startPos + 2] == 'd' and text[startPos + 3] == 'u':
        return 4
  return 0

proc appendRange(target: var string, source: string, startPos: int, endPos: int) {.inline.} =
  let rangeLen = endPos - startPos
  let prevLength = target.len
  target.setLen(prevLength + rangeLen)
  copyMem(addr target[prevLength], unsafeAddr source[startPos], rangeLen)

proc flushIfFull(outputBuffer: var string) {.inline.} =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc parseTestCount(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and (
      inputData[scanPos] == asciiSpace or
      inputData[scanPos] == asciiTab or
      inputData[scanPos] == asciiCarriage or
      inputData[scanPos] == asciiNewline):
    inc scanPos
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    result = result * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  while scanPos < inputLen and inputData[scanPos] != asciiNewline:
    inc scanPos
  if scanPos < inputLen and inputData[scanPos] == asciiNewline:
    inc scanPos

proc solve() =
  let inputData = readAllStdin()
  let inputLen = inputData.len
  var scanPos = 0
  let testCount = parseTestCount(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var matchStarts: seq[int] = @[]
  var matchEnds: seq[int] = @[]

  for caseNumber in 1..testCount:
    let lineStart = scanPos
    while scanPos < inputLen and inputData[scanPos] != asciiNewline:
      inc scanPos
    var lineEnd = scanPos
    if scanPos < inputLen and inputData[scanPos] == asciiNewline:
      inc scanPos
    while lineEnd > lineStart and inputData[lineEnd - 1] == asciiCarriage:
      dec lineEnd

    matchStarts.setLen 0
    matchEnds.setLen 0
    var minStart = lineStart
    var searchPos = lineStart

    while searchPos < lineEnd:
      if inputData[searchPos] != asciiAt:
        inc searchPos
        continue
      let atPos = searchPos
      var prefixEnd = atPos + 1
      while prefixEnd < lineEnd and isAlphaNum(inputData[prefixEnd]):
        inc prefixEnd
      let suffixLen = if prefixEnd > atPos + 1: matchSuffixLength(inputData, prefixEnd, lineEnd) else: 0
      if suffixLen == 0:
        searchPos = prefixEnd
        continue
      var rawStart = atPos
      while rawStart > minStart and isUsernameChar(inputData[rawStart - 1]):
        dec rawStart
      var userStart = rawStart
      while userStart < atPos and not isAlphaNum(inputData[userStart]):
        inc userStart
      if atPos - userStart >= minUsernameLength:
        let matchEnd = prefixEnd + suffixLen
        matchStarts.add userStart
        matchEnds.add matchEnd
        minStart = matchEnd
        searchPos = matchEnd
      else:
        searchPos = prefixEnd

    outputBuffer.add "Case #"
    outputBuffer.add $caseNumber
    outputBuffer.add ": "
    outputBuffer.add $matchStarts.len
    outputBuffer.add asciiNewline
    flushIfFull(outputBuffer)

    for matchIndex in 0..<matchStarts.len:
      appendRange(outputBuffer, inputData, matchStarts[matchIndex], matchEnds[matchIndex])
      outputBuffer.add asciiNewline
      flushIfFull(outputBuffer)

  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
