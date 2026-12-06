# ADAMOLD — Ada and Mold (SPOJ)

<https://www.spoj.com/problems/ADAMOLD/>

## Problem

A row of N vegetables each carries a bloom value. Place K separators to cut the row into K + 1 contiguous groups. A group's mold value is the XOR sum of every pair inside it, and the total is the sum over all groups. Output the smallest total.

The first line holds N and K. The next lines hold the N bloom values. Output one integer, the smallest total mold value, which can exceed 32 bits.

| item | bound |
|---|---|
| vegetables N | 2 to 5000 |
| separators K | 1 to N - 1 |
| bloom value | 0 to 10^9 |
| judge limit | 5000 ms, 1536 MB |

Both the interval table and the split search have to stay cheap at these bounds.

Sample input:

```
6 1
1 2 3 4 5 6
```

Sample output:

```
12
```

## Idea

A group's mold value depends only on the bit counts of its plants, and the best cut for more groups never sits left of the best cut for fewer groups. A narrow-band search replaces the full scan.

Picture the row as a ribbon and the separators as scissor cuts. Each cut drops the XOR cost of the pairs it separates, so more cuts never cost more. The choices are the K cuts that drop the most.

The program runs three steps. First it fills a table with the mold value of every interval in one pass. Then it runs a dynamic program over the group count, one row per count. Each row uses divide and conquer: the best split of a longer prefix never sits left of the best split of a shorter prefix, so each half of the row tries only a narrow band of splits.

One candidate split costs one table read. A row costs about (N - k) log(N - k) reads. A plain row scan costs (N - k) squared reads, and rebuilding each interval cost from scratch adds another factor of N.

Takeaway: one table build plus a narrow split search covers the largest legal row.

## Why It Works

1. XOR is a sum over bits, so a group pays 2^b times the number of one-zero pairs at bit b, summed over every bit.
2. Appending the last plant of an interval adds its XOR with every earlier plant of that interval.
3. That gives `segmentCosts` in one pass: the cell for an interval equals the cell one plant shorter plus the running `addedCost`.
4. `previousCosts[splitIndex]` is the best total for the first `splitIndex` plants with one group fewer, so a candidate is that value plus `segmentCost(splitIndex, rightIndex)`.
5. The interval cost obeys the quadrangle inequality: for a ≤ b ≤ c ≤ d, cost(a,c) + cost(b,d) ≤ cost(a,d) + cost(b,c).
6. A split therefore stays optimal over a range of end positions, so the best split is monotone along the row.
7. `fillRow` uses that: it solves the middle end, then hands its split to the left half as a right bound and to the right half as a left bound.
8. When K is at least the number of adjacent unequal pairs, cutting at every change leaves every group constant, so the answer is 0.

| term | meaning |
|---|---|
| `segmentCosts` | mold value of every interval in one flat array |
| `costRowStart` | where the row of intervals ending at one index begins |
| `previousCosts` | best total per prefix for the current group count |
| `currentCosts` | the same for one group more |
| `fillRow` | recursive fill of one row over a narrowing band of splits |
| `infiniteCost` | sentinel above every legal total |

The table names every quantity the program carries.

A script trace of the sample with one separator:

| cut after plant | left cost | right cost | total |
|---|---|---|---|
| 1 | 0 | 42 | 42 |
| 2 | 3 | 24 | 27 |
| 3 | 6 | 6 | 12 |
| 4 | 24 | 3 | 27 |
| 5 | 42 | 0 | 42 |

The smallest total is 12, which matches the sample output. The same script reports 12, 7, 2, 1 and 0 for one to five separators, so extra cuts never raise the total.

One cell shows the build rule: cost(0,3) = cost(0,2) + (1 xor 3) + (2 xor 3) = 3 + 2 + 1 = 6.

## Code

**Input layer.** The whole stream is read once and scanned by index.

```nim
const flushBlockBytes = 1 shl 17
const infiniteCost = int64(1) shl 62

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
```

A non-digit byte ends a number, so wrapped or padded input parses the same way.
The reader keeps no per-line state beyond the shared buffer.

