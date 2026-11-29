# DIV15 — Divisibility by 15 (SPOJ)

<https://www.spoj.com/problems/DIV15/>

## Problem

Rearrange some or all digits of each string into the largest number divisible by 15. Use each character at most once, omit leading zeros, and print "impossible" when no number works.

Input starts with t, then t lines of decimal digit strings. Output one number per line.

| Item | Bound |
|---|---|
| Test cases t | at most 90 |
| String length | 1 to 1000 |
| Judge limit | 1.919 s, 1536 MB |

The length bound makes one count-and-remove pass per string enough.

The sample from the statement:

```
1
02041
```

```
4200
```

## Idea

Pack the largest number first, then remove the lightest digits until the scale balances. Divisibility by 15 needs a last digit of 0 or 5 and a digit sum divisible by 3.

The algorithm counts the ten digits, reserves one ending digit, and fixes the digit-sum remainder with the fewest possible removals. It then writes the kept digits in descending order. Each case costs O(length + 10).

Trying every subset and permutation would grow far faster than the 1000-digit limit allows.

Keeping more digits always wins, so the program removes the smallest digits from the needed remainder class.

## Why It Works

1. A number divisible by 15 ends in 0 or 5, and its digit sum is a multiple of 3. The program tries both endings.
2. Removing one digit shortens the answer by one place. Fewer removals always give a larger number, so the program prefers a one-digit fix over a two-digit fix.
3. Remainder 1 is fixed by removing one digit from `classOne` or two from `classTwo`. Remainder 2 uses the reverse choice. Removing the smallest digits in that class keeps the kept digits as large as possible.
4. Descending order is the largest arrangement of a fixed multiset. Leading zeros are stripped after the ending digit is appended, and the result is checked once more.

The values used for one ending:

| Term | Meaning |
|---|---|
| `targetRemainder` | needed digit-sum remainder for the kept digits |
| `changeRemainder` | amount removed from the current remainder |
| `classOne` | digits with remainder one modulo three |
| `classTwo` | digits with remainder two modulo three |
| `kept` | digit counts after removals |

The table makes each repair a choice between two small digit classes.

A generated trace of the sample string:

```
string 02041, sum 7, remainder 1
try ending 5: no digit 5, skip
try ending 0: reserve 0, kept sum 7, target 0
remove one from classOne: remove 1
kept digits 0 2 0 4, descending 4200, append 0 -> 4200
```

The result matches the sample output.

## Code

**Scanners.** Both readers skip stray line-break bytes and work from one input buffer.

```nim
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const impossibleText = "impossible"

proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos = scanPos + 1
  return value

proc nextDigits(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)
```

A digit string never splits across tokens, even with Windows line breaks in the file.

**Repair helpers.** These routines remove the smallest digits in a remainder class and compare candidates.

```nim
proc removeSmallest(kept: var array[10, int], residueDigits: array[3, int], removeCount: int): bool =
  var trial = kept
  var remaining = removeCount
  for residueIndex in 0 .. 2:
    let digitValue = residueDigits[residueIndex]
    while remaining > 0 and trial[digitValue] > 0:
      trial[digitValue] = trial[digitValue] - 1
      remaining = remaining - 1
  if remaining > 0: return false
  kept = trial
  return true

proc divisibleByFifteen(text: string): bool =
  var remainder = 0
  for character in text:
    remainder = (remainder * 10 + int(character) - firstDigitValue) mod 15
  return remainder == 0

proc betterCandidate(candidate: string, best: string): bool =
  if best == impossibleText: return true
  if candidate.len != best.len: return candidate.len > best.len
  return candidate > best
```

A failed removal leaves the trial counts untouched. The final check works without converting huge numbers.

**Driver.** Each case tries ending 0 and ending 5, then keeps the larger result.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
let classOne = [1, 4, 7]
let classTwo = [2, 5, 8]
var outputBuffer = ""
for caseIndex in 0 ..< caseCount:
  let digitString = nextDigits(inputData, scanPos)
  var counts: array[10, int]
  for character in digitString:
    counts[int(character) - firstDigitValue] = counts[int(character) - firstDigitValue] + 1
  var best = impossibleText
  for endDigit in [0, 5]:
    if counts[endDigit] == 0: continue
    var kept = counts
    kept[endDigit] = kept[endDigit] - 1
    var sumRemainder = 0
    for digitValue in 0 .. 9:
      sumRemainder = (sumRemainder + digitValue * kept[digitValue]) mod 3
    let targetRemainder = (3 - endDigit mod 3) mod 3
    let changeRemainder = (sumRemainder - targetRemainder + 3) mod 3
    var feasible = true
    if changeRemainder == 1:
      var trial = kept
      if removeSmallest(trial, classOne, 1):
        kept = trial
      elif removeSmallest(trial, classTwo, 2):
        kept = trial
      else:
        feasible = false
    elif changeRemainder == 2:
      var trial = kept
      if removeSmallest(trial, classTwo, 1):
        kept = trial
      elif removeSmallest(trial, classOne, 2):
        kept = trial
      else:
        feasible = false
    if not feasible: continue
    var candidate = ""
    for digitValue in countdown(9, 0):
      for repeatIndex in 0 ..< kept[digitValue]:
        candidate.add char(firstDigitValue + digitValue)
    candidate.add char(firstDigitValue + endDigit)
    var firstNonZero = 0
    while firstNonZero < candidate.len - 1 and candidate[firstNonZero] == '0':
      firstNonZero = firstNonZero + 1
    let stripped = candidate.substr(firstNonZero)
    if divisibleByFifteen(stripped) and betterCandidate(stripped, best):
      best = stripped
  outputBuffer.add best
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The loop reserves the ending digit before it repairs the remainder. `countdown` writes the largest digit first.

## Complexity

Each case scans its string once and performs constant work per digit class.

| Phase | Time | Space |
|---|---|---|
| Count digits | O(length) | ten counters |
| Repair remainder | O(10) | one copy of the counters |
| Build and compare | O(length) | one candidate string |
| Output | one append per case | 256 KiB block |

The whole run stays linear in the total number of input digits.

The asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(total input digits) |
| Space | O(max string length) |

Brute force over subsets and permutations grows exponentially, while this repair keeps only two endings.
