# TAP2014F — String fertilization (SPOJ)

Problem URL: https://www.spoj.com/problems/TAP2014F/

## Problem

You track `N` initially empty strings over `T` seasons.
Each season removes `C` characters from the right end of every string, appends one given letter to each string, and asks for the 1-based ID of the string at sorted position `P`.

Strings sort alphabetically from smallest to largest.
Ties place smaller string IDs first.

### Input and Output

Line 1 holds two integers `N` and `T`.
Each of the next `T` lines holds a non-negative integer `C`, a string `S` of `N` lowercase English letters, and an integer `P`.
Print `T` lines, each containing the 1-based ID of the string at sorted position `P` at the end of that season.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Strings (`N`) | `2 <= N <= 100` |
| Seasons (`T`) | `1 <= T <= 10^4` |
| Prune count (`C`) | `C >= 0` |
| Appended letters (`S`) | `N` lowercase letters `'a'..'z'` |
| Query position (`P`) | `1 <= P <= N` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every string grows or shrinks by the exact same length in every season.

### Sample

```text
2 4
0 aa 1
0 ba 1
1 ba 2
2 aa 2
```

```text
1
2
1
2
```

## Idea

Think of a stack of class rankings saved at the end of each chapter, so undoing chapters returns to an earlier page immediately.
Because every string starts empty and gets the same prune and one-letter append, all `N` strings always share the same length `L`.
Save the sorted ID list (`orderStack`) and equal-prefix class ID (`rankStack`) at every depth `0..L`.

Pruning `C` characters sets `currentLen = max(0, currentLen - C)` in constant time.
Appending one letter per string computes the next sorted order and ranks with two stable counting sorts over 26 letters and at most `N` ranks.
The naive method compares whole strings of length up to `T` every season, which takes `O(T^2 * N log N)` time.

The stack turns pruning into a pointer move and limits each season to `O(N + 26)` work.

## Why It Works

1. Every string has equal length after every season, so pruning `C` characters keeps the exact prefix from depth `max(0, currentLen - C)`.
2. Two strings after pruning to depth `prevLen` and appending `charCodes` compare by the pair `(rankStack[prevLen][id], charCodes[id])`, then by `id` for ties.
3. Because `orderStack[prevLen]` is already sorted by `(rankStack[prevLen][id], id)`, a stable counting sort by `charCodes` produces order `(charCodes, rank, id)`.
4. A second stable counting sort by `rankStack[prevLen]` restores primary key `rank`, giving exact order `(rank, charCodes, id)`.
5. If `maxRankStack[prevLen]` already equals `N - 1`, all prefixes are distinct, so appending any letters keeps the exact order and ranks unchanged.
6. Clamping parsed `C` values to `pruneCap` (`maxSeasons + 1`) prevents integer overflow even when `C` has hundreds of digits.

The table below defines each array stored on the stack.

| Array | Meaning |
| :--- | :--- |
| `orderStack[depth][pos]` | String ID (`0..N-1`) at sorted position `pos` for prefix length `depth` |
| `rankStack[depth][stringId]` | Equivalence rank (`0..N-1`) of string `stringId` for prefix length `depth` |
| `maxRankStack[depth]` | Highest rank present at prefix length `depth` |
| `charCodes[stringId]` | Letter index (`0..25`) appended to `stringId` in the current season |

The first three arrays preserve exact lexicographical order across arbitrary prunes and appends.

### Worked Example

Tracing Sample 1 (`N = 2, T = 4`) yields the states below.

| Season | Prune `C` | Append `S` | Depth | Strings (1-based) | Sorted IDs (`orderStack + 1`) | Ranks (`rankStack`) | Query `P` | Output |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 0 | `aa` | 1 | `['a', 'a']` | `[1, 2]` | `[0, 0]` | 1 | 1 |
| 2 | 0 | `ba` | 2 | `['ab', 'aa']` | `[2, 1]` | `[1, 0]` | 1 | 2 |
| 3 | 1 | `ba` | 2 | `['ab', 'aa']` | `[2, 1]` | `[1, 0]` | 2 | 1 |
| 4 | 2 | `aa` | 1 | `['a', 'a']` | `[1, 2]` | `[0, 0]` | 2 | 2 |

Season 3 drops back to depth 1 and re-applies `ba`, matching season 2 with inverted query position.

## Code

