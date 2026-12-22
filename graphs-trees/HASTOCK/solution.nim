{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const maxStocks = 16
const maxPoints = 25

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var prices: array[maxStocks, array[maxPoints, int]]
var below: array[maxStocks, array[maxStocks, bool]]

proc augment(stock: int, stockCount: int, matchedTo: var array[maxStocks, int],
             visited: var array[maxStocks, bool]): bool =
  for other in 0..<stockCount:
    if below[stock][other] and not visited[other]:
      visited[other] = true
      if matchedTo[other] == -1 or
          augment(matchedTo[other], stockCount, matchedTo, visited):
        matchedTo[other] = stock
        return true
  return false

let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for caseIndex in 1..caseCount:
  let stockCount = nextInt(inputData, scanPos)
  let pointCount = nextInt(inputData, scanPos)
  for stock in 0..<stockCount:
    for point in 0..<pointCount:
      prices[stock][point] = nextInt(inputData, scanPos)
  for upper in 0..<stockCount:
    for lower in 0..<stockCount:
      var ordered = upper != lower
      var point = 0
      while ordered and point < pointCount:
        if prices[lower][point] >= prices[upper][point]:
          ordered = false
        point += 1
      below[lower][upper] = ordered
  var matchedTo: array[maxStocks, int]
  for index in 0..<stockCount:
    matchedTo[index] = -1
  var matchCount = 0
  for stock in 0..<stockCount:
    var visited: array[maxStocks, bool]
    if augment(stock, stockCount, matchedTo, visited):
      matchCount += 1
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ": "
  outputBuffer.add $(stockCount - matchCount)
  outputBuffer.add '\n'
stdout.write outputBuffer
