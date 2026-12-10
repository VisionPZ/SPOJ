# ADABANKET — Ada and Banquet (SPOJ)

<https://www.spoj.com/problems/ADABANKET/>

## Problem

Split the friends into two nonempty groups so that the fewest friendships cross between the groups. A crossing friendship upsets both of its friends, so the answer is twice the number of crossing edges.

Input gives the friend count, then one line of N bits per friend. A one means friendship, the matrix is symmetric, and no friend befriends herself. Output the minimum total dissatisfaction.

| item | bound |
|---|---|
| friends N | 2 to 900 |
| matrix entries | 0 or 1, symmetric, diagonal 0 |
| crossing cost | 2 points per friendship |
| graph | connected, about 10 percent of pairs |
| judge limit | 2000 ms, 1536 MB |

The friend count rules out subset enumeration, so the design uses a graph algorithm.

Sample input:

```
2
0 1
1 0
```

The sample has two friends who know each other.

Sample output:

```
2
```

Any split puts one friendship across the rooms, which costs one point per friend.

## Idea

Finding the thinnest seam in a fabric works like this: pull the threads together and the last one pulled shows the seam. Stoer-Wagner runs one such pull per phase, records the cut the pull exposes, then merges the last two groups it touched. Repeating the phase over a shrinking table leaves the global minimum cut. Each phase costs O(N^2) array steps and there are N-1 phases, so the total time is O(N^3). Checking all 2^N partitions costs far more at N = 900. Find the cut, then double it for the two upset friends per edge.

## Why It Works

1. In one phase, adding the group most tightly connected to the grown set makes that weight the cut to the rest.
2. The last two groups of a phase can be merged without changing the value of any global minimum cut.
3. Every phase exposes one candidate cut, and the smallest candidate over all phases is the global minimum cut.
4. Each crossing friendship costs one point per endpoint, so the answer is twice the cut size.

| term | meaning |
|---|---|
| `friendship` | flat N by N table of edge weights, including weights of merged groups |
| `groupWeight` | summed weight from the grown set to each open slot |
| `phaseCutValue` | cut exposed by the current phase |
| `bestCutValue` | smallest phase cut found so far |

The four terms name the shrinking table, the running weight of each slot, and the two cut values.

A script trace of the five-friend sample:

```
side A: 0 1 2 3
side B: 4
crossing friendship: 0-4
cut size: 1
dissatisfaction: 2 * 1 = 2
```

The single crossing friendship produces the sample answer.

## Code

**Input and scanner.** The reader loads the whole stream into one string and parses the digits by hand.

```nim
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

let friendCount = nextInt(inputData, scanPos)
var friendship = newSeq[int32](friendCount * friendCount)
for rowIndex in 0 .. friendCount - 1:
  let rowOffset = rowIndex * friendCount
  for columnIndex in 0 .. friendCount - 1:
    friendship[rowOffset + columnIndex] = int32(nextInt(inputData, scanPos))
```

One pass over the bytes avoids a parse per line, and one flat array keeps the hot rows contiguous.

**Greedy phase.** Each step takes the heaviest open slot, records its weight, and adds its row to every weight.

```nim
var groupWeight = newSeq[int32](friendCount)
var activeCount = friendCount
var bestCutValue = high(int32)

while activeCount > 1:
  for slotIndex in 0 .. activeCount - 1:
    groupWeight[slotIndex] = 0
  var lastSlot = -1
  var previousSlot = -1
  var phaseCutValue: int32 = 0
  var chosenSlot = 0
  var chosenWeight: int32 = 0
  for phaseStep in 0 .. activeCount - 1:
    groupWeight[chosenSlot] = absentWeight
    previousSlot = lastSlot
    lastSlot = chosenSlot
    phaseCutValue = chosenWeight
    let rowOffset = chosenSlot * friendCount
    var nextSlot = 0
    var nextWeight = absentWeight
    for slotIndex in 0 .. activeCount - 1:
      let updatedWeight = groupWeight[slotIndex] + friendship[rowOffset + slotIndex]
      groupWeight[slotIndex] = updatedWeight
      if updatedWeight > nextWeight:
        nextWeight = updatedWeight
        nextSlot = slotIndex
    chosenSlot = nextSlot
    chosenWeight = nextWeight
  if phaseCutValue < bestCutValue:
    bestCutValue = phaseCutValue
```

A chosen slot drops to `absentWeight`, so the next scan skips it without a second branch.
The scan that adds a row also finds the next maximum, which halves the passes over the weights.

**Merge and compaction.** The last two slots merge, and the freed slot takes the row and column of the tail.

```nim
  let previousOffset = previousSlot * friendCount
  let lastOffset = lastSlot * friendCount
  for slotIndex in 0 .. activeCount - 1:
    friendship[previousOffset + slotIndex] += friendship[lastOffset + slotIndex]
  for slotIndex in 0 .. activeCount - 1:
    friendship[slotIndex * friendCount + previousSlot] += friendship[slotIndex * friendCount + lastSlot]
  let movedFrom = activeCount - 1
  if lastSlot != movedFrom:
    let movedRow = movedFrom * friendCount
    let removedRow = lastSlot * friendCount
    for slotIndex in 0 .. activeCount - 1:
      friendship[removedRow + slotIndex] = friendship[movedRow + slotIndex]
    for slotIndex in 0 .. activeCount - 1:
      friendship[slotIndex * friendCount + lastSlot] = friendship[slotIndex * friendCount + movedFrom]
  activeCount -= 1

var outputBuffer = ""
outputBuffer.add $(2'i64 * int64(bestCutValue))
outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Merging adds the two rows and the two columns, so the table stays symmetric while groups grow.
The output doubles the cut, because each crossing edge upsets both of its friends.

## Complexity

The active table shrinks by one slot per phase.

| phase | time | space |
|---|---|---|
| input read | one token scan | input string |
| cut phases | O(N^2) steps per phase | one weight array |
| merges | O(N^2) steps per phase | flat N by N table |
| output | one buffered write | tiny buffer |

The table dominates memory and keeps its size while slots merge.

| measure | Big O |
|---|---|
| time | O(N^3) |
| space | O(N^2) |

Trying all partitions needs 2^N checks, which is impossible at N = 900. The greedy phases find the same cut in cubic time.
