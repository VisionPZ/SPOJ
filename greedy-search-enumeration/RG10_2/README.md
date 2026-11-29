# RG10_2 — New Year Grado 10 (SPOJ)

<https://www.spoj.com/problems/RG10_2/>

## Problem

Each input line gives a 24-hour clock time `HH:MM`, and the program computes how many minutes remain until midnight `00:00`.

Input contains one `HH:MM` timestamp per line from `00:00` to `23:59`, ending with `00:00` which is not processed. Output prints one integer per timestamp on its own line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| timestamp range | `00:01` to `23:59` |
| sentinel | `00:00` |
| minutes per day | 1440 |
| judge limits | 1 s, 256 MB |

One constant subtraction turns every line into an answer.

Sample in, sample out:

```
23:45
21:30
00:01
00:00
```

```
15
150
1439
```

## Idea

Convert each clock time to minutes since midnight and subtract from a full day, like reading how much track remains on a 1440-meter lap.

The algorithm is direct arithmetic conversion using a hand digit scanner and a 128 KiB output buffer. Each line costs constant time because two integers determine the answer at once.

Counting minute-by-minute in a loop visits up to 1439 steps per line instead of one subtraction. Direct arithmetic resolves every timestamp in constant time.

## Why It Works

Two facts carry the calculation.

1. A 24-hour day holds 24 times 60, or 1440 minutes.
2. Any time `HH:MM` sits `60 * HH + MM` minutes after `00:00`, so `1440 - (60 * HH + MM)` minutes remain until midnight.

This table names the terms in the formula.

| term | meaning |
|---|---|
| `hours * minutesPerHour + minutes` | minutes elapsed since midnight |
| `minutesPerDay` | total minutes in one day, 1440 |
| `minutesPerDay - (hours * minutesPerHour + minutes)` | remaining minutes before `00:00` |

Subtracting the elapsed total from `minutesPerDay` yields the answer in one expression.

Watch the sample walk through the arithmetic.

```
23:45 -> 23 * 60 + 45 = 1425 elapsed -> 1440 - 1425 = 15
21:30 -> 21 * 60 + 30 = 1290 elapsed -> 1440 - 1290 = 150
00:01 ->  0 * 60 +  1 =    1 elapsed -> 1440 -    1 = 1439
00:00 -> sentinel reached, loop stops
```

Zero-padded hours and minutes such as `00:01` parse directly because leading zeros contribute zero tens.

## Code

**Constants.** Fixed clock factors and the 128 KiB output block size live outside the loop.

```nim
const firstDigitValue = 48
const minutesPerHour = 60
const minutesPerDay = 24 * 60
const flushBlockBytes = 1 shl 17
```

Naming `firstDigitValue` and `minutesPerDay` removes magic literals from the loop.

**Digit scanner.** Digits are scanned in place, so the colon separator is skipped with no string split.

```nim
proc nextInt(inputData: string, scanPos: var int, found: var bool): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  if scanPos >= inputData.len:
    found = false
    return 0
  found = true
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value
```

Because the colon separator has ASCII code 58 (above `'9'`), the first `while` skips both whitespace and colons in one scan pass. Each token costs linear time in its two digits.

**Driver.** One buffer holds all input, and answers flush in 128 KiB chunks.

```nim
var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
var outputBuffer = ""
while true:
  var hasHour = false
  var hasMinute = false
  let hours = nextInt(inputData, scanPos, hasHour)
  let minutes = nextInt(inputData, scanPos, hasMinute)
  if not hasHour or not hasMinute:
    break
  if hours == 0 and minutes == 0:
    break
  let remaining = minutesPerDay - (hours * minutesPerHour + minutes)
  outputBuffer.add $remaining
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

Checking `not hasHour or not hasMinute` stops safely if input ends cleanly, while `hours == 0 and minutes == 0` stops on `00:00` before appending anything.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| conversion | constant work per line | constant |
| output write | one write per 128 KiB block | 128 KiB |
| total, for `N` lines | `O(N)` arithmetic and `O(input bytes)` | `O(input bytes)` |

Each phase touches the input or output stream once with constant state per timestamp.

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(N)` for `N` timestamps |
| space | `O(input bytes)` |

Stepping minute by minute costs up to `O(1440 * N)` steps instead of one subtraction per line. Direct subtraction keeps every line constant time.
