# EIGHT — Eight Directions Crossword (SPOJ)

https://www.spoj.com/problems/EIGHT/

## Problem

You are given an N by N grid of lowercase English letters and a target word W.
Count how many ways W appears as a subsequence along any row, column, or diagonal.
Letters may be skipped along a line, and all eight directions count separately.

Input starts with an integer N and the target word W, separated by a space.
The next N lines each contain N lowercase English letters for one row of the grid.
Output a single non-negative integer giving the total number of ways.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Grid size N | 2 to 1000 |
| Word length M | 2 to 10 |
| Characters | Lowercase English letters `a` to `z` |
| Answer range | Fits in signed 64-bit integer |
| Time limit | 107 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
8 silba
siolobba
oooaoooo
oooboooo
aooooooo
oboloooo
oolooooo
oooioooo
ooossooo
```

Sample output:

```
4
```

## Idea

Scanning in all eight directions is the same as scanning four line families in two word orders.
Reading W forward matches right, down, down-right, and down-left lines.
Reading W in reverse matches left, up, up-left, and up-right lines.

For each line, dynamic programming counts how many subsequences match every prefix of W.
We remap the distinct letters of W to compact IDs from 0 to `alphaSize - 1`.
We also record bitmasks and letter counts so impossible lines are skipped before any DP runs.

## Why It Works

1. Every horizontal, vertical, main-diagonal, and anti-diagonal line holds two opposite directions.
   Reversing the target word turns each backward scan into a forward scan along the same line.
2. When W is a palindrome, the forward and backward counts on every line are equal.
   We run only the forward pass and double the final sum at the end.
3. Updating prefix positions in descending order prevents a single grid cell from matching two positions at once.
   Thus each cell is used at most once in any counted subsequence.
4. Any line missing a required letter or lacking enough copies of a letter yields zero ways.
   Checking `rowMask`, `colMask`, `mainMask`, `antiMask`, and letter counts skips those lines safely.
5. Every grid cell is non-negative in contribution, and the final answer fits in signed `int64`.
   If an intermediate prefix count `dp[k]` overflows `uint64`, no matching suffix can follow it on that line.
   Otherwise that suffix would push the true answer past `2^63 - 1`, breaking the problem guarantee.
6. Using `uint64` gives defined modular arithmetic and cannot corrupt any prefix state that reaches `dp[wordLen]`.
7. Padding each grid row to stride 1003 avoids power-of-two cache aliasing during column and diagonal traversals.

This table defines the main symbols used in the implementation.

| Term | Meaning |
| --- | --- |
| `alphaSize` | Number of distinct letters in the target word |
| `fullMask` | Bitmask with the lowest `alphaSize` bits set |
| `mainIdx` | Main diagonal index `gridSize - 1 + row - col` |
| `antiIdx` | Anti-diagonal index `row + col` |
| `fwdPos`, `bwdPos` | Descending 1-based match positions per letter ID |
| `dpFwd`, `dpBwd` | Prefix subsequence counts for forward and reverse W |

On the third sample (`8 silba`), row 0 (`siolobba`) yields 2 ways using either `b`.
Column 3 read upward gives 1 way, and the anti-diagonal from `(7,4)` up-left gives 1 way.
All other lines miss a letter of `silba` and are skipped, giving a total of 4.

## Code

Character remapping, palindrome detection, and descending match tables:

```nim
  var alphaSize = 0
  var wordIds: array[MaxWordLen, int]
  for pos in 0 ..< wordLen:
    let letter = int(wordChars[pos])
    if charMap[letter] == 255'u8:
      charMap[letter] = uint8(alphaSize)
      inc alphaSize
    let cid = int(charMap[letter])
    wordIds[pos] = cid
    inc wordFreq[cid]

  var isPalindrome = true
  for pos in 0 ..< (wordLen div 2):
    if wordIds[pos] != wordIds[wordLen - 1 - pos]:
      isPalindrome = false
      break

  for pos in countdown(wordLen - 1, 0):
    let fwdId = wordIds[pos]
    fwdPos[fwdId][fwdCount[fwdId]] = pos + 1
    inc fwdCount[fwdId]
    fwdSingle[fwdId] = pos + 1

    let bwdId = wordIds[wordLen - 1 - pos]
    bwdPos[bwdId][bwdCount[bwdId]] = pos + 1
    inc bwdCount[bwdId]
    bwdSingle[bwdId] = pos + 1
