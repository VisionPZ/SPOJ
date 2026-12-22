# CTPDIRTY — Dirty Plates (SPOJ)

https://www.spoj.com/problems/CTPDIRTY/

## Problem

You have a clean table and a stack of two-sided plates in three types: clean-clean, clean-dirty, and dirty-dirty. Before each meal you may reorder and flip plates in one stack, grime spreads across every touching dirty-clean surface pair, and you eat from the top side only if it stays clean. Find the maximum number of meals before no clean top side is possible.

Input starts with `n`, the number of scenarios. Each of the next `n` lines gives three integers `c`, `s`, and `d`. Output `Scenario #i: m` for each scenario, starting at `i = 1`.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Scenarios `n` | positive integer |
| Plate counts `c, s, d` | `0 <= c, s, d <= 100` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The largest scenario answer for `c = 100, s = 100, d = 100` is `151`.

Sample input:

```text
4
1 0 0
2 0 0
1 1 3
2 2 2
```

Sample output:

```text
Scenario #1: 2
Scenario #2: 3
Scenario #3: 2
Scenario #4: 4
```

## Idea

Think of the stack as a row of light switches toggled only by one-sided plates, where grime spoils any mismatched joint between a clean face and a dirty face. Once the table turns dirty, every meal eats one clean face and forces an extra lost clean face whenever the count of clean faces is even. A closed-form parity formula answers each scenario in `O(1)` time without building any stack.

Searching every stack ordering across meals takes exponential time in the number of plates.

## Why It Works

1. Let `K = 2 * c + s` be the count of clean plate faces. Since `2 * c` is even, `s` and `K` share the same parity.
2. When the table is dirty, a clean stack path from dirty table to clean top flips state an odd number of times, so zero-loss play requires `s` odd.
3. If `s` is odd on a dirty table, eating drops `K` to `K - 1` (even). If `s` is even and `K > 0`, at least one clean face touches grime, so `K` drops to at most `K - 2`.
4. Both cases lower `ceil(K / 2)` by at least `1`, so a dirty table allows at most `c + ceil(s / 2)` meals.
5. Alternating `(D, C)` and `(C, D)` plates achieves that exact bound: place `d` dirty-dirty plates at the bottom, put the `s` one-sided plates in the middle, and put the `c` clean-clean plates on top (sacrificing one clean face when `s` is even).
6. Starting from a clean table, if `c = 0` and `s = 0`, zero clean faces exist and the answer is `0`.
7. If `s = 0` and `d > 0`, every valid meal either dirties the table with a dirty-dirty plate (losing one clean face to reach `K - 2`) or keeps the table clean around a dirty-dirty plate (losing two clean faces to reach `K - 3`). That caps the total at `c`, which stacking `d` dirty-dirty plates beneath `c` clean-clean plates achieves.
8. If `s = 0` and `d = 0` (with `c > 0`), the first meal loses no grime and leaves `(c - 1, 1, 0)` on a clean table, giving `c + 1`.
9. If `s >= 1`, the first meal either puts a dirty-dirty plate and odd `s` plates below the clean-clean plates (zero loss, dirty table, `K' = K - 1`), or puts clean-clean plates below even `s` plates spanning the dirty-dirty block (zero loss, clean table, odd `s' = s - 1`). Both yield `c + floor(s / 2) + 1`.

This table summarizes every term and branch of the formula.

| Condition | Result | Reason |
| --- | --- | --- |
| `c = 0` and `s = 0` | `0` | No clean plate face exists |
| `s = 0` and `d > 0` | `c` | Crossing from dirty-dirty plates ruins at least one clean face |
| `s = 0` and `d = 0` (with `c > 0`) | `c + 1` | First meal creates one dirty face without grime spread |
| `s >= 1` | `c + floor(s / 2) + 1` | One-sided plates separate clean and dirty blocks cleanly |

Every case reduces to a single division and addition.

Worked trace on the four sample scenarios:

