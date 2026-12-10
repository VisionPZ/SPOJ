# AKVOD05 — Ross generates Data (SPOJ)

<https://www.spoj.com/problems/AKVOD05/>

## Problem

A list starts with K given non-negative integers. Each later value is the smallest non-negative integer absent from the K values before it. The question is the N-th value of the list.

Input starts with T, the number of cases. Each case has a line with N and K, then a line with the K known values. Output prints one integer per case.

| Item | Bound |
|---|---|
| Test cases T | 1 to 10 |
| Known values K | 1 to 100000 |
| Target position N | K + 1 to 100000000 |
| Known value | 0 to 100000000 |
| Judge limit | 2000 ms, 1536 MB |

A known value can exceed K, but every answer is at most K. Such a large value can never be the smallest missing number, so the program ignores it in its counters.

The sample case:

```
2
7 4
0 4 3 2
8 5
4 7 2 3 0
```

```
4
5
```

## Idea

Picture the K most recent values as numbered tickets in a tray. The next number is the lowest ticket number missing from the tray, so that number is written and then joins the tray.

A tray of K tickets can hide at most K numbers, so the missing number is at most K. Generate the next K values. Each new value cannot repeat any value inside its own window, so those K values are all different. With the following value they are exactly the K+1 numbers 0 to K. From index K on, the list repeats every K+1 values.

The program generates K+1 values from index K to index 2K, then maps a large N into that stored block with one modulo. A tree of 64-bit words answers "smallest missing value" in O(log K) per step. A plain rescan from zero costs up to K per step, which is K squared per case at K=100000 and too slow.

## Why It Works

1. The window holds K values, so at most K numbers appear and the mex is at most K.
2. The window for position t holds positions t-K through t-1. One update drops the oldest value and adds the new one.
3. For K <= i < j <= 2K-1, value i sits inside the window of value j, so value j differs from value i.
4. Values K through 2K-1 are therefore K different numbers from 0 to K. Exactly one number of 0..K is left, and it becomes value 2K.
5. The next window drops value K and adds that missing number, so its mex is value K again. Shifting one step at a time gives value 2K+1 = value K.
6. A target index at or after K maps to stored value K plus (targetIndex - K) mod (K+1).

| Term | Meaning |
|---|---|
| K | window size, the number of earlier values that decide the next one |
| periodStart | index K, where the repeating part begins |
| periodLength | K+1, the number of values in one full rotation |
| targetIndex | N-1, the zero-based position asked for |
| withinPeriod | offset inside one rotation, targetIndex minus periodStart mod periodLength |

A script generated the list for K=4 and the known values 0 4 3 2:

```
index   0  1  2  3  4  5  6  7  8  9 10 11 12 13 14
value   0  4  3  2  1  0  4  3  2  1  0  4  3  2  1
                     ^
                     period starts at 4, length 5
```

N=7 is index 6, so the answer is 4. N=100000000 is index 99999999, and (99999999 - 4) mod 5 = 0, so the answer is the value at index 4, which is 1.

## Code

**Input and scanner.** The program reads all of standard input once and parses integers by hand.

```nim
import bitops

const flushBlockBytes = 1 shl 17
const wordBits = 64
const allBitsOn = not uint64(0)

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
```

The read loop copies every line into one buffer, so the parser never touches the stream again. The scanner skips every non-digit, which covers spaces, tabs and line breaks. The cost is one pass over the input bytes.

**Output buffer.** Answers collect in one buffer and leave in 128 KiB blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write per block replaces one write per answer. The buffer is reused with `setLen 0`, so no new string is allocated.

**Missing-value tree.** One bit per value marks which values are present. A tree over 64-bit words marks which word still holds a missing value.

```nim
proc storeWordState(presentBits: seq[uint64], blockTree: var seq[int32], blockBase: int, wordIndex: int) =
  var node = blockBase + wordIndex
  if presentBits[wordIndex] == allBitsOn:
    blockTree[node] = 0
  else:
    blockTree[node] = 1
  node = node div 2
  while node >= 1:
    blockTree[node] = blockTree[2 * node] + blockTree[2 * node + 1]
    node = node div 2

proc firstAbsentValue(presentBits: seq[uint64], blockTree: seq[int32], blockBase: int): int =
  var node = 1
  while node < blockBase:
    if blockTree[2 * node] > 0:
      node = 2 * node
    else:
      node = 2 * node + 1
  let wordIndex = node - blockBase
  return wordIndex * wordBits + countTrailingZeroBits(not presentBits[wordIndex])
```

