# G11_4 — Digits Count (SPOJ)

<https://www.spoj.com/problems/G11_4/>

## Problem

Diana writes every integer from the smaller endpoint through the larger endpoint
in base 10 without leading zeros. Count how many times each digit appears across
that whole list.

Each test case is one line with two integers. The problem header allows values
from 1 through 100000000, and the judge can present the two endpoints in either
order, so the code orders them first. A line with two zeros ends the input.
Print ten counts on one line, for digits 0 through 9 in order.

| Item | Bound |
|---|---|
| Endpoints | 1 to 100000000 |
| Test cases | until the 0 0 line |
| Judge limit | 1000 ms |

Counting every written integer cannot work near the upper endpoint.

Sample input:

```
1 9
12 321
5987 6123
12345678 12345679
0 0
```

Sample output:

```
0 1 1 1 1 1 1 1 1 1
61 169 163 83 61 61 61 61 61 61
134 58 28 24 23 36 147 24 27 47
0 2 2 2 2 2 2 2 1 1
```

## Idea

Think of house numbers on a long street, where each digit position has a rhythm.

Fix a position and count how often a chosen digit fills it.
Smaller leading digits leave all lower positions free.
Equal leading digits leave a bounded suffix.
The count from the smaller endpoint through the larger endpoint is the count
through the larger endpoint minus the count through one less than the smaller.

Position counting replaces millions of written integers with a few arithmetic steps.

## Why It Works

1. The count from the smaller endpoint through the larger endpoint equals the
   count through the larger endpoint minus the count through one less than the
   smaller endpoint.
2. Shorter numbers contribute fixed counts based on their digit length.
3. A smaller leading digit frees all remaining positions, giving 10 raised to
   that remainder.
4. An equal leading digit leaves only the numeric suffix available.

| Term | Meaning |
|---|---|
| `countThrough` | returns ten counts for the range 1 through a limit |
| `remainingPositions` | positions still free after the current digit |
| `suffixValue` | numeric value of digits after the current one |

Every position contributes an exact block of counts, so the sum is exact.

Script-generated example from `gen.py`:

```
9 0 1 1 1 1 1 1 1 1 1
99 9 20 20 20 20 20 20 20 20 20
100 11 21 20 20 20 20 20 20 20 20
```

Each line starts with a limit, then lists the ten counts for 1 through that
limit. For limit 9 the digit 0 is absent and each digit 1 through 9 appears once.
For limit 99 the digit 0 appears nine times and each other digit appears twenty
times. For limit 100 the extra number adds two zeros and one one, so zero rises
to eleven and one rises to twenty-one.

## Code

**Reader.** This block reads all input bytes through a buffer that doubles when
full, then scans them in place.

```nim
{.push checks: off.}
{.passC: "-O3".}

const digitZeroCode = 48
const outputBlockBytes = 1 shl 17

var inputCapacity = 1 shl 16
var inputBuffer = newSeq[char](inputCapacity)
var inputLength = 0

while true:
  if inputLength == inputCapacity:
    inputCapacity = inputCapacity * 2
    inputBuffer.setLen(inputCapacity)
  let readCount = stdin.readBuffer(addr inputBuffer[inputLength], inputCapacity - inputLength)
  if readCount <= 0:
    break
  inputLength += readCount

let inputPointer = cast[ptr UncheckedArray[char]](addr inputBuffer[0])
var scanPos = 0
```

`readBuffer` fills the buffer without one allocation per line.
`inputPointer` gives direct byte access during scanning.

**Scanner and powers.** This block reads one non-negative integer and prepares
powers of ten.

```nim
proc nextValue(position: var int): int64 =
  while position < inputLength and (inputPointer[position] < '0' or inputPointer[position] > '9'):
    position += 1
  var value = 0.int64
  while position < inputLength and inputPointer[position] >= '0' and inputPointer[position] <= '9':
    value = value * 10 + int64(int(inputPointer[position]) - digitZeroCode)
    position += 1
  value

var powersOfTen: array[12, int64]
powersOfTen[0] = 1
for exponent in 1..11:
  powersOfTen[exponent] = powersOfTen[exponent - 1] * 10
```

