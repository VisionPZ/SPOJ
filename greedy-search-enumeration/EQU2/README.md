# EQU2 — Yet Another Equation (SPOJ)

<https://www.spoj.com/problems/EQU2/>

## Problem

For each given integer n, find the smallest positive integers x and y that satisfy x squared minus n times y squared equals one. Print x and y separated by a space on their own line.

The first line gives the number of test cases. Each following line gives one n between 2 and 1000. A solution exists for every given n.

| item | bound |
|---|---|
| test cases | about 30 |
| coefficient n | 2 to 1000 |
| unknowns | strictly positive integers |
| judge limit | 4739 ms |

The smallest solution is the first convergent of the square root of n that solves the equation.

Sample input:

```
3
2
6
61
```

Sample output:

```
3 2
5 2
1766319049 226153980
```

## Idea

Expand the square root of n as a repeating continued fraction, like unfolding a strip of paper that curls back on itself. Each fold produces the next best fraction approximation to the square root.

The algorithm walks the continued fraction and builds its convergents at the same time. The first convergent that solves the Pell equation is the answer. The value can be far larger than 64 bits: n equals 991 needs a 30-digit x. The program stores each big number as a short list of base-1e9 limbs and multiplies by one small term per step. Brute force over y would scan astronomical ranges for n equals 991.

The continued fraction term tells exactly when to stop: at the end of the repeat block for an even period, or after a second pass for an odd period.

## Why It Works

1. The continued fraction of the square root of a nonsquare integer repeats after a finite block.
2. Updating `numerator`, `denominator` and `term` with the standard recurrence generates one term per step.
3. The block ends when `term` returns to twice the integer square root.
4. A convergent updates as `next = term * current + previous`; applying the same rule to x and y keeps the pair a convergent.
5. The fundamental solution appears at the last convergent of the first block for an even period, and of the second block for an odd period.
6. Base-1e9 limbs make each multiply-add exact regardless of the answer's length.

| term | meaning |
|---|---|
| `wholePart` | integer square root of n, the first fraction term |
| `limbBase` | 1000000000, the base of one big-number limb |
| `currentNumerator` | current x value as a limb list |
| `currentDenominator` | current y value as a limb list |
| `multiplyAdd` | computes `term * current + previous` limb by limb |
| `appendBigUint` | prints the high limb and nine digits per lower limb |

The largest answer in range is n equals 991: x is 379516400906811930638014896080 and y is 12055735790331359447442538767. Both fit in four limbs.

A trace for three sample coefficients shows the growth:

```
n   x                     y
2   3                     2
6   5                     2
61  1766319049            226153980
```

Every line matches the sample output. The same loop reaches the 30-digit answer for 991 without overflow.

## Code

**Input buffer and scanner.** The reader pulls the whole stream in 64 KiB chunks.

```nim
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const limbBase = 1000000000'i64
const limbDigits = 9
const zeroCharCode = 48
const cacheLimit = 1000

type BigUint = seq[int32]

proc readInputBuffer(): string =
  result = newStringOfCap(readChunkBytes)
  var chunkBuffer: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunkBuffer[0], bytesRead)

proc readNextInt(data: string, pos: var int, parsedOut: var int64): bool =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  if pos >= data.len:
    return false
  var value = 0'i64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'i64 + int64(int(data[pos]) - zeroCharCode)
    pos += 1
  parsedOut = value
  return true
```

`readNextInt` returns false at end of input.
The scanner handles one coefficient at a time.

**Big numbers.** A big number is a little-endian list of base-1e9 limbs.

```nim
proc toBigUint(initialValue: int64): BigUint =
  if initialValue <= 0'i64:
    return @[0'i32]
  result = @[]
  var remaining = initialValue
  while remaining > 0'i64:
    result.add int32(remaining mod limbBase)
    remaining = remaining div limbBase

proc multiplyAdd(termFactor: int64, currentValue: BigUint, previousValue: BigUint): BigUint =
  let maxLimbs = max(currentValue.len, previousValue.len)
  result = newSeq[int32](maxLimbs)
  var carry = 0'i64
  for limbIndex in 0 ..< maxLimbs:
    var total = carry
    if limbIndex < currentValue.len:
      total += termFactor * int64(currentValue[limbIndex])
    if limbIndex < previousValue.len:
      total += int64(previousValue[limbIndex])
    result[limbIndex] = int32(total mod limbBase)
    carry = total div limbBase
  while carry > 0'i64:
    result.add int32(carry mod limbBase)
    carry = carry div limbBase

proc appendBigUint(targetBuffer: var string, number: BigUint) =
  let highIndex = number.len - 1
  targetBuffer.add($number[highIndex])
  var digitBlock: array[limbDigits, char]
  for limbIndex in countdown(highIndex - 1, 0):
    var remainingDigits = int(number[limbIndex])
    for digitIndex in countdown(limbDigits - 1, 0):
      digitBlock[digitIndex] = char(zeroCharCode + (remainingDigits mod 10))
      remainingDigits = remainingDigits div 10
    for digitIndex in 0 ..< limbDigits:
      targetBuffer.add digitBlock[digitIndex]
```

