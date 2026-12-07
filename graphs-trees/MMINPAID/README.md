# MMINPAID — Paid Roads (SPOJ)

<https://www.spoj.com/problems/MMINPAID/>

## Problem

Find the cheapest trip from city 1 to city N. Road i goes from city `a_i` to city `b_i`. Its ticket costs `P_i` when city `c_i` has already been visited, and `R_i` when it has not. The pay city `c_i` can be any city, and it can differ from `a_i`.

A visited pay city is a discount, never a surcharge. When `c_i` is visited, the cheaper of `P_i` and `R_i` is accepted, so the price after a visit is `min(P_i, R_i)`. The stated data has `P_i` at most `R_i`, so this is the same as `P_i`, and a road whose `P_i` is larger still charges `R_i`.

A trip is a walk: roads may be used more than once, and cities may be entered more than once. The input holds one case. The first line gives the city count N and the road count m. Each of the next m lines gives `a_i`, `b_i`, `c_i`, `P_i`, `R_i`. Print the cheapest cost of a walk from city 1 to city N, or `impossible` when no walk exists.

| item | bound |
|---|---|
| cities N | 1 to 10 |
| roads m | 1 to 10 |
| road endpoints and pay city | 1 to N |
| prices P_i and R_i | 0 to 100 |
| judge limit | 1000 ms, 1536 MB |

Two details decide the answer. City 1 is the start, so it counts as visited before the first road. When city 1 is also city N the trip is empty and costs 0.

Sample input:

```
4 5
1 2 1 10 10
2 3 1 30 50
3 4 3 80 80
2 1 2 10 10
1 3 2 10 50
```

Sample output:

```
110
```

## Idea

A visit is a stamp in a passport. Once city `c` carries a stamp, every road that names `c` as its pay city sells the cheaper ticket.

The search runs over states made of the current city and the set of cities already entered. A road costs `min(P_i, R_i)` when `c_i` is in the set and `R_i` otherwise, and the destination joins the set. A search that remembers only the city cannot tell a stamped road from an unstamped one, so it may pay a price that is not on offer.

The visited set is a bitmask over N cities. The table `bestCosts` holds one cost per (mask, city) pair. A move to a city already in the mask stays inside the same mask and only lowers the current city array. A move to a new city writes into a larger mask, and larger masks are processed later, so every mask reads only finished values.

Each mask is a small graph of N cities with nonnegative road prices, and a plain O(N^2) selection Dijkstra settles it.

## Why It Works

1. City 1 is stamped at the start, so the first state is mask 1 with city 1 and cost 0.
2. A road from the current city costs `min(P_i, R_i)` when `c_i` is stamped, and `R_i` otherwise. The rule is a function of the mask and the road, nothing else.
3. Entering `b_i` stamps `b_i`, so the next mask is the old mask with one bit set. The mask value can only grow.
4. Every walk maps to one state path with the same cost, and every state path maps back to a walk with the same cost. The two sets have equal cheapest values.
5. Masks are visited in increasing numeric order, and a new bit always raises the mask value, so each mask is settled before any mask that reads it.
6. Inside one mask the prices are nonnegative, so the selection Dijkstra gives final values, and the cheapest settled cost at city N is the answer for that mask.
7. The smallest such value over all masks is the cheapest trip, and a trip that never reaches city N leaves the answer at `unreachableCost`, which prints `impossible`.

| name | meaning |
|---|---|
| `visitedMask` | one bit per city already entered |
| `bestCosts` | least cost for each (mask, city) pair |
| `cityCosts` | working distance array for one mask |
| `settledCities` | cities whose distance is final for the current mask |
| `roadVisitedPrices` | `min(P_i, R_i)`, the price when `c_i` is stamped |
| `roadUnvisitedPrices` | `R_i`, the price when `c_i` is not stamped |
| `travelCost` | price of one road traversal |
| `unreachableCost` | sentinel larger than any legal total |

The sample route is 1 to 2, back to 1, then 3, then 4. City 1 is stamped at the start, so road 1 costs `min(10, 10) = 10`. City 2 is stamped on arrival, so road 4 costs `min(10, 10) = 10` and road 5 costs `min(10, 50) = 10`. City 3 is stamped when road 5 lands, so road 3 costs `min(80, 80) = 80`. The total is 10 + 10 + 10 + 80 = 110.

The direct road 1 to 3 sells for 50 without the stamp on city 2, and the detour through city 2 costs 20 and then 10, which is cheaper. The mask is what makes the second price legal.

A road with `P_i = 100` and `R_i = 10` is the trap that ended the older submission. With city `c_i` stamped, forcing `P_i` charges 100 where the road accepts 10, so the visited price is `min(P_i, R_i)`.

## Code

**Output writer.** The answer is one short line, and the writer keeps a 128 KiB byte block so no number builds a temporary string.

```nim
const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 16
const unreachableCost = 1000000000

var outputBuffer = newString(flushBlockBytes)
var outputUsed = 0
```

```nim
proc flushOutput() =
  if outputUsed > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputUsed)
    outputUsed = 0

proc appendCharacter(value: char) =
  if outputUsed >= flushBlockBytes:
    flushOutput()
  outputBuffer[outputUsed] = value
  outputUsed += 1

proc appendText(text: string) =
  for textIndex in 0 .. text.len - 1:
    appendCharacter(text[textIndex])

proc appendInteger(value: int) =
  if outputUsed + 24 > flushBlockBytes:
    flushOutput()
  if value == 0:
    outputBuffer[outputUsed] = '0'
    outputUsed += 1
    return
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = char(48 + remaining mod 10)
    remaining = remaining div 10
    digitCount += 1
  while digitCount > 0:
    digitCount -= 1
    outputBuffer[outputUsed] = digits[digitCount]
    outputUsed += 1
```

