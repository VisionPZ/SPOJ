# MMMAGIC3 — Mickey Mouse Magic Trick v3 (SPOJ)

https://www.spoj.com/problems/MMMAGIC3/

## Problem

You answer two query types using a deck of 8 cards labeled `1` through `8`. A hand query gives 3 distinct cards and asks for 2 of them in a chosen order. A table query gives 2 distinct cards in order and asks for the 1 hidden card.

Your program can pick any strategy, as long as both query types agree. If a hand query on `{a, b, c}` prints `u v`, then a table query on `u v` must print the remaining card.

Input starts with two integers `M` and `D` (`M + D < 200`). The next `M` lines each give 3 distinct integers from `1` to `8`. The last `D` lines each give 2 distinct integers from `1` to `8`.

Output `M` lines with 2 space-separated integers each, followed by `D` lines with 1 integer each. All values on a line are single-space separated.

This table lists the fixed problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Deck size `n` | `8` cards (`1` to `8`) |
| Hand size `k` | `3` cards |
| Total queries | `M + D < 200` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The judge accepts any coherent strategy, not only the sample output lines.

Sample input:

```text
3 0
1 2 3
4 6 2
8 7 4
```

Example output shown in the statement:

```text
2 1
4 6
4 7
```

## Idea

The rule works like a fixed 8-slot gear wheel that locks every ordered pair of cards to one unique third card. Subtract 1 from each card to move values into `0..7`, compute `hidden = first xor mulByAlpha[first xor second]`, and add 1 back. Donald applies this formula once, and Mickey tests the 6 ordered pairs inside his 3-card hand to find the match.

Each query runs in `O(1)` time with constant memory. A general backtracking search over bipartite matchings works too, but it wastes code and setup time when one formula matches all 56 hands directly.

## Why It Works

1. The deck has `C(8, 3) = 56` unordered 3-card hands and `8 * 7 = 56` ordered pairs of distinct cards. A perfect strategy pairs them one to one.
2. Treat `0..7` as elements of the 8-element finite field `GF(8)` built with `x^3 + x + 1` (binary `1011`). Addition and subtraction are both bitwise `xor`.
3. Define `mulByAlpha[d]` as multiplying `d` by `x` modulo `x^3 + x + 1`. This produces the fixed 8-entry lookup table `[0, 2, 4, 6, 3, 1, 7, 5]`.
4. For distinct `first` and `second`, `d = first xor second` is nonzero. Because `mulByAlpha[d]` is neither `0` nor `d`, the result `hidden = first xor mulByAlpha[d]` differs from both `first` and `second`.
5. No two distinct ordered pairs produce the same 3-card set. Scaling and shifting any pair `(first, second)` to `(0, 1)` gives the set `{0, 1, alpha}`, where none of the other 5 ordered pairs maps back to the missing card.
6. By counting, all 56 ordered pairs hit all 56 unordered hands once each. Therefore every Mickey query has a unique matching pair, and every Donald query decodes it without impossible states.

This table lists the `mulByAlpha` lookup entries for every 3-bit value.

| `diff` | Binary | `diff * alpha mod (x^3 + x + 1)` | Result |
| --- | --- | --- | --- |
| `0` | `000` | `000` | `0` |
| `1` | `001` | `010` | `2` |
| `2` | `010` | `100` | `4` |
| `3` | `011` | `110` | `6` |
| `4` | `100` | `011` | `3` |
| `5` | `101` | `001` | `1` |
| `6` | `110` | `111` | `7` |
| `7` | `111` | `101` | `5` |

Only `0` maps to itself, so every nonzero difference produces a distinct third card.

Worked example for the three sample hands:

```text
Mickey (1, 2, 3) -> zero-based (0, 1, 2):
  test (0, 1): 0 xor mulByAlpha[0 xor 1] = 0 xor 2 = 2 (matches!)
  output: 1 2
  Donald (1, 2) -> (0 xor mulByAlpha[0 xor 1]) + 1 = 2 + 1 = 3

Mickey (4, 6, 2) -> zero-based (3, 5, 1):
  test (1, 3): 1 xor mulByAlpha[1 xor 3] = 1 xor 4 = 5 (matches!)
  output: 2 4
  Donald (2, 4) -> (1 xor mulByAlpha[1 xor 3]) + 1 = 5 + 1 = 6

Mickey (8, 7, 4) -> zero-based (7, 6, 3):
  test (6, 3): 6 xor mulByAlpha[6 xor 3] = 6 xor 1 = 7 (matches!)
  output: 7 4
  Donald (7, 4) -> (6 xor mulByAlpha[6 xor 3]) + 1 = 7 + 1 = 8
```

