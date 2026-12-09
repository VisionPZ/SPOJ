# ACFRAC — Another Continuous Fractions Problem (SPOJ)

<https://www.spoj.com/problems/ACFRAC/>

## Problem

Turn a fraction into a fixed ASCII picture, or rebuild the fraction from that picture. Each case is type `A` (forward) or type `B` (reverse). A lone `C` ends the input.

A type `A` case gives `p q` and prints only the picture. A type `B` case gives the picture lines and prints only `p q`. The picture has no width or height header, and the forward answer omits the fraction line. Every case prints a `Case k:` header first.

| item | bound |
|---|---|
| cases | fewer than 1000 |
| `p`, `q` | positive integers below `10^20` |
| judge limit | 4000 ms, 1536 MB, 50000 B source |

Either number may be the larger one, and the fraction is reduced before drawing. Values can exceed `2^64`, so the program carries its own big integers.

Sample input:

```
A
75 34
B
..........1......
2.+.-------------
............1....
....4.+.---------
..............1..
........1.+.-----
................1
............5.+.-
................1
C
```

Sample output:

```
Case 1:
..........1......
2.+.-------------
............1....
....4.+.---------
..............1..
........1.+.-----
................1
............5.+.-
................1
Case 2:
75 34
```

## Idea

Think of the picture as a row of signposts, like milestones that each record one division step. The Euclidean algorithm lays the signposts down; a reverse pass folds them back into one fraction.

The algorithm is quotient extraction on big integers. Each quotient costs one big-number division. Rebuilding scans the picture once and walks the terms backwards. The picture is streamed straight to the output buffer, never held as a grid.

A naive search over possible numerators would be unbounded. The quotient chain fixes the answer directly.

## Why It Works

1. Dividing `p` by `q` gives quotient `a` and remainder `r`.
2. Repeating with `q` and `r` gives the Euclidean quotient list.
3. The fraction is reduced by its gcd first, so the chain is unique.
4. The loop stops when the denominator reaches 1; the stored final term is the remaining numerator minus 1.
5. Reading the terms backwards rebuilds the numerator and denominator.
6. The marker column is the midpoint of the span from the current term to the picture edge.

| term | meaning |
|---|---|
| `limbBase` | each big number is a sequence of base-`10^9` limbs |
| `continuedTerms` | Euclidean quotients plus the reduced final remainder |
| `pictureWidth` | three columns per term, one separator, and all digits |
| `restoreFraction` | reverse pass that folds terms into a fraction |
| `appendRepeatedChar` | streams a run of one character into the output block |

A worked example for `75 34`:

```
75 = 2 * 34 + 7
34 = 4 * 7 + 6
7 = 1 * 6 + 1
final remainder 6 -> stored term 5
terms: 2, 4, 1, 5
reverse fold: 5+1=6, 1+1/6=7/6, 4+6/7=34/7, 2+7/34=75/34
```

The reverse fold returns the original fraction, so the picture is exact.

## Code

**Constants and big-number layout.** A big number is a little-endian sequence of 32-bit limbs, each holding nine decimal digits.

```nim
const readBlockBytes = 1 shl 16
const flushBlockBytes = 1 shl 17
const limbBase: int64 = 1000000000
const limbDigits = 9
```

`limbBase` is `10^9`, so two limbs multiply inside `int64` without overflow. `limbDigits` is the nine digits each limb carries.

**Bulk input and token scanner.** One read fills the input; a token is any run of non-whitespace.

```nim
proc readBulkStdin(): string =
  result = ""
  var totalBytes = 0
  while true:
    result.setLen(totalBytes + readBlockBytes)
    let gotBytes = stdin.readBuffer(addr result[totalBytes], readBlockBytes)
    if gotBytes <= 0:
      result.setLen(totalBytes)
      break
    totalBytes += gotBytes

proc nextTokenSpan(data: string, pos: var int, tokenStart: var int, tokenLen: var int) =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  tokenStart = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  tokenLen = pos - tokenStart

proc isCaseCommand(data: string, tokenStart: int, tokenLen: int): bool =
  if tokenLen != 1:
    return false
  let ch = data[tokenStart]
  return ch == 'A' or ch == 'B' or ch == 'C'
```