```

Irrelevant letters keep map value 255 and are ignored during every DP loop.
Descending loops guarantee each cell extends each prior prefix length at most once.

Grid parsing with per-line bitmask and frequency tracking:

```nim
  for row in 0 ..< gridSize:
    var rMask: uint16 = 0
    for col in 0 ..< gridSize:
      while cursor < inputLen and (inputData[cursor] < 'a' or inputData[cursor] > 'z'):
        inc cursor
      let mapped = charMap[ord(inputData[cursor]) - ord('a')]
      inc cursor
      grid[row][col] = mapped
      if int(mapped) < alphaSize:
        let cid = int(mapped)
        let bit = uint16(1 shl cid)
        rMask = rMask or bit
        colMask[col] = colMask[col] or bit
        let mainIdx = mainOffset + row - col
        let antiIdx = row + col
        mainMask[mainIdx] = mainMask[mainIdx] or bit
        antiMask[antiIdx] = antiMask[antiIdx] or bit
        inc totalCharCount[cid]
        if needFreqCheck:
          inc rowCount[row][cid]
          inc colCount[col][cid]
          inc mainCount[mainIdx][cid]
          inc antiCount[antiIdx][cid]
    rowMask[row] = rMask
```

Skipping bytes outside `'a'..'z'` handles blank lines, spaces, tabs, and CRLF line endings cleanly.
Per-line frequency arrays are updated only when some letter repeats in W.

Prefix DP update templates for distinct and repeated words:

```nim
  template updateDistinct(cid: int) =
    let fp = fwdSingle[cid]
    dpFwd[fp] = dpFwd[fp] + dpFwd[fp - 1]
    if not isPalindrome:
      let bp = bwdSingle[cid]
      dpBwd[bp] = dpBwd[bp] + dpBwd[bp - 1]

  template updateGeneral(cid: int) =
    for k in 0 ..< fwdCount[cid]:
      let fp = fwdPos[cid][k]
      dpFwd[fp] = dpFwd[fp] + dpFwd[fp - 1]
    if not isPalindrome:
      for k in 0 ..< bwdCount[cid]:
        let bp = bwdPos[cid][k]
        dpBwd[bp] = dpBwd[bp] + dpBwd[bp - 1]
```

Distinct words avoid an inner loop and update one slot per direction directly.
Repeated words iterate only over positions matching the current letter ID.

Buffered integer output writer:

```nim
proc writeUint64Line(value: uint64) =
  var digits: array[24, char]
  var length = 0
  var current = value
  if current == 0'u64:
    digits[0] = '0'
    length = 1
  else:
    while current > 0'u64:
      digits[length] = char(ord('0') + int(current mod 10'u64))
      current = current div 10'u64
      inc length
  if outLen + length + 1 > OutBufSize:
    flushOut()
  for idx in countdown(length - 1, 0):
    outBuf[outLen] = digits[idx]
    inc outLen
  outBuf[outLen] = '\n'
  inc outLen
```

Formatting digits directly into `outBuf` avoids string allocation and flushes once at exit.

## Complexity

Let N be the grid side length and M be the target word length (`M <= 10`).

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read and parse grid | O(N^2) | O(N^2) |
| Bitmasks and frequency tables | O(N^2) | O(N * M) |
| Row, column, and diagonal DP | O(N^2 * M) worst case | O(M) |
| Total | O(N^2 * M) | O(N^2 + N * M) |

Each grid cell belongs to four lines, so at most `4 * N^2` cells are scanned in the DP.
Static arrays avoid heap churn and keep the active DP state inside CPU registers.
