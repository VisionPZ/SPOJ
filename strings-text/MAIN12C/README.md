# MAIN12C — Email ID (SPOJ)

https://www.spoj.com/problems/MAIN12C/

## Problem

Each line of text contains zero or more valid email IDs hidden inside free-form characters.
Find every non-overlapping email ID in left-to-right order and report the count plus each match per test case.

A valid email ID has the shape `username@site-address` with no spaces.
The `username` uses `{a-z, A-Z, 0-9, ., _}`, has length at least 5, and starts with an alphanumeric character.
The `site-address` starts with a non-empty alphanumeric prefix and ends with `.com`, `.org`, `.edu`, or `.co.in`.

The original statement lists `"edu"` without its dot, which represents the email suffix `".edu"`.

Input starts with an integer `T` on the first line, followed by `T` lines of text `S`.
For each case `X` from `1` to `T`, output `Case #X: K` followed by `K` matched email IDs, one per line.

These limits define the maximum problem size and judge budget.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `<= 100` |
| Line length `\|S\|` | `<= 10000` |
| Allowed `S` characters | `{a-z, A-Z, 0-9, _, @, space, ~!#$%^&*()<>?,.}` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The input stays within one megabyte total, so a linear scan finishes well inside one second.

Sample input:

```text
2
svm11@gmail.com
svm11@gmail.com svm12@gmail.co.in
```

Sample output:

```text
Case #1: 1
svm11@gmail.com
Case #2: 2
svm11@gmail.com
svm12@gmail.co.in
```

## Idea

Anchor every candidate match at its `@` sign, like checking a bridge from the middle before measuring either bank.
When the scanner sees `@`, it checks the site-address to the right first and then walks left for the username.
This `@`-anchored scan (single-pass substring search) runs in constant amortized work per character, without regex backtracking.

A naive search tries starting a username at every position and scans forward to find `@`, risking quadratic time on long letter runs.
By advancing past each accepted match and never crossing a previous `@`, each character gets visited a constant number of times.

Takeaway: anchoring at `@` turns email extraction into one predictable linear sweep per line.

## Why It Works

1. Neither a username nor a site-address can contain `@`, so each `@` belongs to at most one email ID.
2. The site-address prefix contains no dots, so a dot immediately after the alphanumeric run fixes the sole possible suffix position.
3. The four suffixes (`.com`, `.org`, `.edu`, `.co.in`) are prefix-free (no suffix begins another suffix), so at most one matches.
4. Scanning left from `@` up to `minStart` stops at the first non-username character, including any earlier `@`.
5. Skipping leading `.` and `_` chars from `rawStart` yields the longest valid username ending at `atPos`.
6. Setting `minStart` to `matchEnd` after a match guarantees non-overlapping left-to-right output.
7. Reading the entire stdin into one buffer and flushing output in 256 KiB blocks keeps I/O fast and memory bounded.
8. Stripping trailing `\r` handles CRLF line endings without corrupting suffix checks at line ends.

Each variable tracks one boundary of the current candidate email ID.

| Term | Meaning |
| :--- | :--- |
| `lineStart`, `lineEnd` | Half-open bounds of the current line without `\r` or `\n` |
| `minStart` | Leftmost index available for the next username (after the last match) |
| `atPos` | Index of the `@` separator under inspection |
| `prefixEnd` | First index after the alphanumeric site prefix |
| `suffixLen` | Matched suffix length: `4`, `6` for `.co.in`, or `0` on failure |
| `rawStart` | Start of the contiguous username-character run ending at `atPos` |
| `userStart` | First alphanumeric index at or after `rawStart` |
| `matchEnd` | Exclusive end index `prefixEnd + suffixLen` |

Together these indices slice each valid match directly from `inputData` with zero extra copies.

Walk the line `..a@bad.net@gmail.com!_ok_12@x.co.in` (length `36`, indices `0..35`).

