# DIV — Divisors (SPOJ)

<https://www.spoj.com/problems/DIV/>

## Problem

List every N from 1 to 1 000 000 whose divisor count equals the product of two distinct primes. Print every ninth entry of that list, starting with the ninth.

There is no input. The program writes one number per line.

| Item | Bound |
|---|---|
| Candidate range | 1 ≤ N ≤ 1 000 000 |
| Required divisor count | p * q, p and q distinct primes |
| Printed entries | every 9th match, starting with the 9th |
| Judge limit | 0.705 s, 1536 MB |

The fixed upper bound drives the design: one precomputation covers the whole answer.

The sample output from the statement follows. The input file stays empty.

```
50
99
162
...
999524
999728
999927
```

## Idea

Count divisors by walking multiples, like crossing dates off a calendar. One sweep over each divisor marks every number it divides.

The algorithm is a divisor-count sieve. Divisor d visits 1 000 000 / d slots, so the sweep costs about N log N marks. Factoring each candidate separately repeats that work for every number.

A tiny table then decides which divisor counts qualify. A running match index selects every ninth qualifying number.

One sweep builds every answer, so each test costs a single array read.

## Why It Works

1. Each divisor d divides exactly d, 2d, 3d, and so on. Adding one at each such multiple gives the exact divisor count of every candidate.
2. A divisor count is p * q with p and q distinct when its factorization holds two different primes, each once. The table `goodDivisorCount` records exactly those values.
3. The ninth match has zero-based index 8. The test `matchIndex mod everyNth == firstPrintedIndex` prints 50, then 99, then 162.

The main terms of the sieve:

| Term | Meaning |
|---|---|
| `divisorCount` | number of positive divisors of one candidate |
| `goodDivisorCount` | true when a divisor count is p * q with p != q |
| `matchIndex` | zero-based rank among all matching candidates |
| `everyNth` | gap between printed entries, equal to 9 |

The table turns each candidate test into one lookup.

A generated trace of the first matches:

```
 0  N= 12  d(N)= 6
 1  N= 18  d(N)= 6
 2  N= 20  d(N)= 6
 3  N= 28  d(N)= 6
 4  N= 32  d(N)= 6
 5  N= 44  d(N)= 6
 6  N= 45  d(N)= 6
 7  N= 48  d(N)=10
 8  N= 50  d(N)= 6 <== print
 9  N= 52  d(N)= 6
10  N= 63  d(N)= 6
11  N= 68  d(N)= 6
12  N= 75  d(N)= 6
13  N= 76  d(N)= 6
14  N= 80  d(N)=10
15  N= 92  d(N)= 6
16  N= 98  d(N)= 6
17  N= 99  d(N)= 6 <== print
18  N=112  d(N)=10
19  N=116  d(N)= 6
20  N=117  d(N)= 6
21  N=124  d(N)= 6
22  N=144  d(N)=15
23  N=147  d(N)= 6
24  N=148  d(N)= 6
25  N=153  d(N)= 6
26  N=162  d(N)=10 <== print
```

The marked rows are the first three printed numbers: 50, 99, and 162.

## Code

**Constants.** Fixed sizes and the print rule live in one place.

```nim
const maxNumber = 1000000
const everyNth = 9
const firstPrintedIndex = 8
const maxDivisorValue = 300
const flushBlockBytes = 1 shl 18
```

The inner loop runs once per divisor up to `maxNumber`. `firstPrintedIndex` selects the ninth match, not the first.

**Divisor sweep.** Every divisor adds one to each of its multiples.

```nim
var divisorCount = newSeq[int16](maxNumber + 1)
for divisorValue in 1 .. maxNumber:
  var multipleValue = divisorValue
  while multipleValue <= maxNumber:
    divisorCount[multipleValue] = divisorCount[multipleValue] + 1
    multipleValue = multipleValue + divisorValue
```

The loop visits about N log N slots. `int16` holds every divisor count in range.

**Small prime sieve.** This finds primes up to 300 for the divisor-count test.

```nim
var primeFlags = newSeq[bool](maxDivisorValue + 1)
for value in 2 .. maxDivisorValue:
  primeFlags[value] = true
for value in 2 .. maxDivisorValue:
  if primeFlags[value]:
    var multipleValue = value * value
    while multipleValue <= maxDivisorValue:
      primeFlags[multipleValue] = false
      multipleValue = multipleValue + value
```

Marking starts at `value * value` so a prime stays prime. The table holds 300 entries.

**Qualifying counts.** Each product of two distinct primes becomes a valid divisor count.

```nim
var goodDivisorCount = newSeq[bool](maxDivisorValue + 1)
for firstPrime in 2 .. maxDivisorValue:
  if not primeFlags[firstPrime]: continue
  for secondPrime in firstPrime + 1 .. maxDivisorValue:
    if primeFlags[secondPrime] and firstPrime * secondPrime <= maxDivisorValue:
      goodDivisorCount[firstPrime * secondPrime] = true
```

The second index starts above the first, so equal primes never qualify. The loop is tiny.

**Driver.** Empty input still goes through the reader, and output flushes in blocks.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""
var matchIndex = 0
for numberValue in 1 .. maxNumber:
  if goodDivisorCount[int(divisorCount[numberValue])]:
    if matchIndex mod everyNth == firstPrintedIndex:
      outputBuffer.add $numberValue
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
    matchIndex = matchIndex + 1
stdout.write outputBuffer
```

`matchIndex` advances only on matches. The final write covers the tail of the buffer.

## Complexity

The sweep dominates the precomputation; the output walk is linear.

| Phase | Time | Space |
|---|---|---|
| Divisor sweep | about N log N marks | N divisor counts |
| Small prime sieve | tiny constant | 300 flags |
| Qualifying counts | tiny constant | 300 flags |
| Output walk | one pass over N candidates | 256 KiB block |

The sweep and the walk together set the runtime.

The asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(N log N + N) |
| Space | O(N) |

Factoring every candidate would cost about O(N sqrt N) divisions; the sieve reduces that to a steady stream of increments.
