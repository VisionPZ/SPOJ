# ININT — Incrementing The Integer (SPOJ)

<https://www.spoj.com/problems/ININT/>

## Problem

Starting from 1, each move adds one digit of the current number to the number. For each query K, print the fewest moves to reach K and the number of shortest move sequences modulo 1000000007, or `IMPOSSIBLE` when no sequence reaches K.

Every line of input holds one query integer, and input ends at end of file.

| item | bound |
|---|---|
| query value K | 1 to 1000000000 |
| number of queries | at most 100 |
| path-count modulus | 1000000007 |
| judge limit | 1000 ms, 1536 MB |

The digit values, not the digit positions, define distinct moves.

Sample input:

```
16
100
87
```

Sample output:

```
4 1
17 2
IMPOSSIBLE
```

## Idea

The size of K is the hard part, not the move rule. Every path moves upward, so it must cross each aligned block boundary on the way. At a boundary, the only useful memory is the last digit and the set of digits in the fixed high part.

This is like crossing a river at bridges: you do not map every stone in the water, only the two ends of each bridge. The block boundaries are the bridge ends.

The program precomputes the cheapest crossing of a block of size 10^d, from block start + i to the next block start + j. The key is `mask`, a 9-bit set of the digits that appear in the fixed high part. Ten crossings of size 10^(d-1) compose into one crossing of size 10^d, so doubling builds every block size up to 10^9.

Each macro stores two numbers: the fewest moves and the number of shortest crossings modulo the prime. Composition adds distances and combines path counts. A query then walks its decimal digits from the most significant down, applies the matching macros, and finishes with a short walk inside the last decade.

A naive breadth-first search over every number to K visits up to 10^9 states and needs three arrays of that size, which cannot fit the 1-second limit.

## Why It Works

1. Every move adds 1 to 9, so the numbers on a path strictly increase.
2. An increasing path crosses each aligned block boundary exactly once.
3. The first number in the next block is block start + j with j from 0 to 8. The last number below the boundary is block start - 1, and a move adds at most 9.
4. Inside a block, the available digits are the digits of the fixed high prefix plus the digits of the low part. Only the high prefix's digit set matters, and 512 masks cover every set.
5. `levelDistances` stores the fewest moves from block start + i to the next block start + j. `levelWays` counts those crossings modulo the prime.
6. Ten sub-block crossings of size 10^(level-1) compose into one crossing of size 10^level. Distances add; path counts multiply per sub-crossing and add on ties.
7. The digits of K select a nested sequence of blocks. Chaining the matching macros and the final decade walk gives the exact minimum and count.

Table of terms.

| term | meaning |
|---|---|
| `digitMask` | bit d-1 set when digit d appears in the fixed high part |
| `levelDistances` | fewest moves across one aligned block |
| `levelWays` | shortest crossings modulo the prime |
| `prefixMask` | digit set of the query digits already fixed |
| `currentDistance`, `currentWays` | state at the start of the current block |

The trace below comes from the same tables and covers the two sample targets.

| query | block crossing | moves | ways |
|---|---|---|---|
| 16 | 1 to 16 inside the first 10-block | 4 | 1 |
| 100 | 1 to 100 inside the first 100-block | 17 | 2 |

The two shortest 17-move paths to 100 match the sample count of 2.

```
1-2-4-8-16-17-24-28-36-39-48-56-62-68-76-83-91-100
1-2-4-8-16-22-24-28-36-39-48-56-62-68-76-83-91-100
```

The tables answer both sample queries with no search over the number line.

## Code

**Macro table.** One flat index holds every block crossing for every digit mask.

```nim
const solutionModulus = 1000000007
const infinity = 1000000000
const flushBlockBytes = 1 shl 17
const maskCount = 512
const macroStates = 9
const maxLevel = 9

var levelDistances = newSeq[int32]((maxLevel + 1) * maskCount * macroStates * macroStates)
var levelWays = newSeq[int32]((maxLevel + 1) * maskCount * macroStates * macroStates)

proc macroIndex(level, mask, startDigit, finishDigit: int): int =
  ((level * maskCount + mask) * macroStates + startDigit) * macroStates + finishDigit
```

The table has 9 levels, 512 masks, and 9 start and finish digits. One flat index keeps the hot rows close in memory.

**Base level.** The decade crossing walks from `startDigit` to 9 and then steps into the next decade.

```nim
      for number in startDigit .. 9:
        if localDistance[number] == int32(infinity):
          continue
        let currentDistance = localDistance[number]
        let currentWays = localWays[number]
        var digitSet = digitMask
        if number > 0:
          digitSet = digitSet or (1 shl (number - 1))
        for digit in 1 .. 9:
          if (digitSet and (1 shl (digit - 1))) == 0:
            continue
          let reached = number + digit
          if reached <= 9:
            if currentDistance + 1 < localDistance[reached]:
              localDistance[reached] = currentDistance + 1
              localWays[reached] = currentWays
            elif currentDistance + 1 == localDistance[reached]:
              localWays[reached] = int32((int64(localWays[reached]) + int64(currentWays)) mod int64(solutionModulus))
          else:
            let finishDigit = reached - 10
            if finishDigit >= 0 and finishDigit < macroStates:
              if currentDistance + 1 < crossDistance[finishDigit]:
                crossDistance[finishDigit] = currentDistance + 1
                crossWays[finishDigit] = currentWays
              elif currentDistance + 1 == crossDistance[finishDigit]:
                crossWays[finishDigit] = int32((int64(crossWays[finishDigit]) + int64(currentWays)) mod int64(solutionModulus))
```

