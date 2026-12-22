# NWERC11H — Tichu (SPOJ)

<https://www.spoj.com/problems/NWERC11H/>

## Problem

Partition a 13-card hand into the fewest legal Tichu combinations and print that count plus the combinations.
Only card ranks matter for legality, while suits distinguish cards during output.

The first line holds the test case count `T`.
Each following line lists 13 distinct cards as two-character tokens: value (`2`–`9`, `T`, `J`, `Q`, `K`, `A`) followed by suit (`h`, `d`, `c`, `s`).
For each hand, output the minimum count `n` on one line, then `n` lines each listing one legal combination.

Legal combinations are a single card, pair, triple, quad, full house (triple plus pair of another rank), or straight of five or more consecutive ranks.
Ace does not wrap below `2`.
Any valid minimal partition and any card ordering inside a line is accepted.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases | `1 <= T <= 100` |
| Cards per hand | 13 distinct cards from a 52-card deck |
| Ranks | 13 values (`2` to `A`), at most 4 cards per rank |
| Judge limit | 509 ms, 1536 MB, 50000 bytes |

Because each hand has only 13 cards and every straight takes at least 5, at most two straights can appear in any partition.

The sample case:

```
2
2h 3c 4d 5d 6s Th Qc Qs Ad Tc Ts 9c 9d
2h 3h 4h 5h 6d 7s 8h 8d 8c 8s 9c Td Js
```

```
4
2h 3c 4d 5d 6s
Th Ts Tc Qc Qs
9d 9c
Ad
2
2h 3h 4h 5h 6d 7s 8d 9c Td Js
8h 8s 8c 
```

## Idea

Think of sorting your hand into 13 rank slots like placing coins in labeled trays.
First try removing zero, one, or two straights across all 45 valid rank intervals.
Once those straights are removed, count the leftover rank groups directly with a closed-form formula in constant time.

A naive recursive search explores singles, pairs, triples, quads, full houses, and straights at every step and repeats identical subproblems.
Trying at most two straights plus the formula evaluates at most 1081 choices per hand.

## Why It Works

These facts prove the search and formula are exact.

1. Suits never affect legality, so a hand reduces to an array of 13 rank counts from 0 to 4.
2. Each straight consumes at least 5 cards, so `3 * 5 = 15 > 13` forbids three straights in one hand.
3. No rank holds 5 cards, so a triple and a pair always come from distinct ranks and form a legal full house.
4. Without straights, splitting a pair adds a group, while splitting a triple or quad into a single gives no gain.
5. Splitting one quad into two pairs turns one quad plus two unmatched triples (3 groups) into two full houses (2 groups).

The main terms and formulas:

| Term | Meaning |
|---|---|
| `straightTotal = 45` | intervals `[leftRank, rightRank]` inside `0..12` with length at least 5 |
| `matchedCount` | `min(pairCount, tripleCount)`, pairs directly merged into full houses |
| `freeTripleCount` | `tripleCount - matchedCount`, unmatched triples left after pairing |
| `splitQuadCount` | `min(quadCount, freeTripleCount div 2)`, quads split into two pairs |
| `noStraightCost` | `singleCount + pairCount + tripleCount + quadCount - matchedCount - splitQuadCount` |

Every leftover count vector hits its exact minimum without further search.

A script-traced worked example from `gen.py`:

```
sample_1: 2345699TTTQQA -> 4 moves: [('straight', 0, 4), ('group', 7, 2), ('fh', 8, 10), ('group', 12, 1)]
sample_2: 23456788889TJ -> 2 moves: [('straight', 0, 9), ('group', 6, 3)]
quad_split: 2222444666888 -> 3 moves: [('fh', 2, 0), ('fh', 4, 0), ('group', 6, 3)]
double_straight: 234566778899T -> 2 moves: [('straight', 0, 7), ('straight', 4, 8)]
```

The first two lines match the sample counts, while the last two expose quad splitting and overlapping double straights.

## Code

**Precompute straight intervals.** Builds the 45 legal rank ranges once before reading test cases.

```nim
proc initStraights() =
  var straightIdx = 0
  for leftRank in 0..(rankCountTotal - 5):
    for rightRank in (leftRank + 4)..(rankCountTotal - 1):
      straightLeft[straightIdx] = leftRank
      straightRight[straightIdx] = rightRank
      straightIdx = straightIdx + 1
```

The nested loop runs over `leftRank` from `0` to `8` and `rightRank` from `leftRank + 4` to `12`.
That produces all 45 intervals once in `O(1)` time and avoids rebuilding interval bounds per hand.

**Closed-form non-straight cost.** Computes the exact minimum combination count after removing straights.