| Step | `atPos` | Site check | Username scan | Result | New `minStart` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `3` | `bad` + `.net` fails (`suffixLen = 0`) | skipped | reject | `0` |
| 2 | `11` | `gmail` + `.com` (`suffixLen = 4`) | `4..10` = `bad.net` (len `7`) | `bad.net@gmail.com` | `21` |
| 3 | `28` | `x` + `.co.in` (`suffixLen = 6`) | `22..27` = `_ok_12` -> `ok_12` (len `5`) | `ok_12@x.co.in` | `36` |

Step 2 shows why a failed `@` leaves `minStart` unchanged: `bad.net` becomes the valid username for the next `@`.

## Code

Role: pragmas and named constants.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 16
  firstDigitValue = 48
  minUsernameLength = 5
  asciiCarriage = '\r'
  asciiNewline = '\n'
  asciiAt = '@'
  asciiDot = '.'
  asciiUnderscore = '_'
  asciiSpace = ' '
  asciiTab = '\t'
```

These pragmas drop runtime checks and turn on C optimization.
The block size `1 shl 18` holds 256 KiB per output flush.
Named constants prevent stray magic numbers across the parser and scanner.

Role: bulk stdin reader.

```nim
proc readAllStdin(): string =
  var chunk = newString(readChunkBytes)
  result = newStringOfCap(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead == 0:
      break
    let prevLength = result.len
    result.setLen(prevLength + bytesRead)
    copyMem(addr result[prevLength], addr chunk[0], bytesRead)
```

This loop loads all input bytes into one contiguous buffer with raw chunk reads.
It preserves empty lines, `\r\n` endings, and inputs missing a final newline.
Total work is linear in the input byte count.

Role: character classifiers and suffix matcher.

```nim
proc isAlphaNum(currentChar: char): bool {.inline.} =
  (currentChar >= 'a' and currentChar <= 'z') or
    (currentChar >= 'A' and currentChar <= 'Z') or
    (currentChar >= '0' and currentChar <= '9')

proc isUsernameChar(currentChar: char): bool {.inline.} =
  isAlphaNum(currentChar) or currentChar == asciiDot or currentChar == asciiUnderscore

proc matchSuffixLength(text: string, startPos: int, lineEnd: int): int {.inline.} =
  let remaining = lineEnd - startPos
  if remaining >= 4 and text[startPos] == asciiDot:
    let firstLetter = text[startPos + 1]
    if firstLetter == 'c':
      if text[startPos + 2] == 'o' and text[startPos + 3] == 'm':
        return 4
      if remaining >= 6 and
          text[startPos + 2] == 'o' and
          text[startPos + 3] == asciiDot and
          text[startPos + 4] == 'i' and
          text[startPos + 5] == 'n':
        return 6
    elif firstLetter == 'o':
      if text[startPos + 2] == 'r' and text[startPos + 3] == 'g':
        return 4
    elif firstLetter == 'e':
      if text[startPos + 2] == 'd' and text[startPos + 3] == 'u':
        return 4
  return 0
```

Each check compares ASCII ranges directly in `O(1)` time.
The `remaining` guards stop out-of-bounds reads before testing `.com`, `.org`, `.edu`, or `.co.in`.
Lowercase comparisons reject uppercase suffixes such as `.COM`.

Role: buffered slice writer and test-count scanner.

```nim
proc appendRange(target: var string, source: string, startPos: int, endPos: int) {.inline.} =
  let rangeLen = endPos - startPos
  let prevLength = target.len
  target.setLen(prevLength + rangeLen)
  copyMem(addr target[prevLength], unsafeAddr source[startPos], rangeLen)

proc flushIfFull(outputBuffer: var string) {.inline.} =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc parseTestCount(inputData: string, scanPos: var int): int =
  let inputLen = inputData.len
  while scanPos < inputLen and (
      inputData[scanPos] == asciiSpace or
      inputData[scanPos] == asciiTab or
      inputData[scanPos] == asciiCarriage or
      inputData[scanPos] == asciiNewline):
    inc scanPos
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    result = result * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  while scanPos < inputLen and inputData[scanPos] != asciiNewline:
    inc scanPos
  if scanPos < inputLen and inputData[scanPos] == asciiNewline:
    inc scanPos
```

`appendRange` copies matched bytes straight into `outputBuffer` without allocating per-match strings.
`flushIfFull` writes in 256 KiB blocks and reuses the buffer with `setLen 0`.
`parseTestCount` skips leading whitespace and discards trailing spaces or `\r` on the first line.

Role: main per-line extraction loop.

```nim
proc solve() =
  let inputData = readAllStdin()
  let inputLen = inputData.len
  var scanPos = 0
  let testCount = parseTestCount(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var matchStarts: seq[int] = @[]
  var matchEnds: seq[int] = @[]

  for caseNumber in 1..testCount:
    let lineStart = scanPos
    while scanPos < inputLen and inputData[scanPos] != asciiNewline:
      inc scanPos
    var lineEnd = scanPos
    if scanPos < inputLen and inputData[scanPos] == asciiNewline:
      inc scanPos
    while lineEnd > lineStart and inputData[lineEnd - 1] == asciiCarriage:
      dec lineEnd

    matchStarts.setLen 0
    matchEnds.setLen 0
    var minStart = lineStart
    var searchPos = lineStart

    while searchPos < lineEnd:
      if inputData[searchPos] != asciiAt:
        inc searchPos
        continue
      let atPos = searchPos
      var prefixEnd = atPos + 1
      while prefixEnd < lineEnd and isAlphaNum(inputData[prefixEnd]):
        inc prefixEnd
      let suffixLen = if prefixEnd > atPos + 1: matchSuffixLength(inputData, prefixEnd, lineEnd) else: 0
      if suffixLen == 0:
        searchPos = prefixEnd
        continue
      var rawStart = atPos
      while rawStart > minStart and isUsernameChar(inputData[rawStart - 1]):
        dec rawStart
      var userStart = rawStart
      while userStart < atPos and not isAlphaNum(inputData[userStart]):
        inc userStart
      if atPos - userStart >= minUsernameLength:
        let matchEnd = prefixEnd + suffixLen
        matchStarts.add userStart
        matchEnds.add matchEnd
        minStart = matchEnd
        searchPos = matchEnd
      else:
        searchPos = prefixEnd

    outputBuffer.add "Case #"
    outputBuffer.add $caseNumber
    outputBuffer.add ": "
    outputBuffer.add $matchStarts.len
    outputBuffer.add asciiNewline
    flushIfFull(outputBuffer)

    for matchIndex in 0..<matchStarts.len:
      appendRange(outputBuffer, inputData, matchStarts[matchIndex], matchEnds[matchIndex])
      outputBuffer.add asciiNewline
      flushIfFull(outputBuffer)

  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

solve()
```

Reusing `matchStarts` and `matchEnds` avoids per-case sequence allocations.
Jumping `searchPos` to `prefixEnd` skips zero `@` characters because the prefix contains only alphanumerics.
The final flush writes any remaining bytes after the last test case ends.

## Complexity

Let `N` be the total input size (`T * |S| <= 1,000,000` bytes) and `M` be the total output size.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(N)` | `O(N)` |
| Line slicing and `@` scan | `O(N)` | `O(max \|S\|)` |
| Output buffering and flush | `O(M)` | `O(1)` (256 KiB cap) |
| Total | `O(N + M)` | `O(N)` |

Both `matchStarts` and `matchEnds` hold at most `|S| / 11` integers because the shortest email ID is 11 bytes.

A naive backtracking search that re-scans usernames at every letter takes `O(T * |S|^2)` time on long letter runs.
Anchoring at `@` guarantees linear time on every legal input.

Takeaway: total cost stays strictly linear in the input and output sizes, with bounded output memory.
