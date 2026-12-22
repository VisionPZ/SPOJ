{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const zeroDigitValue = 48

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - zeroDigitValue
    inc pos
  value

var orders: seq[int] = @[]
var positions: seq[int] = @[]
while true:
  let queryOrder = nextInt(inputData, scanPos)
  let queryPosition = nextInt(inputData, scanPos)
  if queryOrder == 0 and queryPosition == 0:
    break
  orders.add queryOrder
  positions.add queryPosition

var largestOrder = 0
for queryOrder in orders:
  if queryOrder > largestOrder:
    largestOrder = queryOrder

var totient = newSeq[int32](largestOrder + 1)
var fareyLength = newSeq[int64](largestOrder + 1)
for value in 2..largestOrder:
  totient[value] = int32(value)
for prime in 2..largestOrder:
  if totient[prime] == int32(prime):
    let primeValue = int32(prime)
    var multiple = prime
    while multiple <= largestOrder:
      totient[multiple] = totient[multiple] - totient[multiple] div primeValue
      multiple += prime
if largestOrder >= 1:
  totient[1] = 1
  fareyLength[0] = 1
  for value in 1..largestOrder:
    fareyLength[value] = fareyLength[value - 1] + int64(totient[value])

var outputBuffer = ""
for index in 0..<orders.len:
  let queryOrder = orders[index]
  let queryPosition = positions[index]
  if queryOrder < 1:
    continue
  var leftNum = 0
  var leftDen = 1
  var rightNum = 1
  var rightDen = queryOrder
  var termIndex = 1
  while termIndex < queryPosition:
    let step = (queryOrder + leftDen) div rightDen
    let nextNum = step * rightNum - leftNum
    let nextDen = step * rightDen - leftDen
    leftNum = rightNum
    leftDen = rightDen
    rightNum = nextNum
    rightDen = nextDen
    inc termIndex
  outputBuffer.add $leftNum
  outputBuffer.add '/'
  outputBuffer.add $leftDen
  outputBuffer.add ' '
  outputBuffer.add $fareyLength[queryOrder]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
