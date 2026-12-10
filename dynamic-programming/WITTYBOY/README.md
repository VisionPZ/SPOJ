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

When the boy finishes watching required channel `i`, the only history that still matters is which allowed channel sits in the Previous slot. Keep a dynamic programming table `dp[p]` for the fewest button presses to watch the first `i` required channels while ending on required channel `i` with `p` as the Previous channel.

Between required channel `u` and required channel `v`, pressing Previous can only help as the very first move (jumping from `(u, p)` to `(p, u)` in one click); every subsequent move before landing on `v` is Up, Down, or typing digits. Two linear passes around the circular dial compute both the cheapest typed-then-walked cost to every channel and the cheapest walk from any Previous state, so each required channel updates all `n` Previous states in `O(n)` time.

## Why It Works

1. Allowed channels form a circle ordered by channel number, and `relaxRing` computes shortest dial distances around that circle in linear time.
2. Without using Previous, the shortest trip from `u` to any intermediate channel `q` is `min(ringDist(u, q), nearestTyped[q])`.
3. Using Previous on the first move from `(u, p)` and then walking to `q` costs `min_p (dp[p] + 1 + ringDist(p, q))`, which `relaxRing` computes for all `q` at once.
4. Taking the minimum of those two paths gives `reachCost(q)`, the fewest presses to stand on `q` before the final move into `v`.
5. The final move into `v` from `q` either types `v` (setting Previous to `q`), steps by Up/Down from a neighbor of `v` (setting Previous to that neighbor), or presses Previous directly when `p = v` (setting Previous to `u`).

| term | meaning |
|---|---|
| `rankOfChannel` | position of a channel on the circular dial |
| `nearestTyped` | cheapest cost to type some allowed channel and walk to a position |
| `dp[p]` | fewest presses to reach the current target with Previous equal to `p` |
| `walkFromPrev[q]` | cheapest cost to press Previous once and walk to `q` |

For the second sample (`140, 160, 139, 160`), stepping down from 140 to 139 before typing 160 leaves `prev = 139` at cost 7, then two Previous presses reach 139 and 160 for a total of 9.

## Code

**Input and digit cost.** One buffer holds all tokens.

```nim
const flushBlockBytes = 1 shl 17
const infCost = 1000000000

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

**Circular relaxation and DP.** Two circular sweeps propagate dial distances, and each target updates all Previous states in one pass.

```nim
proc relaxRing(values: var seq[int], ringSize: int) =
  for passIndex in 0 .. 1:
    var position = 0
    while position < ringSize:
      let nextPos = if position + 1 == ringSize: 0 else: position + 1
      let candidate = values[position] + 1
      if candidate < values[nextPos]:
        values[nextPos] = candidate
      position += 1
    position = ringSize - 1
    while position >= 0:
      let prevPos = if position == 0: ringSize - 1 else: position - 1
      let candidate = values[position] + 1
      if candidate < values[prevPos]:
        values[prevPos] = candidate
      position -= 1

var isAllowed = newSeq[bool](0)
var rankOfChannel = newSeq[int](0)
var digitOfChannel = newSeq[int](0)
var nearestTyped = newSeq[int](0)
var dp = newSeq[int](0)
var nextDp = newSeq[int](0)
var walkFromPrev = newSeq[int](0)

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. caseCount - 1:
  let channelCount = nextInt(inputData, scanPos)
  let bannedCount = nextInt(inputData, scanPos)
  isAllowed.setLen(channelCount + 1)
  for channelIndex in 1 .. channelCount:
    isAllowed[channelIndex] = true
  for bannedIndex in 0 .. bannedCount - 1:
    isAllowed[nextInt(inputData, scanPos)] = false
  let targetCount = nextInt(inputData, scanPos)
  var targets = newSeq[int](targetCount)
  for targetIndex in 0 .. targetCount - 1:
    targets[targetIndex] = nextInt(inputData, scanPos)
  rankOfChannel.setLen(channelCount + 1)
  digitOfChannel.setLen(0)
  for channelIndex in 1 .. channelCount:
    if isAllowed[channelIndex]:
      rankOfChannel[channelIndex] = digitOfChannel.len
      digitOfChannel.add digitCount(channelIndex)
  let allowedCount = digitOfChannel.len
  nearestTyped.setLen(allowedCount)
  for position in 0 .. allowedCount - 1:
    nearestTyped[position] = digitOfChannel[position]
  if allowedCount > 1:
    relaxRing(nearestTyped, allowedCount)
  dp.setLen(allowedCount)
  nextDp.setLen(allowedCount)
  walkFromPrev.setLen(allowedCount)
  for position in 0 .. allowedCount - 1:
    dp[position] = infCost
  var dpNone = digitCount(targets[0])
  for targetIndex in 1 .. targetCount - 1:
    let fromRank = rankOfChannel[targets[targetIndex - 1]]
    let toRank = rankOfChannel[targets[targetIndex]]
    if fromRank == toRank:
      continue
    var bestPrev = dpNone
    for position in 0 .. allowedCount - 1:
      if dp[position] < bestPrev:
        bestPrev = dp[position]
      walkFromPrev[position] = dp[position] + 1
    if allowedCount > 1:
      relaxRing(walkFromPrev, allowedCount)
    for position in 0 .. allowedCount - 1:
      nextDp[position] = infCost
    let targetDigits = digitOfChannel[toRank]
    let leftTarget = if toRank == 0: allowedCount - 1 else: toRank - 1
    let rightTarget = if toRank + 1 == allowedCount: 0 else: toRank + 1
    for prevRank in 0 .. allowedCount - 1:
      var stepDistance = fromRank - prevRank
      if stepDistance < 0:
        stepDistance = -stepDistance
      if allowedCount - stepDistance < stepDistance:
        stepDistance = allowedCount - stepDistance
      let directDist = if stepDistance < nearestTyped[prevRank]: stepDistance else: nearestTyped[prevRank]
      var reachCost = bestPrev + directDist
      if walkFromPrev[prevRank] < reachCost:
        reachCost = walkFromPrev[prevRank]
      if prevRank != toRank:
        let typedCost = reachCost + targetDigits
        if typedCost < nextDp[prevRank]:
          nextDp[prevRank] = typedCost
      if prevRank == leftTarget or prevRank == rightTarget:
        let dialCost = reachCost + 1
        if dialCost < nextDp[prevRank]:
          nextDp[prevRank] = dialCost
    let directPrevCost = dp[toRank] + 1
    if directPrevCost < nextDp[fromRank]:
      nextDp[fromRank] = directPrevCost
    for position in 0 .. allowedCount - 1:
      dp[position] = nextDp[position]
    dpNone = infCost
  var totalClicks = dpNone
  for position in 0 .. allowedCount - 1:
    if dp[position] < totalClicks:
      totalClicks = dp[position]
  appendOutput("Case #" & $(caseIndex + 1) & ": " & $totalClicks)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

`relaxRing` handles wrap-around in two sweeps so no heap is needed.
Each step updates every candidate Previous channel in linear time.

## Complexity

One pass builds the dial and the typed table. Each required channel then runs linear circular sweeps.

| phase | time | space |
|---|---|---|
| read case | one pass over tokens | input buffer |
| dial and typed table | O(n) | rank and typed arrays |
| DP transitions | O(n) per target | three arrays of size n |
| output | one line per case | output buffer |

| measure | Big O |
|---|---|
| time | O(n m) per case |
| space | O(n + m) |

A full state-space Dijkstra over `(index, current, previous)` would cost O(n^2 m log n) and can miss large cases under the time limit.
