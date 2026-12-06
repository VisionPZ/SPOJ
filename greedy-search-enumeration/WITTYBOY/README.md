# WITTYBOY — THE WITTY BOY (SPOJ)

<https://www.spoj.com/problems/WITTYBOY/>

## Problem

A remote controls channels 1 through n, with some channels blocked. Find the fewest button presses that watch a required channel list in order, allowing extra channels in between. The first required channel must be typed with digits.

| item | bound |
|---|---|
| test cases | 1 to 100 |
| channels n | 1 to 1000 |
| blocked channels | 0 to n-1 |
| required channels | 1 to 1000 |
| judge limit | 3000 ms, 1536 MB |

Input starts with the test count. Each case gives n and the blocked count, the blocked ids, the required count, then the required ids. Output has one `Case #X: answer` line per case.

Sample input:

```
3
5 0

5
1 2 3 4 5
500 0

4
140 160 139 160
5 2
2 4
5
1 3 5 3 5
```

Sample output:

```
Case #1: 5
Case #2: 9
Case #3: 5
```

## Idea

Treat every gap between two required channels as a separate short trip. Most trips are cheapest by typing the target or by walking around the circular channel dial.

The cost of one gap is the smallest of three options: type the target, walk from the source, or type any allowed channel and walk from there. The Previous button adds one more option: pay one press to return to the channel watched before the source, then pay the best cost from that channel to the target.

Checking every state with a priority queue is slower and was the source of time-limit failures. The gap costs collapse to a handful of array lookups.

## Why It Works

1. Allowed channels form a circle ordered by channel number.
2. Walking distance between two allowed channels is the smaller of the two directions around that circle.
3. Typing a channel costs its digit count from any position.
4. Typing some channel `k` and walking to the target costs `digits(k)` plus that walk, so one nearest-typed table covers every such option.
5. Previous returns to the channel watched before the current one. Between two required channels that is the required channel two positions back.
6. Each gap is independent once its starting channel and the previous required channel are known.

| term | meaning |
|---|---|
| `allowedChannel` | allowed channels in increasing order |
| `rankOfChannel` | position of a channel on the circular dial |
| `digitNearest` | distance from a position to the nearest channel of each digit length |
| `nearestTyped` | cheapest cost to type some channel and walk to a position |
| `gapCost` | cheapest cost between two channels without Previous |

The sample's second case needs 3 presses to reach 140, 3 to reach 160, 2 to return to 139, and 1 to return to 160, for 9 in total.

## Code

**Input and digit cost.** One buffer holds all tokens.

```nim
const flushBlockBytes = 1 shl 17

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

proc digitCount(value: int): int =
  if value < 10:
    return 1
  if value < 100:
    return 2
  if value < 1000:
    return 3
  return 4
```

The scanner skips blocked-channel lines with zero entries.
Digit cost is one press per decimal digit.

**Allowed channels and typed table.** Ranks make the circular distance a subtraction.

```nim
var isAllowed = newSeq[bool](0)
var rankOfChannel = newSeq[int](0)
var allowedChannel = newSeq[int](0)
var digitOfChannel = newSeq[int](0)
var nearestTyped = newSeq[int](0)
var digitNearest: array[5, seq[int]]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let channelCount = nextInt(inputData, scanPos)
  let bannedCount = nextInt(inputData, scanPos)
  isAllowed = newSeq[bool](channelCount + 1)
  for channelIndex in 1 .. channelCount:
    isAllowed[channelIndex] = true
  for bannedIndex in 0 .. bannedCount - 1:
    isAllowed[nextInt(inputData, scanPos)] = false
  let targetCount = nextInt(inputData, scanPos)
  var targets = newSeq[int](targetCount)
  for targetIndex in 0 .. targetCount - 1:
    targets[targetIndex] = nextInt(inputData, scanPos)
  rankOfChannel = newSeq[int](channelCount + 1)
  allowedChannel = newSeq[int](0)
  digitOfChannel = newSeq[int](0)
  for channelIndex in 1 .. channelCount:
    if isAllowed[channelIndex]:
      rankOfChannel[channelIndex] = allowedChannel.len
      allowedChannel.add channelIndex
      digitOfChannel.add digitCount(channelIndex)
  let allowedCount = allowedChannel.len
  for digitLength in 1 .. 4:
    digitNearest[digitLength] = newSeq[int](allowedCount)
    for position in 0 .. allowedCount - 1:
      digitNearest[digitLength][position] = allowedCount * 4
    var lastSeen = -1
    for step in 0 ..< 2 * allowedCount:
      let position = step mod allowedCount
      if digitOfChannel[position] == digitLength:
        lastSeen = step
      if lastSeen >= 0:
        let distance = step - lastSeen
        if distance < digitNearest[digitLength][position]:
          digitNearest[digitLength][position] = distance
    lastSeen = -1
    for step in 0 ..< 2 * allowedCount:
      let position = (2 * allowedCount - 1 - step) mod allowedCount
      if digitOfChannel[position] == digitLength:
        lastSeen = step
      if lastSeen >= 0:
        let distance = step - lastSeen
        if distance < digitNearest[digitLength][position]:
          digitNearest[digitLength][position] = distance
  nearestTyped = newSeq[int](allowedCount)
  for position in 0 .. allowedCount - 1:
    var bestTyped = digitOfChannel[position]
    for digitLength in 1 .. 4:
      let candidate = digitLength + digitNearest[digitLength][position]
      if candidate < bestTyped:
        bestTyped = candidate
    nearestTyped[position] = bestTyped
```

Two passes around the circle give the distance to the nearest channel of each digit length.
The typed table takes the best digit length plus that distance.

**Gap cost and driver.** Each required channel adds one gap.

```nim
  let cycleDistance = allowedCount
  proc gapCost(firstChannel, secondChannel: int): int =
    if firstChannel == secondChannel:
      return 0
    let firstRank = rankOfChannel[firstChannel]
    let secondRank = rankOfChannel[secondChannel]
    var stepDistance = secondRank - firstRank
    if stepDistance < 0:
      stepDistance = -stepDistance
    if cycleDistance - stepDistance < stepDistance:
      stepDistance = cycleDistance - stepDistance
    var bestCost = digitCount(secondChannel)
    if stepDistance < bestCost:
      bestCost = stepDistance
    if nearestTyped[secondRank] < bestCost:
      bestCost = nearestTyped[secondRank]
    return bestCost
  var totalClicks = digitCount(targets[0])
  for targetIndex in 1 .. targetCount - 1:
    var gap = gapCost(targets[targetIndex - 1], targets[targetIndex])
    if targetIndex >= 2:
      let alternative = 1 + gapCost(targets[targetIndex - 2], targets[targetIndex])
      if alternative < gap:
        gap = alternative
    totalClicks = totalClicks + gap
  appendOutput("Case #" & $(caseIndex + 1) & ": " & $totalClicks)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

`gapCost` takes the minimum of typing, walking and typed-then-walk.
The Previous option costs one extra press and starts from the channel two targets back.

## Complexity

One pass builds the dial and the typed table. Each required channel then costs constant time.

| phase | time | space |
|---|---|---|
| read case | one pass over tokens | input buffer |
| dial and typed table | 16 passes over allowed channels | rank and distance arrays |
| gap scan | one constant-time lookup per target | target array |
| output | one line per case | output buffer |

| measure | Big O |
|---|---|
| time | O(n + m) per case |
| space | O(n) |

A full state-space Dijkstra would cost O(n^2 m) and can miss large cases under the time limit.
