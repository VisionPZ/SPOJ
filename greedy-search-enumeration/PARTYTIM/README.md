# PARTYTIM — Party Time (SPOJ)

<https://www.spoj.com/problems/PARTYTIM/>

## Problem

Two elevators A and B start at floor 0 of an n-floor resort. Everyone waiting on floors 0 through n-1 must reach the party on floor n. An elevator moves from floor i to floor j in j−i time units. Carrying x riders on that move costs `A[i] XOR A[j] XOR x`, and elevator B uses its own array B. A stop takes no time.

The trip must finish in the least possible time, and then cost the least. The minimum time is n, so both elevators may only move upward and may stop wherever they like.

| item | bound |
|---|---|
| test cases | at most 10 |
| floors n | 1 to 30 |
| people per floor | at least 1 |
| people per case | at most 1000 |
| elevator values | 0 to 1000 |
| judge limit | 1000 ms, 1536 MB |
| source limit | 50000 bytes |

Input starts with the test count. Each case gives n, then n+1 A values, n+1 B values, and n waiting counts. Output has one minimum cost per line.

Sample input:

```
2
2
0 1 3
0 1 5
2 1
4
1 3 5 7 9
2 4 6 8 10
1 2 3 4
```

Sample output:

```
1
16
```

## Idea

Treat each elevator like a delivery van that may skip houses. The van charges for each run between two addresses where it stops, so a direct run is not the sum of the small runs.

An elevator pays for each leg between two consecutive stops, and the leg cost uses the number of riders aboard during that leg. Since stops are free, an elevator can stop at any floor, skip any floor, or stop for good. Only one thing is fixed: a floor with waiting people must be a stop for at least one elevator.

The program tracks three facts per floor: where elevator A last stopped, where elevator B last stopped, and how many riders A carries. All people from the floors seen so far are inside the two elevators, so A's count fixes B's count. When both elevators stop at the same floor, riders may switch freely, so every split of the riders has the same cost.

## Why It Works

1. The minimum time is n, because a rider at floor 0 must rise n floors at one floor per time unit.
2. Time n allows only upward moves and stops. A downward detour of d floors adds 2d time.
3. Every floor from 0 to n-1 has a waiting person, so at least one elevator stops there.
4. A leg from floor i to floor j with x riders costs `A[i] XOR A[j] XOR x`. A trip is the sum of its legs.
5. A rider may leave an elevator only where it stops, and may board another elevator only where that one also stops.
6. The future depends only on each elevator's last stop and its load. So the state is `(floor, last stop of A, last stop of B, load of A)`.
7. When both elevators stop at the same floor, the leg costs depend on the old loads. The new split is free, so all splits share one cheapest value.

| term | meaning |
|---|---|
| `previousPeople` | riders picked up through floor `floorIndex - 1` |
| `waitingHere` | riders waiting on floor `floorIndex` |
| `aStepBase` | XOR of the two A values around the current floor |
| `bStepBase` | XOR of the two B values around the current floor |
| `aStoppedStates` | cheapest costs when A last stopped at each floor |
| `costBothStopped` | cheapest cost when both elevators stopped at the floor |

The table names the values used at each floor.

A generated trace walks the cheapest plan of a small case. The case has `n = 2`, `A = [1, 7, 0]`, `B = [6, 6, 0]`, and `waiting = [3, 2]`. The answer is 4.

```
floor 0: 3 people. A takes 1, B takes 2.
floor 0 to 2, A carries 1: 1 XOR 0 XOR 1 = 0
floor 0 to 1, B carries 2: 6 XOR 6 XOR 2 = 2
floor 1: 2 people board B, which now carries 4.
floor 1 to 2, B carries 4: 6 XOR 0 XOR 4 = 2
total 0 + 2 + 2 = 4
```

A plan that stops both elevators at every floor costs 6, so the skipped stop is what wins.

## Code

**Input and scanning.** One buffer holds the whole stream, and a hand scanner reads integers.

