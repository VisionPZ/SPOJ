# ALIEN3 — Aliens at the subway (SPOJ)
<https://www.spoj.com/problems/ALIEN3/>

## Problem

Find the fewest moves from station 0 to station L, using at most T moves and at most one trip per teleporter. Each walk moves one station forward; each teleporter jumps by its signed value.

Input starts with the case count. Each case gives N and K, then K teleporter values, then L and T. Stations run from 0 to N. Print `Scenario #i: R`, where R is the minimum move count or -1 when L is unreachable within T moves.

| Constraint | Value |
| --- | --- |
| Cases | 1 to 50 |
| Stations N | 1 to 100 |
| Teleporters K | 1 to 17 |
| Teleporter value | -100 to 100 |
| Destination L | 0 to N |
| Move limit T | 1 to 50 |
| Judge time | 600 ms |
| Judge memory | 1536 MB |

The sample input and its expected output follow byte for byte.

```
4
12 6
1 3 4 1 2 -2
10 10
12 6
1 3 2 1 2 -2
10 10
10 2
6 -2
5 10
10 2
1 1
10 5
```

```
Scenario #1: 4
Scenario #2: 6
Scenario #3: 3
Scenario #4: -1
```

## Idea

Think of a set of used tickets as one hand of cards. Walking only moves forward, so once you can stand at the lowest station of a hand, you can stand anywhere above it by walking.

For each subset of teleporters the program keeps only the lowest station that subset can reach. From that lowest station every higher station is reachable, so the subset either reaches L or it does not. Its move count is fixed: one move per used teleporter plus one move per walked station. The cost is `popcount(mask) + L - sum(mask)`.

A plain search tries every order of the teleporters and repeats the same subset many times. Keeping one lowest station per subset collapses all orders into 2^K states.

## Why It Works

1. Walking only increases the station, so after reaching station m the whole interval from m to N is reachable at extra cost.
2. A fixed subset has a fixed total teleporter shift S, because addition does not depend on order.
3. Finishing at L therefore uses exactly L - S walk steps.
4. One teleporter with shift v moves the reachable interval to `[max(0, m + v), N]` when the low end stays legal, and is unusable when it jumps past N.
5. The new low end is `max(0, m + v)`; choosing a higher starting station never produces a lower landing.
6. Masks are visited in increasing numeric order, and every predecessor of a mask is smaller, so the low end is final when its mask is processed.

| Term | Meaning |
| --- | --- |
| `lowestStation` | smallest station reachable with a given teleporter subset |
| `shiftSums` | total teleporter displacement of a subset |
| `usedCounts` | number of teleporters in a subset |
| `bestAnswer` | smallest feasible move count found |

A script-generated check uses N of 12, teleporters 1, 3, 4, 1, 2 and -2, and destination 10. The subset with shifts 3, 4 and 2 has sum 9, so it needs three teleporter moves and one walk. That is four moves, which matches the sample. The subset with all six teleporters has sum 11, which overshoots the destination and cannot finish at 10.

## Code

**Input and scanner.** The reader loads all lines and parses signed values by hand.

```nim
const flushBlockBytes = 1 shl 17
const unreachablePosition = 1 shl 29

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and data[pos] != '-' and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var sign = 1
  if pos < data.len and data[pos] == '-':
    sign = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return sign * value
```

Negative teleporter values parse through the sign branch.
Each call consumes one integer.
Line breaks do not affect parsing.

**Output writer.** One buffer collects every scenario line.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer flushes at a fixed size.
The final flush writes any remaining text.
No write happens per station.

**Subset search.** Each mask checks the finish, then relaxes every unused teleporter.

```nim
let caseTotal = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseTotal - 1:
  let stationCount = nextInt(inputData, scanPos)
  let teleporterCount = nextInt(inputData, scanPos)
  var teleporterValues = newSeq[int](teleporterCount)
  var teleporterIndex = 0
  while teleporterIndex < teleporterCount:
    teleporterValues[teleporterIndex] = nextInt(inputData, scanPos)
    teleporterIndex += 1
  let destination = nextInt(inputData, scanPos)
  let visitLimit = nextInt(inputData, scanPos)

  let maskCount = 1 shl teleporterCount
  var shiftSums = newSeq[int](maskCount)
  var usedCounts = newSeq[int](maskCount)
  var lowestStation = newSeq[int](maskCount)
  var maskValue = 0
  while maskValue < maskCount:
    lowestStation[maskValue] = unreachablePosition
    maskValue += 1
  lowestStation[0] = 0
  var bestAnswer = unreachablePosition
  maskValue = 0
  while maskValue < maskCount:
    let currentPosition = lowestStation[maskValue]
    if currentPosition < unreachablePosition:
      if currentPosition <= destination:
        let walkCount = destination - shiftSums[maskValue]
        let moveCount = usedCounts[maskValue] + walkCount
        if moveCount <= visitLimit and moveCount < bestAnswer:
          bestAnswer = moveCount
      teleporterIndex = 0
      while teleporterIndex < teleporterCount:
        let bitValue = 1 shl teleporterIndex
        if (maskValue and bitValue) == 0:
          let nextMask = maskValue or bitValue
          let teleporterShift = teleporterValues[teleporterIndex]
          var landingStation = currentPosition + teleporterShift
          var usableLanding = true
          if landingStation < 0:
            if -teleporterShift <= stationCount:
              landingStation = 0
            else:
              usableLanding = false
          elif landingStation > stationCount:
            usableLanding = false
          if usableLanding and landingStation < lowestStation[nextMask]:
            lowestStation[nextMask] = landingStation
            shiftSums[nextMask] = shiftSums[maskValue] + teleporterShift
            usedCounts[nextMask] = usedCounts[maskValue] + 1
        teleporterIndex += 1
    maskValue += 1

  var answer = -1
  if bestAnswer <= visitLimit:
    answer = bestAnswer
  appendOutput("Scenario #" & $(caseIndex + 1) & ": " & $answer & "\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

The unreachable sentinel is larger than every legal station.
A landing below zero is legal only when walking to the needed start is possible.
A landing above N is discarded.
The finish costs one walk per remaining station.

## Complexity

Each mask is processed once and tries every unused teleporter.

| Phase | Time | Space |
| --- | --- | --- |
| Input read | one pass over K values | one input string |
| Mask relaxation | O(K) per mask | three arrays of 2^K |
| Answer check | O(1) per mask | one answer |
| Output | one line per case | one output buffer |

| Measure | Big O |
| --- | --- |
| Time per case | O(2 to the K times K) |
| Space | O(2 to the K) |

Trying every teleporter order would multiply work by K factorial.

Keeping the lowest station per subset turns all orders into one state per subset.