`multiplyAdd` is the only arithmetic the solver needs.
`appendBigUint` prints the high limb without padding and every lower limb with exactly nine digits.

**Continued fraction solver.** The loop advances the fraction and the convergent together.

```nim
proc integerSquareRoot(value: int64): int64 =
  if value <= 0'i64:
    return 0'i64
  var lowBound = 1'i64
  var highBound = min(value, 3037000499'i64)
  var bestRoot = 0'i64
  while lowBound <= highBound:
    let midValue = lowBound + (highBound - lowBound) div 2'i64
    if midValue * midValue <= value:
      bestRoot = midValue
      lowBound = midValue + 1'i64
    else:
      highBound = midValue - 1'i64
  return bestRoot

proc pellSolution(value: int64): tuple[xValue: BigUint, yValue: BigUint] =
  let wholePart = integerSquareRoot(value)
  if value <= 1'i64 or wholePart * wholePart == value:
    return (toBigUint(1'i64), toBigUint(0'i64))
  var previousNumerator = toBigUint(1'i64)
  var currentNumerator = toBigUint(wholePart)
  var previousDenominator = toBigUint(0'i64)
  var currentDenominator = toBigUint(1'i64)
  var numerator = 0'i64
  var denominator = 1'i64
  var term = wholePart
  var stepCount = 0
  var completedCycles = 0
  while true:
    numerator = denominator * term - numerator
    denominator = (value - numerator * numerator) div denominator
    term = (wholePart + numerator) div denominator
    stepCount += 1
    if term == 2'i64 * wholePart:
      if completedCycles == 1 or (stepCount mod 2) == 0:
        break
      completedCycles = 1
    let nextNumerator = multiplyAdd(term, currentNumerator, previousNumerator)
    let nextDenominator = multiplyAdd(term, currentDenominator, previousDenominator)
    previousNumerator = currentNumerator
    currentNumerator = nextNumerator
    previousDenominator = currentDenominator
    currentDenominator = nextDenominator
  return (currentNumerator, currentDenominator)
```

`completedCycles` and `stepCount` detect the even-period and odd-period stopping points.
The solver returns the first fundamental pair.

**Cache and output.** A repeated coefficient reuses its formatted line.

```nim
proc formatPairLine(xValue: BigUint, yValue: BigUint): string =
  result = newStringOfCap(64)
  appendBigUint(result, xValue)
  result.add ' '
  appendBigUint(result, yValue)
  result.add '\n'

let inputData = readInputBuffer()
var scanPos = 0
var outputBuffer = newStringOfCap(flushBlockBytes)
var hasCached: array[cacheLimit + 1, bool]
var cachedLines: array[cacheLimit + 1, string]

var caseCount = 0'i64
if readNextInt(inputData, scanPos, caseCount):
  var remainingCases = caseCount
  while remainingCases > 0'i64:
    remainingCases -= 1'i64
    var coefficient = 0'i64
    if not readNextInt(inputData, scanPos, coefficient):
      break
    if coefficient >= 0'i64 and coefficient <= int64(cacheLimit):
      let cacheIndex = int(coefficient)
      if not hasCached[cacheIndex]:
        let solution = pellSolution(coefficient)
        cachedLines[cacheIndex] = formatPairLine(solution.xValue, solution.yValue)
        hasCached[cacheIndex] = true
      outputBuffer.add cachedLines[cacheIndex]
    else:
      let solution = pellSolution(coefficient)
      appendBigUint(outputBuffer, solution.xValue)
      outputBuffer.add ' '
      appendBigUint(outputBuffer, solution.yValue)
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
  outputBuffer.setLen 0
```

The cache covers every legal n from 2 to 1000.
The output buffer flushes in 128 KiB blocks.

## Complexity

The continued fraction period for n up to 1000 is short, and each step does one small multiply-add over the current limb list.

| phase | time | space |
|---|---|---|
| input read | one pass over the stream | one input buffer |
| fraction solver | O(P * L) limb work per distinct n | O(L) limbs |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time per distinct n | O(P * L) |
| space | O(L) per cached line |

Here P is the period length and L is the number of limbs in the answer. Scanning y values would be exponential in the size of the answer, while the continued fraction takes only linear time in the period.
