# BUZZW — Buzzwords (SPOJ)

<https://www.spoj.com/problems/BUZZW/>

## Problem

You receive lines of uppercase letters and spaces, ignoring spaces. For each line, find the highest count of any repeated substring for lengths `1, 2, 3, ...` until no substring repeats.

### Input

- Each line before the last holds `1` to `1000` uppercase letters (`A` to `Z`) and spaces.
- The last line is empty and ends input without output.

### Output

- For each processed line, print one integer per line giving the highest count for lengths `1, 2, ...` while that count is at least `2`.
- When no substring of the next length repeats, print one blank line and move on.

This table lists the statement bounds and judge limits.

| Item | Bound |
| --- | --- |
| Letters and spaces per line | `1` to `1000` |
| Number of lines | Unbounded in statement |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

The unbounded line count means each line must run quickly with minimal memory churn.

The sample input:

```text
OTHER MATHEMATICS NOT HERE
AA

```

The sample output:

```text
4
3
3
2
2

2

```

## Idea

Imagine placing all suffixes of a line on index cards and sorting them alphabetically. Identical prefixes now sit side by side in contiguous blocks.

Two adjacent suffixes tell us how many leading letters they share. That length is the longest common prefix (LCP).

A substring of length `L` repeats `k` times when a block of `k` adjacent suffixes shares at least `L` leading letters. Inside that block, every neighboring pair has an LCP value of at least `L`.

The program sorts suffixes with prefix doubling and counting sort. It then builds the LCP array with Kasai's algorithm and scans spans using a monotonic stack.

A naive loop counting every substring slice takes quadratic time per line. Sorting suffixes once handles all lengths in one linear pass.

## Why It Works

1. Strip spaces and keep only `A` through `Z` on each line. If zero letters remain, stop reading.
2. Build the suffix array `suffixArray[0 ..< textLen]` so suffixes appear in sorted order.
3. Compute `lcp[i]` as the shared prefix length of `suffixArray[i - 1]` and `suffixArray[i]`.
4. For each index `i`, find `leftBound[i]` (nearest left index with smaller LCP) and `rightBound` (nearest right index with smaller LCP).
5. Every index strictly between `leftBound[i]` and `rightBound` has LCP at least `lcp[i]`. Those pairs link `rightBound - leftBound[i]` adjacent suffixes sharing a prefix of length at least `lcp[i]`.
6. Update `bestFreq[lcp[i]]` with that count. Propagate a suffix maximum from `maxLcp - 1` down to `1`. Each length `L + 1` substring contains a length `L` prefix occurring at least as often.
7. Output `bestFreq[1]` through `bestFreq[maxLcp]`, followed by a blank line.

This table lists the main arrays in the solver.

| Term | Meaning |
| --- | --- |
| `letters` | Zero-based letter codes (`0` to `25`) for the current line |
| `suffixArray` | Suffix start indices sorted in alphabetical order |
| `lcp` | Shared prefix length between consecutive sorted suffixes |
| `leftBound` | Nearest left index with strictly smaller `lcp` value |
| `bestFreq` | Maximum substring count found for each length `L` |

All arrays are allocated once and reused across every line in the input.

### Worked Example

Remove spaces from the first sample line to get `OTHERMATHEMATICSNOTHERE` (length `23`). Sorting its suffixes groups matching prefixes together.

This table shows two key regions of the sorted suffix array.

| Index `i` | `suffixArray[i]` | `lcp[i]` | Suffix prefix |
| --- | --- | --- | --- |
| `14` | `17` | `0` | `OTHERE` |
| `15` | `0` | `5` | `OTHERMATHE` |
| `19` | `7` | `0` | `THEMATICSN` |
| `20` | `18` | `3` | `THERE` |
| `21` | `1` | `4` | `THERMATHEM` |
| `22` | `12` | `1` | `TICSNOTHER` |

