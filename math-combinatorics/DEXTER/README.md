# DEXTER — Dexter Rank (SPOJ)

<https://www.spoj.com/problems/DEXTER/>

## Problem

Find Dexter's expected rank after system tests, given each coder's submitted problems and each problem's pass chance. Coders are ordered by solved count, then by total penalty. Equal records share a rank.

Input starts with the test count. Each case gives the coder count and problem count, then one penalty row per coder, then the pass percentages. A penalty of -1 means no submission. Output one expected rank with four decimals.

The bounds from the statement:

| item | bound |
|---|---|
| test cases | 1 to 16 |
| coders N | 2 to 256 |
| problems M | 1 to 12 |
| pass percentage | 0 to 100 |
| judge limit | 4000 ms, 1536 MB |

At most 12 problems keep each coder's outcome list small.

Sample input:

```
3
2 1
100
150
50
2 2
-1 -1
10 -1
0 100
3 2
100 200
-1 199
99 -1
50 50
```

Sample output:

```
1.2500
1.0000
1.6250
```

## Idea

Add the chance each rival beats Dexter the way you add separate tolls on a trip.

A rival beats Dexter on solved count, or on equal count with less penalty. Expected rank is one plus the sum of those chances. Each coder builds at most 2^M outcomes, one per pass pattern. Grouping outcomes by solved count lets a merge compare all penalties. Enumerating joint outcomes for every coder grows far faster.

Add rival chances one rival at a time.

## Why It Works

1. A rival beats Dexter on more solved problems.
2. With equal solved counts, a smaller penalty wins.
3. Equal records add nothing, because both coders share a rank.
4. Expected rank is one plus the sum of the beat chances.
5. Each submitted problem passes on its own, so one coder has at most 2^M outcomes.
6. A merge over sorted penalties compares every pair of outcomes in linear time.

The code uses these names:

| term | meaning |
|---|---|
| `passChance` | pass probability for one problem |
| `buildOutcomes` | incrementally merges sorted outcomes for one coder |
| `mergeBuf` | scratch buffer for merging two sorted penalty lists |
| `dexterOutcome` | Dexter's grouped outcome lists and score probabilities |
| `suffixGreater` | chance of a higher solved count |
| `expectedRank` | one plus all rival beat chances |

Each name covers one step of the calculation.

The first sample case traces as follows:

```
pass chance 0.50 for both submitted problems
Dexter fail (0, 0)    chance 0.50 -> rival better 0.50
Dexter pass (1, 100)  chance 0.50 -> rival better 0.00
beat chance = 0.50 * 0.50 + 0.50 * 0.00 = 0.25
expected rank = 1 + 0.25 = 1.2500
```

The expected rank matches the first sample output.

Percentages are divided by 100, and `formatFloat` writes four decimals.

## Code

**Input and scanning.** The reader loads the matrix and the pass percentages.

```nim
{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 17
const maxProblems = 12
const maxGroupSize = 1024

type
  ChancePair = object
    penalty: int
    chance: float64

  OutcomeSet = object
    groups: array[maxProblems + 1, array[maxGroupSize, ChancePair]]
    lens: array[maxProblems + 1, int]
    scoreProb: array[maxProblems + 1, float64]

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and ((data[pos] < '0' or data[pos] > '9') and data[pos] != '-'):
    pos += 1
  var signValue = 1
  if pos < data.len and data[pos] == '-':
    signValue = -1
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return signValue * value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`nextInt` reads the minus sign in penalty entries.
`appendOutput` waits for a full block before writing.
Fixed-size arrays avoid per-coder heap allocations.

**Outcome build.** Each submitted problem merges directly into sorted groups without sorting.

```nim
var mergeBuf: array[maxGroupSize, ChancePair]

