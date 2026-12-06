{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextSignedInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] <= ' ': pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value * signValue

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let routeCount = nextSignedInt(inputData, scanPos)
for routeNumber in 1 .. routeCount:
  let stopCount = nextSignedInt(inputData, scanPos)
  var prefixSum = 0
  var minPrefixValue = 0
  var minPrefixIndex = 0
  var bestSum = 0
  var bestStartIndex = 0
  var bestEndIndex = 0
  for stopOffset in 1 ..< stopCount:
    prefixSum += nextSignedInt(inputData, scanPos)
    let candidateSum = prefixSum - minPrefixValue
    let candidateLength = stopOffset - minPrefixIndex
    let bestLength = bestEndIndex - bestStartIndex
    if candidateSum > bestSum or
       (candidateSum == bestSum and candidateSum > 0 and
        (candidateLength > bestLength or
         (candidateLength == bestLength and minPrefixIndex < bestStartIndex))):
      bestSum = candidateSum
      bestStartIndex = minPrefixIndex
      bestEndIndex = stopOffset
    if prefixSum < minPrefixValue:
      minPrefixValue = prefixSum
      minPrefixIndex = stopOffset
  if bestSum > 0:
    outputBuffer.add "The nicest part of route "
    outputBuffer.add $routeNumber
    outputBuffer.add " is between stops "
    outputBuffer.add $(bestStartIndex + 1)
    outputBuffer.add " and "
    outputBuffer.add $(bestEndIndex + 1)
    outputBuffer.add '\n'
  else:
    outputBuffer.add "Route "
    outputBuffer.add $routeNumber
    outputBuffer.add " has no nice parts\n"
stdout.write outputBuffer
outputBuffer.setLen 0