```nim
proc noStraightCost(counts: array[rankCountTotal, int]): int =
  var singleCount = 0
  var pairCount = 0
  var tripleCount = 0
  var quadCount = 0
  for rankIdx in 0..(rankCountTotal - 1):
    let countValue = counts[rankIdx]
    if countValue == 1:
      singleCount = singleCount + 1
    elif countValue == 2:
      pairCount = pairCount + 1
    elif countValue == 3:
      tripleCount = tripleCount + 1
    elif countValue == 4:
      quadCount = quadCount + 1
  let matchedCount = if pairCount < tripleCount: pairCount else: tripleCount
  let freeTripleCount = tripleCount - matchedCount
  let splitQuadLimit = freeTripleCount div 2
  let splitQuadCount = if quadCount < splitQuadLimit: quadCount else: splitQuadLimit
  result = singleCount + pairCount + tripleCount + quadCount - matchedCount - splitQuadCount
```

The loop walks all 13 rank slots and counts multiplicities 1 through 4.
Subtracting `matchedCount` pairs triples with natural pairs, and subtracting `splitQuadCount` accounts for splitting quads into two pairs.

**Emit minimal non-straight groups.** Outputs the exact combination lines matching `noStraightCost`.

```nim
  let matchedCount = if pairCount < tripleCount: pairCount else: tripleCount
  for matchIdx in 0..(matchedCount - 1):
    appendFullHouse(tripleRanks[matchIdx], pairRanks[matchIdx], suitsByRank, suitTop)
  var nextTripleIdx = matchedCount
  let freeTripleCount = tripleCount - nextTripleIdx
  let splitQuadLimit = freeTripleCount div 2
  let splitQuadCount = if quadCount < splitQuadLimit: quadCount else: splitQuadLimit
  for quadIdx in 0..(splitQuadCount - 1):
    let quadRank = quadRanks[quadIdx]
    appendFullHouse(tripleRanks[nextTripleIdx], quadRank, suitsByRank, suitTop)
    appendFullHouse(tripleRanks[nextTripleIdx + 1], quadRank, suitsByRank, suitTop)
    nextTripleIdx = nextTripleIdx + 2
```

Each rank pops its suits from `suitsByRank` using `suitTop`, so every card prints once in its original format.
Emitting the split-quad full houses before remaining quads prevents double-using any rank.

**Search zero, one, or two straights.** Finds the best straight choice and reconstructs the partition.

```nim
  var workCounts = rankCounts
  var bestCost = noStraightCost(workCounts)
  var bestStraightCount = 0
  var bestLeftOne = 0
  var bestRightOne = 0
  var bestLeftTwo = 0
  var bestRightTwo = 0
  for firstIdx in 0..(straightTotal - 1):
    let leftOne = straightLeft[firstIdx]
    let rightOne = straightRight[firstIdx]
    if canTakeStraight(workCounts, leftOne, rightOne):
      for rankIdx in leftOne..rightOne:
        workCounts[rankIdx] = workCounts[rankIdx] - 1
      let costOne = 1 + noStraightCost(workCounts)
      if costOne < bestCost:
        bestCost = costOne
        bestStraightCount = 1
        bestLeftOne = leftOne
        bestRightOne = rightOne
      if bestCost > 2:
        for secondIdx in firstIdx..(straightTotal - 1):
          let leftTwo = straightLeft[secondIdx]
          let rightTwo = straightRight[secondIdx]
          if canTakeStraight(workCounts, leftTwo, rightTwo):
            for rankIdx in leftTwo..rightTwo:
              workCounts[rankIdx] = workCounts[rankIdx] - 1
            let costTwo = 2 + noStraightCost(workCounts)
            if costTwo < bestCost:
              bestCost = costTwo
              bestStraightCount = 2
              bestLeftOne = leftOne
              bestRightOne = rightOne
              bestLeftTwo = leftTwo
              bestRightTwo = rightTwo
            for rankIdx in leftTwo..rightTwo:
              workCounts[rankIdx] = workCounts[rankIdx] + 1
      for rankIdx in leftOne..rightOne:
        workCounts[rankIdx] = workCounts[rankIdx] + 1
```

Starting `secondIdx` at `firstIdx` skips symmetric pairs while still allowing the same straight twice.
The guard `bestCost > 2` stops checking two-straight pairs once a cost of 1 or 2 is already found.

**Buffered input and output.** Reads all lines into one buffer and flushes output in 256 KiB blocks.

```nim
proc readAllInput() =
  inputData = ""
  lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'
```

```nim
proc flushIfFull() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Scanning `inputData` by index handles extra spaces, tabs, blank lines, CRLF endings, and missing trailing newlines.
Appending to `outputBuffer` and flushing at `flushBlockBytes` keeps output writes bounded and fast.

## Complexity

One pass reads the input, and each hand runs a fixed bounded search.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Straight search | at most 1081 checks of 13 slots per hand | two 45-int arrays and 13-slot arrays |
| Output | one write per 256 KiB block | 256 KiB block buffer |

Because hand size is fixed at 13, total work scales linearly with `T`.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(T)` with a small constant (at most `1081 * 13` steps per hand) |
| Space | `O(T)` for buffered input, `O(1)` working memory per hand |

A general recursive partition search visits thousands of overlapping states per hand, while two-straight enumeration stays constant and direct.
