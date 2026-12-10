# HITOMISS — Hit or Miss (SPOJ)

<https://www.spoj.com/problems/HITOMISS/>

## Problem

Simulate a multi-player card game and report the last card each player passed on, or report that the game never ends.

Input: `n`, then `n` sets of 53 integers: the player count followed by 52 card values from top to bottom. Output: one `Case k:` line per set, with the cards separated by spaces or the word `unwinnable`.

The bounds from the statement:

| Item | Bound |
|---|---|
| Input sets | positive, unbounded in the statement |
| Players | 1 to 10 |
| Cards per set | exactly 52, values 1 to 13 |
| Judge limit | 0.290 s, 1536 MB |

Card values repeat four times, so a deck is a queue of small numbers.

The sample case:

```
2
4 1 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13
  1 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13
4 2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13 1
  2 3 4 5 6 7 8 9 10 11 12 13 1 2 3 4 5 6 7 8 9 10 11 12 13 1
```

```
Case 1: 13 13 13 13
Case 2: unwinnable
```

## Idea

A game either removes every card or repeats a previous position forever. Detect that repeat by racing two copies of the game at different speeds, like two runners on a circular track.

Each copy advances one lockstep cycle at a time; the fast copy advances twice per slow step. Equal positions mean a loop, so the game cannot finish. Otherwise a falling card count marks a win.

Storing every visited position would need a hash table and a new key per step. The two-copy check uses fixed arrays and constant extra work.

A race between two copies settles the game without storing any history.

## Why It Works

Four facts support the race.

1. One lockstep cycle is a fixed step: every player with cards checks once, and every passed card is then appended.
2. The complete game state is the ordered deck of each player plus that player's count.
3. A repeated state fixes all future states, because the rules depend only on the current state.
4. Two copies starting together meet exactly when the slow copy has gone around a loop.

The terms used by the program:

| Term | Meaning |
|---|---|
| `deckHeads[playerIndex]` | position of the top card in a circular deck |
| `counts[playerIndex]` | number the player says next, from 1 to 13 |
| `lastPassed[playerIndex]` | most recent card that player handed on or discarded |
| `sameState` | compares the visible decks and counts of both copies |

The circular deck keeps each rotation and each append at constant cost.

A script trace of sample case 1:

```
cycle  counts  tops   passes
 1     1 1 1 1    1 - - -  P1:1
 2     2 1 1 1    2 1 - -  P1:2, P2:1
 3     3 2 1 1    3 2 1 -  P1:3, P2:2, P3:1
 4     4 3 2 1    4 3 2 1  P1:4, P2:3, P3:2, P4:1
 5     5 4 3 2    5 4 3 2  P1:5, P2:4, P3:3, P4:2
 6     6 5 4 3    6 5 4 3  P1:6, P2:5, P3:4, P4:3
case 1: 55 cycles, last cards 13 13 13 13
case 2: state repeats after 13 cycles, so unwinnable
```

Every card in case 1 reaches the last player, whose final discard is 13.

## Code

**Constants, state and scanner.** Keep all decks in fixed arrays and read integers by index.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const playerLimit = 10
const cardLimit = 52
const countLimit = 13
const stepCeiling = 200000

type GameState = object
  decks: array[playerLimit, array[cardLimit, int]]
  deckLengths: array[playerLimit, int]
  deckHeads: array[playerLimit, int]
  counts: array[playerLimit, int]

proc nextInt(inputData: string, pos: var int): int =
  while pos < inputData.len and (inputData[pos] < '0' or inputData[pos] > '9'):
    pos += 1
  var value = 0
  while pos < inputData.len and inputData[pos] >= '0' and inputData[pos] <= '9':
    value = value * 10 + int(inputData[pos]) - firstDigitValue
    pos += 1
  return value