At `i = 15`, `lcp[15] = 5` spans `(14, 16)`, giving count `2` for length `5` (`OTHER`). At `i = 21`, `lcp[21] = 4` spans `(20, 22)`, giving count `2` for length `4` (`THER`).

At `i = 20`, `lcp[20] = 3` spans `(19, 22)`, giving count `3` for length `3` (`THE`). At `i = 22`, `lcp[22] = 1` spans `(19, 23)`, giving count `4` for length `1` (`T`).

Taking the suffix maximum from length `5` down to `1` yields `bestFreq[1..5] = [4, 3, 3, 2, 2]`. Printing those counts and a blank line matches the sample output.

## Code

**Input reader.** This function reads all of stdin into one string in `262144`-byte chunks.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

It avoids per-line read overhead and handles EOF without a trailing blank line.

**Suffix array builder.** This function sorts all suffixes by prefix doubling and counting sort.

```nim
proc buildSuffixArray(buf: var SolverBuffers, textLen: int) =
  for c in 0 ..< alphabetSize:
    buf.counts[c] = 0
  for pos in 0 ..< textLen:
    inc buf.counts[buf.letters[pos]]
  for c in 1 ..< alphabetSize:
    buf.counts[c] = buf.counts[c] + buf.counts[c - 1]
  for pos in countdown(textLen - 1, 0):
    let code = buf.letters[pos]
    dec buf.counts[code]
    buf.suffixArray[buf.counts[code]] = pos

  var classes = 1
  buf.rankArr[buf.suffixArray[0]] = 1
  for i in 1 ..< textLen:
    if buf.letters[buf.suffixArray[i]] != buf.letters[buf.suffixArray[i - 1]]:
      inc classes
    buf.rankArr[buf.suffixArray[i]] = classes

  var step = 1
  while step < textLen and classes < textLen:
    var outIdx = 0
    for pos in (textLen - step) ..< textLen:
      buf.tempSuffixes[outIdx] = pos
      inc outIdx
    for i in 0 ..< textLen:
      let shifted = buf.suffixArray[i] - step
      if shifted >= 0:
        buf.tempSuffixes[outIdx] = shifted
        inc outIdx

    for c in 0 .. classes:
      buf.counts[c] = 0
    for i in 0 ..< textLen:
      inc buf.counts[buf.rankArr[buf.tempSuffixes[i]]]
    for c in 1 .. classes:
      buf.counts[c] = buf.counts[c] + buf.counts[c - 1]
    for i in countdown(textLen - 1, 0):
      let pos = buf.tempSuffixes[i]
      let bucket = buf.rankArr[pos]
      dec buf.counts[bucket]
      buf.suffixArray[buf.counts[bucket]] = pos

    var newClasses = 1
    buf.tempRank[buf.suffixArray[0]] = 1
    for i in 1 ..< textLen:
      let prevPos = buf.suffixArray[i - 1]
      let currPos = buf.suffixArray[i]
      let prevTail = if prevPos + step < textLen: buf.rankArr[prevPos + step] else: 0
      let currTail = if currPos + step < textLen: buf.rankArr[currPos + step] else: 0
      if buf.rankArr[prevPos] != buf.rankArr[currPos] or prevTail != currTail:
        inc newClasses
      buf.tempRank[currPos] = newClasses

    swap(buf.rankArr, buf.tempRank)
    classes = newClasses
    step = step shl 1
```

One-based ranks keep `0` strictly smaller than any character rank when a suffix ends past `textLen`. The loop stops early as soon as every suffix has a unique rank.

**LCP and monotonic stack.** This function computes the LCP array, finds each maximum span, and writes answers.

