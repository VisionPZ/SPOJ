# JOCTENIS — Joy of CompuTenis (SPOJ)

https://www.spoj.com/problems/JOCTENIS/

## Problem

You organize a single-elimination tournament for $2^K$ players using a fixed bracket chosen before play starts. Given every pair's game win probability, find the maximum expected total number of games played in the tournament.

Each match goes to the first player who wins $S$ sets. Each set goes to the first player who wins at least $J$ games and leads by at least $D$ games.

The input repeats test cases until a line containing `-1 -1 -1 -1`. Each test case gives `K S J D`. It then lists an $N \times N$ table of integer percentages `pij` ($N = 2^K$, `pii = 0`, `pij + pji = 100`).

Print one line per test case with the maximum expected games rounded to two decimal digits. Ties round up, and trailing zeros always print.

This table lists the stated limits for each test case.

| Field | Range |
| --- | --- |
| Rounds `K` | $1 \le K \le 3$ ($N \in \{2, 4, 8\}$) |
| Sets to win `S` | $1 \le S \le 10$ |
| Minimum games `J` | $1 \le J \le 100$ |
| Required lead `D` | $1 \le D \le J$ |
| Win percentage `pij` | $0 \le p_{ij} \le 100$, integer |
| Time limit | 4.602 s |
| Source limit | 50000 bytes |

Because $N$ is at most 8, the bracket space stays small while set lengths can be unbounded.

Sample input and output:

```text
1 1 2 2
0 50
50 0
3 3 6 2
0 88 2 76 71 24 50 4
12 0 54 37 84 95 88 98
98 46 0 66 36 13 33 33
24 63 34 0 29 21 96 63
29 16 64 71 0 0 47 13
76 5 87 79 100 0 56 89
50 12 67 4 53 44 0 23
96 2 67 37 87 11 77 0
-1 -1 -1 -1
```

```text
4.00
224.08
```

## Idea

Think of each set as a short opening race followed by a tug-of-war (a one-dimensional random walk) where only the score gap matters.

We solve each pair's match statistics once using closed-form random-walk formulas and binomial sums, then test all distinct brackets. Each pair takes $O(J + D + S)$ time, and at most 315 distinct brackets exist for 8 players.

A naive score simulation or full game-by-game dynamic table loses time and precision on long deuce chains.

Splitting each set into a bounded prefix and an exact random walk turns an infinite game process into fast arithmetic.

## Why It Works

1. **Symmetry folding.** Swapping two players turns win chance `p` into `1 - p` and leaves expected games unchanged. Every set computation runs with `probInt <= 50`, which keeps ratios at most 1 and prevents overflow.
2. **Exact deuce random walk.** Once both players have at least `deuceStart = J - D` games, reaching a lead of `D` guarantees at least `J` games. From then on, win chance and remaining games depend only on the signed lead `lead` in `[-D, D]`.
3. **Closed-form prefix boundary.** A set leaves the region `{a < J, b < J, min(a, b) < deuceStart}` along four disjoint edges: quick wins for either player, or first entry at `b = deuceStart` or `a = deuceStart`. Each edge sums in linear time via multiplicative binomial ratios.
4. **Wald's identity for matches.** Whether a match stops before set `i` depends only on earlier sets, which are independent of set `i`. Expected match games therefore equal expected sets times expected games per set.
5. **All distinct brackets.** A subtree bracket changes both its internal expected games and its winner distribution, so local maxima can hurt parent rounds. Enumerating all 1, 3, or 315 unlabeled bracket shapes finds the true global maximum.
6. **Half-up rounding.** Scaling by `100.0`, adding `0.5 + 1e-7`, and truncating rounds exact `.xx5` ties up without banker's rounding.

This table lists every formula in the reduction. Here $p = p_{ij}/100$, $q = 1 - p$, and $t = p/q$ for $p < 0.5$.

