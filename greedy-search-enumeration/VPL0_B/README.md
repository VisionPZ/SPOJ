# VPL0_B — Basic Grapes Instinct (SPOJ)

<https://www.spoj.com/problems/VPL0_B/>

## Problem

Render a stemplot: split each value into a stem of value div U and a leaf of value mod U. List leaves in ascending order under each ascending stem. Line up every pipe by padding stems on the left.

Input starts with T. Each case gives N and U, then N values on separate lines. Output a scenario header, the stemplot, and a blank line for each case.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| values per case N | 1 to 10000 |
| stem unit U | 1 to 1000 |
| value si | 1 to 1000 |
| judge limit | 1000 ms, 1536 MB |

The largest legal file holds one million values, so both reading and ordering must stay linear.

Sample input:

```
2
17 10
44
46
47
49
63
64
66
68
68
72
72
75
76
81
84
88
106
5 23
1
9
127
23
73
```

Sample output:

```
Scenario #1:
 4 | 4 6 7 9
 6 | 3 4 6 8 8
 7 | 2 2 5 6
 8 | 1 4 8
10 | 6

Scenario #2:
0 | 1 9
1 | 0
3 | 4
5 | 12

```

## Idea

Tally the values into 1001 buckets instead of sorting them, like counting votes by writing one mark per vote.

A value and its bucket share one order. One ascending walk over the buckets emits every stem and every leaf in order. Each value `v` lands in bucket `v`, and the render walk reads bucket `v` under stem `v div U` with leaf `v mod U`. Counting costs one increment per value; the walk costs one step per bucket and one copy per leaf.

Sorting each case repeats comparisons and allocates a working array. At one million values that cost pushed the old version near the time limit. The program reads the whole input once in 1 MiB blocks. Output leaves in 128 KiB blocks, so the IO layer costs one pass over the bytes.

Takeaway: a frequency table over the bounded value range replaces the sort and fixes both output orders.

## Why It Works

1. Every value belongs to exactly one bucket, indexed by the value itself.
2. Bucket `v` sits under stem `v div U`, so walking `v` from 0 to 1000 walks the stems from low to high.
3. Inside one stem the values are consecutive, so their leaves `v mod U` also rise with `v`.
4. The count in bucket `v` says how many copies of that leaf to print.
5. The widest stem is the largest value div U, and its digit count pads every shorter stem on the left.

| term | meaning |
|---|---|
| `stemUnit` | divisor U that defines a stem |
| `largestValue` | biggest value in the case |
| `largestStem` | highest stem in the case, used for width |
| `stemWidth` | digit count of `largestStem` |
| `valueCounts` | bucket per value, reset for every case |
| `numberText` | precomputed decimal text for 0 to 1000 |

The render walk reads each bucket once and prints each stored copy once.

A script-generated trace for the second sample case, with U = 23:

```
value  ->  stem | leaf
1      ->     0 | 1
9      ->     0 | 9
23     ->     1 | 0
73     ->     3 | 4
127    ->     5 | 12
buckets with a mark: 1, 9, 23, 73, 127
stem width 1, so no padding
```

The trace produces the four lines of `Scenario #2`.

## Code

**Bulk reader and digit scanner.** One buffer holds the whole input and the scanner walks it by index.

```nim
const flushBlockBytes = 1 shl 17
const readBlockBytes = 1 shl 20
const maximumValue = 1000
const digitBase = 48

var inputData = ""
var inputChunk = newString(readBlockBytes)
while true:
  let readCount = readBuffer(stdin, addr inputChunk[0], readBlockBytes)
  if readCount <= 0:
    break
  let oldLength = inputData.len
  inputData.setLen(oldLength + readCount)
  copyMem(addr inputData[oldLength], addr inputChunk[0], readCount)

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - digitBase
    pos += 1
  return value
```

`readBuffer` moves 1 MiB per call instead of one line.
The scanner skips every non-digit, so line breaks and spaces cost nothing.
`copyMem` appends the block without copying the block twice.

**Shared writer and number table.** One buffer collects text, and small integers are formatted once.

```nim
var outputBuffer = ""

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var numberText = newSeq[string](maximumValue + 1)
for value in 0 .. maximumValue:
  numberText[value] = $value

var valueCounts = newSeq[int](maximumValue + 1)
```

The writer flushes only when the buffer is full.
`numberText` turns one million format calls into one million table reads.
`valueCounts` is reused by every case.

**Count, reset, render.** Each value increments its bucket, then one ascending walk prints the plot.

```nim
let testCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. testCount:
  let valueTotal = nextInt(inputData, scanPos)
  let stemUnit = nextInt(inputData, scanPos)
  for value in 0 .. maximumValue:
    valueCounts[value] = 0
  var largestValue = 0
  for valueIndex in 1 .. valueTotal:
    let value = nextInt(inputData, scanPos)
    valueCounts[value] += 1
    if value > largestValue:
      largestValue = value
  let largestStem = largestValue div stemUnit
  let stemWidth = numberText[largestStem].len
  outputBuffer.add "Scenario #"
  outputBuffer.add numberText[caseIndex]
  outputBuffer.add ":\n"
  for stem in 0 .. largestStem:
    let firstValue = stem * stemUnit
    var lastValue = firstValue + stemUnit - 1
    if lastValue > maximumValue:
      lastValue = maximumValue
    var leafTotal = 0
    for value in firstValue .. lastValue:
      leafTotal += valueCounts[value]
    if leafTotal == 0:
      continue
    for padIndex in 1 .. stemWidth - numberText[stem].len:
      outputBuffer.add ' '
    outputBuffer.add numberText[stem]
    outputBuffer.add " | "
    var firstLeaf = true
    for value in firstValue .. lastValue:
      for copyIndex in 1 .. valueCounts[value]:
        if not firstLeaf:
          outputBuffer.add ' '
        firstLeaf = false
        outputBuffer.add numberText[value - firstValue]
    outputBuffer.add '\n'
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

flushOutput()
```

The reset loop touches 1001 buckets, not the whole value list.
`leafTotal` skips empty stems without printing spaces.
The leaf is `value - firstValue`, which equals `value mod stemUnit` inside the stem range.
The header index comes from the same `numberText` table.

## Complexity

Counting replaces sorting, so time grows with the values and the emitted leaves.

| phase | time | space |
|---|---|---|
| input read | one pass over the input bytes | 1 MiB block plus the buffer |
| counting | O(N) increments plus O(1000) reset | 1001 buckets |
| rendering | O(1000) buckets plus every emitted leaf | 128 KiB block |
| output | block flushes | 128 KiB block |

| measure | Big O |
|---|---|
| time | O(T * (N + 1000 + output)) |
| space | O(1000 + output block) |

The naive form sorts each case in O(N log N) and formats every number on the fly. Both cost more per value than one bucket increment.

Takeaway: bounded values allow bucket counting, and counting makes both orderings free.