```nim
proc solveLine(buf: var SolverBuffers, textLen: int) =
  if textLen <= 1:
    writeByte(buf, '\n')
    return

  buildSuffixArray(buf, textLen)

  for i in 0 ..< textLen:
    buf.rankArr[buf.suffixArray[i]] = i

  var matched = 0
  var maxLcp = 0
  for pos in 0 ..< textLen:
    let rankIdx = buf.rankArr[pos]
    if rankIdx == 0:
      matched = 0
      continue
    let prevPos = buf.suffixArray[rankIdx - 1]
    while pos + matched < textLen and prevPos + matched < textLen and
        buf.letters[pos + matched] == buf.letters[prevPos + matched]:
      inc matched
    buf.lcp[rankIdx] = matched
    if matched > maxLcp:
      maxLcp = matched
    if matched > 0:
      dec matched

  if maxLcp == 0:
    writeByte(buf, '\n')
    return

  for length in 0 .. maxLcp:
    buf.bestFreq[length] = 0

  var stackTop = 0
  for i in 1 ..< textLen:
    let height = buf.lcp[i]
    while stackTop > 0 and buf.lcp[buf.stackIdx[stackTop - 1]] >= height:
      dec stackTop
    buf.leftBound[i] = if stackTop == 0: 0 else: buf.stackIdx[stackTop - 1]
    buf.stackIdx[stackTop] = i
    inc stackTop

  stackTop = 0
  for i in countdown(textLen - 1, 1):
    let height = buf.lcp[i]
    while stackTop > 0 and buf.lcp[buf.stackIdx[stackTop - 1]] >= height:
      dec stackTop
    let rightBound = if stackTop == 0: textLen else: buf.stackIdx[stackTop - 1]
    if height > 0:
      let freq = rightBound - buf.leftBound[i]
      if freq > buf.bestFreq[height]:
        buf.bestFreq[height] = freq
    buf.stackIdx[stackTop] = i
    inc stackTop

  for length in countdown(maxLcp - 1, 1):
    if buf.bestFreq[length + 1] > buf.bestFreq[length]:
      buf.bestFreq[length] = buf.bestFreq[length + 1]

  for length in 1 .. maxLcp:
    writeIntLine(buf, buf.bestFreq[length])
  writeByte(buf, '\n')
```

Resetting `bestFreq[0 .. maxLcp]` on every line prevents stale counts from carrying over between lines. Using `>=` in both monotonic stack loops lets equal LCP values claim the entire plateau.

**Main loop.** This function scans input lines, filters uppercase letters, and flushes output once at the end.

```nim
proc main() =
  let inputData = readAllInput()
  let totalLen = inputData.len
  var buf = initBuffers()
  var scanPos = 0

  while scanPos < totalLen:
    var textLen = 0
    while scanPos < totalLen:
      let code = ord(inputData[scanPos])
      inc scanPos
      if code == newlineCode:
        break
      if code >= upperACode and code <= upperZCode:
        if textLen >= buf.capacity:
          ensureCapacity(buf, textLen + 1)
        buf.letters[textLen] = code - upperACode
        inc textLen
    if textLen == 0:
      break
    solveLine(buf, textLen)

  flushOutput(buf)
```

Checking `code` between `65` and `90` skips spaces, tabs, and carriage returns in one pass. Breaking when `textLen == 0` stops cleanly on the final blank line or at EOF.

## Complexity

Let `n` be the number of uppercase letters on one line and `B` be the total input size.

| Phase | Time | Space |
| --- | --- | --- |
| Input read | `O(B)` | `O(B)` |
| Suffix array | `O(n log n)` per line | `O(n)` reused |
| Kasai LCP | `O(n)` per line | `O(n)` reused |
| Monotonic stack | `O(n)` per line | `O(n)` reused |
| Output buffer | `O(maxLcp)` per line | `O(1)` (`262144` bytes) |

All working arrays are sized to the longest line and reused across lines.

| Measure | Big O |
| --- | --- |
| Time | `O(B + sum(n log n))` |
| Space | `O(B + max(n))` |

Naive substring counting takes `O(n^3)` time per line without hashing, while this approach stays `O(n log n)` even on all-equal strings.
