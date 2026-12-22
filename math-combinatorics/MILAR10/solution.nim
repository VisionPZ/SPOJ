{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '

var scanPos = 0

proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  var sign = 1
  if scanPos < inputData.len and inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value

proc greatestCommonDivisor(left: int, right: int): int =
  var first = left
  var second = right
  while second != 0:
    let remainder = first mod second
    first = second
    second = remainder
  first

var outputBuffer = ""
const flushBlockBytes = 1 shl 16

while true:
  let teleporterCount = nextInt()
  let queryCount = nextInt()
  if teleporterCount == 0 and queryCount == 0:
    break
  var basePosition = 0
  var positionGcd = 0
  for index in 0..<teleporterCount:
    let position = nextInt()
    if index == 0:
      basePosition = position
    else:
      positionGcd = greatestCommonDivisor(positionGcd, abs(position - basePosition))
  for _ in 0..<queryCount:
    let startStation = nextInt()
    let destinationStation = nextInt()
    var reachable = false
    if positionGcd == 0:
      reachable = destinationStation == startStation or
                  destinationStation == 2 * basePosition - startStation
    else:
      let period = 2 * positionGcd
      reachable = (destinationStation - startStation) mod period == 0 or
                  (destinationStation - (2 * basePosition - startStation)) mod period == 0
    if reachable:
      outputBuffer.add 'Y'
    else:
      outputBuffer.add 'N'
    outputBuffer.add ' '
  if queryCount > 0:
    outputBuffer[^1] = '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
