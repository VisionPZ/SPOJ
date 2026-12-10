{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const initialBufferBytes = 1 shl 16
const letterCount = 26
const firstLetterCode = 97

var inputData = newString(initialBufferBytes)
var inputLength = 0
while true:
  if inputLength == inputData.len:
    inputData.setLen inputData.len * 2
  let bytesRead = stdin.readBuffer(addr inputData[inputLength], inputData.len - inputLength)
  if bytesRead <= 0:
    break
  inputLength += bytesRead
inputData.setLen inputLength

var outputBuffer = ""

if inputLength > 0:
  let inputBytes = cast[ptr UncheckedArray[char]](addr inputData[0])
  var firstLetterCounts: array[letterCount, int]
  var secondLetterCounts: array[letterCount, int]
  var pairPhase = 0
  var scanPos = 0
  while scanPos <= inputLength:
    var lineEnd = scanPos
    while lineEnd < inputLength and inputBytes[lineEnd] != '\n':
      lineEnd += 1
    if lineEnd == inputLength and scanPos == inputLength:
      break
    var contentEnd = lineEnd
    if contentEnd > scanPos and inputBytes[contentEnd - 1] == '\r':
      contentEnd -= 1
    if pairPhase == 0:
      for letterIndex in 0 ..< letterCount:
        firstLetterCounts[letterIndex] = 0
      for position in scanPos ..< contentEnd:
        let letterOffset = int(inputBytes[position]) - firstLetterCode
        if letterOffset >= 0 and letterOffset < letterCount:
          firstLetterCounts[letterOffset] += 1
      pairPhase = 1
    else:
      for letterIndex in 0 ..< letterCount:
        secondLetterCounts[letterIndex] = 0
      for position in scanPos ..< contentEnd:
        let letterOffset = int(inputBytes[position]) - firstLetterCode
        if letterOffset >= 0 and letterOffset < letterCount:
          secondLetterCounts[letterOffset] += 1
      for letterIndex in 0 ..< letterCount:
        let sharedCount = min(firstLetterCounts[letterIndex], secondLetterCounts[letterIndex])
        for repeatIndex in 0 ..< sharedCount:
          outputBuffer.add chr(firstLetterCode + letterIndex)
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
      pairPhase = 0
    scanPos = lineEnd + 1

stdout.write outputBuffer