| Quantity | Formula |
| --- | --- |
| Deuce start | $m = J - D$ |
| Walk win prob ($p = 0.5$) | $W_k = (k + D) / (2D)$ |
| Walk exp games ($p = 0.5$) | $E_k = D^2 - k^2$ |
| Walk win prob ($0 < p < 0.5$) | $W_k = (t^{D-k} - t^{2D}) / (1 - t^{2D})$ |
| Walk exp games ($0 < p < 0.5$) | $E_k = (k + D - 2D W_k) / (q - p)$ |
| Match exp games | $E_{\text{match}} = E_{\text{set}} \cdot E_{\text{sets}}$ |

Every power of $t$ lies in $[0, 1]$ when $p < 0.5$, avoiding exponent overflow even for $p = 0.01$ and $D = 100$.

Worked example for one pair with `p = 50, J = 2, D = 2, S = 1`.

- Here `deuceStart = 0`, so `(0, 0)` starts inside the random walk at `lead = 0`.
- `W_0 = 2 / 4 = 0.50`, and `E_0 = 2^2 - 0^2 = 4.00`.
- With `S = 1`, `matchExp = 4.00`, matching the first sample line.

Worked example for a 4-player bracket with `S = 5, J = 10, D = 2`. Players 1 and 2 tie (`p = 50`), and players 3 and 4 tie (`p = 50`). Players 1 and 2 beat players 3 and 4 with `p = 100`.

- Between tied players, `matchExp = 128.4089` and `matchWin = 0.5000`.
- Between a strong and weak player, `matchExp = 50.0000` and `matchWin = 1.0000`.

This table compares all three distinct 4-player pairings.

| Round 1 pairing | Round 1 exp | Final exp | Total exp |
| --- | --- | --- | --- |
| `(1, 2)` vs `(3, 4)` | `256.8177` | `50.0000` | `306.8177` |
| `(1, 3)` vs `(2, 4)` | `100.0000` | `128.4089` | `228.4089` |
| `(1, 4)` vs `(2, 3)` | `100.0000` | `128.4089` | `228.4089` |

Pairing equals in round 1 beats pairing strong against weak by `78.41` games because two long matches replace one.

## Code

Role: disable runtime checks and enable C speed flags.

```nim
{.push checks: off.}
{.passC: "-O3".}
```

The judge compiles without release flags, so these pragmas keep inner loops fast and bounds-free. Cost is zero at runtime.

Role: read stdin once into a single string and scan signed integers without allocations.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= totalLen:
    return -1
  var isNeg = false
  if inputData[scanPos] == '-':
    isNeg = true
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  if isNeg: -value else: value
```

The minus branch catches the `-1 -1 -1 -1` sentinel while skipping spaces, tabs, blank lines, and CRLF. It runs in $O(1)$ amortized time per byte.

Role: compute exact deuce random-walk tables and sum the four boundary edges of a set.

```nim
  if needDiff == 1:
    walkWin[0] = 0.0
    walkWin[1] = winP
    walkWin[2] = 1.0
    walkExp[0] = 0.0
    walkExp[1] = 1.0
    walkExp[2] = 0.0
  elif probInt == halfProb:
    let denom = float64(span)
    let diffSq = float64(needDiff * needDiff)
    for lead in (-needDiff)..needDiff:
      walkWin[lead + needDiff] = float64(lead + needDiff) / denom
      walkExp[lead + needDiff] = diffSq - float64(lead * lead)
  else:
    let ratio = float64(probInt) / float64(probScale - probInt)
    let probGap = float64(probScale - 2 * probInt) / float64(probScale)
    var ratioPow: array[maxWalkStates, float64]
    ratioPow[0] = 1.0
    for step in 1..span:
      ratioPow[step] = ratioPow[step - 1] * ratio
    let denom = 1.0 - ratioPow[span]
    for lead in (-needDiff)..needDiff:
      let winHere = (ratioPow[needDiff - lead] - ratioPow[span]) / denom
      walkWin[lead + needDiff] = winHere
      walkExp[lead + needDiff] = (float64(lead + needDiff) - float64(span) * winHere) / probGap
