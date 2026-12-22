# TENNIS — Entertainment (SPOJ)

Problem URL: https://www.spoj.com/problems/TENNIS/

## Problem

Maryanna and Lucyanna play a best-of-five tennis match with no tiebreaks. You receive Maryanna's point win percentages when serving (`M`) and receiving (`Y`). Compute her percentage chance of winning the match if she serves first.

Each game ends when one player reaches at least four points and leads by two. Each set ends when one player reaches at least six games and leads by two. Service alternates every game, and the first server alternates every set.

The table below lists the input format, output format, and judge limits.

| Field | Value |
| :--- | :--- |
| Input | Integer `T` (`T <= 10000`), then `T` lines of integers `M Y` (`0 < M, Y < 100`) |
| Output | `Case #i: X.XXXX%` for each test case, rounded to four decimal places |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

Every answer is a probability from 0 to 100 with exactly four digits after the decimal point.

Sample input:

```text
2
50 50
51 51
```

Sample output:

```text
Case #1: 50.0000%
Case #2: 63.5654%
```

## Idea

Think of a tennis match as three stacked coin flips: points build games, games build sets, and sets build the match. Compute the exact win probability of one level before moving up to the next.

Because a set has no tiebreak, server order inside a set does not change who wins. We treat ten games as five serve games plus five receive games, then solve the `5-5` deuce loop in closed form.

Each query takes constant work using precomputed game probabilities for point rates `1..99`. A naive simulation would repeat millions of random rallies and lose precision on every case.

This layered formula turns an infinite game and set tree into exact, constant-time arithmetic.

## Why It Works

1. **Game probability:** Winning a game before deuce means reaching `4-0`, `4-1`, or `4-2`. Reaching `3-3` (deuce) happens with probability `20 * p^3 * (1 - p)^3`.
2. **Game deuce loop:** From `3-3`, Maryanna wins two straight points with probability `p^2`, or Lucyanna does with `(1 - p)^2`. Splitting points returns to deuce, so the win probability from deuce is `p^2 / (p^2 + (1 - p)^2)`.
3. **Set independence:** Consider the first ten games of a set: five served by Maryanna and five by Lucyanna. Reaching six wins before `5-5` means winning at least six of those ten games.
4. **Set deuce loop:** Reaching `5-5` means Maryanna won exactly five of the first ten games. Every next pair of games contains one serve by each player, regardless of who served first.
5. **Identical sets:** Because set win probability ignores who serves first, all five sets share one probability `s`. The match is a best-of-five series with independent sets.
6. **Cancellation guard:** Computing `gameWinProbability(1 - p)` directly avoids rounding loss when `p` sits close to `1`.

The table below gives the closed-form expression for each layer.

| Layer | Formula | Meaning |
| :--- | :--- | :--- |
| Game before deuce | `p^4 * (1 + 4*(1-p) + 10*(1-p)^2)` | Win `4-0`, `4-1`, or `4-2` |
| Game at deuce | `20 * p^3 * (1-p)^3 * p^2 / (p^2 + (1-p)^2)` | Reach `3-3`, then pull ahead by two |
| Set before `5-5` | `sum_{i+j >= 6} Bin(5, gM)(i) * Bin(5, gL)(j)` | At least six wins in five serve and five receive games |
| Set at `5-5` | `sum_{i+j == 5} Bin(5, gM)(i) * Bin(5, gL)(j) * (gM*gL) / (gM*gL + (1-gM)*(1-gL))` | Tie after ten games, then win a two-game pair |
| Match | `s^3 * (10 - 15*s + 6*s^2) * 100` | Win three sets before losing three |

All denominators stay strictly positive because `0 < M, Y < 100` keeps every probability inside `(0, 1)`.

For the sample case `51 51`, both `servePointPercent` and `receivePointPercent` equal `51` (`p = 0.51`, `1 - p = 0.49`):

- Game before deuce: `0.362682`.
- Reach deuce (`3-3`): `0.312125`, with deuce win probability `0.519992`.
- Game win probability `g`: `0.524985`.
- Binomial probabilities for five games at `g`: `[0.024184, 0.133643, 0.295404, 0.326479, 0.180412, 0.039878]`.
- Set win before `5-5`: `0.439764`.
- Reach `5-5`: `0.243037`, with pair win probability `0.549846`.
- Set win probability `s`: `0.573397`.
- Match win percentage: `0.635654 * 100 = 63.5654%`.

Rounding adds `0.5` after scaling by `10000` and prints four zero-padded decimal digits. Across all `9801` legal pairs `(M, Y)`, no exact value sits closer than `0.00049` scaled units to a half-tie.

## Code

Each block below comes verbatim from `solution.nim`.

Computes the exact win probability for one game from a single point probability:

```nim
proc gameWinProbability(pointProb: float64): float64 =
  let lossProb = 1.0 - pointProb
  let winSquare = pointProb * pointProb
  let lossSquare = lossProb * lossProb
  let winCube = winSquare * pointProb
  let winFourth = winSquare * winSquare
  let lossCube = lossSquare * lossProb
  let beforeDeuce = winFourth * (1.0 + 4.0 * lossProb + 10.0 * lossSquare)
  let reachDeuce = 20.0 * winCube * lossCube
  let deuceWinProb = winSquare / (winSquare + lossSquare)
  return beforeDeuce + reachDeuce * deuceWinProb
```

- Loop bound: none; runs a fixed number of multiplications.
- Trap avoided: avoids division by zero because `winSquare + lossSquare >= 0.5`.
- Cost: `O(1)`.

Computes the set win probability by combining five serve games and five receive games:

