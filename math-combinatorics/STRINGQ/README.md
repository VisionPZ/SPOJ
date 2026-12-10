# STRINGQ — String Queries (SPOJ)

<https://www.spoj.com/problems/STRINGQ/>

## Problem

For each query on a lowercase string, either count rearrangements of a substring that read the same backwards, or sort that substring. Answer each count query modulo 106109099, then print the final string.

Input starts with the test count T. Each case gives the string, then a query count, then that many lines of the form `Q a b` or `U a b` with one-based inclusive bounds. Print one line per count query and one final line per case.

| item | bound |
|---|---|
| test count T | 1 to 10 |
| string length | 1 to 50000 |
| queries per case | 1 to 2000 |
| judge limit | 1000 ms, 1536 MB |

The modulus is prime, so factorial inverses exist for all supported lengths.

Sample input:

```
2
nittirichy
3
Q 2 5
U 1 4
Q 1 5
shabba
5
Q 2 3
Q 2 6
U 1 4
Q 2 5
Q 1 6
```

Sample output:

```
2
2
inttirichy
0
2
0
0
abhsba
```

The first query counts the two palindromes of `itti`.

## Idea

A string whose every substring has its reverse present must itself be a palindrome, like a row of tiles that matches its own mirror. A palindrome permutation exists when at most one letter has an odd count, and its count is a multinomial of the paired letters. To answer range queries and range sorts in `O(26 log |S|)` instead of `O(|S|)`, maintain 26 lazy-assign segment trees (one per lowercase letter).

## Why It Works

1. The whole string is one of its substrings, so its reverse must also be a substring of the same length.
2. Two strings of equal length with one contained in the other are equal, so the arrangement is a palindrome.
3. A palindrome needs matching letters on both sides, leaving at most one unpaired letter.
4. The first half is a permutation of the paired letters, giving the multinomial count.
5. Each of the 26 segment trees stores how many occurrences of that letter lie in a node's range, with lazy range-fill (0 or 1).
6. A `U a b` update queries the 26 counts on `[a, b]` and, for each letter with `cnt > 0`, assigns `1` to its sorted subrange and `0` to the rest of `[a, b]`.

| term | meaning |
|---|---|
| `segSum`, `segLazy` | 26 lazy-assign segment trees tracking per-letter counts |
| `oddGroups` | letters with an odd count in the range |
| `halfLength` | number of positions in one half of the palindrome |
| `factorials` | precomputed factorials modulo the modulus |
| `inverseFactorials` | precomputed inverse factorials modulo the modulus |

The table covers both the count formula and the update path.

A script trace for the sample ranges:

```
range itti: counts i=2 t=2, oddGroups=0, halfLength=2, 2!/(1!1!) = 2
range ha: counts h=1 a=1, oddGroups=2, answer 0
range intti after update: counts i=2 t=2 n=1, oddGroups=1, 2!/(1!1!) = 2
```

The trace reproduces all three sample answers.

## Code

**Input, scanner, and factorial tables.** All input is read once, and modular factorials are precomputed up to 50000.

```nim
{.push checks: off.}
{.passC: "-O3".}

const modulus = 106109099
const maxTextLength = 50000
const maxSegNodes = 131075
const flushBlockBytes = 1 shl 17

var inputData = readAll(stdin)
var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  result = newString(pos - startPos)
  for i in 0 ..< pos - startPos:
    result[i] = data[startPos + i]

proc powMod(baseValue: int64, exponentValue: int64): int64 =
  var powerResult: int64 = 1
  var power = baseValue mod modulus
  var remaining = exponentValue
  while remaining > 0:
    if (remaining and 1) == 1:
      powerResult = powerResult * power mod modulus
    power = power * power mod modulus
    remaining = remaining shr 1
  return powerResult

var factorials: array[maxTextLength + 1, int64]
var inverseFactorials: array[maxTextLength + 1, int64]
factorials[0] = 1
for lengthValue in 1 .. maxTextLength:
  factorials[lengthValue] = factorials[lengthValue - 1] * int64(lengthValue) mod modulus
inverseFactorials[maxTextLength] = powMod(factorials[maxTextLength], int64(modulus - 2))
for lengthValue in countdown(maxTextLength, 1):
  inverseFactorials[lengthValue - 1] = inverseFactorials[lengthValue] * int64(lengthValue) mod modulus
```

The modulus is prime, so Fermat's rule builds the inverse factorial table once.

**Lazy segment trees.** Twenty-six trees support range count, range assign, and final string reconstruction.

