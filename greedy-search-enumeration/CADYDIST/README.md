# CADYDIST — Candy Distribution (SPOJ)
<https://www.spoj.com/problems/CADYDIST/>

## Problem

Each class needs one distinct candy type, and the cost of a type is its price times the class size. Choose the pairing with the least total cost.

Input is a sequence of cases. Each case has `classCount`, then that many class sizes, then that many candy prices.

A line holding 0 ends the input. Print one line per case with the least cost.

The table lists the input and judge limits.

| item | bound |
|---|---|
| classes N | 1 to 100000 |
| class size Ci | 1 to 100000 |
| candy price Pi | 1 to 100000 |
| judge limit | 301 ms, 1536 MB |

A product of two bounds can reach 10 to the 10th power.

The sample below is verbatim from the statement.

```
4
1 1 1 1
2 2 2 2
5
10 80 37 22 109
6 8 8 20 15
0
```

```
8
2120
```

The second case pairs 109 students with the price of 6.

## Idea

Match the largest class with the cheapest candy, like fitting the biggest box into the smallest slot. The exchange argument says any crossed pair can be swapped without raising the cost, so this pairing is optimal.

The implementation does not sort. Values stay between 1 and 100000, so two counting arrays record how many classes and prices have each value. A bit per value finds the next nonempty size and the next nonempty price. Each pair is consumed in one pass over the set bits.

Sorting would cost O(N log N) per case. Counting costs O(N + V) per case, where V is the value range. A shared bit table also avoids clearing 200000 counters after every case, which is what made many small cases slow.

One pass over the occupied values settles the case.

## Why It Works

1. Take two classes with sizes `a` and `b`, where `a` is at least `b`.
2. Take two prices `p` and `q`, where `p` is at least `q`.
3. The crossed cost `a*q + b*p` exceeds the sorted cost by `(a - b) * (p - q)`.
4. Swapping any inverted pair never raises the cost.
5. Repeating the swaps ends with sizes rising and prices falling.

| term | meaning |
|---|---|
| `sizeCounts` | how many classes have each size |
| `priceCounts` | how many candies have each price |
| `sizeBits` | one bit per size value that is still present |
| `priceBits` | one bit per price value that is still present |
| `totalCost` | accumulated product sum |

The accumulator uses `int64` because a single product reaches 10 to the 10th power.

In the second sample case, sizes become 10, 22, 37, 80, 109. Prices become 20, 15, 8, 8, 6.

The sum is 200 plus 330 plus 296 plus 640 plus 654, which is 2120.

The bit scan reads the lowest set bit of a size word and the highest set bit of a price word. Clearing a bit when its count reaches zero keeps the next case free of stale values.

## Code

**Reading and bit tables.** One buffered read feeds a digit scanner, and the two bit tables start empty.

```nim
import bitops

const flushBlockBytes = 1 shl 17
const maximumValue = 100000
const bucketCount = (maximumValue + 63) div 64

proc readStreamBytes(): string =
  var resultText = ""
  var chunk = newString(1 shl 16)
  while true:
    let got = readBuffer(stdin, addr chunk[0], chunk.len)
    if got <= 0:
      break
    let oldLength = resultText.len
    resultText.setLen(oldLength + got)
    copyMem(addr resultText[oldLength], addr chunk[0], got)
  return resultText

var inputData = readStreamBytes()
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var sizeCounts = newSeq[int32](maximumValue + 1)
var priceCounts = newSeq[int32](maximumValue + 1)
var sizeBits = newSeq[uint64](bucketCount)
var priceBits = newSeq[uint64](bucketCount)
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The scanner reads all whitespace as a separator. The two bit tables hold 1563 words each. The output buffer flushes at 128 KiB.

**Counting and pairing.** Each case sets bits while reading, then walks the set bits from opposite ends.

```nim
while true:
  let classCount = nextInt(inputData, scanPos)
  if classCount == 0:
    break
  var firstSizeWord = bucketCount - 1
  var lastSizeWord = 0
  var firstPriceWord = bucketCount - 1
  var lastPriceWord = 0
  for indexValue in 0 .. classCount - 1:
    let value = nextInt(inputData, scanPos)
    sizeCounts[value] += 1
    let wordIndex = value shr 6
    sizeBits[wordIndex] = sizeBits[wordIndex] or (1'u64 shl (value and 63))
    if wordIndex < firstSizeWord:
      firstSizeWord = wordIndex
    if wordIndex > lastSizeWord:
      lastSizeWord = wordIndex
  for indexValue in 0 .. classCount - 1:
    let value = nextInt(inputData, scanPos)
    priceCounts[value] += 1
    let wordIndex = value shr 6
    priceBits[wordIndex] = priceBits[wordIndex] or (1'u64 shl (value and 63))
    if wordIndex < firstPriceWord:
      firstPriceWord = wordIndex
    if wordIndex > lastPriceWord:
      lastPriceWord = wordIndex
  var sizeWord = firstSizeWord
  var priceWord = lastPriceWord
  var totalCost: int64 = 0
  while sizeWord <= lastSizeWord and priceWord >= firstPriceWord:
    while sizeWord <= lastSizeWord and sizeBits[sizeWord] == 0'u64:
      sizeWord += 1
    while priceWord >= firstPriceWord and priceBits[priceWord] == 0'u64:
      priceWord -= 1
    if sizeWord > lastSizeWord or priceWord < firstPriceWord:
      break
    let sizeValue = (sizeWord shl 6) + countTrailingZeroBits(sizeBits[sizeWord])
    let priceValue = (priceWord shl 6) + 63 - countLeadingZeroBits(priceBits[priceWord])
    let sharedCount = min(sizeCounts[sizeValue], priceCounts[priceValue])
    totalCost += int64(sharedCount) * int64(sizeValue) * int64(priceValue)
    sizeCounts[sizeValue] -= sharedCount
    priceCounts[priceValue] -= sharedCount
    if sizeCounts[sizeValue] == 0:
      sizeBits[sizeWord] = sizeBits[sizeWord] and not (1'u64 shl (sizeValue and 63))
    if priceCounts[priceValue] == 0:
      priceBits[priceWord] = priceBits[priceWord] and not (1'u64 shl (priceValue and 63))
```

The size scan moves upward from the smallest occupied word. The price scan moves downward from the largest. `sharedCount` consumes both sides at once. A zero count clears the bit so the next case starts clean.

**Output.** One line per case leaves through the block buffer.

```nim
  appendOutput($totalCost)
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
```

`totalCost` is formatted only once per case. The final write emits the last partial block.

## Complexity

The table shows the work in each phase.

| phase | time | space |
|---|---|---|
| input read | 2N values per case | one input string |
| counting | 2N increments | two count arrays and two bit tables |
| pairing | one pass over occupied words | one accumulator |
| output | one line per case | block buffer |

N is the case size and V is the value range.

| measure | Big O |
|---|---|
| time | O(N + V) per case |
| space | O(V) |

Enumerating assignments would cost N factorial pairings. The sorted pairing gives the optimum in one counting pass, and the bit tables keep many small cases cheap.