```nim
proc setWinProbability(
    serveGameProb: float64,
    serveGameLoss: float64,
    receiveGameProb: float64,
    receiveGameLoss: float64
): float64 =
  var servePowers: array[6, float64]
  var serveLossPowers: array[6, float64]
  var receivePowers: array[6, float64]
  var receiveLossPowers: array[6, float64]
  servePowers[0] = 1.0
  serveLossPowers[0] = 1.0
  receivePowers[0] = 1.0
  receiveLossPowers[0] = 1.0
  for winCount in 1 .. pairCount:
    servePowers[winCount] = servePowers[winCount - 1] * serveGameProb
    serveLossPowers[winCount] = serveLossPowers[winCount - 1] * serveGameLoss
    receivePowers[winCount] = receivePowers[winCount - 1] * receiveGameProb
    receiveLossPowers[winCount] = receiveLossPowers[winCount - 1] * receiveGameLoss
  var winBeforeDeuce = 0.0
  var reachDeuce = 0.0
  for serveWins in 0 .. pairCount:
    let serveTerm =
      binomialFive[serveWins] *
      servePowers[serveWins] *
      serveLossPowers[pairCount - serveWins]
    for receiveWins in 0 .. pairCount:
      let receiveTerm =
        binomialFive[receiveWins] *
        receivePowers[receiveWins] *
        receiveLossPowers[pairCount - receiveWins]
      let totalWins = serveWins + receiveWins
      if totalWins >= setGamesToWin:
        winBeforeDeuce += serveTerm * receiveTerm
      elif totalWins == setGamesToWin - 1:
        reachDeuce += serveTerm * receiveTerm
  let winBoth = serveGameProb * receiveGameProb
  let loseBoth = serveGameLoss * receiveGameLoss
  let deuceSetProb = winBoth / (winBoth + loseBoth)
  return winBeforeDeuce + reachDeuce * deuceSetProb
```

- Loop bound: `serveWins` and `receiveWins` each run from `0` to `5` (`36` pairs total).
- Trap avoided: uses passed-in `serveGameLoss` and `receiveGameLoss` instead of `1.0 - prob` to prevent cancellation near `1`.
- Cost: `O(1)`.

Converts one set win probability into the best-of-five match percentage:

```nim
proc matchWinProbability(setProb: float64): float64 =
  let setCube = setProb * setProb * setProb
  return setCube * (10.0 - 15.0 * setProb + 6.0 * setProb * setProb) * 100.0
```

- Loop bound: none; closed-form polynomial for winning three of five sets.
- Trap avoided: avoids repeating a DP loop for every test case.
- Cost: `O(1)`.

Formats a percentage to four decimal places inside the shared output buffer:

```nim
proc appendFormattedPercent(outputBuffer: var string, percentValue: float64) =
  let scaledValue = int(percentValue * scaleFactor + halfRound)
  let wholePart = scaledValue div scaleInt
  let fracPart = scaledValue mod scaleInt
  outputBuffer.add($wholePart)
  outputBuffer.add('.')
  let thousandDigit = fracPart div 1000
  let hundredDigit = (fracPart div 100) mod 10
  let tenDigit = (fracPart div 10) mod 10
  let oneDigit = fracPart mod 10
  outputBuffer.add(char(thousandDigit + firstDigitValue))
  outputBuffer.add(char(hundredDigit + firstDigitValue))
  outputBuffer.add(char(tenDigit + firstDigitValue))
  outputBuffer.add(char(oneDigit + firstDigitValue))
  outputBuffer.add('%')
  outputBuffer.add('\n')
```

- Loop bound: none; extracts four fixed decimal digits.
- Trap avoided: zero-pads leading zeros in the fractional part (such as `0000` or `0001`).
- Cost: `O(1)`.

Precomputes game probabilities for `1..99`, reads stdin once, scans integers, and flushes output in blocks:

```nim
proc solve() =
  var gameWinTable: array[maxPointPercent + 1, float64]
  var gameLossTable: array[maxPointPercent + 1, float64]
  for pointPercent in 1 .. maxPointPercent:
    let pointProb = float64(pointPercent) / 100.0
    let lossProb = float64(100 - pointPercent) / 100.0
    gameWinTable[pointPercent] = gameWinProbability(pointProb)
    gameLossTable[pointPercent] = gameWinProbability(lossProb)
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  var outputBuffer = ""
  for caseIndex in 1 .. caseCount:
    let servePercent = nextInt(inputData, scanPos)
    let receivePercent = nextInt(inputData, scanPos)
    let setProb = setWinProbability(
      gameWinTable[servePercent],
      gameLossTable[servePercent],
      gameWinTable[receivePercent],
      gameLossTable[receivePercent]
    )
    let matchPercent = matchWinProbability(setProb)
    outputBuffer.add("Case #")
    outputBuffer.add($caseIndex)
    outputBuffer.add(": ")
    appendFormattedPercent(outputBuffer, matchPercent)
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)
```

- Loop bound: `pointPercent` runs `99` times; `caseIndex` runs `caseCount` times.
- Trap avoided: final `flushOutput(outputBuffer, true)` prevents losing the last partial buffer block.
- Cost: `O(T)` total after `O(1)` table setup.

## Complexity

The table below lists the time and space cost of each phase and the full program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Game probability table (`1..99`) | `O(1)` | `O(1)` |
| Bulk input read and scan | `O(T)` | `O(T)` |
| Per-query set and match math | `O(1)` per query | `O(1)` |
| Block-buffered output write | `O(T)` | `O(1)` buffer capped at `256 KiB` |
| Total | `O(T)` | `O(T)` for input buffer |

Here `T` is the number of test cases. A naive Markov simulation per query would spend orders of magnitude more time and still risk rounding errors.

Exact closed-form math keeps every query constant-time and accurate far past four decimal places.