```

The `needDiff == 1` branch avoids cancellation, and `probInt == halfProb` handles division by zero when `probGap` is zero. Using integer differences keeps `probGap` accurate, and the loop takes $O(D)$ steps.

Role: walk the opening race edges using multiplicative binomial ratios in $O(J)$ time.

```nim
  let prodProb = winP * loseP
  var entryBase = prodProb
  for step in 1..<deuceStart:
    entryBase = entryBase * prodProb * float64(2 * (2 * step + 1)) / float64(step + 1)
  term = entryBase
  for winCount in deuceStart..<needGames:
    let leadIdx = winCount - deuceStart + needDiff
    totalWin = totalWin + term * walkWin[leadIdx]
    totalExp = totalExp + term * (float64(winCount + deuceStart) + walkExp[leadIdx])
    term = term * winP * float64(winCount + deuceStart) / float64(winCount + 1)
  term = entryBase
  for loseCount in deuceStart..<needGames:
    let leadIdx = deuceStart - loseCount + needDiff
    totalWin = totalWin + term * walkWin[leadIdx]
    totalExp = totalExp + term * (float64(deuceStart + loseCount) + walkExp[leadIdx])
    term = term * loseP * float64(loseCount + deuceStart) / float64(loseCount + 1)
```

Interleaving `prodProb` with the binomial factor keeps every intermediate step at most 1, avoiding overflow near $J = 100$. Both loops start at `deuceStart` so `(deuceStart, deuceStart)` counts each entry direction once.

Role: cache set statistics by `(needGames, needDiff)` and fold `probInt > 50` by symmetry.

```nim
proc getSetStats(probInt, needGames, needDiff: int): PairStats =
  if needGames != cachedGames or needDiff != cachedDiff:
    cachedGames = needGames
    cachedDiff = needDiff
    for idx in 0..halfProb:
      cacheValid[idx] = false
  if probInt <= halfProb:
    if not cacheValid[probInt]:
      cacheStats[probInt] = computeSetStatsRaw(probInt, needGames, needDiff)
      cacheValid[probInt] = true
    return cacheStats[probInt]
  let mirrorInt = probScale - probInt
  if not cacheValid[mirrorInt]:
    cacheStats[mirrorInt] = computeSetStatsRaw(mirrorInt, needGames, needDiff)
    cacheValid[mirrorInt] = true
  let mirrored = cacheStats[mirrorInt]
  return (1.0 - mirrored.winProb, mirrored.expGames)
```

Resetting the 51-entry table whenever `(needGames, needDiff)` changes prevents stale values across test cases while skipping duplicate probabilities.

Role: combine set stats into match win probability and expected games via Wald's identity.

```nim
proc computeMatchStats(setWin, setExp: float64, needSets: int): PairStats =
  let setLose = 1.0 - setWin
  var winMatch = 0.0
  var expSets = 0.0
  var term = 1.0
  for step in 1..needSets:
    term = term * setWin
  for loseSets in 0..<needSets:
    winMatch = winMatch + term
    expSets = expSets + term * float64(needSets + loseSets)
    term = term * setLose * float64(needSets + loseSets) / float64(loseSets + 1)
  term = 1.0
  for step in 1..needSets:
    term = term * setLose
  for winSets in 0..<needSets:
    expSets = expSets + term * float64(needSets + winSets)
    term = term * setWin * float64(needSets + winSets) / float64(winSets + 1)
  return (winMatch, expSets * setExp)
```

Each loop sums one player winning `needSets` sets in `needSets + k` total sets, running in $O(S)$ time.

Role: evaluate all three bracket pairings of a 4-player group and record each player's win probability.

```nim
proc buildQuadBrackets(group: array[4, int], results: var array[3, QuadBracket]) =
  for pairIdx in 0..2:
    let firstA = group[pairingOrder[pairIdx][0]]
    let firstB = group[pairingOrder[pairIdx][1]]
    let secondA = group[pairingOrder[pairIdx][2]]
    let secondB = group[pairingOrder[pairIdx][3]]
    let firstPlayers: array[2, int] = [firstA, firstB]
    let secondPlayers: array[2, int] = [secondA, secondB]
    let firstProb: array[2, float64] = [matchProb[firstA][firstB], matchProb[firstB][firstA]]
    let secondProb: array[2, float64] = [matchProb[secondA][secondB], matchProb[secondB][secondA]]
    var bracketExp = matchExp[firstA][firstB] + matchExp[secondA][secondB]
    var winVec: array[4, float64]
    for firstIdx in 0..1:
      let leftPlayer = firstPlayers[firstIdx]
      let leftChance = firstProb[firstIdx]
      for secondIdx in 0..1:
        let rightPlayer = secondPlayers[secondIdx]
        let meetChance = leftChance * secondProb[secondIdx]
        bracketExp = bracketExp + meetChance * matchExp[leftPlayer][rightPlayer]
        winVec[firstIdx] = winVec[firstIdx] + meetChance * matchProb[leftPlayer][rightPlayer]
        winVec[2 + secondIdx] = winVec[2 + secondIdx] + meetChance * matchProb[rightPlayer][leftPlayer]
    results[pairIdx].expGames = bracketExp
    results[pairIdx].winProb = winVec
