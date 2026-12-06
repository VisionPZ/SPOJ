# STUN — Stun Boosting (SPOJ)

<https://www.spoj.com/problems/STUN/>

## Problem

Six players in three teams farm experience by stunning each other in four-minute rounds. Each round forms two groups of three from the teams, and a group starts when its last member reaches the map center. Stun rounds grant experience every seven seconds, and poison grants a larger bonus at the end when enough time remains. Report the first player to reach the goal, or the final experience of all six.

Each test case gives the goal and round count, six starting experience values, then six arrival times per round. A case with goal zero and round count zero ends the input. Print the winner's identifier and round number, or `-1` followed by six experience totals.

| item | bound |
|---|---|
| goal experience | 1 to 650000 |
| rounds | 1 to 1000 |
| arrival time | 1 to 239 seconds |
| round length | 240 seconds |
| stun reward | 300 per seven seconds |
| poison reward | 1800 at second 240 |
| judge limit | 1000 ms, 1536 MB |

Starting experience already at or above the goal wins in round zero.

Sample input:

```
10000 1
1000 12345 50000 9000 100 1
30 10 20 20 10 30
650000 1
100 200 300 400 500 600
20 10 30 20 20 30
0 0
```

Sample output:

```
2 0
-1 9100 11300 9300 11500 11600 9600
```

## Idea

Jump straight to each player's crossing timestamp with one division, like reading an arrival board instead of ticking a clock second by second. For each group, integer division gives the number of completed seven-second stun cycles and whether at least two seconds remain for poison. Each player either finishes in a known second computed directly from the remaining experience needed, or takes the group's full round gain in constant time. Building and sorting per-second events would repeat work on every round, so direct arithmetic keeps every round O(1) with zero heap allocations.

## Why It Works

1. Each team sends its earliest arrival to the first group, with the lower identifier winning a tie.
2. A group starts at `startSecond`, the maximum arrival time among its three members.
3. The group completes `stunRounds = (240 - startSecond) div 7` stun cycles and earns `poisonBonus = 1800` at second 240 if at least 2 seconds remain.
4. A player needing `needed` experience reaches the goal at `startSecond + ceil(needed / 300) * 7` if `needed <= stunRounds * 300`, or at second 240 if `needed <= stunRounds * 300 + poisonBonus`.
5. Across all six players in the round, the smallest `finishSecond` wins, with the lowest player identifier breaking ties.

| term | meaning |
|---|---|
| `groupMembers` | the three players in each boosting group |
| `startSecond` | latest arrival second for the current group |
| `stunTotal` | total experience from completed stun cycles in the round |
| `poisonBonus` | 1800 if at least 2 seconds remain, else 0 |
| `finishSecond` | exact second a player reaches or passes the goal |

Every round evaluates six players in constant time without allocating or sorting events.

Script-generated trace for the second sample case:

```
quantity | value
group one | players 2, 4, 5
group one start | max(10, 20, 20) = 20
group one stuns | (240 - 20) / 7 = 31
group one leftover | 240 - 20 - 217 = 3
group one xp | 31 * 300 + 1800 = 11100
group two | players 1, 3, 6
group two start | max(20, 30, 30) = 30
group two stuns | (240 - 30) / 7 = 30
group two leftover | 0
group two xp | 30 * 300 = 9000
```

No player reaches 650000, so the six final totals are printed.

## Code

**Streaming input and buffered output.** Input streams in 64 KiB chunks with zero dynamic growth, and answers leave in 128 KiB blocks.

```nim
const readBlockBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const roundSeconds = 240
const stunSeconds = 7
const stunReward = 300
const poisonReward = 1800
const poisonMinimum = 2
const playerCount = 6
const teamCount = 3
const groupCount = 2

var readBufferData: array[readBlockBytes, char]
var readPos = 0
var readLen = 0

proc nextChar(): char {.inline.} =
  if readPos >= readLen:
    readLen = readBuffer(stdin, addr readBufferData[0], readBlockBytes)
    readPos = 0
    if readLen == 0:
      return '\0'
  result = readBufferData[readPos]
  readPos += 1

proc nextInt(): int {.inline.} =
  var ch = nextChar()
  while ch != '\0' and (ch < '0' or ch > '9'):
    ch = nextChar()
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + int(ch) - 48
    ch = nextChar()
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Fixed buffers cap IO memory regardless of input file size.
`nextInt` skips whitespace and parses non-negative integers inline.
`appendOutput` flushes whenever the output buffer hits 128 KiB.

**Constant-time round evaluation.** Fixed arrays hold player state and compute each player's exact finish second directly.

```nim
var playerExperience: array[playerCount, int]
var arrivalTimes: array[playerCount, int]
var groupMembers: array[groupCount, array[teamCount, int]]