The scanner treats every byte at or below space as a separator, so tabs, carriage returns and blank lines never break a case. Each picture row is one token.

**Buffered output.** Text and character runs append to one block and flush by byte count.

```nim
var outputBuffer = newStringOfCap(flushBlockBytes + 1024)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendText(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendChar(character: char) =
  outputBuffer.add character
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()

proc appendRepeatedChar(character: char, count: int) =
  var remaining = count
  while remaining > 0:
    var chunk = remaining
    if chunk > flushBlockBytes:
      chunk = flushBlockBytes
    let oldLen = outputBuffer.len
    outputBuffer.setLen(oldLen + chunk)
    for index in oldLen .. oldLen + chunk - 1:
      outputBuffer[index] = character
    remaining -= chunk
    if outputBuffer.len >= flushBlockBytes:
      flushOutput()
```

`appendRepeatedChar` fills the long dash and dot runs without building a row string. The block flushes at 128 KiB, so memory stays fixed while the picture streams out.

**Reading a big integer.** The first digit run of a token becomes limbs, nine digits at a time from the right.

```nim
proc parseFirstBigInt(data: string, spanStart: int, spanLen: int): seq[int32] =
  let spanStop = spanStart + spanLen
  var firstDigit = spanStart
  while firstDigit < spanStop and (data[firstDigit] < '0' or data[firstDigit] > '9'):
    firstDigit += 1
  var pastDigits = firstDigit
  while pastDigits < spanStop and data[pastDigits] >= '0' and data[pastDigits] <= '9':
    pastDigits += 1
  while firstDigit < pastDigits and data[firstDigit] == '0':
    firstDigit += 1
  if firstDigit >= pastDigits:
    return newSeq[int32](0)
  let digitTotal = pastDigits - firstDigit
  let limbCount = (digitTotal + limbDigits - 1) div limbDigits
  result = newSeq[int32](limbCount)
  var cursor = pastDigits
  var limbIndex = 0
  while cursor > firstDigit:
    var chunkStart = cursor - limbDigits
    if chunkStart < firstDigit:
      chunkStart = firstDigit
    var limbValue: int32 = 0
    for pos in chunkStart .. cursor - 1:
      limbValue = limbValue * 10 + int32(int(data[pos]) - 48)
    result[limbIndex] = limbValue
    limbIndex += 1
    cursor = chunkStart
  trimBigInt(result)
```

Leading dots on a picture row are skipped, then the leading zeros of the number are dropped. An empty limb sequence means zero.

**Term extraction.** Each Euclidean step contributes one picture term, all in big integers.

```nim
proc greatestDivisor(first: seq[int32], second: seq[int32]): seq[int32] =
  var left = first
  var right = second
  while right.len > 0:
    let step = divModBigInt(left, right)
    left = right
    right = step.remainder
  return left

proc continuedTerms(numeratorIn: seq[int32], denominatorIn: seq[int32]): seq[string] =
  result = newSeq[string](0)
  if denominatorIn.len == 0:
    return result
  let divisor = greatestDivisor(numeratorIn, denominatorIn)
  var numerator = divModBigInt(numeratorIn, divisor).quotient
  var denominator = divModBigInt(denominatorIn, divisor).quotient
  while denominator.len > 0 and not isOne(denominator):
    let step = divModBigInt(numerator, denominator)
    result.add(bigIntToString(step.quotient))
    numerator = denominator
    denominator = step.remainder
  let lastTerm = subBigInt(numerator, oneBigInt())
  result.add(bigIntToString(lastTerm))
```

`greatestDivisor` reduces the fraction first. The loop divides out each quotient until the denominator is 1, then stores the remaining numerator minus 1. `divModBigInt` is schoolbook long division: it walks the dividend limbs and binary-searches each quotient digit.

**Picture drawing.** Digits, sign markers, dashes and midpoint ones stream out row by row.

