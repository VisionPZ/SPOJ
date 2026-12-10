# CLTZ — Collatz (SPOJ)

<https://www.spoj.com/problems/CLTZ/>

## Problem

Given decimal integers up to 10^1888, count the steps of the Collatz recurrence until each reaches 1. The first term is the input itself, so an input of 1 has answer 1.

Input holds one positive integer per line until end of file. Output one step count per line.

| Item | Bound |
|---|---|
| Input value N | at most 10^1888 |
| Input style | one number per line, EOF terminated |
| Judge limit | 1.983 s, 1536 MB |

The enormous digit count drives a limb-based big integer with O(digits) work per step.

The sample from the statement:

```
1
2
321
1111111111111
111111111111111111111111111111111111111111111111111111111111
```

```
1
2
25
261
1296
```

## Idea

Treat a huge number like an odometer whose wheels hold nine decimal digits each. Every Collatz step carries between wheels instead of rewriting the whole decimal string.

The recurrence simplifies to two operations. Even values halve; odd values become 3x + 1. The program stores the value in base 10^9 limbs and repeats the operation until the value is one.

A limb operation costs O(number of limbs), about 210 at the maximum size. Decimal-string arithmetic would scan every digit and handle carries less regularly; a machine integer cannot hold the input.

Counting starts at one because the input itself is the first term.

## Why It Works

1. When f is even, the recurrence gives (0.5 + 0) f = f / 2. When f is odd, it gives 3 f + 1.
2. The term f(1) equals N, so L = 1 for N = 1. Each applied recurrence step raises the step count by one.
3. Base 10^9 limbs keep each limb below one billion. Halving walks limbs from high to low with a remainder carry; tripling walks low to high with a quotient carry. Both fit in signed 64-bit arithmetic.
4. Parsing groups digits into `chunkDigits` blocks from the right, so no multiplication by ten touches the whole number repeatedly.

The terms used by the arithmetic:

| Term | Meaning |
|---|---|
| `baseValue` | limb radix, one billion |
| `limbs` | little-endian list of base-value digits |
| `carry` | remainder or quotient passed between limbs |
| `stepCount` | current value of L |

The limb radix keeps carries small and the number of wheels short.

A generated trace for N = 321:

```
start   321 odd  -> 964   step 2
        964 even -> 482   step 3
        482 even -> 241   step 4
        241 odd  -> 724   step 5
        ...
          4 even -> 2     step 24
          2 even -> 1     step 25, stop
```

The count 25 matches the sample line for 321.

## Code

**Big integer core.** Parsing groups digits, and the two operations carry between limbs.

```nim
const baseValue = 1000000000
const chunkDigits = 9
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc parseBigInteger(text: string): seq[int32] =
  var limbs: seq[int32] = @[]
  var endPos = text.len
  while endPos > 0:
    let startPos = max(0, endPos - chunkDigits)
    var limbValue = 0
    for digitPos in startPos ..< endPos:
      limbValue = limbValue * 10 + int(text[digitPos]) - firstDigitValue
    limbs.add int32(limbValue)
    endPos = startPos
  while limbs.len > 1 and limbs[limbs.len - 1] == 0:
    limbs.setLen(limbs.len - 1)
  return limbs

proc isOdd(limbs: seq[int32]): bool =
  return limbs[0] mod 2 == 1

proc isUnit(limbs: seq[int32]): bool =
  return limbs.len == 1 and limbs[0] == 1

proc halve(limbs: var seq[int32]) =
  var carry = 0.int64
  for limbIndex in countdown(limbs.len - 1, 0):
    let currentValue = int64(limbs[limbIndex]) + carry * int64(baseValue)
    limbs[limbIndex] = int32(currentValue div 2)
    carry = currentValue mod 2
  while limbs.len > 1 and limbs[limbs.len - 1] == 0:
    limbs.setLen(limbs.len - 1)

proc tripleAndIncrement(limbs: var seq[int32]) =
  var carry = 1.int64
  for limbIndex in 0 ..< limbs.len:
    let currentValue = int64(limbs[limbIndex]) * 3 + carry
    limbs[limbIndex] = int32(currentValue mod int64(baseValue))
    carry = currentValue div int64(baseValue)
  while carry > 0:
    limbs.add int32(carry mod int64(baseValue))
    carry = carry div int64(baseValue)
```

`isOdd` reads only the lowest limb because the radix is even. Trailing zero limbs are removed so `isUnit` stays cheap.

**Token reader.** One pass over the input buffer yields each decimal number.

```nim
proc nextDigits(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)
```

Line breaks and stray carriage returns are skipped as separators.

**Driver.** Each token runs the recurrence until the value is one.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
while scanPos < inputData.len:
  let numberText = nextDigits(inputData, scanPos)
  if numberText.len == 0: continue
  var value = parseBigInteger(numberText)
  var stepCount = 1
  while not isUnit(value):
    if isOdd(value):
      tripleAndIncrement(value)
    else:
      halve(value)
    stepCount = stepCount + 1
  outputBuffer.add $stepCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The loop starts at one and stops on the unit value. Output is written in blocks.

## Complexity

Each step touches every limb once; the limb count is one ninth of the digit count.

| Phase | Time | Space |
|---|---|---|
| Parse decimal | O(digits) | limbs |
| One Collatz step | O(limbs) | same limbs |
| One number | O(steps * limbs) | limbs |
| Output | one append per number | 256 KiB block |

A number with 1888 digits uses about 210 limbs and a few tens of thousands of steps.

The asymptotic bounds, with D digits and S steps:

| Measure | Big O |
|---|---|
| Time per number | O(S * D / 9) |
| Space per number | O(D / 9) |

Decimal-string arithmetic carries across D characters at every step. The limb form groups nine characters into one operation.
