# MAHJONG — Fudan Extracurricular Lives (SPOJ)

https://www.spoj.com/problems/MAHJONG/

## Problem

Given a player's hidden tiles and declared tiles in Sichuan Mahjong, list every remaining tile that completes a winning hand and its highest score. A tile qualifies only when fewer than four copies are already held and at most two suits appear in the completed hand.

Input starts with an integer `T` (the number of hands). Each following line contains two tokens: the hidden tiles and the declared tiles, or `NONE` when no tiles are declared. Each tile uses one digit (`1` to `9`) and one suit letter (`D` for Dots, `B` for Bamboo, `M` for Myriads).

Output prints `Case #i:` on one line for each case `i` starting at `1`. Print `NONE` if no tile completes a win. Otherwise print each winning tile and its maximum score as `XY: S`, sorted by suit (`D`, `B`, `M`) and then rank (`1` to `9`).

The table below lists the problem limits.

| Item | Limit |
|---|---|
| Test cases `T` | `<= 100` |
| Tile kinds | `27` (`3` suits x `9` ranks, `4` copies each) |
| Declared melds | `0` to `4` chunks of `3` or `4` identical tiles |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every hand stays tiny, so exact per-suit checks finish well inside the judge limit.

Sample input:

```text
7 
8D8D8D5D2D2D2D 6D6D6D7D7D7D 
8D8D8D5D2D2D2D6D6D6D7D7D7D NONE 
1D1D1D1D 3D3D3D4D4D4D5D5D5D 
2D2D2D5D5D5D2M2M2M5M5M8M8M NONE 
1D1D1D1D2D2D2D2D3D3D3D3D9M NONE 
1D1D1D1D9D9D9D9D1M1M1M1M9M NONE
2D2D3D3D4D5D5D6D6D7D7D8D8D NONE
```

Sample output:

```text
Case #1:
5D: 4
Case #2:
4D: 3
5D: 4
6D: 4
7D: 4
8D: 4
Case #3:
NONE
Case #4:
5M: 4
8M: 4
Case #5:
9M: 6
Case #6:
9M: 8
Case #7:
1D: 3
4D: 5
```

## Idea

Sort the tiles into a fixed 3-by-9 tally sheet, like counting cards into bins before checking patterns. For each candidate tile among the 27 kinds, add one copy temporarily and evaluate each suit independently with a 4-bit pattern mask. This avoids recursive hand search because suits never share sequences and each suit needs at most one greedy or closed-form pass.

## Why It Works

1. Adding a candidate tile is valid only when `hiddenCounts[s][r] + declaredCounts[s][r] < 4` and at most two suits appear in total.
2. Declared tiles form fixed chunks (triples or quads) and never mix with hidden tiles or form sequences.
3. Three bonuses depend only on tile counts and not on how hidden tiles split: basic win (`+1`), Dragon (`+1` per kind with count `4`), and Purely (`+2` for one suit).
4. Seven Couples applies only when zero chunks are declared and every hidden count is even; it grants `+2`, plus `+2` for Sky-ground Related when every tile is `1` or `9`.
5. For a Regular Target (four sentences and one pair), exactly one suit has hidden total `mod 3 == 2` (it holds the pair) and all other suits have `mod 3 == 0`.
6. Each suit returns a 4-bit mask of compatible styles: any valid split, Chunkious (chunks only), Sky-ground Related (every component hits `1` or `9`), and both together.
7. Combining suit masks with bitwise `AND` prevents mixing bonuses from incompatible splits of the same hand.
8. Royal Chunkious adds `+2` on top of Chunkious whenever every tile rank is in `{2, 5, 8}` and the hand uses only chunks.
9. In `canFormRegularMelds`, peeling `count mod 3` sequences at the smallest remaining rank is exact because three identical sequences equal three chunks.
10. In `canFormSkyGroundMelds`, ranks `4`, `5`, and `6` must be zero, `2` and `3` must match `1-2-3` sequences, and `7` and `8` must match `7-8-9` sequences.

The table below lists every scoring term and its requirement.

| Term | Bonus | Condition |
|---|---|---|
| Basic Win | `+1` | Any valid target architecture |
| Dragon | `+1` each | Tile kind has `4` copies across hidden and declared |
| Purely | `+2` | All tiles belong to one suit |
| Seven Couples | `+2` | No declared chunks and all hidden counts are even |
| Chunkious | `+1` | Regular Target with no sequences |
| Sky-ground Related | `+2` | Every component contains a `1` or `9` |
| Royal Chunkious | `+2` | Chunkious hand containing only ranks `2`, `5`, and `8` |