```text
Scenario #1 (c=1, s=0, d=0): s=0 and d=0 -> 1 + 0 + 1 = 2
Scenario #2 (c=2, s=0, d=0): s=0 and d=0 -> 2 + 0 + 1 = 3
Scenario #3 (c=1, s=1, d=3): s>=1        -> 1 + (1 // 2) + 1 = 2
Scenario #4 (c=2, s=2, d=2): s>=1        -> 2 + (2 // 2) + 1 = 4
```

Each sample line matches the exact optimal stack sequence without search.

## Code

Compiler pragmas drop runtime checks and enable C `-O3` optimization, while fixed 256 KiB arrays buffer all input and output.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
```

Setting `flushMargin = 64` reserves space for a full `Scenario #d: m` line before flushing `outputBuf`.

The byte scanner refills `inputBuf` with `readBuffer` and parses non-negative integers without allocating token strings.

```nim
proc readNextInt(parsed: var int64): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0'i64
  while ch >= '0' and ch <= '9':
    acc = acc * 10'i64 + int64(ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  parsed = acc
  return true
```

Checking `ch > ' '` skips spaces, tabs, carriage returns, and blank lines in one comparison.

The output writer formats each scenario line directly into `outputBuf` and flushes once the free tail drops below `flushMargin`.

```nim
proc writeScenarioLine(scenarioNum: int64, meals: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  outputBuf[outputPos] = 'S'
  outputBuf[outputPos + 1] = 'c'
  outputBuf[outputPos + 2] = 'e'
  outputBuf[outputPos + 3] = 'n'
  outputBuf[outputPos + 4] = 'a'
  outputBuf[outputPos + 5] = 'r'
  outputBuf[outputPos + 6] = 'i'
  outputBuf[outputPos + 7] = 'o'
  outputBuf[outputPos + 8] = ' '
  outputBuf[outputPos + 9] = '#'
  outputPos += 10
  writeInt64(scenarioNum)
  outputBuf[outputPos] = ':'
  outputBuf[outputPos + 1] = ' '
  outputPos += 2
  writeInt64(meals)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Writing fixed bytes avoids string concatenation and keeps total writes proportional to buffer size.

The solver applies the three-branch parity formula in constant time.

```nim
proc maxMeals(cleanBoth, cleanOne, dirtyBoth: int64): int64 {.inline.} =
  if cleanBoth == 0'i64 and cleanOne == 0'i64:
    return 0'i64
  if cleanOne == 0'i64 and dirtyBoth > 0'i64:
    return cleanBoth
  result = cleanBoth + (cleanOne div 2'i64) + 1'i64
```

Checking `cleanBoth == 0` and `cleanOne == 0` first avoids returning `1` when zero clean plate faces exist.

The driver reads `scenarioCount`, streams each triple through `maxMeals`, and calls `flushOutput()` before exit.

```nim
proc main() =
  var scenarioCount = 0'i64
  if not readNextInt(scenarioCount):
    return
  var cleanBoth = 0'i64
  var cleanOne = 0'i64
  var dirtyBoth = 0'i64
  var scenarioNum = 1'i64
  while scenarioNum <= scenarioCount:
    if not readNextInt(cleanBoth):
      break
    if not readNextInt(cleanOne):
      break
    if not readNextInt(dirtyBoth):
      break
    writeScenarioLine(scenarioNum, maxMeals(cleanBoth, cleanOne, dirtyBoth))
    inc scenarioNum
  flushOutput()
```

The loop handles any positive `scenarioCount` in constant memory and stops cleanly on unexpected EOF.

## Complexity

Each phase scales strictly with the number of scenarios and uses fixed-size buffers.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input scan | `O(input bytes)` | `256 KiB` |
| Formula per scenario | `O(1)` | `O(1)` |
| Buffered output write | `O(output bytes)` | `256 KiB` |
| Total | `O(n)` | `O(1)` |

A brute-force search over plate orderings and flips grows exponentially with `c + s + d`, while this formula finishes each scenario in constant time.