```nim
const flushBlockBytes = 1 shl 17
const infiniteCost = int64(1000000000000000000)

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
```

The scanner skips every separator, including carriage returns and blank lines.
All four lines of a case live in one string.
Values stay below 1001.

**Output buffer.** Answers collect in one buffer and leave in blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer flushes after 128 KiB.
Each answer is appended with one newline.
A final flush closes the output.

**Case input and prefix sums.** The case arrays and the running people count are read once.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let floorCount = nextInt(inputData, scanPos)
  var elevatorAValues = newSeq[int](floorCount + 1)
  var elevatorBValues = newSeq[int](floorCount + 1)
  for floorIndex in 0 .. floorCount:
    elevatorAValues[floorIndex] = nextInt(inputData, scanPos)
  for floorIndex in 0 .. floorCount:
    elevatorBValues[floorIndex] = nextInt(inputData, scanPos)
  var peoplePrefix = newSeq[int](floorCount + 1)
  for floorIndex in 0 .. floorCount - 1:
    peoplePrefix[floorIndex + 1] =
      peoplePrefix[floorIndex] + nextInt(inputData, scanPos)

  var costBothStopped = newSeq[int64](floorCount)
  var costOnlyA = newSeq[int64](floorCount)
  var costOnlyB = newSeq[int64](floorCount)
  var aStoppedStates = newSeq[seq[seq[int64]]](floorCount)
  var bStoppedStates = newSeq[seq[seq[int64]]](floorCount)
  costBothStopped[0] = 0
  costOnlyA[0] = 0
  costOnlyB[0] = 0
  aStoppedStates[0] = @[]
  bStoppedStates[0] = @[]
```

`peoplePrefix` counts everyone waiting on the floors seen so far.
Both elevators stand on floor 0, so both stopped there.
`costOnlyA` and `costOnlyB` cover the case where the other elevator quit.

**Floor sweep.** Each floor pays the legs of the elevators that stop, then spreads the riders.

```nim
  for floorIndex in 1 .. floorCount - 1:
    let previousPeople = peoplePrefix[floorIndex]
    let currentPeople = peoplePrefix[floorIndex + 1]
    let waitingHere = currentPeople - previousPeople
    let aStepBase = elevatorAValues[floorIndex - 1] xor elevatorAValues[floorIndex]
    let bStepBase = elevatorBValues[floorIndex - 1] xor elevatorBValues[floorIndex]

    var bestSame = infiniteCost
    for passengersA in 0 .. previousPeople:
      let candidate = costBothStopped[floorIndex - 1] +
        int64(aStepBase xor passengersA) +
        int64(bStepBase xor (previousPeople - passengersA))
      if candidate < bestSame:
        bestSame = candidate

    for otherStop in 0 .. floorIndex - 2:
      let oldArr = aStoppedStates[floorIndex - 1][otherStop]
      let bLegBase = elevatorBValues[otherStop] xor elevatorBValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(aStepBase xor passengersA) +
          int64(bLegBase xor (previousPeople - passengersA))
        if candidate < bestSame:
          bestSame = candidate

    for otherStop in 0 .. floorIndex - 2:
      let oldArr = bStoppedStates[floorIndex - 1][otherStop]
      let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] +
          int64(aLegBase xor passengersA) +
          int64(bStepBase xor (previousPeople - passengersA))
        if candidate < bestSame:
          bestSame = candidate