```

Every pairing performs 4 multiplications over the possible finals matchups, keeping the full winner distribution for round 3.

Role: fix player 0 in the left half and enumerate all 35 partitions times 9 sub-bracket pairs.

```nim
  leftGroup[0] = 0
  for pickOne in 1..5:
    leftGroup[1] = pickOne
    for pickTwo in (pickOne + 1)..6:
      leftGroup[2] = pickTwo
      for pickThree in (pickTwo + 1)..7:
        leftGroup[3] = pickThree
        var rightLen = 0
        for candidate in 1..7:
          if candidate != pickOne and candidate != pickTwo and candidate != pickThree:
            rightGroup[rightLen] = candidate
            inc rightLen
        buildQuadBrackets(leftGroup, leftQuads)
        buildQuadBrackets(rightGroup, rightQuads)
        for leftIdx in 0..2:
          for pos in 0..3:
            leftPlayers[pos] = leftGroup[pairingOrder[leftIdx][pos]]
          for rightIdx in 0..2:
            for pos in 0..3:
              rightPlayers[pos] = rightGroup[pairingOrder[rightIdx][pos]]
            var totalExp = leftQuads[leftIdx].expGames + rightQuads[rightIdx].expGames
            for leftPos in 0..3:
              let leftPlayer = leftPlayers[leftPos]
              let leftChance = leftQuads[leftIdx].winProb[leftPos]
              for rightPos in 0..3:
                let rightPlayer = rightPlayers[rightPos]
                totalExp = totalExp + leftChance * rightQuads[rightIdx].winProb[rightPos] * matchExp[leftPlayer][rightPlayer]
            if totalExp > bestExp:
              bestExp = totalExp
```

Fixing player 0 skips mirror duplicates, evaluating exactly 315 distinct fixtures in $315 \times 16 = 5040$ multiply-adds.

Role: round half-up to two decimals and append formatted output to the reusable buffer.

```nim
proc appendFormatted(outputBuffer: var string, value: float64) =
  let scaled = int64(value * 100.0 + 0.5 + roundEpsilon)
  let wholePart = scaled div 100
  let fracPart = scaled mod 100
  outputBuffer.add $wholePart
  outputBuffer.add '.'
  if fracPart < 10:
    outputBuffer.add '0'
  outputBuffer.add $fracPart
  outputBuffer.add '\n'
```

The `roundEpsilon` offset keeps exact `.xx5` ties rounding up, and `fracPart < 10` preserves the leading fractional zero. Output flushes every 256 KiB and once at EOF.

## Complexity

This table summarizes time and space per test case.

| Phase | Time | Space |
| --- | --- | --- |
| Pair set stats (at most 28 pairs) | $O(N^2 (J + D))$ | $O(D)$ |
| Pair match stats | $O(N^2 S)$ | $O(N^2)$ |
| Bracket search ($K \le 3$) | $O(315 \cdot 16)$ | $O(1)$ |
| Input scan and buffered output | $O(N^2)$ | $O(1)$ per case |
| Total per test case | $O(N^2 (J + D + S) + 315 N^2)$ | $O(N^2 + D)$ |

A naive score-by-score table takes $O(N^2 J^2)$ per test case, while the closed-form walk and prefix sums stay linear in $J + D$.

Because $N \le 8$, $J \le 100$, and $S \le 10$, each test case runs in a few thousand floating-point operations with constant extra memory.
