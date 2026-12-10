# TPERML — Permutation generator (SPOJ)

<https://www.spoj.com/problems/TPERML/>

## Problem

For each element count, starting index and count, print the next lexicographic permutations.
Permutations wrap after the last one. Print a blank line after each test.

Input: a test count, then one line per test with the element count, decimal index, and count to print. The index can have many digits. Output: one permutation per line, numbers separated by single spaces, then a blank line per test.

| Item | Bound |
|---|---|
| Tests `t` | at most 1000 |
| Elements `n` | 2 to 100 |
| Start index | from zero up to n factorial minus one |
| Count `m` | 1 to 100 |
| Judge limit | 4.505 s, 1536 MB |

The sample in and out:

```
12
2 1 1
3 3 3
4 16 3
4 5 9
2 1 1
2 1 1
3 5 1
5 91 7
2 1 1
5 100 7
3 5 1
2 1 1
```

```
2 1

2 3 1
3 1 2
3 2 1

3 4 1 2
3 4 2 1
4 1 2 3

1 4 3 2
2 1 3 4
2 1 4 3
2 3 1 4
2 3 4 1
2 4 1 3
2 4 3 1
3 1 2 4
3 1 4 2

2 1

2 1

3 2 1

4 5 1 3 2
4 5 2 1 3
4 5 2 3 1
4 5 3 1 2
4 5 3 2 1
5 1 2 3 4
5 1 2 4 3

2 1

5 1 4 2 3
5 1 4 3 2
5 2 1 3 4
5 2 1 4 3
5 2 3 1 4
5 2 3 4 1
5 2 4 1 3

3 2 1

2 1

```

## Idea

Treat the start index as a mixture of odometer wheels with radices from 2 to n, like reading a long number one digit at a time. Repeated division of the decimal index by each wheel's radix gives the wheel settings, which select elements from a shrinking list. The program then walks forward with an in-place next-permutation step. Unranking costs `O(n^2)` digit operations on a decimal string of at most 158 digits, and each printed line costs `O(n)`. Converting the whole index to a binary integer would need a big-integer type; wheel-by-wheel division uses only small integers.

## Why It Works

1. Every permutation of n elements has a unique rank. The rank runs from zero to n factorial minus one. Write it as factorial weights with each coefficient below its radix.
2. Dividing the index by each small radix from two up to n extracts these coefficients from the decimal digits without a big-integer library.
3. Choosing the coefficient for that position from the remaining elements builds the permutation at that rank.
4. Advancing one permutation in place keeps lexicographic order, and a failed advance means the last permutation, so the next one is the first.

| Term | Meaning |
|---|---|
| `factoradicDigits` | small radix coefficients obtained by repeated division of the decimal index |
| `remainder` | decimal digits of the index, least significant first |
| `unrank` | builds one permutation by picking `digits[elementCount - position]` from the remaining values |
| `nextPermutation` | advances in place, or reports the last permutation |

The table shows why the index never needs a wider integer type.

Case 4 16 3 from the sample:

```
index = 16
divide by 2: digit[2] = 0, rest 8
divide by 3: digit[3] = 2, rest 2
divide by 4: digit[4] = 2, rest 0
ranks by position: 2, 2, 0, last value
start [1,2,3,4] rank 2 -> 3, remaining [1,2,4]
rank 2 -> 4, remaining [1,2]
rank 0 -> 1, remaining [2]
last -> 2
permutations: 3 4 1 2, 3 4 2 1, 4 1 2 3
```

The trace matches the sample's third test case.

## Code