**Segment cost table.** One pass over increasing `rightIndex` fills every interval.

```nim
proc buildSegmentCosts() =
  costRowStart = newSeq[int](bloomCount + 1)
  for rightIndex in 1 .. bloomCount:
    costRowStart[rightIndex] = costRowStart[rightIndex - 1] + rightIndex - 1
  segmentCosts = newSeq[int64](costRowStart[bloomCount] + bloomCount)
  for rightIndex in 1 .. bloomCount:
    let rightValue = bloomValues[rightIndex - 1]
    let rowStart = costRowStart[rightIndex]
    let previousRowStart = costRowStart[rightIndex - 1]
    var addedCost: int64 = 0
    for leftIndex in countdown(rightIndex - 1, 0):
      addedCost = addedCost + (bloomValues[leftIndex] xor rightValue)
      segmentCosts[rowStart + leftIndex] =
        segmentCosts[previousRowStart + leftIndex] + addedCost
```

Row `rightIndex` holds the `rightIndex` intervals that end there, so the rows tile one flat array.
`addedCost` grows by one XOR per step, which keeps the pass at N(N + 1)/2 additions.
All cells are `int64`, since one interval can pass 2^31.

**Row fill.** Divide and conquer over ends and splits.

```nim
proc fillRow(rightLow: int, rightHigh: int, optLow: int, optHigh: int) =
  if rightLow > rightHigh:
    return
  let middleIndex = (rightLow + rightHigh) div 2
  var bestCost = infiniteCost
  var bestSplit = optLow
  var upperSplit = optHigh
  if upperSplit > middleIndex - 1:
    upperSplit = middleIndex - 1
  var splitIndex = optLow
  while splitIndex <= upperSplit:
    let candidateCost = previousCosts[splitIndex] + segmentCost(splitIndex, middleIndex)
    if candidateCost < bestCost:
      bestCost = candidateCost
      bestSplit = splitIndex
    splitIndex += 1
  currentCosts[middleIndex] = bestCost
  fillRow(rightLow, middleIndex - 1, optLow, bestSplit)
  fillRow(middleIndex + 1, rightHigh, bestSplit, optHigh)
```

The chosen split narrows the band for both halves, which is where the saving comes from.
`upperSplit` keeps one plant for every group already counted.
Deepest recursion is log2(N), so the stack stays small.

**Driver.** One group starts the program, and each pass adds one more.

```nim
proc solve() =
  readInput()
  if separatorCount >= countChanges():
    reportAnswer(0)
    return
  buildSegmentCosts()
  previousCosts = newSeq[int64](bloomCount + 1)
  currentCosts = newSeq[int64](bloomCount + 1)
  for rightIndex in 1 .. bloomCount:
    previousCosts[rightIndex] = segmentCost(0, rightIndex)
  var segmentIndex = 2
  while segmentIndex <= separatorCount + 1 and previousCosts[bloomCount] > 0:
    fillRow(segmentIndex, bloomCount, segmentIndex - 1, bloomCount - 1)
    for rightIndex in 0 .. bloomCount:
      let carriedCost = currentCosts[rightIndex]
      currentCosts[rightIndex] = previousCosts[rightIndex]
      previousCosts[rightIndex] = carriedCost
    segmentIndex += 1
  reportAnswer(previousCosts[bloomCount])
```

The row loop stops as soon as the total reaches 0, because it can never rise.
Rows are swapped by value, so no two names share one array.
The answer is printed once after the last row.

## Complexity

| phase | time | space |
|---|---|---|
| read and parse | one digit scan | O(N) |
| interval table | N(N + 1)/2 additions | N(N + 1)/2 numbers |
| group rows | K + 1 rows, each O(N log N) reads | two rows |
| output | one number | block buffer |

| measure | Big O |
|---|---|
| time | O(N squared + K N log N) |
| space | O(N squared) |

At N = 5000 the table holds 12.5 million numbers and the largest row count is 4999.
The plain row scan takes O(K N squared) reads and recomputes interval costs, so it needs far more work.

Takeaway: the table makes every interval cheap, and the monotone split keeps each row near linear.
