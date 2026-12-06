# MMINPAID — Paid Roads (SPOJ)

<https://www.spoj.com/problems/MMINPAID/>

## Problem

Find the cheapest route from city 1 to city N. Road i runs from `a_i` to `b_i`. It costs `P_i` when city `c_i` has already been visited, and `R_i` otherwise. Because `P_i` is at most `R_i`, an earlier visit to `c_i` makes that road cheaper.

The input holds one case. The first line gives the city count N and the road count m. Each of the next m lines gives `a_i`, `b_i`, `c_i`, `P_i`, `R_i`. Output the minimum cost of a trip from city 1 to city N, or `impossible` when no trip exists.

| item | bound |
|---|---|
| cities N | 1 to 10 |
| roads m | 1 to 10 |
| start and end cities | 1 to N |
| prices P_i and R_i | 0 to 100 |
| discount rule | P_i at most R_i |
| judge limit | 1000 ms, 1536 MB |

The pay city `c_i` need not equal the start city `a_i`. Multiple roads may join the same pair of cities, and a road may be traveled more than once.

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

A city visit is like a stamp in a passport: once city `c` is stamped, every later road that names `c` as its pay city charges the cheap price.

The algorithm is a shortest-path search over states made of a city and the set of cities already visited. Each road traversal costs `P_i` when `c_i` is in the set and `R_i` otherwise, and the destination joins the set. A city-only shortest path forgets the stamps, so it cannot tell a cheap ride from an expensive one and may miss the detour that unlocks it.

Track the visited set as a bitmask, and every payment choice is represented once.

## Why It Works

1. A trip is a walk that starts at city 1; its only memory is which cities it has entered.
2. Entering city `b` adds `b` to the visited set.
3. A road from the current city costs `P_i` when `c_i` is in the set and `R_i` otherwise.
4. Every legal trip maps to one state path with the same cost, and every state path maps back to a legal trip.
5. The least cost of every state is found by relaxation, so the least cost in city N is the answer.

| term | meaning |
|---|---|
| `visitedMask` | one bit per city already entered |
| `bestCosts` | least cost found for each (mask, city) pair |
| `cityCosts` | working distance array for one mask |
| `settledCities` | cities whose distance is final for the current mask |
| `travelCost` | price of one road traversal |

The sample route is 1 to 2, back to 1, then 3, then 4. Start at city 1, so road 1 costs its advance price 10. City 2 is now visited, so road 4 costs 10 and road 5 costs 10. City 3 is visited when road 5 arrives, so road 3 costs 80. The total is 110.

All four roads use the advance price; on roads 1 and 3 the advance and arrival prices happen to be equal. The pay city can be visited long before the road is used, which is why the mask must remember every city, not only the current one. The mask records exactly those stamps.

## Code

**Input and scanning.** The reader loads the header and all five fields of every road.

```nim
const flushBlockBytes = 1 shl 17
const unreachableCost = 1000000000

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
```

City indexes start at zero after parsing. The scanner skips spaces and line breaks. The buffer flushes in large blocks.

**Roads and state table.** Each road keeps its two prices and its pay city, and the state table keeps one cost per (mask, city) pair.

```nim
let cityCount = nextInt(inputData, scanPos)
let roadCount = nextInt(inputData, scanPos)
var roadStarts = newSeq[int](roadCount)
var roadEnds = newSeq[int](roadCount)
var roadPayCities = newSeq[int](roadCount)
var roadAdvancePrices = newSeq[int](roadCount)
var roadArrivalPrices = newSeq[int](roadCount)
for roadIndex in 0 .. roadCount - 1:
  roadStarts[roadIndex] = nextInt(inputData, scanPos) - 1
  roadEnds[roadIndex] = nextInt(inputData, scanPos) - 1
  roadPayCities[roadIndex] = nextInt(inputData, scanPos) - 1
  roadAdvancePrices[roadIndex] = nextInt(inputData, scanPos)
  roadArrivalPrices[roadIndex] = nextInt(inputData, scanPos)

let maskCount = 1 shl cityCount
let stateCount = maskCount * cityCount
var bestCosts = newSeq[int](stateCount)
for stateIndex in 0 .. stateCount - 1:
  bestCosts[stateIndex] = unreachableCost
bestCosts[cityCount] = 0

var cityCosts = newSeq[int](cityCount)
var settledCities = newSeq[bool](cityCount)
var answer = unreachableCost
```

`bestCosts[cityCount]` is the start state: mask 1, city 0. Every mask is a set of visited cities. The table index is `nextMask * cityCount + nextCity`.

**Mask relaxation.** Masks grow only when a new city is entered, so masks are processed in increasing order and a small Dijkstra finishes each mask.

```nim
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
      var travelCost = roadArrivalPrices[roadIndex]
      if (visitedMask and (1 shl roadPayCities[roadIndex])) != 0:
        travelCost = roadAdvancePrices[roadIndex]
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

A road to a visited city relaxes the current city array. A road to a new city writes into a larger mask. The final answer takes the cheapest settled cost in city N over all masks.

**Answer.** The result is one line, and an unreachable target prints `impossible`.

```nim
if answer >= unreachableCost:
  appendOutput("impossible\n")
else:
  appendOutput($answer)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

## Complexity

The search processes every visited set once, and each set runs a city-sized Dijkstra.

| phase | time | space |
|---|---|---|
| input read | one pass over m roads | five road arrays |
| mask scan | one Dijkstra per visited set | one cost table plus two city arrays |
| output | one line | block buffer |

The table shows that reading is cheap and the mask scan does the work.

| measure | Big O |
|---|---|
| states | N times two to the N |
| time | O(N times two to the N times (N + m)) |
| space | O(N times two to the N) |

At N equal to 10 the table holds 10240 numbers and the scan is a few hundred thousand steps.

A route-only search keeps one cost per city, so it cannot use a stamp earned on a detour. Tracking the mask keeps every discount choice and every repeat of a road.

The mask is the whole trick: same graph, one extra dimension, and the cheap price becomes a fact about the past instead of a guess.
