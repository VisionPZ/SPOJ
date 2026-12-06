# PZZAPGON — Pizza and pigeons (SPOJ)

<https://www.spoj.com/problems/PZZAPGON/>

## Problem

A pizza courier starts at the shop on grid point (0,0) and visits N addresses in order. Each input line describes one leg of the trip as a run of moves, such as `2N 4W 3S 2E`. After the last delivery a pigeon flies straight home. Print that straight-line distance rounded up to a whole number.

The first line is N, the number of legs. Each of the next N lines holds one or more moves. A move is a non-negative decimal count followed by one of N, S, E or W. The statement gives no cap on a count. Output one integer: the ceiling of the Euclidean distance from the final point back to (0,0).

| item | bound |
|---|---|
| legs N | fewer than 100 |
| moves per line | one or more |
| move count | non-negative decimal, no stated cap |
| direction letters | N, S, E, W |
| judge limit | 1000 ms, 1536 MB |
| source limit | 50000 B |

Sample input:

```
3
4W 4N
3E 5S
2W 4N
```

Sample output:

```
5
```

The sample nets three steps west and three steps north.

## Idea

Treat the city as graph paper and keep one running address. North and south change one coordinate, east and west change the other. The pigeon flies along the diagonal from the final address back to the shop, so the answer is that diagonal length rounded up.

The real algorithm parses every move after the count line. Two signed 64-bit counters hold the net displacement. A ceiling square root then comes from integer Newton steps, so rounding never depends on floating point. Each move costs constant work, and the root search costs a few dozen divisions. Walking every grid unit would cost time proportional to the step counts, which can dwarf the input size.

The trap is that N counts legs, not moves. A leg may hold any number of moves, and the sample passes even if only the first N tokens are read.

## Why It Works

1. Moves on the same axis add with signs, so the final point is the sum of all moves.
2. The squared distance is the sum of the two squared net displacements.
3. Rounding up asks for the smallest integer whose square is at least that sum.
4. Newton steps from a float seed settle on the floor, and two integer checks lift it to the ceiling.
5. Coordinates up to 2147483647 stay in exact 64-bit arithmetic; one empty axis skips the root search entirely.

| term | meaning |
|---|---|
| `northSouth` | net displacement on the north south axis |
| `eastWest` | net displacement on the east west axis |
| `stepCount` | count from one move token |
| `squaredDistance` | sum of the two squared displacements |
| `root` | candidate ceiling distance |

For the sample the legs give (-4,+4), (+3,-5) and (-2,+4). Their sum is (-3,+3). The squared distance is 18, so the ceiling square root is 5.

The zero rule returns the other axis without any search. Exact arithmetic covers every coordinate a 32-bit judge case can hold.

## Code

**Imports, scanner and output buffer.** The reader loads the whole stream once. The scanner walks digits by index, and the buffer flushes in blocks.

```nim
import math

const flushBlockBytes = 1 shl 17
const firstDigitValue = 48
const maximumExactCoordinate: int64 = 2147483647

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
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc isDirectionLetter(character: char): bool =
  return character == 'N' or character == 'S' or character == 'E' or character == 'W'
```

`nextInt` reads the leg count. `isDirectionLetter` marks the end of each count.

**Move scanning.** The count line is consumed first. The loop then reads every count and direction pair in the rest of the stream.

```nim
discard nextInt(inputData, scanPos)
var northSouth: int64 = 0
var eastWest: int64 = 0
while scanPos < inputData.len:
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  var stepCount: int64 = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    stepCount = stepCount * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos += 1
  while scanPos < inputData.len and not isDirectionLetter(inputData[scanPos]):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  let directionChar = inputData[scanPos]
  scanPos += 1
  case directionChar:
    of 'N':
      northSouth += stepCount
    of 'S':
      northSouth -= stepCount
    of 'E':
      eastWest += stepCount
    of 'W':
      eastWest -= stepCount
    else:
      discard
```

The outer loop reads a count, skips to its letter, and applies the sign. Line breaks, extra spaces and a missing final newline do not matter.

**Ceiling square root.** A float seed lands near the answer, Newton steps remove overshoot, and two checks settle the ceiling.

```nim
proc ceilingSquareRoot(value: int64): int64 =
  if value <= 0:
    return 0
  var root = int64(sqrt(float64(value)))
  if root < 1:
    root = 1
  while root > value div root:
    root = (root + value div root) div 2
  while root + 1 <= value div (root + 1):
    root += 1
  if root * root < value:
    root += 1
  return root
```

The division form avoids overflow that a direct square could cause.

**Ceiling distance.** An empty axis short-circuits. Small coordinates use the exact root, and larger ones use a scaled float estimate.

```nim
let northDistance = abs(northSouth)
let eastDistance = abs(eastWest)
if northDistance == 0:
  appendOutput($eastDistance)
elif eastDistance == 0:
  appendOutput($northDistance)
elif northDistance <= maximumExactCoordinate and eastDistance <= maximumExactCoordinate:
  let squaredDistance = northDistance * northDistance + eastDistance * eastDistance
  appendOutput($ceilingSquareRoot(squaredDistance))
else:
  let approximateDistance = sqrt(float64(northDistance) * float64(northDistance) + float64(eastDistance) * float64(eastDistance))
  var root = int64(approximateDistance)
  if float64(root) < approximateDistance:
    root += 1
  appendOutput($root)
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

`ceilingSquareRoot` starts from a float seed, applies Newton steps while the guess is too high, then lifts the floor to the ceiling. The final write emits one line.

## Complexity

Every token is parsed once. The root search is logarithmic in the distance and touches only two counters.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | one input string |
| displacement | constant work per move | two int64 counters |
| square root | a few dozen divisions | constant extra space |

| measure | Big O |
|---|---|
| time | O(T + log D) for T tokens and distance D |
| space | O(1) beyond input and output |

Walking each grid unit would cost O(S) for a total step count S, which the input does not bound.