A tree leaf is 1 when its word has a zero bit, so the descent lands on the leftmost word with a missing value. `countTrailingZeroBits` then picks the first zero bit inside that word, which is the smallest missing value. `storeWordState` runs only when a word becomes full or stops being full, so a normal update changes one bit.

**Simulation and lookup.** Each case builds the window, generates values up to index 2K, then answers in constant time.

```nim
let testCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. testCount - 1:
  let targetPosition = nextInt(inputData, scanPos)
  let windowSize = nextInt(inputData, scanPos)
  let periodStart = windowSize
  let simulationEnd = 2 * windowSize
  let valueCount = windowSize + 2
  let wordCount = (valueCount + wordBits - 1) div wordBits
  var sequence = newSeq[int](simulationEnd + 1)
  var frequency = newSeq[int](valueCount)
  for position in 0 .. windowSize - 1:
    let knownValue = nextInt(inputData, scanPos)
    sequence[position] = knownValue
    if knownValue <= windowSize:
      frequency[knownValue] += 1
  var blockBase = 1
  while blockBase < wordCount:
    blockBase = blockBase * 2
  var presentBits = newSeq[uint64](wordCount)
  var blockTree = newSeq[int32](2 * blockBase)
  for value in 0 .. valueCount - 1:
    if frequency[value] > 0:
      presentBits[value div wordBits] = presentBits[value div wordBits] or (uint64(1) shl (value mod wordBits))
  for bit in (valueCount - (wordCount - 1) * wordBits) .. wordBits - 1:
    presentBits[wordCount - 1] = presentBits[wordCount - 1] or (uint64(1) shl bit)
  for wordIndex in 0 .. wordCount - 1:
    if presentBits[wordIndex] != allBitsOn:
      blockTree[blockBase + wordIndex] = 1
  for node in countdown(blockBase - 1, 1):
    blockTree[node] = blockTree[2 * node] + blockTree[2 * node + 1]
  var currentMex = firstAbsentValue(presentBits, blockTree, blockBase)
  for position in windowSize .. simulationEnd:
    let generatedValue = currentMex
    sequence[position] = generatedValue
    let expiredValue = sequence[position - windowSize]
    if expiredValue <= windowSize:
      frequency[expiredValue] -= 1
      if frequency[expiredValue] == 0:
        let expiredWord = expiredValue div wordBits
        let wasFull = presentBits[expiredWord] == allBitsOn
        presentBits[expiredWord] = presentBits[expiredWord] and not (uint64(1) shl (expiredValue mod wordBits))
        if wasFull:
          storeWordState(presentBits, blockTree, blockBase, expiredWord)
        if expiredValue < currentMex:
          currentMex = expiredValue
    frequency[generatedValue] = 1
    let generatedWord = generatedValue div wordBits
    presentBits[generatedWord] = presentBits[generatedWord] or (uint64(1) shl (generatedValue mod wordBits))
    if presentBits[generatedWord] == allBitsOn:
      storeWordState(presentBits, blockTree, blockBase, generatedWord)
    if frequency[currentMex] > 0:
      currentMex = firstAbsentValue(presentBits, blockTree, blockBase)
  let targetIndex = targetPosition - 1
  if targetIndex < periodStart:
    appendOutput($sequence[targetIndex])
  else:
    let periodLength = windowSize + 1
    let withinPeriod = (targetIndex - periodStart) mod periodLength
    appendOutput($sequence[periodStart + withinPeriod])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The frequency array covers values 0 to K only, because no answer can be larger. When the expired value was the last copy of a number below `currentMex`, the mex drops to it at once and no search runs. In the other case the tree finds the next missing value. The padding bits of the last word are set to present, so a full word always means "no missing value here".

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | one pass over all bytes | one input string |
| Build window and tree | O(K) | K+2 counters, one bit per value, a tree over K/64 words |
| Generate K+1 values | O(K log K) | 2K+1 stored values |
| Answer lookup | O(1) | none extra |

| Measure | Value |
|---|---|
| Time per case | O(K log K) |
| Space per case | O(K) |
| Time in N | none, N enters only the modulo |

The tree descent costs at most log2(K) steps per generated value, and the bit update is constant time. A rescan from zero would cost up to K per step and O(K squared) per case. Simulating all the way to N would cost O(N) per case and fail at N=100000000.