**Input reader.** One `readBuffer` loop grows the buffer by doubling, so the whole file arrives in a single string. The scanner walks that string once and skips every byte that is not a digit, which covers spaces, tabs, blank lines and CRLF.

```nim
proc readAllInput(): string =
  var capacity = readChunkBytes
  result = newString(capacity)
  var length = 0
  while true:
    if length == capacity:
      capacity = capacity * 2
      result.setLen(capacity)
    let readCount = stdin.readBuffer(cast[pointer](addr result[length]), capacity - length)
    if readCount <= 0:
      break
    length += readCount
  result.setLen(length)

proc nextInteger(data: string, cursor: var int): int =
  let length = data.len
  var position = cursor
  if position >= length:
    cursor = length
    return 0
  let bytes = cast[ptr UncheckedArray[char]](unsafeAddr data[0])
  while position < length and (bytes[position] < '0' or bytes[position] > '9'):
    position += 1
  var value = 0
  while position < length and bytes[position] >= '0' and bytes[position] <= '9':
    value = value * 10 + (ord(bytes[position]) - 48)
    position += 1
  cursor = position
  return value
```

**Road table.** City numbers become zero based here, and each road stores the two prices it can charge.

```nim
let inputData = readAllInput()
var scanPosition = 0
let cityCount = nextInteger(inputData, scanPosition)
let roadCount = nextInteger(inputData, scanPosition)

var roadStarts = newSeq[int](roadCount)
var roadEnds = newSeq[int](roadCount)
var roadPayCities = newSeq[int](roadCount)
var roadVisitedPrices = newSeq[int](roadCount)
var roadUnvisitedPrices = newSeq[int](roadCount)

for roadIndex in 0 .. roadCount - 1:
  roadStarts[roadIndex] = nextInteger(inputData, scanPosition) - 1
  roadEnds[roadIndex] = nextInteger(inputData, scanPosition) - 1
  roadPayCities[roadIndex] = nextInteger(inputData, scanPosition) - 1
  let visitedPrice = nextInteger(inputData, scanPosition)
  let unvisitedPrice = nextInteger(inputData, scanPosition)
  roadVisitedPrices[roadIndex] = min(visitedPrice, unvisitedPrice)
  roadUnvisitedPrices[roadIndex] = unvisitedPrice
```

**Start case.** An empty trip needs no search, and a start that equals the target costs 0 even when roads exist.

```nim
var answer = unreachableCost

if cityCount <= 1:
  answer = 0
```

**Mask scan.** The table has `maskCount * cityCount` cells, and `bestCosts[cityCount]` is mask 1 with city 1. Each mask copies its row into `cityCosts`, then a selection Dijkstra settles cities in increasing cost. A road to a stamped city relaxes the row, and a road to a new city writes into a larger mask.

```nim
else:
  let maskCount = 1 shl cityCount
  let stateCount = maskCount * cityCount
  var bestCosts = newSeq[int](stateCount)
  for stateIndex in 0 .. stateCount - 1:
    bestCosts[stateIndex] = unreachableCost
  bestCosts[cityCount] = 0

  var cityCosts = newSeq[int](cityCount)
  var settledCities = newSeq[bool](cityCount)

  for visitedMask in 1 .. maskCount - 1:
    for cityIndex in 0 .. cityCount - 1:
      cityCosts[cityIndex] = bestCosts[visitedMask * cityCount + cityIndex]
      settledCities[cityIndex] = false
    var settleStep = 0
    while settleStep < cityCount:
      settleStep += 1
      var closestCity = -1
      var closestCost = unreachableCost
      for cityIndex in 0 .. cityCount - 1:
        if not settledCities[cityIndex] and cityCosts[cityIndex] < closestCost:
          closestCost = cityCosts[cityIndex]
          closestCity = cityIndex
      if closestCity < 0:
        break
      settledCities[closestCity] = true
      if closestCity == cityCount - 1 and closestCost < answer:
        answer = closestCost
      for roadIndex in 0 .. roadCount - 1:
        if roadStarts[roadIndex] != closestCity:
          continue
        var travelCost = roadUnvisitedPrices[roadIndex]
        if (visitedMask and (1 shl roadPayCities[roadIndex])) != 0:
          travelCost = roadVisitedPrices[roadIndex]
        let nextCity = roadEnds[roadIndex]
        let nextCost = closestCost + travelCost
        let nextCityBit = 1 shl nextCity
        if (visitedMask and nextCityBit) != 0:
          if nextCost < cityCosts[nextCity]:
            cityCosts[nextCity] = nextCost
        else:
          let nextMask = visitedMask or nextCityBit
          let nextStateIndex = nextMask * cityCount + nextCity
          if nextCost < bestCosts[nextStateIndex]:
            bestCosts[nextStateIndex] = nextCost
```

A newer mask is always larger than the mask that wrote it, so the loop order sees every value after it is final. An untouched target stays at `unreachableCost`, and the last step prints either the number or the word.

```nim
if answer >= unreachableCost:
  appendText("impossible")
else:
  appendInteger(answer)
appendCharacter('\n')
flushOutput()
```

## Complexity

The search settles N cities for each of the 2^N masks. Each settle step scans N cities and m roads.

| measure | value |
|---|---|
| states | N times 2^N |
| time | O(2^N times (N^2 + N times m)) |
| space | O(N times 2^N) |
| read | one pass over the input bytes |

At N equal to 10 the table holds 10240 numbers, and the whole scan is a few hundred thousand steps. The prices bound the answer by 900, so one machine word holds every value and no overflow is possible.

The mask is the whole trick: the same graph with one extra dimension, where a discounted price becomes a fact about the past instead of a guess.
