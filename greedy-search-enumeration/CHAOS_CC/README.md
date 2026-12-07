# CHAOS_CC — Chaos In Arkham (SPOJ)

<https://www.spoj.com/problems/CHAOS_CC/>

## Problem

Two players take turns opening cells in a row of N cells. The first player to make three opened cells consecutive wins, and Joker moves first. Print Bane if Bane wins, else Joker.

The first input value is the test count T. Each following value is one row length N. Print one winner name per row.

| item | bound |
|---|---|
| test count T | 1 to 3333 |
| row length N | 0 to 3333 (the judge data includes 0, 1 and 2) |
| judge limit | 1000 ms, 1536 MB |

Sample input:

```
3
3
5
6
```

Sample output:

```
Joker
Joker
Bane
```

A row of one or two cells cannot hold three consecutive cells. Nobody can win, so the output rule prints Joker for those lengths.

## Idea

Picture each opened cell as a small fence that blocks two cells on either side; the free cells split into two shorter rows. This is an impartial game, so a Grundy number describes each row.

An opening at position p is one move. It leaves free stretches of p-3 cells on the left and N-p-2 on the right. The Grundy number of a row is the smallest non-negative value absent from all its openings.

Precompute the Grundy numbers once for every length up to the largest requested N. Then answer each test with one comparison. Searching the move tree would cost exponential time; the table costs O(N) work per length.

## Why It Works

1. A move at position p blocks positions p-2 through p+2.
2. A player who moves inside that window hands the opponent a winning reply, so both players stay outside it.
3. The free cells form two independent rows of p-3 and N-p-2 cells, clamped at zero.
4. The combined Grundy number of the position is the xor of the two row values.
5. The Grundy number of a length is the mex of the combined values over all openings.
6. A zero Grundy number means the player to move loses, so Joker loses and Bane wins.

| term | meaning |
|---|---|
| `grundyValues` | Grundy number for each row length |
| `seenValues` | marks values produced by the candidate openings |
| `forbiddenEachSide` | cells blocked on each side of a chosen opening |

A script generated this trace for length six:

| opening | left row | right row | xor value |
|---|---|---|---|
| 1 | 0 | 3 | 1 |
| 2 | 0 | 2 | 1 |
| 3 | 0 | 1 | 1 |
| 4 | 1 | 0 | 1 |
| 5 | 2 | 0 | 1 |
| 6 | 3 | 0 | 1 |

Every opening leaves value 1, so the mex is 0 and Bane wins length six.

Rows of zero, one or two cells never reach three consecutive cells, so the game is a draw and the rule prints Joker. The program checks `cellCount >= 3` before it reports Bane.

## Code

**Input and output setup.** One bulk read fills the buffer, a hand scanner pulls out lengths, and output is collected in blocks.

```nim
const flushBlockBytes = 1 shl 17
const forbiddenEachSide = 2

var inputData = newString(1 shl 16)
var inputLength = 0
while true:
  if inputLength == inputData.len:
    inputData.setLen(inputData.len * 2)
  let readCount = stdin.readBuffer(addr inputData[inputLength], inputData.len - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount
inputData.setLen(inputLength)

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

The scanner skips spaces and line breaks. A buffer block is written only when it is full.

**Grundy table and answers.** Each length costs one sweep over its openings.

```nim
let caseCount = nextInt(inputData, scanPos)
var cellCounts = newSeq[int](caseCount)
var largestCellCount = 0
for caseIndex in 0 .. caseCount - 1:
  let cellCount = nextInt(inputData, scanPos)
  cellCounts[caseIndex] = cellCount
  if cellCount > largestCellCount:
    largestCellCount = cellCount

var grundyValues = newSeq[int](largestCellCount + 1)
var seenValues = newSeq[bool](largestCellCount + 4)
for cellCount in 1 .. largestCellCount:
  for index in 0 .. seenValues.len - 1:
    seenValues[index] = false
  var position = 1
  while position <= cellCount:
    let leftCells = position - 1 - forbiddenEachSide
    let rightCells = cellCount - position - forbiddenEachSide
    var leftValue = 0
    var rightValue = 0
    if leftCells > 0:
      leftValue = grundyValues[leftCells]
    if rightCells > 0:
      rightValue = grundyValues[rightCells]
    let combined = leftValue xor rightValue
    if combined < seenValues.len:
      seenValues[combined] = true
    position += 1
  var candidate = 0
  while candidate < seenValues.len and seenValues[candidate]:
    candidate += 1
  grundyValues[cellCount] = candidate

for caseIndex in 0 .. caseCount - 1:
  let cellCount = cellCounts[caseIndex]
  if cellCount >= 3 and grundyValues[cellCount] == 0:
    appendOutput("Bane\n")
  else:
    appendOutput("Joker\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

Out-of-row stretches contribute zero. The flag array is cleared before each length. The last flush writes every winner line.

## Complexity

The table covers every length up to the largest one in the input.

| phase | time | space |
|---|---|---|
| input read | one pass over T lengths | one input buffer |
| Grundy table | n openings for each length n up to N | two arrays of N entries |
| answer pass | one comparison per test | buffered output |

| measure | Big O |
|---|---|
| time | O(T + N^2) |
| space | O(N) |

A game-tree search would branch on every opening; the table reuses two shorter row values instead.

The table is built once, then every test is one lookup.
