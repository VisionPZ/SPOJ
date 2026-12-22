# PAML — Popeye and the magical land (SPOJ)

https://www.spoj.com/problems/PAML/

## Problem

Given `N` clones with non-negative integer strengths `S_i`, arrange all clones into stacks where every clone holds at most `S_i` clones strictly above it. Find the minimum number of stacks and the maximum possible height of a stack in that arrangement.

Input starts with `T`, followed by `T` test cases of two lines each: `N`, then `N` space-separated strengths `S_i`. For each case `i` starting at `1`, print `Case #i: minStacks maxHeight`.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 1000` |
| Clones per case `N` | `1 <= N <= 100` |
| Strength `S_i` | `0 <= S_i <= 100` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

A clone of strength `0` can hold no clones above it, so it always sits at the top of a stack.

Sample input:

```text
2
5
0 1 2 3 4
9
0 1 0 2 0 1 1 2 10
```

Sample output:

```text
Case #1: 1 5
Case #2: 3 4
```

## Idea

Count how many clones have each strength, like sorting numbered cards into labeled bins from `0` to `100`, then sweep the bins upward once. Every bin tells you how many clones still need slots across the stacks and how much taller the single tallest stack can grow.

This counting sweep computes both answers in `O(N + maxStrength)` time per test case with constant memory. Sorting and simulating placements repeatedly takes more work for no extra benefit.

## Why It Works

1. Sort the strengths in non-decreasing order and process them with tallest-fit (place each clone under the tallest existing stack whose current height is at most `S_i`, or start a new stack).
2. Tallest-fit keeps stack heights in non-increasing order after every step, so the first stack with height `<= S_i` is always the tallest valid stack.
3. The first stack grows whenever `S_i` is at least its current height, which matches the greedy maximum height of any single valid stack.
4. When a new stack starts at clone index `idx` (0-indexed), all `m` existing stacks have height at least `S_idx + 1`, so `idx >= m * (S_idx + 1)` and `m + 1 <= floor(idx / (S_idx + 1)) + 1`.
5. Conversely, any clone among the first `idx + 1` clones needs a depth in `0..S_idx`, and `K` stacks provide only `K * (S_idx + 1)` such slots, so `K >= floor(idx / (S_idx + 1)) + 1`.
6. Therefore tallest-fit achieves both the exact minimum stack count `K` and the exact maximum valid stack height simultaneously.
7. Grouping equal strengths into `strengthCounts` only needs the last clone index `placedCount - 1` of each non-empty bin for `K` and caps the tallest stack's growth by `capacity - bestHeight`.

This table defines the state variables updated during the sweep.

| Term | Meaning |
| --- | --- |
| `strengthCounts` | Fixed array counting clones for each strength in `0..100` |
| `placedCount` | Total clones seen with strength at most the current bin |
| `capacity` | `strength + 1`, the maximum clones one stack can hold at depth `<= strength` |
| `stacksNeeded` | Lower bound on stack count forced by the current prefix |
| `bestStacks` | Running maximum of `stacksNeeded` across all non-empty bins |
| `bestHeight` | Height of the tallest valid stack built from the current prefix |

Every variable holds an exact small integer, so overflow cannot occur under the problem bounds.

This trace follows the bin sweep on both sample test cases.

```text
Sample 1: [0, 1, 2, 3, 4]
  s=0 (freq=1): placed=1, cap=1, needed=1, room=1, add=1 -> stacks=1, height=1
  s=1 (freq=1): placed=2, cap=2, needed=1, room=1, add=1 -> stacks=1, height=2
  s=2 (freq=1): placed=3, cap=3, needed=1, room=1, add=1 -> stacks=1, height=3
  s=3 (freq=1): placed=4, cap=4, needed=1, room=1, add=1 -> stacks=1, height=4
  s=4 (freq=1): placed=5, cap=5, needed=1, room=1, add=1 -> stacks=1, height=5
  answer: Case #1: 1 5

