{.push checks: off.}
{.passC: "-O3".}

const displayWidth = 7
const errorMessage = "ERROR"
const digitChars = "0123456789ABCDEF"

proc digitValue(ch: char): int =
  if ch >= '0' and ch <= '9':
    return int(ch) - 48
  return int(ch) - 65 + 10

var
  outputBuffer = ""
  line: string

while stdin.readLine(line):
  var scanPos = 0
  var tokenCount = 0
  var numberStr = ""
  var fromBase = 0
  var toBase = 0
  while scanPos < line.len:
    while scanPos < line.len and (line[scanPos] == ' ' or line[scanPos] == '\t'):
      scanPos = scanPos + 1
    if scanPos >= line.len:
      break
    var tokenStart = scanPos
    while scanPos < line.len and not (line[scanPos] == ' ' or line[scanPos] == '\t'):
      scanPos = scanPos + 1
    var tokenEnd = scanPos
    if tokenCount == 0:
      numberStr = line[tokenStart ..< tokenEnd]
      tokenCount = 1
    elif tokenCount == 1:
      var value = 0
      for idx in tokenStart ..< tokenEnd:
        value = value * 10 + int(line[idx]) - 48
      fromBase = value
      tokenCount = 2
    elif tokenCount == 2:
      var value = 0
      for idx in tokenStart ..< tokenEnd:
        value = value * 10 + int(line[idx]) - 48
      toBase = value
      tokenCount = 3
  var intValue = 0
  for idx in 0 ..< numberStr.len:
    intValue = intValue * fromBase + digitValue(numberStr[idx])
  var digitCount = 0
  var tempValue = intValue
  if tempValue == 0:
    digitCount = 1
  else:
    while tempValue > 0:
      digitCount = digitCount + 1
      tempValue = tempValue div toBase
  if digitCount > displayWidth:
    for idx in 0 ..< displayWidth - errorMessage.len:
      outputBuffer = outputBuffer & " "
    outputBuffer = outputBuffer & errorMessage & "\n"
  else:
    for idx in 0 ..< displayWidth - digitCount:
      outputBuffer = outputBuffer & " "
    var converted = newString(digitCount)
    tempValue = intValue
    for idx in countdown(digitCount - 1, 0):
      converted[idx] = digitChars[tempValue mod toBase]
      tempValue = tempValue div toBase
    outputBuffer = outputBuffer & converted & "\n"

stdout.write(outputBuffer)