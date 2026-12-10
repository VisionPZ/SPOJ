# PETYABRO — Petya Brother and Repairment of Roads (SPOJ)

<https://www.spoj.com/problems/PETYABRO/>

## Problem

Some citizens are milkmen. Repair a minimum-cost set of roads so every citizen reaches a milkman, and the milkman reached is one of that citizen's nearest milkmen by shortest road distance. Print the minimum cost, or impossible when some citizen has no reachable milkman.

| item | bound |
|---|---|
| citizens N | 1 to 100000 |
| roads M | up to 200000 |
| road cost c | 1 to 1000000000 |
| judge limit | 2000 ms, 1536 MB |

Milkmen supply themselves, so they need no road of their own.

Sample input:

```
5 7
0 1 0 1 0
1 2 11
1 3 1
1 5 17
2 3 1
3 5 18
4 5 3
2 4 5
```

Sample output:

```
5
```

## Idea

Treat the nearest-milkman distance as a downhill slope. Every citizen buys the cheapest road that keeps it on that slope, and since the distance strictly falls with each bought road, every path ends at a milkman. Run one multi-source Dijkstra from all milkmen to get each distance, then add the cheapest edge from each non-milkman to a neighbor with `distance[neighbor] + cost == distance[citizen]`. Trying every road subset would be exponential; the downhill rule chooses each citizen's road independently.

## Why It Works

1. Multi-source Dijkstra gives every citizen the exact distance to its nearest milkman.
2. A repaired route from a citizen to a nearest milkman must have total length equal to that distance.
3. On such a route, every edge from `v` to `u` satisfies `distance[u] + cost(v,u) == distance[v]`.
4. The distance strictly decreases along the edge, so any choice of one tight edge per citizen cannot form a cycle.
5. Each chosen edge chain ends at distance zero, which is a milkman, and its length stays at the citizen's nearest distance.
6. Choices are independent, so taking the cheapest tight edge for each citizen minimizes the total.

| term | meaning |
|---|---|
| `shortestDistance` | nearest-milkman distance for each city |
| `bestEdgeCost` | cheapest tight edge leaving one citizen |
| `totalCost` | sum of the chosen repair costs |

A city with no tight edge after Dijkstra makes the answer impossible.

## Code

**Input and graph storage.** The reader loads flags and both directions of every road.

```nim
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
```

Adjacency uses one linked list per city.
Each road appears twice, once from each endpoint.
Costs stay in signed integers during input.

**Heap and shortest paths.** All milkmen enter the heap with distance zero.

```nim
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
```

Stale heap entries are ignored by comparing their distance.
Distances use int64 so long paths cannot wrap.
The heap holds city indexes beside their distances.

**Dijkstra sweep.** Every reachable city gets its nearest-milkman distance.

```nim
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
```

A strict improvement pushes the neighbor with its new distance.
Distance zero marks every milkman.
The sweep stops when the heap is empty.

**Cost selection.** Each citizen pays for one cheapest tight edge.

```nim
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
```

Only non-milkmen pay, because a milkman supplies itself.
A missing tight edge means no repaired route can keep the nearest distance.
The answer is written once through the shared buffer.

## Complexity

Each road is relaxed once in each direction.

| phase | time | space |
|---|---|---|
| input read | one pass over roads | adjacency arrays |
| Dijkstra | one heap pass over roads | distance and heap arrays |
| cost scan | one pass over roads | a few integers |
| output | one line | block buffer |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N + M) |

Trying every subset of roads would take exponential time. Takeaway: one Dijkstra plus one tight-edge scan solves the full bound.
