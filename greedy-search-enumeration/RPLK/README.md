# RPLK — Kind and gently (SPOJ)

<https://www.spoj.com/problems/RPLK/>

## Problem

A staircase is cut from wooden boards, and each step takes one board height plus a fixed separator height. The task is the largest total height reachable with at most a given number of steps.

The first line holds the number of cases T. Each case starts with E, M, K, W: the board count, the overlap, the separator height and the step budget. Then E lines give each board's height and width. Print `Scenario #i: ` followed by the maximum total height, one line per case.

| item | bound |
|---|---|
| cases T | 1 to 200 in the small file, 1 to 10 in the large file |
| boards E | 1 to 100000 |
| overlap M | 1 to 1000 |
| separator K | 0 to 100000 |
| step budget W | 1 to 10000 |
| board width and height | 1 to 1000 |
| judge limit | 1000 ms, 1536 MB |

The board count reaches 100000, so one pass over the boards is affordable and a pass over every step is not.

Sample input:

```
3
5 1 1 3
6 2
5 10
4 20
3 15
1 1
3 1 0 5
3 15
2 20
1 60
2 1 1 25
15 10
12 10
```

Sample output:

```
Scenario #1: 19
Scenario #2: 15
Scenario #3: 145
```

## Idea

Take the tallest steps first, like picking the tallest books off a row of shelves. A small counting array groups steps by board height, and one downward scan spends the budget without building the full step list.

A board of width WE yields WE div (M+1) steps, and every one of them is worth HE + K. Counting the steps of each height costs one array update per board. The downward scan visits at most 1001 heights per case, because the separator K is the same for every step in a case.

The naive way lists every step and sorts that list. The largest case holds up to 50 million steps, so the list is slow to build and slow to sort. Counting by height keeps the work linear in the boards.

## Why It Works

1. Each step occupies exactly M+1 units of board width.
2. A board of width WE therefore supplies WE div (M+1) steps.
3. A step cut from a board of height HE is worth HE + K.
4. All steps of one height have the same value.
5. Values are positive, so the best staircase uses L = min(W, total steps).
6. The best L steps are the L largest values, and a scan from tall heights to short visits them in order.

| term | meaning |
|---|---|
| `stepWidth` | width one step consumes, M+1 |
| `pieceHeights` | heights of the boards in the current case |
| `pieceStepCounts` | steps cut from each board |
| `stepsByHeight` | number of steps available at each board height |
| `highestHeight` | tallest board in the case |
| `remainingSteps` | steps still allowed |
| `totalHeight` | accumulated height, held in 64 bits |

The table names the data kept for one case.

A script trace for the first sample uses M = 1 and K = 1. The step width is 2, and the step values are 7, 6, 5, 4, and 2.

| board | steps | value per step |
|---|---|---|
| 6 x 2 | 1 | 7 |
| 5 x 10 | 5 | 6 |
| 4 x 20 | 10 | 5 |
| 3 x 15 | 7 | 4 |
| 1 x 1 | 0 | 2 |

Taking the three largest values gives 7 + 6 + 6 = 19. This matches the first sample answer.

Width division is exact integer division, so no rounding appears. The height array is sized from the tallest board seen, which avoids a fixed guess.

## Code

**Input and scanning.** The reader pulls the whole stream in 1 MiB blocks and the scanner walks it by index.

```nim
const flushBlockBytes = 1 shl 17

{.push checks: off.}

proc readInput(): string =
  var chunk = newString(1 shl 20)
  while true:
    let got = stdin.readBuffer(addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + got)
    copyMem(addr result[oldLength], addr chunk[0], got)

proc nextInt(data: string, scanPos: var int): int {.inline.} =
  let length = data.len
  while scanPos < length and (data[scanPos] < '0' or data[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < length and data[scanPos] >= '0' and data[scanPos] <= '9':
    value = value * 10 + (int(data[scanPos]) - 48)
    scanPos += 1
  value

let inputData = readInput()
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
```

One copy per block moves the stream into memory.
The scanner skips spaces and line breaks, so any whitespace layout parses.
Runtime checks are off for this arithmetic; every index stays inside its array.

**Output.** Answers go into one buffer and leave in blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer is reused with `setLen 0` instead of a fresh string.

**Bucketing.** Each board becomes one count at its height.

```nim
var pieceHeights: seq[int] = @[]
var pieceStepCounts: seq[int] = @[]

for caseIndex in 1 .. caseCount:
  let pieceCount = nextInt(inputData, scanPos)
  let overlap = nextInt(inputData, scanPos)
  let separatorHeight = nextInt(inputData, scanPos)
  let maxSteps = nextInt(inputData, scanPos)
  let stepWidth = overlap + 1
  if pieceHeights.len < pieceCount:
    pieceHeights.setLen(pieceCount)
    pieceStepCounts.setLen(pieceCount)
  var highestHeight = 0
  for pieceIndex in 0 ..< pieceCount:
    let height = nextInt(inputData, scanPos)
    let width = nextInt(inputData, scanPos)
    pieceHeights[pieceIndex] = height
    pieceStepCounts[pieceIndex] = width div stepWidth
    if height > highestHeight:
      highestHeight = height
  var stepsByHeight = newSeq[int](highestHeight + 1)
  for pieceIndex in 0 ..< pieceCount:
    stepsByHeight[pieceHeights[pieceIndex]] += pieceStepCounts[pieceIndex]
```

The two board arrays grow once and are reused by later cases.
A board narrower than one step stores a zero and adds nothing.
`highestHeight` sets the exact array range, so no height is guessed.

**Greedy scan.** Heights are visited from tall to short until the budget runs out.

```nim
  var remainingSteps = maxSteps
  var totalHeight: int64 = 0
  var heightCursor = highestHeight
  while heightCursor >= 0 and remainingSteps > 0:
    let availableSteps = stepsByHeight[heightCursor]
    if availableSteps > 0:
      let stepValue = heightCursor + separatorHeight
      if availableSteps > remainingSteps:
        totalHeight += int64(remainingSteps) * int64(stepValue)
        remainingSteps = 0
      else:
        totalHeight += int64(availableSteps) * int64(stepValue)
        remainingSteps -= availableSteps
    heightCursor -= 1
  appendOutput("Scenario #")
  appendOutput($caseIndex)
  appendOutput(": ")
  appendOutput($totalHeight)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The scan stops as soon as the budget is spent.
`totalHeight` uses 64 bits for large products.
The final write flushes the buffered answers.

## Complexity

Boards are read once, then counted into height slots.

| phase | time | space |
|---|---|---|
| input read | one pass over the stream | one input buffer |
| scanning | one pass over the numbers | two board arrays |
| bucketing | one pass over the boards | height array |
| greedy scan | at most 1001 heights | constant scratch |
| output | one buffered write | one output buffer |

Bucketing and the greedy scan dominate the board read.

| measure | Big O |
|---|---|
| time | O(E + H) per case, with H the tallest board height |
| space | O(E + H) per case |

H is at most 1000, so the scan is a small constant. Listing and sorting every step would cost O(S log S) for up to 50 million steps.
