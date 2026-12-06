{.push checks: off.}
{.passC: "-O3".}

import tables

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const minutesPerDay = 1440
const dayBuckets = 1440
const unreachableTime = 1000000000

type Leg = object
  departureTime: int
  arrivalTime: int
  fromCity: int
  toCity: int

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

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos ..< pos]

proc parseClock(token: string): int =
  var value = 0
  for character in token:
    if character >= '0' and character <= '9':
      value = value * 10 + int(character) - firstDigitValue
  return value

proc paddedClock(value: int): string =
  result = "0000"
  var remaining = value
  for position in 0 .. 3:
    result[3 - position] = char(firstDigitValue + remaining mod 10)
    remaining = remaining div 10

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let scenarioCount = nextInt(inputData, scanPos)

for scenarioIndex in 1 .. scenarioCount:
  let cityCount = nextInt(inputData, scanPos)
  var cityIndex = initTable[string, int]()
  for cityNumber in 0 ..< cityCount:
    let cityName = nextToken(inputData, scanPos)
    cityIndex[cityName] = cityNumber

  var legsByDeparture = newSeq[seq[Leg]](dayBuckets)
  for bucketNumber in 0 ..< dayBuckets:
    legsByDeparture[bucketNumber] = newSeq[Leg](0)

  let trainCount = nextInt(inputData, scanPos)
  for trainNumber in 0 ..< trainCount:
    let stopCount = nextInt(inputData, scanPos)
    var stopTimes = newSeq[int](stopCount)
    var stopCities = newSeq[int](stopCount)
    for stopNumber in 0 ..< stopCount:
      stopTimes[stopNumber] = parseClock(nextToken(inputData, scanPos))
      stopCities[stopNumber] = cityIndex[nextToken(inputData, scanPos)]
    for stopNumber in 0 ..< stopCount - 1:
      let departureTime = stopTimes[stopNumber]
      let arrivalTime = stopTimes[stopNumber + 1]
      if departureTime >= minutesPerDay or arrivalTime >= minutesPerDay or arrivalTime < departureTime:
        continue
      var connection = Leg(departureTime: departureTime, arrivalTime: arrivalTime,
                           fromCity: stopCities[stopNumber], toCity: stopCities[stopNumber + 1])
      legsByDeparture[departureTime].add connection

  let earliestDeparture = parseClock(nextToken(inputData, scanPos))
  let startCityName = nextToken(inputData, scanPos)
  let destinationCityName = nextToken(inputData, scanPos)
  let startCity = cityIndex[startCityName]
  let destinationCity = cityIndex[destinationCityName]

  var earliestArrival = newSeq[int](cityCount)
  for cityNumber in 0 ..< cityCount:
    earliestArrival[cityNumber] = unreachableTime
  earliestArrival[startCity] = earliestDeparture

  for departureTime in earliestDeparture ..< minutesPerDay:
    for connection in legsByDeparture[departureTime]:
      if earliestArrival[connection.fromCity] <= departureTime and
         connection.arrivalTime < earliestArrival[connection.toCity]:
        earliestArrival[connection.toCity] = connection.arrivalTime

  appendOutput("Scenario " & $scenarioIndex & "\n")
  if earliestArrival[destinationCity] == unreachableTime:
    appendOutput("No connection\n")
  else:
    let destinationArrival = earliestArrival[destinationCity]
    var latestConnection = newSeq[int](cityCount)
    for cityNumber in 0 ..< cityCount:
      latestConnection[cityNumber] = -1
    latestConnection[destinationCity] = destinationArrival

    var connectionsChanged = true
    while connectionsChanged:
      connectionsChanged = false
      for departureTime in 0 ..< minutesPerDay:
        for connection in legsByDeparture[departureTime]:
          if connection.arrivalTime <= latestConnection[connection.toCity] and
             departureTime > latestConnection[connection.fromCity]:
            latestConnection[connection.fromCity] = departureTime
            connectionsChanged = true

    appendOutput("Departure " & paddedClock(latestConnection[startCity]) & " " & startCityName & "\n")
    appendOutput("Arrival   " & paddedClock(destinationArrival) & " " & destinationCityName & "\n")
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
