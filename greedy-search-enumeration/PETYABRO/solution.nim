{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const infiniteDistance = 2305843009213693951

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
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let cityCount = nextInt(inputData, scanPos)
let roadCount = nextInt(inputData, scanPos)

var isMilkman = newSeq[int](cityCount)
for cityIndex in 0 .. cityCount - 1:
  isMilkman[cityIndex] = nextInt(inputData, scanPos)

var firstNeighbour = newSeq[int](cityCount)
for cityIndex in 0 .. cityCount - 1:
  firstNeighbour[cityIndex] = -1
var neighbourCity = newSeq[int](2 * roadCount)
var neighbourCost = newSeq[int](2 * roadCount)
var nextNeighbour = newSeq[int](2 * roadCount)

for roadIndex in 0 .. roadCount - 1:
  let firstCity = nextInt(inputData, scanPos) - 1
  let secondCity = nextInt(inputData, scanPos) - 1
  let repairCost = nextInt(inputData, scanPos)

  neighbourCity[2 * roadIndex] = secondCity
  neighbourCost[2 * roadIndex] = repairCost
  nextNeighbour[2 * roadIndex] = firstNeighbour[firstCity]
  firstNeighbour[firstCity] = 2 * roadIndex

  neighbourCity[2 * roadIndex + 1] = firstCity
  neighbourCost[2 * roadIndex + 1] = repairCost
  nextNeighbour[2 * roadIndex + 1] = firstNeighbour[secondCity]
  firstNeighbour[secondCity] = 2 * roadIndex + 1

var shortestDistance = newSeq[int64](cityCount)
for cityIndex in 0 .. cityCount - 1:
  shortestDistance[cityIndex] = infiniteDistance

var heapCities = newSeq[int]()
var heapDistances = newSeq[int64]()

proc heapPush(cityIndex: int, distanceValue: int64) =
  heapCities.add cityIndex
  heapDistances.add distanceValue
  var childIndex = heapCities.len - 1
  while childIndex > 0:
    let parentIndex = (childIndex - 1) div 2
    if heapDistances[parentIndex] <= heapDistances[childIndex]:
      break
    swap heapDistances[parentIndex], heapDistances[childIndex]
    swap heapCities[parentIndex], heapCities[childIndex]
    childIndex = parentIndex

proc heapPop(): (int, int64) =
  let poppedCity = heapCities[0]
  let poppedDistance = heapDistances[0]
  let lastCity = heapCities[heapCities.len - 1]
  let lastDistance = heapDistances[heapDistances.len - 1]
  heapCities.setLen(heapCities.len - 1)
  heapDistances.setLen(heapDistances.len - 1)
  if heapCities.len > 0:
    heapCities[0] = lastCity
    heapDistances[0] = lastDistance
    var parentIndex = 0
    while true:
      let leftChild = 2 * parentIndex + 1
      if leftChild >= heapCities.len:
        break
      let rightChild = leftChild + 1
      var smallerChild = leftChild
      if rightChild < heapCities.len and heapDistances[rightChild] < heapDistances[leftChild]:
        smallerChild = rightChild
      if heapDistances[parentIndex] <= heapDistances[smallerChild]:
        break
      swap heapDistances[parentIndex], heapDistances[smallerChild]
      swap heapCities[parentIndex], heapCities[smallerChild]
      parentIndex = smallerChild
  return (poppedCity, poppedDistance)

for cityIndex in 0 .. cityCount - 1:
  if isMilkman[cityIndex] == 1:
    shortestDistance[cityIndex] = 0
    heapPush(cityIndex, 0)

while heapCities.len > 0:
  let (cityIndex, distanceValue) = heapPop()
  if distanceValue != shortestDistance[cityIndex]:
    continue
  var edgeIndex = firstNeighbour[cityIndex]
  while edgeIndex != -1:
    let neighbour = neighbourCity[edgeIndex]
    let candidate = distanceValue + int64(neighbourCost[edgeIndex])
    if candidate < shortestDistance[neighbour]:
      shortestDistance[neighbour] = candidate
      heapPush(neighbour, candidate)
    edgeIndex = nextNeighbour[edgeIndex]

var totalCost: int64 = 0
var impossible = false
for cityIndex in 0 .. cityCount - 1:
  if isMilkman[cityIndex] == 1:
    continue
  if shortestDistance[cityIndex] >= infiniteDistance:
    impossible = true
    break
  var bestEdgeCost = infiniteDistance
  var edgeIndex = firstNeighbour[cityIndex]
  while edgeIndex != -1:
    let neighbour = neighbourCity[edgeIndex]
    let edgeCost = int64(neighbourCost[edgeIndex])
    if shortestDistance[neighbour] + edgeCost == shortestDistance[cityIndex] and
       edgeCost < bestEdgeCost:
      bestEdgeCost = edgeCost
    edgeIndex = nextNeighbour[edgeIndex]
  if bestEdgeCost >= infiniteDistance:
    impossible = true
    break
  totalCost += bestEdgeCost

if impossible:
  appendOutput("impossible\n")
else:
  appendOutput($totalCost)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