```

`bestSame` is the cheapest arrival with both elevators stopping here.
Every split of the riders is then free, so one value serves all of them.
The two pair loops handle the case where only A stops or only B stops.

**New pair states.** Each earlier stop pair keeps A's load as its array index.

```nim
    var newAStopped = newSeq[seq[int64]](floorIndex + 1)
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = aStoppedStates[floorIndex - 1][otherStop]
      var newArr = newSeq[int64](currentPeople + 1)
      for passengersA in 0 .. currentPeople:
        newArr[passengersA] = infiniteCost
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] + int64(aStepBase xor passengersA)
        if candidate < newArr[passengersA + waitingHere]:
          newArr[passengersA + waitingHere] = candidate
      newAStopped[otherStop] = newArr

    var mergedA = newSeq[int64](currentPeople + 1)
    for passengersA in 0 .. currentPeople:
      mergedA[passengersA] = infiniteCost
    for passengersA in 0 .. previousPeople:
      let candidate = costBothStopped[floorIndex - 1] + int64(aStepBase xor passengersA)
      if candidate < mergedA[passengersA + waitingHere]:
        mergedA[passengersA + waitingHere] = candidate
    for otherStop in 0 .. floorIndex - 2:
      let oldArr = bStoppedStates[floorIndex - 1][otherStop]
      let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorIndex]
      for passengersA in 0 .. previousPeople:
        let candidate = oldArr[passengersA] + int64(aLegBase xor passengersA)
        if candidate < mergedA[passengersA + waitingHere]:
          mergedA[passengersA + waitingHere] = candidate
    newAStopped[floorIndex - 1] = mergedA
```

`newAStopped` means A stopped on this floor and B last stopped at b.
Only A stops here, so the waiting people join A and B keeps its count.
The merged array also accepts states where both stopped on the previous floor.

**Closing costs.** The final answer pays the last leg to floor n for every running elevator.

```nim
  let topFloor = floorCount - 1
  let totalPeople = peoplePrefix[floorCount]
  let finalAStep = elevatorAValues[topFloor] xor elevatorAValues[floorCount]
  let finalBStep = elevatorBValues[topFloor] xor elevatorBValues[floorCount]
  var bestCost = costOnlyA[topFloor] + int64(finalAStep xor totalPeople)
  let singleBTotal = costOnlyB[topFloor] + int64(finalBStep xor totalPeople)
  if singleBTotal < bestCost:
    bestCost = singleBTotal
  for passengersA in 0 .. totalPeople:
    let candidate = costBothStopped[topFloor] +
      int64(finalAStep xor passengersA) +
      int64(finalBStep xor (totalPeople - passengersA))
    if candidate < bestCost:
      bestCost = candidate
  for otherStop in 0 .. topFloor - 1:
    let oldArr = aStoppedStates[topFloor][otherStop]
    let bLegBase = elevatorBValues[otherStop] xor elevatorBValues[floorCount]
    for passengersA in 0 .. totalPeople:
      let candidate = oldArr[passengersA] +
        int64(finalAStep xor passengersA) +
        int64(bLegBase xor (totalPeople - passengersA))
      if candidate < bestCost:
        bestCost = candidate
  for otherStop in 0 .. topFloor - 1:
    let oldArr = bStoppedStates[topFloor][otherStop]
    let aLegBase = elevatorAValues[otherStop] xor elevatorAValues[floorCount]
    for passengersA in 0 .. totalPeople:
      let candidate = oldArr[passengersA] +
        int64(aLegBase xor passengersA) +
        int64(finalBStep xor (totalPeople - passengersA))
      if candidate < bestCost:
        bestCost = candidate
  appendOutput($bestCost)
  outputBuffer.add '\n'
```

The last leg charges each elevator from its own last stop.
A stopped elevator pays nothing more.
Costs fit easily in 64 bits.

## Complexity

The floor sweep dominates. For each floor it visits every stop pair and every rider count.

| phase | time | space |
|---|---|---|
| input read | one pass over the tokens | one input string |
| floor sweep | O(n² P) | O(n² P) for the state arrays |
| answer | O(n P) | none |
| output | one write per block | one output string |

Here P is the total number of people in the case.

| measure | Big O |
|---|---|
| time per case | O(n² P) |
| space per case | O(n² P) |
| total | O(T · n² P) |

With n at most 30 and P at most 1000, the sweep touches under two million states per case.

A plan that lists every possible route for both elevators is exponential, 2ⁿ choices per elevator, so the floor sweep is the practical method.
