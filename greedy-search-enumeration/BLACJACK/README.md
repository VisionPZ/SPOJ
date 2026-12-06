# BLACJACK — Blackjack (SPOJ)

<https://www.spoj.com/problems/BLACJACK/>

## Problem

Choose one cut of a card deck to maximize the number of rounds the player wins under a fixed hit strategy. Print the best count with a case number.

Input contains cases until end of file. Each case starts with n and k, followed by n card symbols. A cut moves one middle block to the front and keeps the order inside every block. Output is one line per case in the form `Case X: Y`.

| item | bound |
|---|---|
| cards n | 20 to 2000 |
| minimum cards k | 10 to n |
| test cases | about 15 |
| judge limit | 3000 ms, 1536 MB |

The quadratic number of cuts drives the need for fast round skipping.

Sample input:

```
20 10
8 4 7 8 8 K 5 A Q Q A Q 6 4 J 6 9 5
3 9
40 10
3 J 7 7 2 T J 6 A 4 4 8 J T 6 A 6 2 K 9
6 5 7 J T 3 5 5 3 7 7 J 5 3 A 5 9 Q 6 7
```

Sample output:

```
Case 1: 3
Case 2: 6
```

## Idea

A round consumes between four and ten cards, so think of it as a short train car on a long track. Range tables jump over whole runs of rounds inside one block, while only the few rounds crossing a cut need fresh cards. Try every cut but spend constant time on most rounds. Simulating every card for every cut would cost cubic time. Takeaway: skip whole runs with range tables and simulate only the boundaries.

## Why It Works

1. A cut produces three blocks in order: the moved block, the old front block, and the tail.
2. Rounds start at the front and consume four to ten cards each, always in deck order.
3. Inside one block, the next round start depends only on the cards at that start.
4. Range tables store, for every start and stop inside one block, the end index and win count of the longest run of rounds that fits.
5. At most three rounds cross a block boundary, so those rounds are built from up to ten real cards.

| term | meaning |
|---|---|
| `keepLimit` | minimum cards needed to start a round |
| `rangeWins` | player wins in the rounds that fit inside one range |
| `rangeEnd` | first index after those rounds |
| `roundUsed` | cards consumed by one round at a start index |
| `buildCrossWindow` | ten cards spanning a block boundary |

A script trace for one round:

```
player cards 7 and 8 : total 15, hit 5 gives 20, stand
dealer cards 4 and 8 : total 12, hit 8 gives 20, stand
20 ties 20, so neither side wins
```

All totals stay below 32, so plain integers are safe.

## Code

**Input and card parsing.** The reader stores symbols and converts them to values.

```nim
const flushBlockBytes = 1 shl 17
const maxCards = 2005
const maxWindow = 12

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = ""
  while pos < data.len and data[pos] > ' ':
    result.add data[pos]
    pos += 1

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc hasMoreData(data: string, pos: int): bool =
  var scanIndex = pos
  while scanIndex < data.len and data[scanIndex] <= ' ':
    scanIndex += 1
  return scanIndex < data.len

proc cardValue(cardToken: string): int =
  let symbol = cardToken[0]
  if symbol == 'A':
    return 1
  if symbol >= '2' and symbol <= '9':
    return int(symbol) - 48
  return 10
```

The word reader stops at spaces and line breaks.
Face cards map to ten and the ace maps to one.
The header parses with the integer scanner.

**Round simulation.** Both sides follow the same fixed hit strategy.

```nim
var windowCards: array[maxWindow, int]

proc simulateRound(): tuple[wins: int, used: int] =
  var playerTotal = windowCards[0] + windowCards[2]
  var dealerTotal = windowCards[1] + windowCards[3]
  var usedCards = 4
  var playerHits = 0
  while playerHits < 3 and playerTotal <= 15:
    playerTotal = playerTotal + windowCards[usedCards]
    usedCards += 1
    playerHits += 1
    if playerTotal > 21:
      result[0] = 0
      result[1] = usedCards
      return
```

A player bust loses at once and a five-card hand wins at once.
The dealer then repeats the same rules with later cards.
Ties return no win without special handling.

**Range tables.** Every block start and stop stores its round run.

```nim
var deckSize = 0
var keepLimit = 0
var cardValues: array[maxCards, int]
var roundWins: array[maxCards, int]
var roundUsed: array[maxCards, int]
var rangeWins: seq[int16]
var rangeEnd: seq[int16]

proc buildPrefixRound(startIndex: int) =
  for offsetIndex in 0 .. 9:
    windowCards[offsetIndex] = cardValues[startIndex + offsetIndex]
```

Each cell adds one round when it fits and copies the previous cell otherwise.
The next index advances by the cards that round used.
A query returns wins and the first index after the last fitting round.

**Cut evaluation.** Each pair of cut points is scored in one sweep.

```nim
proc buildCrossWindow(cutPosition: int, blockStart: int, blockStop: int) =
  for windowIndex in 0 .. maxWindow - 1:
    windowCards[windowIndex] = 0
  let firstLength = blockStop - blockStart + 1
```

The sweep moves through the three blocks in cut order.
Crossing rounds read ten cards from the correct blocks.
The best win count is kept across all cuts.

**Driver.** Cases are read until the input ends.

```nim
var caseIndex = 0
while hasMoreData(inputData, scanPos):
  deckSize = nextInt(inputData, scanPos)
  keepLimit = nextInt(inputData, scanPos)
  for cardIndex in 0 .. deckSize - 1:
    cardValues[cardIndex] = cardValue(nextWord(inputData, scanPos))
  buildRangeTables()
  caseIndex += 1
  appendOutput("Case " & $caseIndex & ": " & $bestWins())
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Card arrays are rebuilt for every case.
Table construction happens once per case.
One labeled line is written per case.

**Straight rounds.** When a round's whole window lies inside one block, the table already holds its result.

```nim
          var straightIndex = -1
          if cutPosition < firstLength:
            let insideIndex = blockStart + cutPosition
            if blockStop - insideIndex >= 9:
              straightIndex = insideIndex
          elif cutPosition < firstLength + secondLength:
            let insideIndex = cutPosition - firstLength
            if secondLength - insideIndex >= 10:
              straightIndex = insideIndex
          elif deckSize - cutPosition >= 10:
            straightIndex = cutPosition
```

The three cases cover the moved block, the front block, and the tail.
Only a window that straddles a block boundary is rebuilt from cards.

## Complexity

Range tables replace long round simulations inside each block.

| phase | time | space |
|---|---|---|
| input read | one pass over card symbols | one input string |
| table build | O(n^2) entries | two int16 tables |
| cut sweep | O(n^2) cuts with a few ranges each | a few integers |
| output | one line per case | block buffer |

Only boundary rounds use the full ten-card simulation.

| measure | Big O |
|---|---|
| time | O(n^2) per case |
| space | O(n^2) |

Simulating every dealt card for every cut would take O(n^3) per case. Takeaway: range tables bring the full deck bound within the limit.