Sample 2: [0, 1, 0, 2, 0, 1, 1, 2, 10]
  s=0  (freq=3): placed=3, cap=1,  needed=3, room=1, add=1 -> stacks=3, height=1
  s=1  (freq=3): placed=6, cap=2,  needed=3, room=1, add=1 -> stacks=3, height=2
  s=2  (freq=2): placed=8, cap=3,  needed=3, room=1, add=1 -> stacks=3, height=3
  s=10 (freq=1): placed=9, cap=11, needed=1, room=8, add=1 -> stacks=3, height=4
  answer: Case #2: 3 4
```

In Sample 2, the single clone of strength `10` extends the tallest stack from `3` to `4` while `bestStacks` stays at `3`.

## Code

Pragmas turn off runtime checks, enable C optimization, and size the static I/O and frequency buffers.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxStrength = 100
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 64
  firstDigitCode = 48
  casePrefix = "Case #"

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  strengthCounts: array[maxStrength + 1, int]
```

The bulk reader refills `inputBuf` in 256 KiB chunks, and `readNextInt` parses non-negative integers without allocating tokens.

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

Output buffering formats each answer line directly into `outputBuf` and flushes before overflow and once at exit.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc appendInt(value: int) =
  if value == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
    return
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  while rem > 0:
    let quot = rem div 10
    revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos

proc writeCaseLine(caseIndex, minStacks, maxHeight: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  for idx in 0 ..< casePrefix.len:
    outputBuf[outputPos] = casePrefix[idx]
    inc outputPos
  appendInt(caseIndex)
  outputBuf[outputPos] = ':'
  inc outputPos
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(minStacks)
  outputBuf[outputPos] = ' '
  inc outputPos
  appendInt(maxHeight)
  outputBuf[outputPos] = '\n'
  inc outputPos
```

The solver resets the 101-slot frequency table, reads `cloneCount` strengths, and sweeps non-empty bins to update both answers.

```nim
proc solveCase(cloneCount: int, minStacks, maxHeight: var int) =
  for strength in 0 .. maxStrength:
    strengthCounts[strength] = 0
  for idx in 0 ..< cloneCount:
    var strengthVal = 0
    discard readNextInt(strengthVal)
    inc strengthCounts[strengthVal]
  var placedCount = 0
  var bestStacks = 0
  var bestHeight = 0
  for strength in 0 .. maxStrength:
    let freq = strengthCounts[strength]
    if freq == 0:
      continue
    placedCount += freq
    let capacity = strength + 1
    let stacksNeeded = (placedCount - 1) div capacity + 1
    if stacksNeeded > bestStacks:
      bestStacks = stacksNeeded
    let heightRoom = capacity - bestHeight
    if heightRoom > 0:
      let addCount = if freq < heightRoom: freq else: heightRoom
      bestHeight += addCount
  minStacks = bestStacks
  maxHeight = bestHeight
```

Checking `if freq == 0: continue` skips empty bins so `placedCount - 1` is always non-negative.

The driver loops through all `testCaseCount` cases and performs a single final flush.

```nim
proc main() =
  var testCaseCount = 0
  if not readNextInt(testCaseCount):
    return
  for caseIndex in 1 .. testCaseCount:
    var cloneCount = 0
    if not readNextInt(cloneCount):
      break
    var minStacks = 0
    var maxHeight = 0
    solveCase(cloneCount, minStacks, maxHeight)
    writeCaseLine(caseIndex, minStacks, maxHeight)
  flushOutput()

main()
```

## Complexity

This table summarizes time and space cost per test case across each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read strengths and count bins | `O(N)` | `O(maxStrength)` |
| Reset bins and sweep upward | `O(maxStrength)` | `O(1)` |
| Total per test case | `O(N + maxStrength)` | `O(maxStrength)` |

With `T <= 1000`, `N <= 100`, and `maxStrength = 100`, the whole run performs about 300,000 simple operations in constant static memory. A comparison sort followed by repeated stack scans takes `O(N^2)` per case, which scales poorly if `N` grows larger.
