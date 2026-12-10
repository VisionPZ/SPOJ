# BROW — A place for the brewery (SPOJ)

<https://www.spoj.com/problems/BROW/>

## Problem

Cities sit in a ring along a coastal highway. Each city has a demand and a distance to the next city. Choose a brewery city that minimizes the total tank-miles.

Input: a test count, then for each case the city count and one demand-distance pair per city. Each distance leads to the following city, and the last distance closes the ring. Output: one integer, the minimum daily cost.

| Item | Bound |
|---|---|
| Cities `n` | 5 to 10000 |
| Demand `zi` | at most 1000 tanks |
| Highway length | at most 1000000 miles |
| Judge limit | 0.219 s, 1536 MB |

The sample in and out:

```
1
6
1 2
2 3
1 2
5 2
1 10
2 3
```

```
41
```

## Idea

A truck may drive either way around the ring, like choosing the shorter way around a circular track. For a fixed brewery, each city uses the shorter arc, so cities near one side go clockwise and the rest go counterclockwise. The program duplicates the ring, builds prefix sums of demand and demand-times-position, then slides one pointer for the halfway boundary. Each city is evaluated in constant time, so one case costs `O(n)`. Trying every brewery and every city directly costs `O(n^2)` and cannot meet 0.219 s.

## Why It Works

1. The shorter arc between two cities is the smaller of the forward distance and the ring length minus that distance.
2. A city uses the clockwise arc exactly when its clockwise distance is at most half the ring length, so the boundary moves monotonically as the brewery advances.
3. Prefix sums over two copies of the ring give the total demand and weighted distance of any arc in one subtraction.
4. Splitting the cities at that boundary gives the exact sum of shortest distances; 64-bit integers hold costs up to ten trillion.

| Term | Meaning |
|---|---|
| `circuitLength` | total of all distances around the ring |
| `positions` | clockwise position of each city from city 1 |
| `prefixWeights` | cumulative demand over two copies of the ring |
| `prefixWeightedPos` | cumulative demand times position over two copies |
| `rightSlot` | last city still within half of `circuitLength` clockwise |

The table defines the values used in the cost formula.

Sample case, with positions derived from the distances:

```
demands:   1  2  1  5  1  2
distances: 2  3  2  2 10  3
positions: 0  2  5  7  9 19     circuitLength = 22
brewery at city 3, position 5, half = 11
clockwise cities 4,5 (positions 7,9): 5*2 + 1*4 = 14
counterclockwise cities 6,1,2: 2*8 + 1*5 + 2*3 = 27
total = 14 + 27 = 41
```

Every brewery is checked this way; cities 3 and 4 both give the minimum 41.

## Code

`firstDigitValue` maps a digit byte to its value. `flushBlockBytes` sets the 256 KiB output block.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

Both are constants, so no case pays setup cost for them.

**Input reader.** Digits are scanned from the single input buffer.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value
```

All inputs are non-negative, so no sign branch is needed.

**Cost sweep.** One pass per case evaluates every brewery.

```nim
proc bestCost(cityCount: int, demands: seq[int], distances: seq[int], basePositions: var seq[int], positions: var seq[int], prefixWeights: var seq[int64], prefixWeightedPos: var seq[int64]): int64 =
  basePositions.setLen cityCount + 1
  positions.setLen cityCount * 2 + 1
  prefixWeights.setLen cityCount * 2 + 1
  prefixWeightedPos.setLen cityCount * 2 + 1
  basePositions[0] = 0
  for city in 2 .. cityCount:
    basePositions[city] = basePositions[city - 1] + distances[city - 1]
  let circuitLength = basePositions[cityCount] + distances[cityCount]
  prefixWeights[0] = 0
  prefixWeightedPos[0] = 0
  for slot in 1 .. cityCount * 2:
    let city = (slot - 1) mod cityCount + 1
    let slotWeight = int64(demands[city])
    positions[slot] = basePositions[city]
    if slot > cityCount:
      positions[slot] += circuitLength
    prefixWeights[slot] = prefixWeights[slot - 1] + slotWeight
    prefixWeightedPos[slot] = prefixWeightedPos[slot - 1] + slotWeight * int64(positions[slot])
  var answer = int64.high
  var rightSlot = 1
  for brewery in 1 .. cityCount:
    if rightSlot < brewery:
      rightSlot = brewery
    while rightSlot + 1 <= brewery + cityCount - 1 and
          2 * (positions[rightSlot + 1] - positions[brewery]) <= circuitLength:
      rightSlot += 1
    let lastSlot = brewery + cityCount - 1
    let clockwiseWeight = prefixWeights[rightSlot] - prefixWeights[brewery]
    let clockwiseTotal = prefixWeightedPos[rightSlot] - prefixWeightedPos[brewery]
    let clockwiseCost = clockwiseTotal - int64(positions[brewery]) * clockwiseWeight
    let counterWeight = prefixWeights[lastSlot] - prefixWeights[rightSlot]
    let counterTotal = prefixWeightedPos[lastSlot] - prefixWeightedPos[rightSlot]
    let counterCost = int64(circuitLength) * counterWeight - counterTotal + int64(positions[brewery]) * counterWeight
    let totalCost = clockwiseCost + counterCost
    if totalCost < answer:
      answer = totalCost
  return answer
```

`rightSlot` never decreases, so the `while` runs at most `n` times in total. Scratch arrays are passed in and resized, so no case allocates fresh buffers.

**Driver.** One read of all input and one buffered write of all answers.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
var demands = newSeq[int](1)
var distances = newSeq[int](1)
var basePositions = newSeq[int](1)
var positions = newSeq[int](1)
var prefixWeights = newSeq[int64](1)
var prefixWeightedPos = newSeq[int64](1)
let caseCount = nextInt(inputData, scanPos)
for _ in 1 .. caseCount:
  let cityCount = nextInt(inputData, scanPos)
  demands.setLen cityCount + 1
  distances.setLen cityCount + 1
  for city in 1 .. cityCount:
    demands[city] = nextInt(inputData, scanPos)
    distances[city] = nextInt(inputData, scanPos)
  outputBuffer.add $bestCost(cityCount, demands, distances, basePositions, positions, prefixWeights, prefixWeightedPos)
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
```

Pairs are read in sequence, so blank lines and extra spacing cannot shift the parse.

## Complexity

The sweep touches each city a constant number of times.

| Phase | Time | Space |
|---|---|---|
| Input read | one digit pass over the buffer | input bytes |
| Prefix build | two passes over twice n slots | two prefix arrays of twice n entries |
| Brewery sweep | `n` costs, one moving pointer | constant per brewery |
| Output | one write per 256 KiB block | block buffer |

No brewery triggers a second scan of the cities.

| Measure | Big O |
|---|---|
| Time | `O(n)` per case |
| Space | `O(n)` |

Checking every brewery against every city costs `O(n^2)`, which is 100 million pairs at the largest `n`.