```

Each deck holds at most 52 cards. `firstDigitValue` converts a digit byte without a parse call.

**Buffered writer.** Flush output only when a 256 KiB block fills.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer is reused after each write. No line triggers a write by itself.

**One game cycle.** Check, rotate, pass, then append received cards.

```nim
proc advanceGame(state: var GameState, playerCount: int,
                 lastPassed: var array[playerLimit, int]) =
  var incoming: array[playerLimit, int]
  var hasIncoming: array[playerLimit, bool]
  for playerIndex in 0 ..< playerCount:
    if state.deckLengths[playerIndex] > 0:
      let topCard = state.decks[playerIndex][state.deckHeads[playerIndex]]
      state.deckHeads[playerIndex] = (state.deckHeads[playerIndex] + 1) mod cardLimit
      if topCard == state.counts[playerIndex]:
        lastPassed[playerIndex] = topCard
        state.deckLengths[playerIndex] -= 1
        if playerIndex + 1 < playerCount:
          incoming[playerIndex + 1] = topCard
          hasIncoming[playerIndex + 1] = true
      else:
        state.decks[playerIndex][(state.deckHeads[playerIndex] +
            state.deckLengths[playerIndex] - 1) mod cardLimit] = topCard
      state.counts[playerIndex] = state.counts[playerIndex] mod countLimit + 1
  for playerIndex in 1 ..< playerCount:
    if hasIncoming[playerIndex]:
      let tailSlot = (state.deckHeads[playerIndex] +
          state.deckLengths[playerIndex]) mod cardLimit
      state.decks[playerIndex][tailSlot] = incoming[playerIndex]
      state.deckLengths[playerIndex] += 1
```

The first loop visits `playerCount` players. A miss rewrites the old top at the new tail slot. Counts wrap from 13 to 1.

**State checks.** Count the cards and compare the two copies.

```nim
proc cardsRemaining(state: GameState, playerCount: int): int =
  var total = 0
  for playerIndex in 0 ..< playerCount:
    total += state.deckLengths[playerIndex]
  return total

proc sameState(leftState, rightState: GameState, playerCount: int): bool =
  for playerIndex in 0 ..< playerCount:
    if leftState.deckLengths[playerIndex] != rightState.deckLengths[playerIndex]:
      return false
    if leftState.counts[playerIndex] != rightState.counts[playerIndex]:
      return false
    for slotIndex in 0 ..< leftState.deckLengths[playerIndex]:
      let leftSlot = (leftState.deckHeads[playerIndex] + slotIndex) mod cardLimit
      let rightSlot = (rightState.deckHeads[playerIndex] + slotIndex) mod cardLimit
      if leftState.decks[playerIndex][leftSlot] != rightState.decks[playerIndex][rightSlot]:
        return false
  return true
```

Only visible cards matter, so different head positions can still compare equal.

**Input setup.** Read 53 integers per set and seed both copies.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var liveState: GameState
var hareState: GameState
var lastPassed: array[playerLimit, int]
var ignoredPassed: array[playerLimit, int]

for caseIndex in 1 .. caseCount:
  let playerCount = nextInt(inputData, scanPos)
  for playerIndex in 0 ..< playerLimit:
    liveState.deckLengths[playerIndex] = 0
    liveState.deckHeads[playerIndex] = 0
    liveState.counts[playerIndex] = 1
    lastPassed[playerIndex] = 0
  for cardIndex in 0 ..< cardLimit:
    liveState.decks[0][cardIndex] = nextInt(inputData, scanPos)
  liveState.deckLengths[0] = cardLimit
  hareState = liveState
```

Every count starts at 1. All 52 cards start with player 1.

**The race.** Advance one copy once and the other twice each round.

```nim
  var stepCount = 0
  var isWon = false
  while stepCount < stepCeiling:
    advanceGame(liveState, playerCount, lastPassed)
    advanceGame(hareState, playerCount, ignoredPassed)
    advanceGame(hareState, playerCount, ignoredPassed)
    stepCount += 1
    if cardsRemaining(liveState, playerCount) == 0:
      isWon = true
      break
    if sameState(liveState, hareState, playerCount):
      break
```

The win check comes first, so a finished game never prints `unwinnable`. `stepCeiling` bounds a malformed set.

**Result line.** Print the last cards in player order.

```nim
  appendOutput("Case ")
  appendOutput($caseIndex)
  appendOutput(": ")
  if isWon:
    for playerIndex in 0 ..< playerCount:
      if playerIndex > 0: outputBuffer.add ' '
      appendOutput($lastPassed[playerIndex])
  else:
    appendOutput("unwinnable")
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

One space separates the values. The final write covers the buffered tail.

## Complexity

Each round costs one cycle on the slow copy and two on the fast copy.

| Phase | Time | Space |
|---|---|---|
| Input read | one digit pass over 53 integers per set | input bytes |
| One game cycle | at most 10 player checks and 9 appends | fixed state arrays |
| State race | three cycles and one comparison per round | one extra state |
| Output | one write per 256 KiB block | output block |

At most 10 players and 52 cards take part, so a round has a fixed small cost.

| Measure | Big O |
|---|---|
| Time | O(P * R) per set, for P players and R rounds until win or repeat |
| Space | O(P * 52) for the two states |

Storing every visited state would need O(R) memory plus hashing for each round.
