{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const scaleFactor = 1000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextScaled(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var whole: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    whole = whole * 10 + int64(ord(data[pos]) - firstDigitValue)
    inc pos
  var fraction: int64 = 0
  if pos < data.len and data[pos] == '.':
    inc pos
    var place: int64 = 100
    while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
      if place > 0:
        fraction = fraction + int64(ord(data[pos]) - firstDigitValue) * place
        place = place div 10
      inc pos
  result = whole * scaleFactor + fraction

proc canClose(wireLengths: var seq[int64]): bool =
  let wireCount = wireLengths.len
  for outer in 1 .. wireCount - 1:
    let current = wireLengths[outer]
    var inner = outer - 1
    while inner >= 0 and wireLengths[inner] > current:
      wireLengths[inner + 1] = wireLengths[inner]
      dec inner
    wireLengths[inner + 1] = current
  var smallerSum: int64 = 0
  for index in 0 .. wireCount - 1:
    if index > 0 and smallerSum >= wireLengths[index]:
      return true
    smallerSum = smallerSum + wireLengths[index]
  return false

var wireLengths: seq[int64] = @[]
var outputBuffer = ""
while true:
  let wireCount = int(nextScaled(inputData, scanPos) div scaleFactor)
  if wireCount <= 0:
    break
  wireLengths.setLen 0
  for _ in 0 .. wireCount - 1:
    wireLengths.add nextScaled(inputData, scanPos)
  if canClose(wireLengths):
    outputBuffer.add "YES\n"
  else:
    outputBuffer.add "NO\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