`firstDigitValue` maps a digit index to a byte. `flushBlockBytes` sets the 256 KiB output block.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
```

Both constants avoid repeated literals and bound the output buffer.

**Token reader.** Whitespace-delimited tokens are sliced from the one input buffer.

```nim
proc nextToken(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos += 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos += 1
  return inputData[tokenStart ..< scanPos]
```

The huge index stays a string slice, so no integer type limits it.

**Small parser.** Test counts and sizes fit in an `int`.

```nim
proc parseSmallInt(token: string): int =
  var value = 0
  for charPos in 0 .. token.len - 1:
    value = value * 10 + int(token[charPos]) - firstDigitValue
  return value
```

This handles `n`, `m`, and `t`, never the wide index.

**Direct digit writer.** Values up to 100 need at most three digits.

```nim
proc appendNumber(outputBuffer: var string, value: int) =
  if value >= 100:
    outputBuffer.add char(firstDigitValue + value div 100)
    outputBuffer.add char(firstDigitValue + (value div 10) mod 10)
  elif value >= 10:
    outputBuffer.add char(firstDigitValue + value div 10)
  outputBuffer.add char(firstDigitValue + value mod 10)
```

No integer-to-string conversion allocates a temporary string per number.

**Factoradic conversion.** Decimal digits are divided by each small radix in turn.

```nim
proc factoradicDigits(indexToken: string, elementCount: int): seq[int] =
  var remainder: seq[int]
  for charPos in countdown(indexToken.len - 1, 0):
    remainder.add int(indexToken[charPos]) - firstDigitValue
  var digits = newSeq[int](elementCount + 1)
  for divisor in 2 .. elementCount:
    var carry = 0
    for digitPos in countdown(remainder.len - 1, 0):
      var current = carry * 10 + remainder[digitPos]
      remainder[digitPos] = current div divisor
      carry = current mod divisor
    digits[divisor] = carry
  return digits
```

`remainder` holds decimal digits from right to left. Each pass divides once by the next radix and stores the remainder.

**Unranking.** Each coefficient selects one value from the shrinking list.

```nim
proc unrank(digits: seq[int], elementCount: int): seq[int] =
  var available: seq[int]
  for value in 1 .. elementCount:
    available.add value
  var permutation = newSeq[int](elementCount)
  for position in 0 .. elementCount - 1:
    let rank = digits[elementCount - position]
    permutation[position] = available[rank]
    available.delete(rank)
  return permutation
```

The loop runs exactly `n` times, with `n` at most 100.

**Advance.** The next permutation is built by reversing a growing suffix.

```nim
proc nextPermutation(permutation: var seq[int]): bool =
  var leftPos = permutation.len - 2
  while leftPos >= 0 and permutation[leftPos] >= permutation[leftPos + 1]:
    leftPos -= 1
  if leftPos < 0:
    return false
  var rightPos = permutation.len - 1
  while permutation[rightPos] <= permutation[leftPos]:
    rightPos -= 1
  swap permutation[leftPos], permutation[rightPos]
  var lowPos = leftPos + 1
  var highPos = permutation.len - 1
  while lowPos < highPos:
    swap permutation[lowPos], permutation[highPos]
    lowPos += 1
    highPos -= 1
  return true
```

A `false` result identifies the last permutation and triggers the wrap.

**Driver.** One read of all input and one buffered write of all output.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
let caseCount = parseSmallInt(nextToken(inputData, scanPos))
for _ in 1 .. caseCount:
  let elementCount = parseSmallInt(nextToken(inputData, scanPos))
  let indexToken = nextToken(inputData, scanPos)
  let permutationCount = parseSmallInt(nextToken(inputData, scanPos))
  let digits = factoradicDigits(indexToken, elementCount)
  var permutation = unrank(digits, elementCount)
  for emitted in 0 .. permutationCount - 1:
    for position in 0 .. elementCount - 1:
      appendNumber(outputBuffer, permutation[position])
      if position < elementCount - 1:
        outputBuffer.add ' '
    outputBuffer.add '\n'
    if not nextPermutation(permutation):
      permutation.setLen 0
      for value in 1 .. elementCount:
        permutation.add value
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
```

The blank line is appended after each case, including the last. Flushes happen only at block boundaries.

## Complexity

Most work is output, so the write path controls the runtime.

| Phase | Time | Space |
|---|---|---|
| Input read | one scan of the input bytes | input bytes |
| Unranking | `n` decimal divisions over at most 158 digits | `n` digits |
| One printed line | `n` digit appends and one advance | `n` values |
| Output | one write per 256 KiB block | block buffer |

The table shows that printing dominates unranking.

| Measure | Big O |
|---|---|
| Time | `O(t * (n^2 + m*n))` |
| Space | `O(n)` plus input and block buffers |

Generating every permutation up to the start index would take `O(index * n)` time; unranking finishes without walking earlier permutations.