while true:
  let goalExperience = nextInt()
  let roundTotal = nextInt()
  if goalExperience == 0 and roundTotal == 0:
    break
  for playerIndex in 0 .. playerCount - 1:
    playerExperience[playerIndex] = nextInt()
  var winnerIdentifier = 0
  var winnerRound = 0
  for playerIndex in 0 .. playerCount - 1:
    if playerExperience[playerIndex] >= goalExperience:
      winnerIdentifier = playerIndex + 1
      break
  for roundNumber in 1 .. roundTotal:
    for playerIndex in 0 .. playerCount - 1:
      arrivalTimes[playerIndex] = nextInt()
    if winnerIdentifier != 0:
      continue
    for teamIndex in 0 .. teamCount - 1:
      let lowerPlayer = teamIndex * 2
      let higherPlayer = teamIndex * 2 + 1
      if arrivalTimes[lowerPlayer] <= arrivalTimes[higherPlayer]:
        groupMembers[0][teamIndex] = lowerPlayer
        groupMembers[1][teamIndex] = higherPlayer
      else:
        groupMembers[0][teamIndex] = higherPlayer
        groupMembers[1][teamIndex] = lowerPlayer
    var bestSecond = roundSeconds + 1
    var roundWinner = 0
    var groupGain: array[groupCount, int]
    for groupIndex in 0 .. groupCount - 1:
      var startSecond = arrivalTimes[groupMembers[groupIndex][0]]
      let secondArrival = arrivalTimes[groupMembers[groupIndex][1]]
      let thirdArrival = arrivalTimes[groupMembers[groupIndex][2]]
      if secondArrival > startSecond: startSecond = secondArrival
      if thirdArrival > startSecond: startSecond = thirdArrival
      var stunRounds = (roundSeconds - startSecond) div stunSeconds
      if stunRounds < 0: stunRounds = 0
      let stunTotal = stunRounds * stunReward
      let remainingSeconds = roundSeconds - startSecond - stunRounds * stunSeconds
      let poisonBonus = if remainingSeconds >= poisonMinimum: poisonReward else: 0
      let totalGain = stunTotal + poisonBonus
      groupGain[groupIndex] = totalGain
      for memberIndex in 0 .. teamCount - 1:
        let playerIndex = groupMembers[groupIndex][memberIndex]
        let needed = goalExperience - playerExperience[playerIndex]
        if needed <= totalGain:
          let finishSecond =
            if needed <= stunTotal:
              startSecond + ((needed + stunReward - 1) div stunReward) * stunSeconds
            else:
              roundSeconds
          if finishSecond < bestSecond or
              (finishSecond == bestSecond and (roundWinner == 0 or playerIndex + 1 < roundWinner)):
            bestSecond = finishSecond
            roundWinner = playerIndex + 1
    if roundWinner != 0:
      winnerIdentifier = roundWinner
      winnerRound = roundNumber
    else:
      for groupIndex in 0 .. groupCount - 1:
        let totalGain = groupGain[groupIndex]
        for memberIndex in 0 .. teamCount - 1:
          let playerIndex = groupMembers[groupIndex][memberIndex]
          playerExperience[playerIndex] += totalGain
  if winnerIdentifier != 0:
    appendOutput($winnerIdentifier)
    outputBuffer.add ' '
    appendOutput($winnerRound)
    outputBuffer.add '\n'
  else:
    appendOutput("-1")
    for playerIndex in 0 .. playerCount - 1:
      outputBuffer.add ' '
      appendOutput($playerExperience[playerIndex])
    outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Ties inside a team favor the lower identifier.
Once a winner is found, remaining round lines are consumed without extra work.
When no player crosses the goal in a round, each player receives the group's total gain in one pass.

## Complexity

Every round performs a fixed number of integer operations with zero dynamic allocations.

| phase | time | space |
|---|---|---|
| input stream | O(total rounds) | O(1) fixed 64 KiB buffer |
| round evaluation | O(1) per round | O(1) fixed arrays |
| output | O(test cases) | O(1) fixed 128 KiB buffer |
| total | O(total rounds) | O(1) |

Event-based simulation takes O(70 log 70) per round plus heap churn, whereas closed-form arithmetic runs in O(1) per round and constant memory.
