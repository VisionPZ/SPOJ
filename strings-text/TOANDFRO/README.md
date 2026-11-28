# TOANDFRO — To and Fro (SPOJ)

<https://www.spoj.com/problems/TOANDFRO/>

## Problem

Given a column count and a zigzag-encoded string, recover the original message by reading down the columns of the rectangle.

Input repeats pairs of a positive integer column count `c` and a lowercase ciphertext string, stopping at `0`. Output prints one decoded message per line.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| columns `c` | `2 <= c <= 20` |
| string length `L` | at most 200 |
| sentinel | `0` |
| judge limits | 1 s, 1536 MB |

Each ciphertext maps back to a rectangular grid of `L / c` rows.

Sample in, sample out:

```
5
toioynnkpheleaigshareconhtomesnlewx
3
ttyohhieneesiaabss
0
```

```
theresnoplacelikehomeonasnowynightx
thisistheeasyoneab
```

## Idea

Compute each character's grid slot with index arithmetic instead of building a 2D table, like reading seats row by row along a switchback theater aisle.

The algorithm is direct coordinate indexing over the single input buffer. Each character costs constant time because row parity reverses odd rows in place.

Allocating row strings and reversing odd slices copies every row twice before reading columns.

## Why It Works

Two facts carry the index mapping.

1. A string of length `L` across `c` columns fills `r = L / c` complete rows.
2. Even rows (`0, 2, 4, ...`) run left to right (`colIdx`), while odd rows (`1, 3, 5, ...`) run right to left (`c - 1 - colIdx`).

This table lists the index formula terms.

| term | meaning |
|---|---|
| `rowIdx * colCount` | start offset of row `rowIdx` inside the token |
| `colIdx` | column offset on even rows |
| `colCount - 1 - colIdx` | mirrored column offset on odd rows |

Check the sample `3` columns on `ttyohhieneesiaabss` (6 rows of 3 letters):

```
row 0 (even): t t y
row 1 (odd) : o h h  -> reversed: h h o
row 2 (even): i e n
row 3 (odd) : e e s  -> reversed: s e e
row 4 (even): i a a
row 5 (odd) : b s s  -> reversed: s s b
columns 0..2: "thisis" + "theeas" + "yoneab" = "thisistheeasyoneab"
```

Walking `colIdx` in the outer loop and `rowIdx` in the inner loop appends decoded letters straight into the output buffer.

## Code

**Constants.** ASCII offset `48` converts digit bytes, and `flushBlockBytes` bounds buffered output at 128 KiB.

```nim
const firstDigitValue = 48
const flushBlockBytes = 1 shl 17
```

Named constants keep the scanner and output flush self-documenting.

**Token bounds scanner.** Reading start and end indices avoids allocating a new string for every ciphertext.

```nim
proc nextTokenBounds(inputData: string, scanPos: var int, tokenStart, tokenEnd: var int) =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] > ' ':
    scanPos = scanPos + 1
  tokenEnd = scanPos
```

Skipping characters at or below space handles blank lines or extra whitespace between cases without desyncing.

**Decoder loop.** Each column walks all rows and picks the forward or reversed slot by row parity.

```nim
var scanPos = 0
var outputBuffer = ""
while true:
  let colCount = nextInt(inputData, scanPos)
  if colCount == 0:
    break
  var tokenStart = 0
  var tokenEnd = 0
  nextTokenBounds(inputData, scanPos, tokenStart, tokenEnd)
  let rowCount = (tokenEnd - tokenStart) div colCount
  for colIdx in 0 ..< colCount:
    for rowIdx in 0 ..< rowCount:
      let offsetInRow = if (rowIdx and 1) == 0: colIdx else: colCount - 1 - colIdx
      outputBuffer.add inputData[tokenStart + rowIdx * colCount + offsetInRow]
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Using `(rowIdx and 1) == 0` tests parity without division, and `tokenStart` indexes directly into `inputData`.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| decode per case | one read and write per character | constant extra |
| output write | one write per 128 KiB block | 128 KiB |
| total, across `L` characters | `O(L)` | `O(input bytes)` |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(L)` total over all characters |
| space | `O(input bytes)` |

Building a 2D array per case uses `O(L)` temporary allocations per test, whereas index arithmetic decodes directly from the input buffer.