`nextValue` skips non-digits and builds a 64-bit value.
`powersOfTen` holds 10 raised to exponents up to 11.

**Counting function.** This block counts digits from one up to a given limit.

```nim
proc countThrough(limit: int64): array[10, int64] =
  for digit in 0..9:
    result[digit] = 0
  if limit < 1:
    return
  var boundDigits: array[12, int]
  var digitCount = 0
  var remaining = limit
  while remaining > 0:
    boundDigits[digitCount] = int(remaining mod 10)
    digitCount += 1
    remaining = remaining div 10
  for length in 1..<digitCount:
    for digit in 1..9:
      result[digit] += powersOfTen[length - 1]
    if length >= 2:
      for digit in 0..9:
        result[digit] += int64(length - 1) * 9 * powersOfTen[length - 2]
  for position in 0..<digitCount:
    let remainingPositions = digitCount - position - 1
    let currentDigit = boundDigits[digitCount - 1 - position]
    let smallestDigit = if position == 0: 1 else: 0
    for smallerDigit in smallestDigit..<currentDigit:
      result[smallerDigit] += powersOfTen[remainingPositions]
      if remainingPositions >= 1:
        for digit in 0..9:
          result[digit] += int64(remainingPositions) * powersOfTen[remainingPositions - 1]
    let suffixValue = limit mod powersOfTen[remainingPositions]
    result[currentDigit] += suffixValue + 1
```

The first loop handles all shorter digit lengths.
The second loop splits each position into smaller and equal leading digits.
All arithmetic stays in 64-bit integers.

**Output.** This block writes bytes into a fixed buffer and has no string
allocation per number.

```nim
var outputBuffer: array[outputBlockBytes, char]
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc appendByte(character: char) =
  if outputLength == outputBlockBytes:
    flushOutput()
  outputBuffer[outputLength] = character
  outputLength += 1

proc appendNumber(value: int64) =
  if value == 0:
    appendByte('0')
    return
  var digitBuffer: array[24, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digitBuffer[digitCount] = char(digitZeroCode + int(remaining mod 10))
    digitCount += 1
    remaining = remaining div 10
  while digitCount > 0:
    digitCount -= 1
    appendByte(digitBuffer[digitCount])
```

`appendNumber` converts one count into decimal digits in place.
`flushOutput` writes the block only when it is full.

**Answer loop.** This block orders each pair, subtracts two prefix counts and
prints ten differences.

```nim
while true:
  let lowerBound = nextValue(scanPos)
  if scanPos >= inputLength:
    break
  let upperBound = nextValue(scanPos)
  if lowerBound == 0 and upperBound == 0:
    break
  var firstEndpoint = lowerBound
  var secondEndpoint = upperBound
  if firstEndpoint > secondEndpoint:
    let swapValue = firstEndpoint
    firstEndpoint = secondEndpoint
    secondEndpoint = swapValue
  let beforeFirst = countThrough(firstEndpoint - 1)
  let throughSecond = countThrough(secondEndpoint)
  for digit in 0..9:
    if digit > 0:
      appendByte(' ')
    appendNumber(throughSecond[digit] - beforeFirst[digit])
  appendByte('\n')

flushOutput()
```

`beforeFirst` counts through one less than the smaller endpoint, and
`throughSecond` counts through the larger endpoint.
Spaces appear between counts but not after the last one.

## Complexity

Cost: constant work per test case, so O(T) time and O(I) space, where T is the
number of test cases and I is the input size in bytes.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Counting | nine positions times ten digits | one count array |
| Output | one write per 128 KiB block | block buffer |

Work per case does not grow with the numeric endpoints.

| Measure | Big O |
|---|---|
| Time | O(T) |
| Space | O(I) |

Writing and scanning every integer costs O(B - A + 1) per case instead.