Bulk byte input avoids per-line syscall overhead and parses clamped integers without allocation.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readClampedInt(parsed: var int, limitValue: int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var acc = 0
  while ch >= '0' and ch <= '9':
    let digit = ord(ch) - firstDigitCode
    if acc < limitValue:
      acc = acc * 10 + digit
      if acc > limitValue:
        acc = limitValue
    if not nextByte(ch):
      break
  parsed = acc
  return true

proc readFertilizerChars(count: int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  for idx in 0 ..< count:
    if idx > 0:
      if not nextByte(ch):
        return false
    charCodes[idx] = uint8(ord(ch) - firstLetterCode)
  return true
```

`readClampedInt` stops multiplying once `acc` hits `limitValue`, preventing overflow on huge `C` tokens while draining all remaining digits.
`readFertilizerChars` skips whitespace and reads `N` letter offsets (`0..25`).
Both scanners run in linear time over the input bytes.

Buffered output collects answers in a `256 KiB` byte array and writes them in blocks.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  var revDigits: array[16, char]
  var digitCount = 0
  var rem = value
  if rem == 0:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    while rem > 0:
      let quot = rem div 10
      revDigits[digitCount] = char(firstDigitCode + (rem - quot * 10))
      inc digitCount
      rem = quot
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = revDigits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

`writeIntLine` flushes when fewer than `flushMargin` bytes remain, so writes never overflow `outputBuf`.
Each answer takes `O(1)` time (at most three digits plus newline).

`advanceDepth` computes the new sorted order and ranks from the stack top after pruning.

```nim
proc advanceDepth(prevLen: int, stringCount: int) =
  let nextLen = prevLen + 1
  if maxRankStack[prevLen] == uint8(stringCount - 1):
    for pos in 0 ..< stringCount:
      orderStack[nextLen][pos] = orderStack[prevLen][pos]
      rankStack[nextLen][pos] = rankStack[prevLen][pos]
    maxRankStack[nextLen] = maxRankStack[prevLen]
    return
  for letter in 0 ..< alphabetSize:
    letterCounts[letter] = 0
  for pos in 0 ..< stringCount:
    let stringId = int(orderStack[prevLen][pos])
    inc letterCounts[int(charCodes[stringId])]
  var runningStart = 0'i32
  for letter in 0 ..< alphabetSize:
    let bucketSize = letterCounts[letter]
    letterCounts[letter] = runningStart
    runningStart += bucketSize
  for pos in 0 ..< stringCount:
    let stringId = int(orderStack[prevLen][pos])
    let letter = int(charCodes[stringId])
    let dest = int(letterCounts[letter])
    tempOrder[dest] = uint8(stringId)
    inc letterCounts[letter]
  let rankLimit = int(maxRankStack[prevLen]) + 1
  for rankVal in 0 ..< rankLimit:
    rankCounts[rankVal] = 0
  for pos in 0 ..< stringCount:
    let stringId = int(tempOrder[pos])
    inc rankCounts[int(rankStack[prevLen][stringId])]
  runningStart = 0'i32
  for rankVal in 0 ..< rankLimit:
    let bucketSize = rankCounts[rankVal]
    rankCounts[rankVal] = runningStart
    runningStart += bucketSize
  for pos in 0 ..< stringCount:
    let stringId = int(tempOrder[pos])
    let rankVal = int(rankStack[prevLen][stringId])
    let dest = int(rankCounts[rankVal])
    orderStack[nextLen][dest] = uint8(stringId)
    inc rankCounts[rankVal]
  var nextMaxRank = 0
  let firstId = int(orderStack[nextLen][0])
  rankStack[nextLen][firstId] = 0'u8
  for pos in 1 ..< stringCount:
    let prevId = int(orderStack[nextLen][pos - 1])
    let curId = int(orderStack[nextLen][pos])
    if rankStack[prevLen][curId] != rankStack[prevLen][prevId] or
        charCodes[curId] != charCodes[prevId]:
      inc nextMaxRank
    rankStack[nextLen][curId] = uint8(nextMaxRank)
  maxRankStack[nextLen] = uint8(nextMaxRank)
```

The early return handles already-distinct prefixes by copying `orderStack` and `rankStack` directly.
The two counting sorts iterate `0 ..< alphabetSize` and `0 ..< rankLimit`, keeping tie order stable through `tempOrder`.
One final scan assigns contiguous ranks in `O(N + alphabetSize)` time per season.

`main` initializes depth `0`, steps through all `T` seasons, and flushes the remaining output bytes.

```nim
proc main() =
  var stringCount = 0
  var seasonCount = 0
  if not readClampedInt(stringCount, maxStrings):
    return
  if not readClampedInt(seasonCount, maxSeasons):
    return
  for stringId in 0 ..< stringCount:
    orderStack[0][stringId] = uint8(stringId)
    rankStack[0][stringId] = 0'u8
  maxRankStack[0] = 0'u8
  var currentLen = 0
  for seasonIdx in 0 ..< seasonCount:
    var pruneCount = 0
    var queryPos = 0
    if not readClampedInt(pruneCount, pruneCap):
      break
    if not readFertilizerChars(stringCount):
      break
    if not readClampedInt(queryPos, maxStrings):
      break
    if pruneCount >= currentLen:
      currentLen = 0
    else:
      currentLen -= pruneCount
    advanceDepth(currentLen, stringCount)
    inc currentLen
    writeIntLine(int(orderStack[currentLen][queryPos - 1]) + 1)
  flushOutput()

main()
```

Pruning clamps `currentLen` to `0` so over-pruning resets to the empty-string layer cleanly.
The answer is `orderStack[currentLen][queryPos - 1] + 1`, converting the 0-based ID back to 1-based output.

## Complexity

The table below summarizes time and space per phase and in total.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(T * N)` bytes | `O(inputBufSize)` |
| Stack initialization | `O(N)` | `O(T * N)` |
| Per-season prune | `O(1)` | `O(1)` |
| Per-season radix refine | `O(N + 26)` | `O(N + 26)` |
| Output buffer | `O(T)` | `O(outputBufSize)` |
| Total | `O(T * (N + 26))` | `O(T * N)` |

The stack uses roughly `2 MB` of static byte arrays for `N = 100` and `T = 10^4`, avoiding heap allocation completely.
By contrast, sorting full strings directly every season costs `O(T^2 * N log N)` character comparisons.

Total runtime scales linearly with both `T` and `N`, staying far below the `1 s` judge limit.