```nim
proc writeFractionPicture(numerator: seq[int32], denominator: seq[int32]) =
  let termTexts = continuedTerms(numerator, denominator)
  if termTexts.len == 0:
    return
  var pictureWidth = 3 * termTexts.len + 1
  for termIdx in 0 .. termTexts.len - 1:
    pictureWidth += termTexts[termIdx].len
  var column = 0
  for termIdx in 0 .. termTexts.len - 1:
    let digits = termTexts[termIdx]
    let nextColumn = column + digits.len + 3
    let markerColumn = (nextColumn + pictureWidth - 1) div 2
    appendRepeatedChar('.', markerColumn)
    appendChar('1')
    appendRepeatedChar('.', pictureWidth - 1 - markerColumn)
    appendChar('\n')
    appendRepeatedChar('.', column)
    appendText(digits)
    appendText(".+.")
    appendRepeatedChar('-', pictureWidth - nextColumn)
    appendChar('\n')
    column = nextColumn
  appendRepeatedChar('.', pictureWidth - 1)
  appendChar('1')
  appendChar('\n')
```

Every term writes its marker row, then its own row of digits, `.+.` and dashes. Width counts digits, so a term wider than one character still aligns. The final row carries a single `1` at the right edge.

**Reverse folding.** Walking the terms backwards reconstructs the original pair.

```nim
proc restoreFraction(coefficients: seq[seq[int32]]): tuple[numerator: seq[int32], denominator: seq[int32]] =
  var numerator = oneBigInt()
  var denominator = oneBigInt()
  var termIdx = coefficients.len - 1
  while termIdx >= 0:
    let nextNumerator = addBigInt(denominator, mulBigInt(coefficients[termIdx], numerator))
    denominator = numerator
    numerator = nextNumerator
    termIdx -= 1
  return (numerator, denominator)
```

Each step sets the new numerator to `denominator + term * numerator` and keeps the old numerator as the new denominator. All arithmetic stays in big integers, so a 20-digit result never overflows.

**Case driver.** The loop handles both directions and keeps the token cursor aligned.

```nim
let inputData = readBulkStdin()
var scanPos = 0
var tokenStart = 0
var tokenLen = 0
nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
var caseNumber = 0

while tokenLen > 0:
  let currentKind = inputData[tokenStart]
  if tokenLen == 1 and currentKind == 'C':
    break
  if tokenLen == 1 and currentKind == 'A':
    var numStart = 0
    var numLen = 0
    nextTokenSpan(inputData, scanPos, numStart, numLen)
    if numLen == 0:
      break
    var denStart = 0
    var denLen = 0
    nextTokenSpan(inputData, scanPos, denStart, denLen)
    if denLen == 0:
      break
    caseNumber += 1
    appendText("Case ")
    appendText($caseNumber)
    appendText(":\n")
    let numerator = parseFirstBigInt(inputData, numStart, numLen)
    let denominator = parseFirstBigInt(inputData, denStart, denLen)
    writeFractionPicture(numerator, denominator)
    nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
  elif tokenLen == 1 and currentKind == 'B':
    var coefficients = newSeq[seq[int32]](0)
    var artLineIndex = 0
    while true:
      nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)
      if tokenLen == 0 or isCaseCommand(inputData, tokenStart, tokenLen):
        break
      if artLineIndex mod 2 == 1:
        coefficients.add(parseFirstBigInt(inputData, tokenStart, tokenLen))
      artLineIndex += 1
    caseNumber += 1
    appendText("Case ")
    appendText($caseNumber)
    appendText(":\n")
    let restored = restoreFraction(coefficients)
    appendText(bigIntToString(restored.numerator))
    appendChar(' ')
    appendText(bigIntToString(restored.denominator))
    appendChar('\n')
  else:
    nextTokenSpan(inputData, scanPos, tokenStart, tokenLen)

flushOutput()
```

Only odd picture rows carry coefficients. The reverse loop stops at the next command token, which the outer loop then reads as the next case. The last write flushes all answer text at once.

## Complexity

Each case depends on the number of Euclidean quotients and the digit count.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | one input buffer |
| forward case | one big-number division per term | limbs plus output block |
| picture draw | one pass over output characters | fixed output block |
| reverse case | one big-number multiply and add per term | limbs plus output block |

Drawing dominates by output volume. Big-number division is schoolbook, quadratic in the limb count, and a 20-digit value needs only three limbs.

| measure | Big O |
|---|---|
| time | O(total output characters) |
| space | O(input bytes) plus a fixed output block |

The picture streams out, so the program never stores a full grid. Guessing the fraction from a picture by enumeration would be unbounded, while reverse folding takes one pass.