Tracking incompatible splits separately stops double-counting bonuses from two different architectures.

Worked example generated from the oracle:

- Hand `1D1D1D2D2D2D3D3D3D1B1B9B9B` with declared `NONE` waits on `1B` and `9B`.
- Adding `1B` yields two valid Regular Targets: chunks `(1D×3)(2D×3)(3D×3)(1B×3)` plus pair `(9B×2)` for Chunkious (`1 + 1 = 2`), or sequences `(123D)×3` plus chunk `(1B×3)` and pair `(9B×2)` for Sky-ground Related (`1 + 2 = 3`).
- Bitwise mask `AND` keeps those two styles separate, so the output picks `1B: 3` and `9B: 3` instead of adding both bonuses to get `4`.
- Hand `2D2D3D3D4D5D5D6D6D7D7D8D8D` with declared `NONE` outputs `1D: 3` (Regular + Purely) and `4D: 5` (Seven Couples + Purely).

## Code

Bulk input and token scanner — reads stdin once into a buffer and scans tokens by index with zero allocations.

```nim
proc readAllInput(): string =
  result = newStringOfCap(4096)
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    result.add lineBuffer
    result.add '\n'

proc skipSpaces(inputData: string, scanPos: var int) =
  while scanPos < inputData.len and ord(inputData[scanPos]) <= 32:
    scanPos += 1

proc nextInt(inputData: string, scanPos: var int): int =
  skipSpaces(inputData, scanPos)
  var parsedValue = 0
  while scanPos < inputData.len:
    let digitValue = ord(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    scanPos += 1
  return parsedValue

proc nextToken(inputData: string, scanPos: var int, tokenStart: var int, tokenEnd: var int) =
  skipSpaces(inputData, scanPos)
  tokenStart = scanPos
  while scanPos < inputData.len and ord(inputData[scanPos]) > 32:
    scanPos += 1
  tokenEnd = scanPos
```

Skipping bytes `<= 32` handles blank lines, tabs, spare spaces, and CRLF endings without changing token parsing. Its cost is linear in the input byte count.

Per-suit meld checkers — test regular, Chunkious, Sky-ground, and combined decompositions over nine ranks.

```nim
proc canFormRegularMelds(rankCounts: array[totalRanks, int]): bool =
  var workingCounts = rankCounts
  for rankIndex in 0 ..< totalRanks:
    let remainder = workingCounts[rankIndex] mod 3
    if remainder > 0:
      if rankIndex > totalRanks - 3:
        return false
      if workingCounts[rankIndex + 1] < remainder or workingCounts[rankIndex + 2] < remainder:
        return false
      workingCounts[rankIndex + 1] -= remainder
      workingCounts[rankIndex + 2] -= remainder
  return true

proc canFormChunkiousMelds(rankCounts: array[totalRanks, int]): bool =
  for rankIndex in 0 ..< totalRanks:
    if (rankCounts[rankIndex] mod 3) != 0:
      return false
  return true

proc canFormSkyGroundMelds(rankCounts: array[totalRanks, int]): bool =
  if rankCounts[3] != 0 or rankCounts[4] != 0 or rankCounts[5] != 0:
    return false
  if rankCounts[1] != rankCounts[2] or rankCounts[6] != rankCounts[7]:
    return false
  let lowSeqCount = rankCounts[1]
  let highSeqCount = rankCounts[6]
  if rankCounts[0] < lowSeqCount or ((rankCounts[0] - lowSeqCount) mod 3) != 0:
    return false
  if rankCounts[8] < highSeqCount or ((rankCounts[8] - highSeqCount) mod 3) != 0:
    return false
  return true

proc canFormBothMelds(rankCounts: array[totalRanks, int]): bool =
  if (rankCounts[0] mod 3) != 0 or (rankCounts[8] mod 3) != 0:
    return false
  for rankIndex in 1 ..< totalRanks - 1:
    if rankCounts[rankIndex] != 0:
      return false
  return true
```

Each checker runs over a fixed 9-element array copy without recursion or mutation of caller state. The guard `rankIndex > totalRanks - 3` blocks wrap-around sequences such as `8-9-1`. Cost is `O(9)` per call.