```nim
var segSum: array[26, array[maxSegNodes, int32]]
var segLazy: array[26, array[maxSegNodes, int8]]
var currentText = ""

proc buildTree(node: int, l: int, r: int) =
  for c in 0 .. 25:
    segLazy[c][node] = -1'i8
  if l == r:
    let ch = int(currentText[l]) - 97
    for c in 0 .. 25:
      segSum[c][node] = if c == ch: 1'i32 else: 0'i32
    return
  let mid = (l + r) shr 1
  let lc = node shl 1
  let rc = lc or 1
  buildTree(lc, l, mid)
  buildTree(rc, mid + 1, r)
  for c in 0 .. 25:
    segSum[c][node] = segSum[c][lc] + segSum[c][rc]

proc queryTree(c: int, node: int, l: int, r: int, ql: int, qr: int): int =
  let cur = int(segSum[c][node])
  if cur == 0:
    return 0
  if ql <= l and r <= qr:
    return cur
  if segLazy[c][node] == 1'i8 or cur == r - l + 1:
    let hi = if r < qr: r else: qr
    let lo = if l > ql: l else: ql
    return hi - lo + 1
  let mid = (l + r) shr 1
  var total = 0
  if ql <= mid:
    total += queryTree(c, node shl 1, l, mid, ql, qr)
  if qr > mid:
    total += queryTree(c, (node shl 1) or 1, mid + 1, r, ql, qr)
  return total

proc updateTree(c: int, node: int, l: int, r: int, ql: int, qr: int, val: int8) =
  if ql <= l and r <= qr:
    segLazy[c][node] = val
    segSum[c][node] = if val == 1'i8: int32(r - l + 1) else: 0'i32
    return
  let mid = (l + r) shr 1
  let lc = node shl 1
  let rc = lc or 1
  let lz = segLazy[c][node]
  if lz != -1'i8:
    segLazy[c][lc] = lz
    segLazy[c][rc] = lz
    segSum[c][lc] = if lz == 1'i8: int32(mid - l + 1) else: 0'i32
    segSum[c][rc] = if lz == 1'i8: int32(r - mid) else: 0'i32
    segLazy[c][node] = -1'i8
  if ql <= mid:
    updateTree(c, lc, l, mid, ql, qr, val)
  if qr > mid:
    updateTree(c, rc, mid + 1, r, ql, qr, val)
  segSum[c][node] = segSum[c][lc] + segSum[c][rc]

proc collectTree(c: int, node: int, l: int, r: int, ch: char) =
  let cur = int(segSum[c][node])
  if cur == 0:
    return
  if cur == r - l + 1:
    for i in l .. r:
      currentText[i] = ch
    return
  let mid = (l + r) shr 1
  collectTree(c, node shl 1, l, mid, ch)
  collectTree(c, (node shl 1) or 1, mid + 1, r, ch)
```

Empty (`cur == 0`) and full (`cur == r - l + 1`) nodes short-circuit both queries and final string collection.

**Query processing.** Each query reads all 26 counts, then either rewrites the sorted subranges or computes the palindrome count.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var letterCounts: array[26, int]

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  currentText = nextToken(inputData, scanPos)
  let textLen = currentText.len
  buildTree(1, 0, textLen - 1)
  let queryCount = nextInt(inputData, scanPos)
  for queryIndex in 0 ..< queryCount:
    let queryType = nextToken(inputData, scanPos)
    let leftIndex = nextInt(inputData, scanPos) - 1
    let rightIndex = nextInt(inputData, scanPos) - 1
    for c in 0 .. 25:
      letterCounts[c] = queryTree(c, 1, 0, textLen - 1, leftIndex, rightIndex)
    if queryType[0] == 'U':
      var pos = leftIndex
      for c in 0 .. 25:
        let cnt = letterCounts[c]
        if cnt > 0:
          if pos > leftIndex:
            updateTree(c, 1, 0, textLen - 1, leftIndex, pos - 1, 0'i8)
          updateTree(c, 1, 0, textLen - 1, pos, pos + cnt - 1, 1'i8)
          if pos + cnt <= rightIndex:
            updateTree(c, 1, 0, textLen - 1, pos + cnt, rightIndex, 0'i8)
          pos += cnt
    else:
      var oddGroups = 0
      for c in 0 .. 25:
        if (letterCounts[c] and 1) == 1:
          oddGroups += 1
      if oddGroups > 1:
        appendOutput("0\n")
      else:
        let halfLength = (rightIndex - leftIndex + 1) shr 1
        var answerValue = factorials[halfLength]
        for c in 0 .. 25:
          answerValue = answerValue * inverseFactorials[letterCounts[c] shr 1] mod modulus
        appendOutput($answerValue)
        outputBuffer.add '\n'
  for c in 0 .. 25:
    collectTree(c, 1, 0, textLen - 1, chr(97 + c))
  appendOutput(currentText)
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

Letters with count zero in `[leftIndex, rightIndex]` are already zero everywhere in that range and need no updates.

## Complexity

Each case builds 26 segment trees in `O(26 * |S|)` and processes each query in `O(26 * log |S|)`.

| phase | time | space |
|---|---|---|
| factorial setup | `O(max |S|)` | two tables |
| tree build and collect | `O(26 * |S|)` per case | `26 * 4 * |S|` nodes |
| query and update | `O(26 * log |S|)` per query | `26` counters |
| output | one line per query | block buffer |

| measure | Big O |
|---|---|
| time | `O(T * 26 * (|S| + N log |S|))` |
| space | `O(26 * |S|)` |

Using 26 lazy segment trees replaces `O(T * N * |S|)` linear scans with logarithmic range operations.