proc buildOutcomes(penalties: openArray[int], passChance: openArray[float64], problemCount: int, res: var OutcomeSet) =
  for s in 0 .. problemCount:
    res.lens[s] = 0
    res.scoreProb[s] = 0.0
  res.groups[0][0] = ChancePair(penalty: 0, chance: 1.0)
  res.lens[0] = 1
  var maxScore = 0
  for j in 0 ..< problemCount:
    let pen = penalties[j]
    if pen < 0:
      continue
    let p = passChance[j]
    if p == 0.0:
      continue
    let q = 1.0 - p
    if q == 0.0:
      for s in countdown(maxScore, 0):
        let ln = res.lens[s]
        for k in 0 ..< ln:
          res.groups[s + 1][k] = ChancePair(penalty: res.groups[s][k].penalty + pen, chance: res.groups[s][k].chance)
        res.lens[s + 1] = ln
      res.lens[0] = 0
      maxScore += 1
      continue
    for s in countdown(maxScore + 1, 0):
      let lenA = res.lens[s]
      let lenB = if s > 0: res.lens[s - 1] else: 0
      var i = 0
      var k = 0
      var outLen = 0
      while i < lenA and k < lenB:
        let penA = res.groups[s][i].penalty
        let penB = res.groups[s - 1][k].penalty + pen
        if penA < penB:
          mergeBuf[outLen] = ChancePair(penalty: penA, chance: res.groups[s][i].chance * q)
          outLen += 1
          i += 1
        elif penB < penA:
          mergeBuf[outLen] = ChancePair(penalty: penB, chance: res.groups[s - 1][k].chance * p)
          outLen += 1
          k += 1
        else:
          mergeBuf[outLen] = ChancePair(penalty: penA, chance: res.groups[s][i].chance * q + res.groups[s - 1][k].chance * p)
          outLen += 1
          i += 1
          k += 1
      while i < lenA:
        mergeBuf[outLen] = ChancePair(penalty: res.groups[s][i].penalty, chance: res.groups[s][i].chance * q)
        outLen += 1
        i += 1
      while k < lenB:
        mergeBuf[outLen] = ChancePair(penalty: res.groups[s - 1][k].penalty + pen, chance: res.groups[s - 1][k].chance * p)
        outLen += 1
        k += 1
      for idx in 0 ..< outLen:
        res.groups[s][idx] = mergeBuf[idx]
      res.lens[s] = outLen
    maxScore += 1
  for s in 0 .. problemCount:
    var sumP = 0.0
    for idx in 0 ..< res.lens[s]:
      sumP += res.groups[s][idx].chance
    res.scoreProb[s] = sumP
```

Each problem merges two already-sorted lists and combines equal penalties.
Entries with penalty -1 or pass chance 0 are skipped.
`scoreProb` sums chances for each solved count.

**Rank sum.** Each rival adds its chance of beating Dexter.

```nim
var dexterOutcome: OutcomeSet
var coderOutcome: OutcomeSet
var penaltyMatrix: array[256, array[maxProblems, int]]
var passChance: array[maxProblems, float64]
var suffixGreater: array[maxProblems + 1, float64]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let coderCount = nextInt(inputData, scanPos)
  let problemCount = nextInt(inputData, scanPos)
  for coderIndex in 0 ..< coderCount:
    for problemIndex in 0 ..< problemCount:
      penaltyMatrix[coderIndex][problemIndex] = nextInt(inputData, scanPos)
  for problemIndex in 0 ..< problemCount:
    passChance[problemIndex] = float64(nextInt(inputData, scanPos)) / 100.0
  buildOutcomes(penaltyMatrix[0], passChance, problemCount, dexterOutcome)
  var expectedRank = 1.0
  for coderIndex in 1 ..< coderCount:
    buildOutcomes(penaltyMatrix[coderIndex], passChance, problemCount, coderOutcome)
    var runningHigher = 0.0
    for s in countdown(problemCount, 0):
      suffixGreater[s] = runningHigher
      runningHigher += coderOutcome.scoreProb[s]
    var coderBetter = 0.0
    for s in 0 .. problemCount:
      let dProb = dexterOutcome.scoreProb[s]
      if dProb == 0.0:
        continue
      coderBetter += dProb * suffixGreater[s]
      let dLen = dexterOutcome.lens[s]
      let cLen = coderOutcome.lens[s]
      var ci = 0
      var acc = 0.0
      for di in 0 ..< dLen:
        let dPen = dexterOutcome.groups[s][di].penalty
        while ci < cLen and coderOutcome.groups[s][ci].penalty < dPen:
          acc += coderOutcome.groups[s][ci].chance
          ci += 1
        coderBetter += dexterOutcome.groups[s][di].chance * acc
    expectedRank += coderBetter
  appendOutput(formatFloat(expectedRank, ffDecimal, 4))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

`suffixGreater` holds the chance of a higher solved count.
A two-pointer scan over each solved-count group handles equal solved counts.
The final value is written with four decimals.

## Complexity

Each case builds outcome lists for every coder, then compares each rival with Dexter.

| phase | time | space |
|---|---|---|
| input read | one pass over the matrix | one input string |
| outcome build | N lists of up to 2^M entries | grouped outcomes |
| rank sum | one merge per rival and score | score chance arrays |
| output | one line per case | block buffer |

The phase table shows work driven by 2^M outcomes per coder.

| measure | Big O |
|---|---|
| time | O(T * N * 2^M) |
| space | O(N * 2^M) |

Enumerating every joint outcome for all coders grows as 2 raised to N times M.
