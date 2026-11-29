# TRANK — Team Rankings (SPOJ)

<https://www.spoj.com/problems/TRANK/>

## Problem

Choose one ordering of five teams that disagrees least with the given expert orderings. Disagreement counts team pairs placed in opposite relative order; ties go to the alphabetically first ordering.

Input holds several sets. Each set starts with `n`, followed by `n` five-letter permutations, and the last set is followed by 0. Output one line: the winning permutation, the words "is the median ranking with value", and its total disagreement.

| Item | Bound |
|---|---|
| Voters `n` per set | at most 100 |
| Teams | 5 |
| Candidate orderings | 120 |
| Judge limit | 1.065 s, 1536 MB |

Only 120 candidate orderings exist, so enumeration is cheaper than any search.

The sample input:

```
4
ABDCE
BACDE
ABCED
ACBDE
0
```

The sample output:

```
ABCDE is the median ranking with value 4.
```

## Idea

List every possible ranking, score it, and keep the best. Only five teams exist, so there are only 120 rankings to check.

Picture a judge comparing every pair of teams on two scorecards, then counting reversed pairs.

The program precomputes `distanceTable` for all 120 pairs of rankings once. Each case then adds 120 rows of at most 100 entries. That is `O(120 * n)` work per set.

Recomputing pair comparisons for every candidate and voter repeats the same ten pair tests many times.

Precomputation makes each new set a short table lookup.

## Why It Works

1. Two rankings disagree exactly when some pair of teams appears in opposite order.
2. The value of a candidate is the sum of its distances to all voters, as the statement defines.
3. A precomputed distance between two rankings never changes, so one table serves every set.
4. Candidate strings are generated in alphabetical order, and the update uses a strict improvement, so ties keep the first one.

The precomputed values:

| Term | Meaning |
|---|---|
| `rankingLength` | number of teams, fixed at five |
| `encodedCount` | base-five codes for all letter strings of length five |
| `rankByCode` | maps a valid code to its candidate index |
| `positionTable` | position of each team inside a ranking |
| `distanceTable` | reversed-pair count for two candidate indices |

The table turns pair comparison into two array reads.

A script-generated trace of the sample set:

```
voters: ABDCE BACDE ABCED ACBDE
ABCDE -> 1 + 1 + 1 + 1 = 4
CDEAB -> 7 + 7 + 7 + 5 = 26
lowest value among 120 candidates: 4
```

ABCDE wins because no candidate scores below 4 on these four votes.

## Code

The constants fix the alphabet base, the team count, the code space, and the output block size.

```nim
const firstDigitValue = 48
const letterBase = 65
const rankingLength = 5
const encodedCount = 3125
const flushBlockBytes = 1 shl 18
```

`nextInt` reads a count, while `nextToken` reads a five-letter permutation.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  var token = ""
  while pos < data.len and data[pos] > ' ':
    token.add data[pos]
    pos += 1
  return token
```

**Candidate table.** Base-five codes with five distinct digits give the 120 rankings in alphabetical order.

```nim
var candidates: seq[string]
var rankByCode: array[encodedCount, int]
var positionTable: array[120, array[rankingLength, int]]
var distanceTable: array[120, array[120, int]]

for encoded in 0..<encodedCount:
  var value = encoded
  var digits: array[rankingLength, int]
  var allDifferent = true
  for reverseIndex in 0..<rankingLength:
    digits[rankingLength - 1 - reverseIndex] = value mod rankingLength
    value = value div rankingLength
  for leftIndex in 0..<rankingLength:
    for rightIndex in leftIndex + 1..<rankingLength:
      if digits[leftIndex] == digits[rightIndex]: allDifferent = false
  if not allDifferent: continue
  var ranking = ""
  for positionIndex in 0..<rankingLength:
    ranking.add chr(digits[positionIndex] + letterBase)
  rankByCode[encoded] = candidates.len
  for positionIndex in 0..<rankingLength:
    positionTable[candidates.len][digits[positionIndex]] = positionIndex
  candidates.add ranking
```

The loop bound `encodedCount` is five to the fifth power. The digit test rejects repeated teams, and each accepted ranking gets both a code and a position row.

**Distance table.** Every pair of candidate rankings is scored once, before any input set is read.

```nim
for leftIndex in 0..<candidates.len:
  for rightIndex in 0..<candidates.len:
    var disagreements = 0
    for firstTeam in 0..<rankingLength:
      for secondTeam in firstTeam + 1..<rankingLength:
        let leftOrder = positionTable[leftIndex][firstTeam] < positionTable[leftIndex][secondTeam]
        let rightOrder = positionTable[rightIndex][firstTeam] < positionTable[rightIndex][secondTeam]
        if leftOrder != rightOrder: disagreements += 1
    distanceTable[leftIndex][rightIndex] = disagreements
```

There are ten team pairs, so each table cell costs ten comparisons. The whole table is built once.

**Driver.** Read each set, look up each vote, and sum table rows.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""

while true:
  let voterCount = nextInt(inputData, scanPos)
  if voterCount == 0: break
  var voterIndices = newSeq[int](voterCount)
  for voterIndex in 0..<voterCount:
    let token = nextToken(inputData, scanPos)
    var encoded = 0
    for character in token:
      encoded = encoded * rankingLength + (int(character) - letterBase)
    voterIndices[voterIndex] = rankByCode[encoded]
  var bestValue = high(int)
  var bestIndex = 0
  for candidateIndex in 0..<candidates.len:
    var value = 0
    for voterIndex in 0..<voterCount:
      value += distanceTable[candidateIndex][voterIndices[voterIndex]]
    if value < bestValue:
      bestValue = value
      bestIndex = candidateIndex
  outputBuffer.add candidates[bestIndex]
  outputBuffer.add " is the median ranking with value "
  outputBuffer.add $bestValue
  outputBuffer.add ".\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
outputBuffer.setLen 0
```

The zero sentinel stops the loop before any output is added. A strict update on `bestValue` keeps the first minimum, which is the alphabetical winner.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Table build | 120 squared cells times 10 pairs | 120 by 120 integers |
| Per set | 120 rows times `n` votes | `n` voter indices |
| Output | one write per block | block buffer |

The fixed table cost is paid once; each set costs only the row sums.

| Measure | Big O |
|---|---|
| Time | `O(1)` build, then `O(120 * n)` per set |
| Space | `O(120^2 + n)` |

Recomputing pair orders per candidate and voter costs the same ten tests many times over.
