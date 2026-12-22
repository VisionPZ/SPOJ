{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const maxCities = 300

var distanceTable: array[maxCities * maxCities, int64]
var inputData = ""
var inputLine = ""

while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let cityCount = nextInt(inputData, scanPos)
for cityIndex in 0..<cityCount:
  for otherCity in 0..<cityCount:
    distanceTable[cityIndex * cityCount + otherCity] = int64(nextInt(inputData, scanPos))

for midCity in 0..<cityCount:
  let midRow = midCity * cityCount
  for fromCity in 0..<cityCount:
    let fromRow = fromCity * cityCount
    let viaMid = distanceTable[fromRow + midCity]
    for toCity in 0..<cityCount:
      let candidate = viaMid + distanceTable[midRow + toCity]
      if candidate < distanceTable[fromRow + toCity]:
        distanceTable[fromRow + toCity] = candidate

var totalSum: int64 = 0
for fromCity in 0..<cityCount:
  let fromRow = fromCity * cityCount
  for toCity in (fromCity + 1)..<cityCount:
    totalSum += distanceTable[fromRow + toCity]

let queryCount = nextInt(inputData, scanPos)
for _ in 0..<queryCount:
  let newRoadFrom = nextInt(inputData, scanPos) - 1
  let newRoadTo = nextInt(inputData, scanPos) - 1
  let newRoadLength = int64(nextInt(inputData, scanPos))
  let directIndex = newRoadFrom * cityCount + newRoadTo
  if newRoadLength < distanceTable[directIndex]:
    let toRow = newRoadTo * cityCount
    let fromRowEdge = newRoadFrom * cityCount
    for leftCity in 0..<cityCount:
      let leftRow = leftCity * cityCount
      for rightCity in (leftCity + 1)..<cityCount:
        let pairIndex = leftRow + rightCity
        let oldValue = distanceTable[pairIndex]
        var newValue = oldValue
        let throughFrom = distanceTable[leftRow + newRoadFrom] + newRoadLength + distanceTable[toRow + rightCity]
        if throughFrom < newValue:
          newValue = throughFrom
        let throughTo = distanceTable[leftRow + newRoadTo] + newRoadLength + distanceTable[fromRowEdge + rightCity]
        if throughTo < newValue:
          newValue = throughTo
        if newValue < oldValue:
          totalSum += newValue - oldValue
          distanceTable[pairIndex] = newValue
          distanceTable[rightCity * cityCount + leftCity] = newValue
  appendOutput($totalSum)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
