# BASE — Basically Speaking (SPOJ)

<https://www.spoj.com/problems/BASE/>

## Problem

Convert a number from base B to base D, then print it right-justified in a 7-digit display. If the converted number is longer than 7 digits, print `ERROR` right-justified instead.

Input lines each hold three tokens: the number (digits 0-9 and letters A-F), the source base (2-16), and the target base (2-16). Leading zeros may appear. Read until EOF. Output prints the formatted result on one line per input.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| source base | `2 to 16` |
| target base | `2 to 16` |
| display width | `7` digits |
| judge limits | 1 s, 1536 MB |

Sample input, one conversion per line:

```
1111000 2 10
1111000 2 16
2102101 3 10
2102101 3 15
12312 4 2
1A 15 2
1234567 10 16
ABCD 16 15
```

Sample output (quotes show the seven columns):

```
    120
     78
   1765
    7CA
  ERROR
  11001
 12D687
   D071
```

## Idea

Convert to decimal first, then convert decimal to the target base, like changing dollars to yen by going through euros.

The algorithm is two sequential base-conversion loops: one reads each digit of the source number and accumulates `value = value * sourceBase + digitValue`, and the second repeatedly divides the value by the target base and collects remainders. Formatting pads or clamps to exactly 7 columns.

Calling `strtol` or `int()` with the base argument sounds simpler but costs a library call per case and cannot print ERROR on overflow without a second pass.

## Why It Works

1. Positional notation works in any base: the k-th digit from the right contributes `digitValue * base^(k-1)`. Accumulating left-to-right with multiplication before each next digit rebuilds that sum.
2. Repeated division by the target base extracts digits from least significant to most significant, a property of integer division and modulo in any base.
3. The 7-digit display check is a length comparison after the digits are counted; a display that shows `FFFFFFF` (16^7 - 1 ≈ 268 million) already holds every number that fits in 7 hex digits.

This table traces the first sample case `1111000` in base 2 to decimal 120.

| step | digit | value |
|---|---|---|
| start | — | `0` |
| read `1` | `1` | `0 × 2 + 1 = 1` |
| read `1` | `1` | `1 × 2 + 1 = 3` |
| read `1` | `1` | `3 × 2 + 1 = 7` |
| read `1` | `1` | `7 × 2 + 1 = 15` |
| read `0` | `0` | `15 × 2 + 0 = 30` |
| read `0` | `0` | `30 × 2 + 0 = 60` |
| read `0` | `0` | `60 × 2 + 0 = 120` |

Dividing 120 by 10: `120 / 10 = 12` remainder `0`, `12 / 10 = 1` remainder `2`, `1 / 10 = 0` remainder `1`. Reverse gives `120`.

## Code

**Constants and helpers.** A lookup table maps digit characters and a helper parses them.

```nim
const displayWidth = 7
const errorMessage = "ERROR"
const digitChars = "0123456789ABCDEF"

proc digitValue(ch: char): int =
  if ch >= '0' and ch <= '9':
    return int(ch) - 48
  return int(ch) - 65 + 10
```

**Per-line parser.** Split each line into three tokens by skipping whitespace.

```nim
var
  outputBuffer = ""
  line: string

while stdin.readLine(line):
  var scanPos = 0
  var tokenCount = 0
  var numberStr = ""
  var fromBase = 0
  var toBase = 0
  while scanPos < line.len:
    while scanPos < line.len and (line[scanPos] == ' ' or line[scanPos] == '\t'):
      scanPos = scanPos + 1
    if scanPos >= line.len:
      break
    var tokenStart = scanPos
    while scanPos < line.len and not (line[scanPos] == ' ' or line[scanPos] == '\t'):
      scanPos = scanPos + 1
    var tokenEnd = scanPos
    if tokenCount == 0:
      numberStr = line[tokenStart ..< tokenEnd]
      tokenCount = 1
    elif tokenCount == 1:
      var value = 0
      for idx in tokenStart ..< tokenEnd:
        value = value * 10 + int(line[idx]) - 48
      fromBase = value
      tokenCount = 2
    elif tokenCount == 2:
      var value = 0
      for idx in tokenStart ..< tokenEnd:
        value = value * 10 + int(line[idx]) - 48
      toBase = value
      tokenCount = 3
```

**Base-to-integer conversion.** Walk the digit string left to right, multiplying and adding.

```nim
  var intValue = 0
  for idx in 0 ..< numberStr.len:
    intValue = intValue * fromBase + digitValue(numberStr[idx])
```

**Integer-to-base conversion.** Count digits, then fill them from right to left via division.

```nim
  var digitCount = 0
  var tempValue = intValue
  if tempValue == 0:
    digitCount = 1
  else:
    while tempValue > 0:
      digitCount = digitCount + 1
      tempValue = tempValue div toBase
```

**7-digit formatting.** Pad with spaces or print ERROR.

```nim
  if digitCount > displayWidth:
    for idx in 0 ..< displayWidth - errorMessage.len:
      outputBuffer = outputBuffer & " "
    outputBuffer = outputBuffer & errorMessage & "\n"
  else:
    for idx in 0 ..< displayWidth - digitCount:
      outputBuffer = outputBuffer & " "
    var converted = newString(digitCount)
    tempValue = intValue
    for idx in countdown(digitCount - 1, 0):
      converted[idx] = digitChars[tempValue mod toBase]
      tempValue = tempValue div toBase
    outputBuffer = outputBuffer & converted & "\n"

stdout.write(outputBuffer)
```

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| token parse | one pass over input | constant |
| base-to-int | O(digit count) per number | constant |
| int-to-base | O(result digit count) per number | constant |
| output build | one append per input | O(output size) |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(total digits across all conversions)` |
| space | `O(1)` per number, `O(output)` aggregate |

A naive approach that converts via a floating-point library or a generic `strtol` call would still be O(digit count) but would add per-call parsing overhead and miss the ERROR overflow path without a separate size estimate.