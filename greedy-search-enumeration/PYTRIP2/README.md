# PYTRIP2 — Pythagorean triples (medium) (SPOJ)

<https://www.spoj.com/problems/PYTRIP2/>

## Problem

Count Pythagorean triples whose three sides all lie between N and M inclusive. A triple is a set, so order does not matter, and each query needs one count. The input holds up to 99 queries, and the product T times M stays below 1.21e8.

| item | bound |
|---|---|
| test cases T | 1 to 99 |
| query bounds | 0 < N < M |
| combined bound | T * M < 1.21e8 |
| judge limit | 1000 ms, 1536 MB |

Every integer solution of a² + b² = c² is a positive multiple of one primitive triple, and Euclid's formula builds each primitive triple from two integers of opposite parity and coprime value. Scaling a primitive triple covers all its multiples.

Sample input:

```
3
1 5
4 10
10 100
```

Sample output:

```
1
1
45
```

## Idea

List each primitive shape once, and count its legal scales for every query while you still hold it. This is like checking one master key against every lock in a single pass, instead of fetching the key again for each door.

Euclid's formula is the key. Two integers m > n with gcd(m, n) = 1 and opposite parity give a primitive triple with legs m²−n² and 2mn and hypotenuse m²+n². Scaling that triple by a positive integer k gives every other triple with the same shape, and every triple arises this way exactly once.

For one query, the scale k must satisfy k times smallLeg at least N and k times hypotenuse at most M. Two divisions give the first and last legal scale, so the contribution is one subtraction. The program generates each primitive triple exactly once and adds its contribution to every query that can hold it.

A brute force tests pairs of legs for each query and repeats the same square checks T times. Here the parameter space is walked once, and each primitive costs one division per active query.

## Why It Works

1. Every primitive triple is m²−n², 2mn, m²+n² with m > n, gcd(m, n) = 1 and m−n odd.
2. Every triple is one primitive triple times a positive integer k.
3. The smallest leg fixes the first scale: firstMultiple = floor((N−1) / smallLeg) + 1, which equals ceil(N / smallLeg).
4. The hypotenuse fixes the last scale: lastMultiple = floor(M / hypotenuse).
5. The number of valid scales is the larger of 0 and lastMultiple − firstMultiple + 1.
6. If 2N² > M², no triple can fit, because both legs are at least N and the hypotenuse is then longer than M.

| term | meaning |
|---|---|
| `legParameter`, `otherParameter` | Euclid parameters m and n for one primitive triple |
| `smallLeg` | smaller of the two primitive legs |
| `firstMultiple` | first scale that keeps every side at least N |
| `lastMultiple` | last scale that keeps every side at most M |

For the query 4 10, the primitive triple 3 4 5 has smallLeg 3. The first multiple is floor(3 / 3) + 1 = 2 and the last is floor(10 / 5) = 2, so one triple qualifies: 6 8 10.

| query | primitive shapes used | answer |
|---|---|---|
| 1 5 | 3 4 5 at scale 1 | 1 |
| 4 10 | 3 4 5 at scale 2 | 1 |
| 10 100 | shapes scaled inside the window | 45 |

The count adds one for each integer scale in that closed interval.

Coprimality is the expensive test. A gcd call per parameter pair dominates the walk, so the program factors m once and marks every multiple of each odd prime factor of m. A running stamp makes the marks free to clear: an entry is blocked for the current m only when its stamp matches. Parity is handled by stepping otherParameter in twos from a start that is opposite to m.

Queries are sorted by their upper bound, and the walk stops touching a query as soon as the hypotenuse passes that bound. The zero test 2N² > M² removes hopeless queries before the walk starts.

## Code

**Input and scanner.** The reader stores the whole stream once and walks it with a hand scanner.

```nim
import math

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
```

The scanner skips any non-digit, so spaces, tabs and CRLF endings parse the same way. One pass over the stream replaces a read call per line.

**Query table and ordering.** Each query keeps its bounds and its accumulated answer in fixed slots.

```nim
let testCount = nextInt(inputData, scanPos)
var lowerBounds = newSeq[int32](testCount)
var upperBounds = newSeq[int32](testCount)
var answers = newSeq[int64](testCount)
var activeOrder = newSeq[int](0)
var maxUpper = 0
for queryIndex in 0 .. testCount - 1:
  let lower = nextInt(inputData, scanPos)
  let upper = nextInt(inputData, scanPos)
  lowerBounds[queryIndex] = int32(lower)
  upperBounds[queryIndex] = int32(upper)
  if 2 * int64(lower) * int64(lower) > int64(upper) * int64(upper):
    discard
  else:
    activeOrder.add queryIndex
    if upper > maxUpper:
      maxUpper = upper

for orderIndex in 1 .. activeOrder.len - 1:
  let current = activeOrder[orderIndex]
  var insertPos = orderIndex - 1
  while insertPos >= 0 and upperBounds[activeOrder[insertPos]] > upperBounds[current]:
    activeOrder[insertPos + 1] = activeOrder[insertPos]
    insertPos -= 1
  activeOrder[insertPos + 1] = current
```

