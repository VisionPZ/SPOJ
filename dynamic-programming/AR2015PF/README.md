# AR2015PF — Jumping Joey (SPOJ)

<https://www.spoj.com/problems/AR2015PF/>

## Problem

Joey crosses a line of lily pads from the left end to the right end. He visits pads in order and either jumps a gap of at most D or swims it. Pulling a rope shortens the gap ahead and drags later pads, so Joey minimizes the number of swims.

The first line holds the test count. A case gives n and D, then n+2 pad positions and n+1 rope lengths. Blank lines may separate cases. Print `Case x: y` with the fewest swims.

| item | bound |
|---|---|
| test cases | up to 50 |
| pads n | up to 1000 |
| jump D and all values | up to 1000000000 |
| judge limit | 1000 ms, 1536 MB |

The number of pads drives the state search design.

Sample input:

```
5
1 10
0 10 20
10 10

1 10
0 11 20
11 10

1 10
0 11 20
11 9

1 5
0 10 20
20 20

1 5
0 10 20
20 12
```

Sample output:

```
Case 1: 0
Case 2: 0
Case 3: 1
Case 4: 1
Case 5: 2
```

## Idea

Think of spare rope as water poured from the left. Earlier pulls push a total amount of length into the suffix ahead, and each later gap absorbs that water up to its own spare rope before the rest flows on.

The program tracks one number per state: how much length has been poured into the current suffix. At a pad, that number fixes the current gap. If the gap is short enough Joey jumps. Otherwise he either swims, which costs one, or pulls exactly the shortfall and pours it into the remaining suffix.

Most water amounts are worse than a smaller amount with no more swims, because smaller gaps leave more rope to pull later. Keeping only those undominated pairs shrinks the search to a short frontier per pad. Trying both choices at every pad without this rule explores 2 to the n states.

## Why It Works

1. Every pull moves length from the current gap into later gaps; the total pushed into the suffix is a single number.
2. Filling later gaps from the left is monotone, so a suffix with `water` poured in has each gap equal to its base plus the part of `water` that reaches it.
3. If the current gap is at most D, the jump is free and the water that does not fit in this gap passes on.
4. If the current gap is longer than D, swimming keeps the gaps and costs one.
5. Pulling exactly the shortfall is the only useful pull; a smaller pull still leaves a gap above D, and a larger one wastes rope.
6. A state with less water and no more swims dominates one with more water, because every future gap is no longer and every future pull has at least as much rope available.

| term | meaning |
| --- | --- |
| `water` | length already poured into the current suffix by earlier pulls |
| `swims` | number of swims used to reach this state |
| `gapBase` | original length of the current gap |
| `gapSlack` | spare rope of the current gap |
| `frontier` | undominated pairs of water and swims |

The fifth sample case has gaps 10 and 10, ropes 20 and 12, and D of 5. The first gap needs 5 units but only 2 units of rope remain to its right, so Joey swims. The last gap has no rope to its right, so he swims again. The answer is 2.

## Code

**Input and scanner.** All input is read once, then integers are extracted by hand.

```nim
import algorithm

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

Blank lines and spaces are skipped by the scanner.
Digits are accumulated one at a time.
The scan position tracks the next token.

**Buffered output.** One string collects all answer lines.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer flushes only after a large block fills.
Individual answers cause no write.
A final write flushes the remaining text.

**Frontier search.** Each pad turns every undominated state into at most two new states.

```nim
type
  WaterState = tuple[water: int, swims: int]

proc compareWater(first, second: WaterState): int =
  if first.water < second.water: return -1
  if first.water > second.water: return 1
  return 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let padCount = nextInt(inputData, scanPos)
  let jumpDistance = nextInt(inputData, scanPos)
  var positions = newSeq[int](padCount + 2)
  for positionIndex in 0 .. padCount + 1:
    positions[positionIndex] = nextInt(inputData, scanPos)
  var gaps = newSeq[int](padCount + 1)
  var slack = newSeq[int](padCount + 1)
  for gapIndex in 0 .. padCount:
    gaps[gapIndex] = positions[gapIndex + 1] - positions[gapIndex]
  for ropeIndex in 0 .. padCount:
    slack[ropeIndex] = nextInt(inputData, scanPos) - gaps[ropeIndex]

  var suffixSlack = newSeq[int](padCount + 2)
  var suffixIndex = padCount
  while suffixIndex >= 0:
    suffixSlack[suffixIndex] = suffixSlack[suffixIndex + 1] + slack[suffixIndex]
    suffixIndex -= 1

  var frontier = newSeq[WaterState](1)
  frontier[0] = (0, 0)
  var candidates = newSeq[WaterState](0)
  var gapIndex = 0
  while gapIndex <= padCount:
    candidates.setLen 0
    let gapBase = gaps[gapIndex]
    let gapSlack = slack[gapIndex]
    for stateIndex in 0 .. frontier.len - 1:
      let water = frontier[stateIndex].water
      let swims = frontier[stateIndex].swims
      let currentGap = gapBase + min(gapSlack, water)
      let passWater = max(0, water - gapSlack)
      if currentGap <= jumpDistance:
        candidates.add((passWater, swims))
      else:
        candidates.add((passWater, swims + 1))
        if gapIndex < padCount:
          let pullAmount = currentGap - jumpDistance
          let nextWater = water - (jumpDistance - gapBase)
          if pullAmount <= suffixSlack[gapIndex + 1] - passWater:
            candidates.add((nextWater, swims))
```

The suffix slack is precomputed once per case.
The pull branch runs only when the shortfall fits the remaining rope.
Each candidate records the water that reaches the next pad.

**Prune and answer.** Sorting groups equal water, and the scan drops dominated states.

```nim
    candidates.sort(compareWater)
    var compacted = newSeq[WaterState](0)
    var candidateIndex = 0
    while candidateIndex < candidates.len:
      let water = candidates[candidateIndex].water
      var bestSwims = candidates[candidateIndex].swims
      candidateIndex += 1
      while candidateIndex < candidates.len and candidates[candidateIndex].water == water:
        if candidates[candidateIndex].swims < bestSwims:
          bestSwims = candidates[candidateIndex].swims
        candidateIndex += 1
      if compacted.len == 0 or bestSwims < compacted[compacted.len - 1].swims:
        compacted.add((water, bestSwims))
    frontier = compacted
    gapIndex += 1

  var answer = 1 shl 29
  for stateIndex in 0 .. frontier.len - 1:
    if frontier[stateIndex].swims < answer:
      answer = frontier[stateIndex].swims
  appendOutput("Case " & $caseIndex & ": " & $answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Equal water keeps the smallest swim count.
A state is kept only when its swim count is strictly below every smaller-water state.
The last scan takes the smallest swim count on the final frontier.

## Complexity

The frontier holds at most one state per possible swim count, and the count is at most n+1.

| phase | time | space |
| --- | --- | --- |
| input read | one pass over positions and ropes | one input string |
| suffix slack | one pass over gaps | one array |
| pad scan | O(frontier) pairs per pad | candidates and frontier |
| answer | one scan of the frontier | one integer |

| measure | Big O |
| --- | --- |
| time per case | O(n squared) worst case |
| space | O(n) |

Trying swim and pull at every pad without pruning explores 2 to the n states.

The dominance rule keeps only the few water amounts that can still lead to a better answer.
