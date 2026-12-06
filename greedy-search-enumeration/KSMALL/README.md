# KSMALL — K-th smallest number (SPOJ)

<https://www.spoj.com/problems/KSMALL/>

## Problem

A fixed C-style generator turns four numbers into five million 32-bit values. Report the `K`-th smallest generated value.

Input: one line with `a b mod K`. Output: one integer, the `K`-th smallest value.

| item | bound |
|---|---|
| seeds `a`, `b` | 0 to 65535 |
| modulus `mod` | 2 to 2^32 - 1 |
| rank `K` | 1 to 5000000 |
| values generated | 5000000 |
| judge limit | 0.1 s to 1 s, hardest file 0.1 s |
| judge memory | 1536 MB |

Sample input:

```
2 3 100000007 23
```

Sample output:

```
434
```

## Idea

Count the top 12 bits of every value first, like sorting mail by postcode before sorting by house number. The first count finds the postcode that holds rank `K`. The second count looks at house numbers inside that postcode only.

The generator advances two 32-bit states with wraparound. Each value is `((a << 16) + b) mod mod`. One pass stores the values and counts their top 12 bits. A scan of at most 4096 counters finds the top digit that holds rank `K`. A second pass counts the remaining bits only for values with that top digit.

The first table is 16 KiB, small enough to stay in the processor's fast level-1 cache. A 16-bit top digit would make a 256 KiB table, which spills that cache and slows the hot loop on the judge's older processor.

Sorting five million values costs about 110 million comparisons. The two counting passes compare no values with each other.

The takeaway: split each value into a small top digit and the remaining bits, then count only the winning bucket.

## Why It Works

1. Every generated value is below `mod`, so it is below `2^32`.
2. `valueBits` is the number of bits needed to write `mod - 1`.
3. The top `firstBits` bits form the first digit, at most 12 bits wide.
4. The other `shift` bits form the second digit.
5. The first histogram counts every value by top digit.
6. The cumulative count identifies the top digit whose range contains rank `K`.
7. Inside that digit, the second histogram identifies the exact value at rank `K`.
8. Duplicates land in the same slot, so repeated values need no special case.

The table names each moving part.

| term | meaning |
|---|---|
| `stateFirst`, `stateSecond` | generator states, wrapped to 32 bits |
| `valueBits` | bits needed for `mod - 1` |
| `shift` | first-digit width; `valueBits - firstBits` |
| `firstCounts` | frequency of each top digit |
| `secondCounts` | frequency of each low digit inside the chosen top digit |
| `targetRank` | requested rank, counted from one |
| `targetWithin` | rank relative to the chosen top digit |

The code uses these names unchanged.

Worked example with four values and `mod = 100000007`. Here `valueBits` is 27, `firstBits` is 12, and `shift` is 15.

| value | top digit (`value >> 15`) | low bits (`value & 32767`) |
|---|---|---|
| 5 | 0 | 5 |
| 261 | 0 | 261 |
| 7 | 0 | 7 |
| 40000 | 1 | 7232 |

For rank 2, the top histogram is `{0: 3, 1: 1}`. Digit 0 holds ranks 1 through 3, so the rank inside it is 2. Its low bits are `5, 261, 7`, which sort to `5, 7, 261`. The answer is 7.

Nim's `uint32` arithmetic wraps on overflow, matching the C generator exactly.

## Code

**Build settings and storage.** The pragmas keep the judge's build from adding checks or dropping the C compiler to a slower level. The large arrays live in static storage, so no allocation pass is paid at run time.

```nim
{.push checks: off.}
{.passC: "-O3".}

const sequenceLength = 5000000
const maximumFirstBits = 12
const maximumFirstBuckets = 1 shl maximumFirstBits
const maximumSecondBuckets = 1 shl (32 - maximumFirstBits)

var generatedValues: array[sequenceLength, uint32]
var firstCounts: array[maximumFirstBuckets, int32]
var secondCounts: array[maximumSecondBuckets, int32]
```

**Input and scanner.** Four numbers are read from one input string by a hand digit scanner.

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

let firstSeed = uint32(nextInt(inputData, scanPos))
let secondSeed = uint32(nextInt(inputData, scanPos))
let modulus = uint32(nextInt(inputData, scanPos))
let targetRank = nextInt(inputData, scanPos)
```

**First digit.** `valueBits` sizes the split, and the generation loop stores each value and counts its top digit.

```nim
var valueBits = 0
var probe = modulus - 1
while probe > 0'u32:
  valueBits += 1
  probe = probe shr 1

var firstBits = maximumFirstBits
if firstBits > valueBits:
  firstBits = valueBits
let shift = valueBits - firstBits
let firstBucketCount = 1 shl firstBits
let secondBucketCount = 1 shl shift

var stateFirst = firstSeed
var stateSecond = secondSeed
for valueIndex in 0 .. sequenceLength - 1:
  stateFirst = 31014'u32 * (stateFirst and 65535'u32) + (stateFirst shr 16)
  stateSecond = 17508'u32 * (stateSecond and 65535'u32) + (stateSecond shr 16)
  let generatedValue = ((stateFirst shl 16) + stateSecond) mod modulus
  generatedValues[valueIndex] = generatedValue
  firstCounts[int(generatedValue shr shift)] += 1
```

**Winning bucket.** A cumulative scan of at most 4096 counters finds the top digit that holds rank `K`.

```nim
var selectedFirst = 0
var seenBefore = 0
for bucket in 0 .. firstBucketCount - 1:
  let nextSeen = seenBefore + int(firstCounts[bucket])
  if nextSeen >= targetRank:
    selectedFirst = bucket
    break
  seenBefore = nextSeen
let targetWithin = targetRank - seenBefore
```

`targetWithin` is the rank inside the chosen top digit.

**Exact value.** A second pass counts the low digits only inside the winning bucket.

```nim
var answer = uint32(selectedFirst)
if shift > 0:
  let lowMask = uint32(secondBucketCount - 1)
  for valueIndex in 0 .. sequenceLength - 1:
    let generatedValue = generatedValues[valueIndex]
    if int(generatedValue shr shift) == selectedFirst:
      secondCounts[int(generatedValue and lowMask)] += 1
  var selectedSecond = 0
  var lowSeen = 0
  for bucket in 0 .. secondBucketCount - 1:
    let nextSeen = lowSeen + int(secondCounts[bucket])
    if nextSeen >= targetWithin:
      selectedSecond = bucket
      break
    lowSeen = nextSeen
  answer = (uint32(selectedFirst) shl shift) or uint32(selectedSecond)
```

**Output.** One small result goes through one write.

```nim
var outputBuffer = ""
outputBuffer.add $answer
outputBuffer.add '\n'
stdout.write outputBuffer
```

## Complexity

The phases run in this order.

| phase | time | space |
|---|---|---|
| generation and first histogram | 5000000 steps | 20 MB of values, 16 KiB of counters |
| first scan | at most 4096 steps | constant |
| second histogram | 5000000 checks | up to 4 MiB of counters, touched only where needed |
| second scan and output | at most 2^20 steps | small buffer |

The total is two linear passes plus a short counter scan.

The same cost in Big O:

| measure | Big O |
|---|---|
| time | O(n + 2^20), n = 5000000 |
| space | O(n) |
| comparisons between values | zero |

Sorting is the slower contrast.