Queries that fail 2N² > M² stay at answer 0. The rest are sorted by upper bound with an insertion sort, which is cheap because T is at most 99.

**Smallest-prime-factor sieve.** A table of length √maxM answers the factor question for every parameter.

```nim
let parameterLimit = int(sqrt(float(maxUpper))) + 2
var smallestFactor = newSeq[int32](parameterLimit + 1)
for value in 2 .. parameterLimit:
  if smallestFactor[value] == 0:
    smallestFactor[value] = int32(value)
    var multiple = value * value
    while multiple <= parameterLimit:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = int32(value)
      multiple += value
```

Each parameter is at most the square root of the largest M, so the table holds at most about 11000 entries.

**Primitive generation and counting.** One walk over the Euclid parameters feeds every query at once.

```nim
var blockedAt = newSeq[int32](parameterLimit + 1)
var currentStamp: int32 = 0
var legParameter = 2
while legParameter * legParameter + 1 <= maxUpper:
  let squareLeg = legParameter * legParameter
  let remaining = maxUpper - squareLeg
  var otherLimit = int(sqrt(float(remaining)))
  while (otherLimit + 1) * (otherLimit + 1) <= remaining:
    otherLimit += 1
  while otherLimit * otherLimit > remaining:
    otherLimit -= 1
  if otherLimit >= legParameter:
    otherLimit = legParameter - 1
  if otherLimit >= 1:
    currentStamp += 1
    var factorValue = legParameter
    while factorValue > 1:
      let prime = int(smallestFactor[factorValue])
      if prime > 2:
        var multiple = prime
        while multiple <= otherLimit:
          blockedAt[multiple] = currentStamp
          multiple += prime
      while factorValue mod prime == 0:
        factorValue = factorValue div prime
    var otherParameter = 1 + (legParameter and 1)
    while otherParameter <= otherLimit:
      if blockedAt[otherParameter] != currentStamp:
        let hypotenuse = squareLeg + otherParameter * otherParameter
        let firstLeg = squareLeg - otherParameter * otherParameter
        let secondLeg = 2 * legParameter * otherParameter
        let smallLeg = if firstLeg < secondLeg: firstLeg else: secondLeg
        var orderIndex = activeOrder.len - 1
        while orderIndex >= 0:
          let query = activeOrder[orderIndex]
          let upper = int(upperBounds[query])
          if hypotenuse > upper:
            break
          let lowerMinusOne = int(lowerBounds[query]) - 1
          let firstMultiple = if lowerMinusOne == 0: 1 else: lowerMinusOne div smallLeg + 1
          let lastMultiple = upper div hypotenuse
          if lastMultiple >= firstMultiple:
            answers[query] = answers[query] + int64(lastMultiple - firstMultiple + 1)
          orderIndex -= 1
      otherParameter += 2
  legParameter += 1
```

The outer bound is m² + 1 at most maxUpper, because the smallest hypotenuse for a given m uses n = 1. The inner limit is floor(sqrt(maxUpper − m²)), capped at m − 1. The start value 1 + (m and 1) makes m − n odd, and the step of two keeps it odd. Each surviving pair costs at most two divisions per active query, and one when the lower bound is 1.

**Output buffer.** Answers collect in one buffer and leave in 128 KiB blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

for queryIndex in 0 .. testCount - 1:
  appendOutput($answers[queryIndex])
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The buffer is reused with `setLen 0`, so the final flush costs nothing extra.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over T queries | two bounds arrays and one answer array |
| factor sieve | O(√maxM log log maxM) | one table of √maxM entries |
| generation | one pass over parameter pairs with m²+n² at most maxM | one mark array of √maxM entries |
| counting | one division per primitive per active query | one accumulator per query |

| measure | Big O |
|---|---|
| generated parameter pairs | O(maxM) |
| primitive triples P | about 0.159 * maxM |
| counting | O(T * P) |
| space | O(√maxM + T) |

The naive leg-pair scan tests M² pairs for every query. Sharing one primitive walk across all queries removes that factor and keeps memory independent of M.