Suit mask evaluator — produces the 4-bit set of valid styles for one suit with or without a pair.

```nim
proc evaluateSuitMask(rankCounts: array[totalRanks, int], needsPair: bool): int =
  var flagMask = 0
  if not needsPair:
    if canFormRegularMelds(rankCounts):
      flagMask = flagMask or maskAny
    if canFormChunkiousMelds(rankCounts):
      flagMask = flagMask or maskChunkious
    if canFormSkyGroundMelds(rankCounts):
      flagMask = flagMask or maskSkyGround
    if canFormBothMelds(rankCounts):
      flagMask = flagMask or maskBoth
    return flagMask
  var reducedCounts = rankCounts
  for pairRank in 0 ..< totalRanks:
    if rankCounts[pairRank] >= 2:
      reducedCounts[pairRank] = rankCounts[pairRank] - 2
      if (flagMask and maskAny) == 0 and canFormRegularMelds(reducedCounts):
        flagMask = flagMask or maskAny
      if (flagMask and maskChunkious) == 0 and canFormChunkiousMelds(reducedCounts):
        flagMask = flagMask or maskChunkious
      if isTerminalRank(pairRank):
        if (flagMask and maskSkyGround) == 0 and canFormSkyGroundMelds(reducedCounts):
          flagMask = flagMask or maskSkyGround
        if (flagMask and maskBoth) == 0 and canFormBothMelds(reducedCounts):
          flagMask = flagMask or maskBoth
      reducedCounts[pairRank] = rankCounts[pairRank]
  return flagMask
```

Checking `isTerminalRank(pairRank)` before setting `maskSkyGround` or `maskBoth` guarantees the pair touches `1` or `9`. The loop tests at most `9` pair choices, so cost is `O(81)` constant work.

Hand scorer — validates the two-suit cap, computes base bonuses, checks Seven Couples, and intersects suit masks.

```nim
  if suitCount > maxAllowedSuits:
    return 0

  var baseScore = 1 + dragonCount
  if suitCount == 1:
    baseScore += 2

  var bestScore = 0
  if declaredChunkCount == 0 and allHiddenEven:
    var sevenPairsScore = baseScore + 2
    if allTilesTerminal:
      sevenPairsScore += 2
    if sevenPairsScore > bestScore:
      bestScore = sevenPairsScore

  var pairSuit = -1
  var validModCounts = true
  for suitIndex in 0 ..< totalSuits:
    let remainder = suitHiddenTotal[suitIndex] mod 3
    if remainder == 1:
      validModCounts = false
      break
    if remainder == 2:
      if pairSuit != -1:
        validModCounts = false
        break
      pairSuit = suitIndex

  if validModCounts and pairSuit != -1:
    var combinedMask = maskAny or maskChunkious
    if declaredAllTerminal:
      combinedMask = combinedMask or maskSkyGround or maskBoth
    for suitIndex in 0 ..< totalSuits:
      if suitHiddenTotal[suitIndex] > 0:
        combinedMask = combinedMask and evaluateSuitMask(hiddenCounts[suitIndex], suitIndex == pairSuit)
        if combinedMask == 0:
          break
```

Intersecting `combinedMask` across suits ensures every component in the chosen architecture satisfies the same style rule. It avoids the common bug of combining Chunkious from one split with Sky-ground from another.

Buffered output — appends formatted lines into one growable buffer and flushes in 256 KiB blocks.

```nim
proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc maybeFlush(outputBuffer: var string) =
  if outputBuffer.len >= flushBlockBytes:
    flushBuffer(outputBuffer)
```

`setLen 0` reuses the same buffer storage across flushes and prevents per-line system calls.

## Complexity

Let `T` be the number of hands, `K = 27` be the tile kinds, and `R = 9` be the ranks per suit.

The table below lists time and space cost per phase.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(input bytes)` | `O(input bytes)` |
| Parse one hand | `O(tiles)` | `O(K)` |
| Test candidate waits | `O(K * R^2)` | `O(K)` |
| Buffered output write | `O(output bytes)` | `O(1)` capped block |
| Total | `O(T * K * R^2 + input + output)` | `O(input + block)` |

Each hand does constant work (`<= 27` waits over 9-rank loops). Recursive whole-hand search branches over sequences and chunks across 14 tiles. Total work stays linear in `T` with tiny constant memory.
