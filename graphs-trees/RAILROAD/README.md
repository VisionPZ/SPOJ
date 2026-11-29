# RAILROAD — Railroads (SPOJ)

<https://www.spoj.com/problems/RAILROAD/>

## Problem

Given train schedules with stops at named cities, find the earliest arrival at the destination. Among journeys that arrive that early, choose the one that departs last. A connection is valid only when every train boarded leaves no earlier than the arrival of the previous one, all on the same day.

Input: a scenario count, then for each scenario the city names, the trains with their timed stops, an earliest starting time, the start city, and the destination city. Output: `Scenario i`, then a zero-padded departure and arrival with city names, or `No connection`, then a blank line.

The bounds from the statement:

| Item | Bound |
|---|---|
| Cities `C` | 1 < C ≤ 100 |
| Trains `T` | at most 1000 |
| Stops per train `t_i` | at most 100 |
| Times | four digits, same day, arrival after departure |
| Judge limit | 0.523 s, 1536 MB |

Time buckets and city count drive the design.

The sample case:

```
2
3
Hamburg
Frankfurt
Darmstadt
3
2
0949 Hamburg
1006 Frankfurt
2
1325 Hamburg
1550 Darmstadt
2
1205 Frankfurt
1411 Darmstadt
0800
Hamburg
Darmstadt
2
Paris
Tokyo
1
2
0100 Paris
2300 Tokyo
0800
Paris
Tokyo
```

```
Scenario 1
Departure 0949 Hamburg
Arrival   1411 Darmstadt

Scenario 2
No connection

```

The blank line closes every scenario.

## Idea

Read the timetable as a set of timed legs, then sweep the clock twice. Use two passes over the day. The first finds when each city can first be reached. The second walks backward to find the latest departure.

Every leg is a pair of stops on one train. Forward sweep considers a leg only after its departure time, so it relaxes arrival times in clock order. Backward sweep repeats relaxation until no city improves, then the start city holds the latest possible departure. Transfers cost zero minutes, so waiting at a station is always allowed.

Each case sweeps at most 1440 minute buckets and all legs once per pass. Enumerating all journeys by hand would be exponential, while the two sweeps touch each leg a bounded number of times.

Two clock sweeps replace the whole journey search.

## Why It Works

1. A traveller reaching a city by time `t` may board any leg departing at or after `t`.
2. The forward sweep processes legs in departure order, so when a leg is seen its source already holds its earliest reachable time.
3. Repeating the backward relaxation preserves the latest departure that can still reach the destination by its chosen arrival time.
4. City-to-city indices are stored in a table, so names never enter the time loops.
5. Times that cross midnight cannot form a same-day connection, so they are dropped.

The terms of the computation:

| Term | Meaning |
|---|---|
| `legsByDeparture` | legs grouped by departure minute |
| `earliestArrival` | earliest minute each city can be reached |
| `destinationArrival` | earliest arrival at the destination |
| `latestConnection` | latest departure that still reaches the arrival target |
| `paddedClock` | four-digit timestamp with leading zeroes |

Only arrival times enter the scoring loops.

Sample scenario 1 has legs Hamburg 0949 to Frankfurt 1006, Frankfurt 1205 to Darmstadt 1411, and a direct Hamburg 1325 to Darmstadt 1550. The forward sweep reaches Darmstadt at 1411 through Frankfurt. The backward sweep keeps departure 0949 at Hamburg, since the later direct train arrives after 1411. Scenario 2 has only a 0100 train, earlier than the 0800 start, so there is no connection.

## Code

**Constants and reader.** The input buffer and scanners handle both numbers and names.

```nim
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
```

`nextToken` slices the shared buffer instead of copying substrings. `parseClock` skips the colon case entirely because the input format has none. Times become minutes from 0000.

**Timestamp writer.** Four digits are written directly into a reused string.

```nim
proc paddedClock(value: int): string =
  result = "0000"
  var remaining = value
  for position in 0 .. 3:
    result[3 - position] = char(firstDigitValue + remaining mod 10)
    remaining = remaining div 10
```

The loop fills digits from right to left. `mod` and `div` keep every character in range.

**Buffered writer.** One string collects every scenario before a write.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`flushBlockBytes` is 256 KiB. `setLen 0` reuses the allocation.

**Driver.** Each scenario builds legs, sweeps forward, then sweeps backward.

```nim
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
```

The five-zero sentinel does not appear here; this input always starts with a scenario count. The forward sweep starts at `earliestDeparture`, so earlier legs cannot be boarded. The backward loop stops when no city improves, and the final write covers the tail.

## Complexity

The work splits into three phases.

| Phase | Time | Space |
|---|---|---|
| Parse and bucket legs | one pass over stop pairs | legs plus minute buckets |
| Forward and backward sweeps | proportional to legs and day buckets | one arrival value per city |
| Output write | one write per 256 KiB block | block buffer |

Each sweep is linear in the number of legs plus 1440 buckets.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(total stops + 1440 times legs) per scenario |
| Space | O(total stops + cities + 1440) |

Enumerating every journey would cost exponential time; the two sweeps touch each leg a bounded number of times.