A move past 9 is the crossing step. The loop visits numbers in increasing order, so each distance is final when used.

**Doubling.** Ten sub-block crossings build the next block size; distances add and path counts compose.

```nim
        for blockDigit in 0 .. 9:
          var innerMask = digitMask
          if blockDigit > 0:
            innerMask = innerMask or (1 shl (blockDigit - 1))
          var nextDistance: array[macroStates, int32]
          var nextWays: array[macroStates, int32]
          for index in 0 .. macroStates - 1:
            nextDistance[index] = int32(infinity)
            nextWays[index] = 0
          for startIndex in 0 .. macroStates - 1:
            let startWays = pendingWays[startIndex]
            if startWays == 0:
              continue
            let startDistance = pendingDistance[startIndex]
            let rowBase = macroIndex(level - 1, innerMask, startIndex, 0)
            for finishIndex in 0 .. macroStates - 1:
              let finishWays = levelWays[rowBase + finishIndex]
              if finishWays == 0:
                continue
              let reachedDistance = startDistance + levelDistances[rowBase + finishIndex]
              let reachedWays = int32((int64(startWays) * int64(finishWays)) mod int64(solutionModulus))
              if reachedDistance < nextDistance[finishIndex]:
                nextDistance[finishIndex] = reachedDistance
                nextWays[finishIndex] = reachedWays
              elif reachedDistance == nextDistance[finishIndex]:
                nextWays[finishIndex] = int32((int64(nextWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
```

`innerMask` adds the sub-block digit to the high prefix. A tie between two sub-crossings adds their path counts.

**Query walk.** The digits of K from left to right select the block crossings.

```nim
  for position in 0 .. digitCount - 2:
    let currentDigit = orderedDigits[position]
    let level = digitCount - 1 - position
    for blockDigit in 0 .. currentDigit - 1:
      var innerMask = prefixMask
      if blockDigit > 0:
        innerMask = innerMask or (1 shl (blockDigit - 1))
      for index in 0 .. 9:
        nextDistance[index] = int32(infinity)
        nextWays[index] = 0
      for startIndex in 0 .. macroStates - 1:
        let startWays = currentWays[startIndex]
        if startWays == 0:
          continue
        let startDistance = currentDistance[startIndex]
        let rowBase = macroIndex(level, innerMask, startIndex, 0)
        for finishIndex in 0 .. macroStates - 1:
          let finishWays = levelWays[rowBase + finishIndex]
          if finishWays == 0:
            continue
          let reachedDistance = startDistance + levelDistances[rowBase + finishIndex]
          let reachedWays = int32((int64(startWays) * int64(finishWays)) mod int64(solutionModulus))
          if reachedDistance < nextDistance[finishIndex]:
            nextDistance[finishIndex] = reachedDistance
            nextWays[finishIndex] = reachedWays
          elif reachedDistance == nextDistance[finishIndex]:
            nextWays[finishIndex] = int32((int64(nextWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
      for index in 0 .. 9:
        currentDistance[index] = nextDistance[index]
        currentWays[index] = nextWays[index]
    if currentDigit > 0:
      prefixMask = prefixMask or (1 shl (currentDigit - 1))
```

Each block digit crosses one aligned block. The mask carries the digits of the prefix fixed so far.

**Final decade.** The last digit is reached with the moves available inside the last ten numbers.

```nim
  let lastDigit = orderedDigits[digitCount - 1]
  for startIndex in 0 .. macroStates - 1:
    if currentWays[startIndex] == 0:
      continue
    var digitSet = prefixMask
    if startIndex > 0:
      digitSet = digitSet or (1 shl (startIndex - 1))
    for finishIndex in startIndex + 1 .. 9:
      if (digitSet and (1 shl (finishIndex - startIndex - 1))) == 0:
        continue
      let reachedDistance = currentDistance[startIndex] + 1
      let reachedWays = currentWays[startIndex]
      if reachedDistance < currentDistance[finishIndex]:
        currentDistance[finishIndex] = reachedDistance
        currentWays[finishIndex] = reachedWays
      elif reachedDistance == currentDistance[finishIndex]:
        currentWays[finishIndex] = int32((int64(currentWays[finishIndex]) + int64(reachedWays)) mod int64(solutionModulus))
  return (currentDistance[lastDigit], currentWays[lastDigit])
```

The loop relaxes digits from low to high, so a two-step path uses the updated entry of the middle digit.

**Output.** One buffered line per query; a zero count prints the impossible message.

```nim
for queryValue in queries:
  let answer = answerQuery(queryValue)
  if answer.ways == 0:
    appendOutput("IMPOSSIBLE")
  else:
    appendOutput($answer.distance & " " & $answer.ways)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

All answers share one buffer, and the final flush writes the remaining lines.

## Complexity

| phase | time | space |
|---|---|---|
| macro precompute | 512 · 9 · 9 · 10 · 9 · 9 pair updates | two int32 tables, about 3.3 MB |
| per query | at most 10 digits · 9 crossings · 81 pair updates | 10 state pairs |
| total for 100 queries | precompute plus 100 short walks | about 3.3 MB |

| measure | Big O |
|---|---|
| time | O(512 · 9² · 10 · 9 + T · 10 · 9 · 9²) |
| space | O(512 · 9² · 10) |

The naive table uses O(K) time and O(K) space, which is 10^9 states at the largest query. The block table replaces those states with 512 digit masks and a short walk per query.

Takeaway: the precompute is fixed, and each query costs a few thousand table reads.
