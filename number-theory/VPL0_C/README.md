# VPL0_C — Collision on Christmas Eve (SPOJ)

<https://www.spoj.com/problems/VPL0_C/>

## Problem

Given N and K, walk the chain 1, 1+K+1, 1+K+1+K+2, ... and report the chain member not above N with the most divisors; on a tie report the smaller member. Print one labeled line per test case with that member and its divisor count.

| item | bound |
|---|---|
| test cases T | 1 or more; the page states no upper bound |
| maximum N | 1 to 10000000 |
| progression step K | 0 to 100 |
| judge limit | 1000 ms, 1536 MB |

The n-th member equals 1 + nK + n(n+1)/2, so at N = 10000000 a chain holds about 4470 members.

Sample input:

```
4
4 0
28 1
2 2
78 3
```

Sample output:

```
Scenario #1: 4 3
Scenario #2: 28 6
Scenario #3: 1 1
Scenario #4: 40 8
```

## Idea

Think of a library catalog: write the divisor count of every needed number once, then answer each question with a lookup.

The chain for a fixed K is one fixed sequence, and many test cases share the same K. Build each K's chain once and record the best member for every prefix. Each case is then a binary search for the last member not above N, followed by one table lookup.

The divisor counts come from a smallest-factor table. Every composite up to the largest N stores its smallest prime factor, and repeated division turns a member into its prime exponents.

The naive version counts divisors of every member of every case and repeats the same work. Here the heavy table is built once and each case costs a short binary search.

## Why It Works

1. Member n is 1 + nK + n(n+1)/2, and members strictly increase because each step adds K+n+1 > 0.
2. Marking multiples of every prime p with p² ≤ N stores p as the smallest factor of each composite that has no smaller factor.
3. Dividing a value by its stored factor leaves 1 or a prime. The count is the product of each exponent plus one.
4. A prefix table replaces the best only on a strict improvement, which keeps the first and therefore smaller member on a tie.
5. Binary search returns the last member not above N, and the prefix entry at that index is the answer.

| term | meaning |
|---|---|
| `termValue` | current member of the chain |
| `progressionStep` | the given constant K |
| `smallestFactor` | smallest prime factor of every composite up to the largest N |
| `prefixValues` | best member for every chain prefix |
| `prefixCounts` | divisor count of that best member |

For N = 28 and K = 1 the members are 1, 3, 6, 10, 15, 21, 28. Their counts are 1, 2, 4, 4, 4, 4, 6, so the best member is 28 with 6 divisors.

The sieve marks about N log log N multiples. The chain tables hold at most 447,000 entries when all 101 steps appear.

## Code

**Input and scanning.** The reader loads every test case before the sieve chooses its size.

```nim
const flushBlockBytes = 1 shl 17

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

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Whitespace between tokens is ignored by the scanner.
One string holds all input and one string holds all output.

**Case storage.** Every case is stored and each K that appears is recorded with its largest N.

```nim
let caseCount = nextInt(inputData, scanPos)
var numberLimits = newSeq[int](caseCount)
var progressionSteps = newSeq[int](caseCount)
var largestLimit = 0
for caseIndex in 0 .. caseCount - 1:
  let numberLimit = nextInt(inputData, scanPos)
  let progressionStep = nextInt(inputData, scanPos)
  numberLimits[caseIndex] = numberLimit
  progressionSteps[caseIndex] = progressionStep
  if numberLimit > largestLimit:
    largestLimit = numberLimit

var stepLargestLimit = newSeq[int](101)
var stepPresent = newSeq[bool](101)
for caseIndex in 0 .. caseCount - 1:
  let progressionStep = progressionSteps[caseIndex]
  stepPresent[progressionStep] = true
  if numberLimits[caseIndex] > stepLargestLimit[progressionStep]:
    stepLargestLimit[progressionStep] = numberLimits[caseIndex]
```

Only the K values present in the input get a chain table.
The largest N sizes the factor table once.

**Smallest-factor table.** Each prime marks its multiples, and the first mark wins.

```nim
var smallestFactor = newSeq[int16](largestLimit + 1)
var factorCandidate = 2
while factorCandidate * factorCandidate <= largestLimit:
  if smallestFactor[factorCandidate] == 0:
    var multiple = factorCandidate * factorCandidate
    while multiple <= largestLimit:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = int16(factorCandidate)
      multiple += factorCandidate
  factorCandidate += 1

proc countDivisors(value: int, smallestFactor: seq[int16]): int =
  var remaining = value
  var total = 1
  while smallestFactor[remaining] != 0:
    let prime = int(smallestFactor[remaining])
    var exponent = 0
    while remaining mod prime == 0:
      remaining = remaining div prime
      exponent += 1
    total = total * (exponent + 1)
  if remaining > 1:
    total = total * 2
  return total
```

The table stores factors up to the square root of N, so 16 bits per cell are enough.
A leftover above 1 is a single prime and doubles the count.

**Chain tables.** One pass per present K builds the best member for every prefix.

```nim
var prefixValues = newSeq[seq[int]](101)
var prefixCounts = newSeq[seq[int]](101)
for progressionStep in 0 .. 100:
  if not stepPresent[progressionStep]:
    continue
  let numberLimit = stepLargestLimit[progressionStep]
  var bestValues = newSeq[int]()
  var bestCounts = newSeq[int]()
  var termIndex = 0
  var bestValue = 0
  var bestCount = 0
  while true:
    let termValue = 1 + termIndex * progressionStep + termIndex * (termIndex + 1) div 2
    if termValue > numberLimit:
      break
    let divisorCount = countDivisors(termValue, smallestFactor)
    if divisorCount > bestCount:
      bestCount = divisorCount
      bestValue = termValue
    bestValues.add bestValue
    bestCounts.add bestCount
    termIndex += 1
  prefixValues[progressionStep] = bestValues
  prefixCounts[progressionStep] = bestCounts
```

A strict comparison resolves ties toward the smaller member.
The table for a shared K is built once and reused by every case with that K.

**Answering and output.** Doubling finds an upper bound, then binary search finds the last member not above N.

```nim
proc lastTermIndex(numberLimit: int, progressionStep: int): int =
  var high = 0
  while 1 + high * progressionStep + high * (high + 1) div 2 <= numberLimit:
    high = high * 2 + 1
  var low = 0
  while low < high:
    let middle = (low + high + 1) div 2
    let termValue = 1 + middle * progressionStep + middle * (middle + 1) div 2
    if termValue <= numberLimit:
      low = middle
    else:
      high = middle - 1
  return low

for caseIndex in 0 .. caseCount - 1:
  let progressionStep = progressionSteps[caseIndex]
  let termIndex = lastTermIndex(numberLimits[caseIndex], progressionStep)
  appendOutput("Scenario #" & $(caseIndex + 1) & ": " & $prefixValues[progressionStep][termIndex] & " " & $prefixCounts[progressionStep][termIndex])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The doubling step keeps the search valid for any N the statement allows.
The final flush writes all labeled lines at once.

## Complexity

The factor table is built once, and each chain is built once per K.

| phase | time | space |
|---|---|---|
| input read | one pass over the token stream | one input string |
| smallest-factor table | N log log N marks | N 16-bit cells |
| chain tables | C members, each factored in O(log N) | two tables of C integers |
| case answer | O(log sqrt N) member checks | one array of T integers |

C is the number of chain members over all K values that appear, at most about 447,000 here.

| measure | Big O |
|---|---|
| time | O(N log log N + C log N + T log N) |
| space | O(N + C + T) |

A divisor-count sieve touches N log N multiples, and a per-case chain scan repeats sqrt(N) lookups. Both grow faster than the table build here.
