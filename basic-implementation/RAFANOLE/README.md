# RAFANOLE — Nadal vs Djokovic (SPOJ)

https://www.spoj.com/problems/RAFANOLE/

## Problem

Each test case gives the volley winners of one tennis set between Nadal (`N`) and Djokovic (`D`). Simulate the tennis scoring rules for games, deuces, sets, and tiebreakers, then print the winner and loser lines.

The first line holds the number of test cases `T`. The next `T` lines each list volley winners `N` or `D`.

For each test case, print two lines. Line 1 prints the winner, the winner's game count, and `(winnerTiebreak-loserTiebreak)` when a tiebreaker runs. Line 2 prints the loser and the loser's game count.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | Unbounded in statement |
| Volley symbols | `N` (Nadal), `D` (Djokovic) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
2
N N N N N N N N N N N N N N N N N N N N D D D D D D D D N N N N
D D D D N N N N D D D D N N N N D D D D N N N N D D D D N N N N D D D D N N N N D D D D N N N N D D D D D D N N N N N D
```

```text
N 6
D 2
D 7 (7-5)
N 6
```

## Idea

Think of the program as an umpire's flip scoreboard that advances one notch per volley. A single streaming pass (one left-to-right scan with fixed scalar counters) processes each `'N'` or `'D'` character in `O(1)` time and stops the set the instant a winner is decided.

Clamping deuce back to `3-3` keeps game points bounded at `5` even across massive rallies. A naive tokenizer that splits every line into a string array allocates millions of tiny objects and wastes memory and time.

One linear scan handles arbitrary set lengths in constant working memory.

## Why It Works

1. Standard tennis game labels `0, 15, 30, 40` map directly to integers `0, 1, 2, 3`. A player wins the game upon reaching at least `4` points with a lead of at least `2`.
2. When both players reach `4` points, resetting both counters to `3` matches returning to deuce (`40-40`). The lead difference stays exact while preventing integer growth.
3. A player wins the set upon reaching at least `6` games with a lead of at least `2`. That covers `6-0` through `6-4` and `7-5`.
4. Reaching `6-6` switches `inTiebreak` to `true`. Tiebreak points are not clamped because the final score prints verbatim.
5. In tiebreak mode, a player wins the set upon reaching at least `7` points with a lead of at least `2`. The winning game total becomes `7` while the loser stays at `6`.
6. After `setDone` turns `true`, the scanner skips remaining characters through the newline, ignoring any trailing volleys or whitespace on that line.

This table lists the scoring thresholds used inside the state machine.

| Constant | Value | Meaning |
| :--- | :--- | :--- |
| `gameWinPoints` | `4` | Minimum points to win a normal game |
| `deucePoints` | `3` | Reset level for both players at deuce |
| `setWinGames` | `6` | Minimum games to win a normal set |
| `tiebreakWinPoints` | `7` | Minimum points to win a tiebreaker |
| `tiebreakSetGames` | `7` | Winner's printed game count after a tiebreaker |
| `minLead` | `2` | Required margin in games and tiebreakers |

These six constants encode every victory condition in one unified helper.

This table traces the two sample sets across each phase of play.

| Case | Game Progression | Tiebreak | Output |
| :--- | :--- | :--- | :--- |
| 1 | `5-0` (20 `N`), `5-2` (8 `D`), `6-2` (4 `N`) | None | `N 6` / `D 2` |
| 2 | Twelve alternating holds to `6-6` (48 volleys) | `0-6` (6 `D`), `5-6` (5 `N`), `5-7` (1 `D`) | `D 7 (7-5)` / `N 6` |

Both sample results match the exact required byte layout.

## Code

The bulk reader loads all input bytes into one buffer in `64 KiB` chunks using `readBuffer` and `copyMem`. This avoids per-line syscall overhead on large inputs.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

The hand scanner reads `T` directly from `inputData` by advancing `scanPos`. It skips non-digits and builds the integer without allocating tokens.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

The scoring helper advances one point for either player and returns `true` when that point wins the set. It handles both normal games (clamping deuce back to `3-3`) and tiebreakers in `O(1)` time.

```nim
proc scorePoint(leaderPoints, trailerPoints, leaderGames, trailerGames,
                leaderTiebreak, trailerTiebreak: var int,
                inTiebreak, setDone: var bool): bool {.inline.} =
  if inTiebreak:
    inc leaderTiebreak
    if leaderTiebreak >= tiebreakWinPoints and
       leaderTiebreak - trailerTiebreak >= minLead:
      leaderGames = tiebreakSetGames
      setDone = true
      return true
    return false
  inc leaderPoints
  if leaderPoints >= gameWinPoints and
     leaderPoints - trailerPoints >= minLead:
    inc leaderGames
    leaderPoints = 0
    trailerPoints = 0
    if leaderGames >= setWinGames and
       leaderGames - trailerGames >= minLead:
      setDone = true
      return true
    if leaderGames == setWinGames and trailerGames == setWinGames:
      inTiebreak = true
  elif leaderPoints >= gameWinPoints and trailerPoints >= gameWinPoints:
    leaderPoints = deucePoints
    trailerPoints = deucePoints
  return false
```

The set driver scans `'N'` and `'D'` bytes until `setDone`, skips to the end of that line, and appends both output lines into `outputBuffer`. It flushes when the buffer reaches `256 KiB` (`1 shl 18` bytes).

```nim
  while scanPos < inputLength and not setDone:
    let volleyChar = inputData[scanPos]
    inc scanPos
    if volleyChar == 'N':
      if scorePoint(nadalPoints, djokovicPoints, nadalGames, djokovicGames,
                    nadalTiebreak, djokovicTiebreak, inTiebreak, setDone):
        winnerIsNadal = true
    elif volleyChar == 'D':
      if scorePoint(djokovicPoints, nadalPoints, djokovicGames, nadalGames,
                    djokovicTiebreak, nadalTiebreak, inTiebreak, setDone):
        winnerIsNadal = false
  while scanPos < inputLength and inputData[scanPos] != '\n':
    inc scanPos
  if scanPos < inputLength:
    inc scanPos
```

## Complexity

Let `B` be the total input byte count and `T` be the number of test cases. Every input byte is visited once and every output line is appended once.

This table reports time and space for each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Parsing `T` and scanning volleys | `O(B)` | `O(1)` |
| Buffered output formatting | `O(T)` | `O(2^18)` |
| Total | `O(B + T)` | `O(B + 2^18)` |

A naive parser that calls string splitting per line allocates `O(B)` extra token objects alongside the input text.

Single-pass scalar scoring keeps runtime proportional to input size with minimal allocation overhead.