Every Donald answer recovers the exact card that Mickey hid.

## Code

Compiler pragmas turn off runtime checks, enable `-O3`, and declare the fixed 8-entry field table and I/O buffers.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 16
  firstDigitCode = 48
  mulByAlpha: array[8, int] = [0, 2, 4, 6, 3, 1, 7, 5]

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
```

The `mulByAlpha` table fits in 8 integers, avoiding bit shifts inside the query loop. Both buffers stay allocated once for the whole run.

Bulk input reading refills one 256 KiB array and parses non-negative integers by hand.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Checking `ch > ' '` skips spaces, tabs, blank lines, and `\r\n` endings. Stopping on `nextByte` returning false handles inputs with no trailing newline.

Buffered output writes single-digit card values directly into a 256 KiB array and flushes only when full or at exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc ensureSpace() =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()

proc hiddenZeroBased(firstCard, secondCard: int): int =
  firstCard xor mulByAlpha[firstCard xor secondCard]

proc writePair(firstCard, secondCard: int) =
  ensureSpace()
  outputBuf[outputPos] = char(firstDigitCode + firstCard)
  outputBuf[outputPos + 1] = ' '
  outputBuf[outputPos + 2] = char(firstDigitCode + secondCard)
  outputBuf[outputPos + 3] = '\n'
  inc outputPos, 4

proc writeSingle(cardValue: int) =
  ensureSpace()
  outputBuf[outputPos] = char(firstDigitCode + cardValue)
  outputBuf[outputPos + 1] = '\n'
  inc outputPos, 2
```

Every card lies in `1..8`, so each value takes one ASCII digit byte. `flushMargin` guarantees room for a full line without per-byte bounds checks.

Mickey checks the 6 ordered pairs inside his hand, and Donald calls `hiddenZeroBased` directly.

```nim
proc solveMickey(firstCard, secondCard, thirdCard: int) =
  let zeroFirst = firstCard - 1
  let zeroSecond = secondCard - 1
  let zeroThird = thirdCard - 1
  if hiddenZeroBased(zeroFirst, zeroSecond) == zeroThird:
    writePair(firstCard, secondCard)
  elif hiddenZeroBased(zeroSecond, zeroFirst) == zeroThird:
    writePair(secondCard, firstCard)
  elif hiddenZeroBased(zeroFirst, zeroThird) == zeroSecond:
    writePair(firstCard, thirdCard)
  elif hiddenZeroBased(zeroThird, zeroFirst) == zeroSecond:
    writePair(thirdCard, firstCard)
  elif hiddenZeroBased(zeroSecond, zeroThird) == zeroFirst:
    writePair(secondCard, thirdCard)
  else:
    writePair(thirdCard, secondCard)

proc solveDonald(firstCard, secondCard: int) =
  writeSingle(hiddenZeroBased(firstCard - 1, secondCard - 1) + 1)
```

Because the mapping is a bijection, the first 5 checks miss only when the 6th pair `(thirdCard, secondCard)` matches. Each query finishes in at most 5 lookups.

The main driver reads `mickeyCount` and `donaldCount`, runs both loops, and flushes remaining output.

```nim
proc main() =
  var mickeyCount = 0
  var donaldCount = 0
  if not readNextInt(mickeyCount):
    return
  if not readNextInt(donaldCount):
    return
  var firstCard = 0
  var secondCard = 0
  var thirdCard = 0
  for queryIndex in 0 .. mickeyCount - 1:
    if not readNextInt(firstCard):
      break
    if not readNextInt(secondCard):
      break
    if not readNextInt(thirdCard):
      break
    solveMickey(firstCard, secondCard, thirdCard)
  for queryIndex in 0 .. donaldCount - 1:
    if not readNextInt(firstCard):
      break
    if not readNextInt(secondCard):
      break
    solveDonald(firstCard, secondCard)
  flushOutput()

main()
```

An empty range like `0 .. -1` skips the loop when `mickeyCount` or `donaldCount` is `0`. The final `flushOutput()` call writes all buffered answers once.

## Complexity

This table summarizes time and space cost for each phase and total runtime.

| Phase | Time | Space |
| --- | --- | --- |
| Table setup (`mulByAlpha`) | `O(1)` | `O(1)` |
| Mickey query | `O(1)` (at most 5 checks) | `O(1)` |
| Donald query | `O(1)` (1 lookup) | `O(1)` |
| Buffered I/O | `O(M + D)` | `O(1)` (fixed 512 KiB) |
| Total | `O(M + D)` | `O(1)` |

Total time is linear in the number of queries with constant working memory. A matching-based solver builds a 56-by-56 bipartite graph before answering the first query, while this formula starts immediately.
