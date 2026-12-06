# RETRO — Retrovirus (SPOJ)

<https://www.spoj.com/problems/RETRO/>

## Problem

Two RNA strands share a length. A query asks how many positions match between one segment of the first strand and one segment of the second strand. Answer every query in input order.

The input gives `strandLength`, two strings of that length, then `queryCount`, then one triple per query. Each triple holds `X`, `Y`, and `L`: compare `L` characters starting at position `X` in the first strand with `L` characters starting at position `Y` in the second strand. Positions start at one. Print one match count per line.

| item | bound |
|---|---|
| `strandLength` | 1 to 1000 |
| `queryCount` | 1 to 1000000 |
| query region | fits inside both strands |
| judge limit | 500 ms, 1536 MB |

The query count drives the design, since each answer must be produced in constant time.

Sample input:

```
7
AUGCAAG
GGAUGCG
2
1 3 4
6 1 2
```

Sample output:

```
4
1
```

## Idea

Counting a segment repeats work across queries, like recounting the same shelf for every visitor. Build a suffix-match table once: each cell stores matches from its two positions to the ends. A query subtracts the score after its segment from the score at its start. Direct counting costs O(L) per query, while the subtraction costs O(1). Precomputation costs O(N²) once, which pays off for a million queries.

A million queries also make input and output the real budget. Read stdin in large blocks, write answers in 256 KiB blocks, and keep each table cell in two bytes. Those three choices set the constant factor of an O(N² + Q) program.

## Why It Works

1. A cell of `similarityTable` counts matches of the two suffixes beginning at those positions.
2. A matching pair contributes one at the current cell and nothing more; a mismatch contributes zero.
3. The suffix score at `(i, j)` equals the current match bit plus the suffix score at `(i + 1, j + 1)`.
4. Matches inside a segment equal the full suffix score minus the suffix score beyond the segment.
5. Both endpoints use zero-based offsets, so `firstStart` is `X - 1` and `secondStart` is `Y - 1`.
6. A cell counts at most `strandLength` matches, so a two-byte cell cannot overflow for N ≤ 1000.

| term | meaning |
|---|---|
| `similarityTable` | suffix match counts for every pair of positions |
| `rowWidth` | stride of one row, `strandLength + 1` |
| `fullScore` | suffix score at the segment start |
| `tailScore` | suffix score beyond the segment |
| `matchValue` | one for equal nucleotides, zero otherwise |
| `answerText` | precomputed decimal text for every legal answer |

A worked trace from the sample follows.

```
first strand   A U G C A A G
second strand  G G A U G C G
query          1 3 4
firstStart     0
secondStart    2
fullScore      similarityTable[0][2] = 4
tailScore      similarityTable[4][6] = 0
answer         4 - 0 = 4
```

The same table gives query two as `similarityTable[5][0] - similarityTable[7][2] = 1 - 0 = 1`.

## Code

**Input scanner.** One block size for reading, one for writing, and a hand digit scanner.

```nim
const readBlockBytes = 1 shl 20
const flushBlockBytes = 1 shl 18

proc nextInt(data: string, pos: var int): int {.inline.} =
  var scan = pos
  while data[scan] <= ' ':
    inc scan
  var value = 0
  while data[scan] >= '0' and data[scan] <= '9':
    value = value * 10 + int(data[scan]) - 48
    inc scan
  pos = scan
  result = value
```

`nextInt` skips whitespace, then reads digits until the first non-digit.
Each token costs one pass over its digits and allocates nothing.
No per-token strings are created.

**Bulk input.** The whole of stdin lands in one buffer, read in 1 MiB blocks.

```nim
var inputData = newString(readBlockBytes)
var inputLength = 0
while true:
  if inputData.len - inputLength < readBlockBytes:
    var grownLength = inputData.len * 2
    if grownLength - inputLength < readBlockBytes:
      grownLength = inputLength + readBlockBytes
    inputData.setLen(grownLength)
  let grabbed = readBuffer(stdin, addr inputData[inputLength], inputData.len - inputLength)
  if grabbed <= 0:
    break
  inputLength += grabbed
inputData.setLen(inputLength)
inputData.add '\n'
```

`readBuffer` exists in Nim 0.19.4 and fills raw bytes without a line loop.
The buffer doubles, so a 12 MB input is copied per doubling, not per block.
The final newline is a sentinel that stops the scanner inside the buffer.

**Strand offsets and suffix table.** Both strands stay as byte ranges, and the table is filled from the end backwards.

```nim
var scanPos = 0
let strandLength = nextInt(inputData, scanPos)
while inputData[scanPos] <= ' ':
  inc scanPos
let firstStrandStart = scanPos
scanPos += strandLength
while inputData[scanPos] <= ' ':
  inc scanPos
let secondStrandStart = scanPos
scanPos += strandLength
let queryCount = nextInt(inputData, scanPos)

let rowWidth = strandLength + 1
var similarityTable = newSeq[uint16](rowWidth * rowWidth)
var firstIndex = strandLength - 1
while firstIndex >= 0:
  let rowBase = firstIndex * rowWidth
  let nextRowBase = rowBase + rowWidth
  let firstNucleotide = inputData[firstStrandStart + firstIndex]
  var secondIndex = strandLength - 1
  while secondIndex >= 0:
    var matchValue = 0'u16
    if firstNucleotide == inputData[secondStrandStart + secondIndex]:
      matchValue = 1
    similarityTable[rowBase + secondIndex] =
      matchValue + similarityTable[nextRowBase + secondIndex + 1]
    dec secondIndex
  dec firstIndex
```

Whitespace skipping makes CRLF and extra spaces harmless.
The last row and column stay zero by allocation.
The first nucleotide is hoisted out of the inner loop, so each cell costs one comparison and one addition.
`uint16` holds every score up to 1000, which keeps the table at 2 MB.

**Query answers.** Each query reads three integers and writes one difference.

```nim
var answerText = newSeq[string](strandLength + 1)
for value in 0 .. strandLength:
  answerText[value] = $(value) & "\n"

var outputBuffer = ""
for queryIndex in 0 .. queryCount - 1:
  let firstStart = nextInt(inputData, scanPos) - 1
  let secondStart = nextInt(inputData, scanPos) - 1
  let regionLength = nextInt(inputData, scanPos)
  let fullScore = int(similarityTable[firstStart * rowWidth + secondStart])
  let tailScore = int(similarityTable[(firstStart + regionLength) * rowWidth + secondStart + regionLength])
  outputBuffer.add answerText[fullScore - tailScore]
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

stdout.write outputBuffer
```

`regionLength` advances both positions past the segment.
Two table reads and one subtraction answer each query.
`answerText` holds the finished line for every answer, so the loop formats nothing.
The buffer flushes at 256 KiB and once more at the end.

## Complexity

Precomputation runs once; queries run a million times.

| phase | time | space |
|---|---|---|
| input read | one pass over stdin in 1 MiB blocks | one growing byte buffer |
| suffix table | one step per position pair | 2-byte cells, 2 MB |
| queries | two reads per query | precomputed answer text |
| output | one write per 256 KiB block | 256 KiB buffer |

| measure | Big O |
|---|---|
| time | O(N² + Q) |
| space | O(N²) |

Scanning `L` characters per query costs O(Q·N), while the suffix table answers each query in O(1). The table costs square space, yet N never exceeds 1000.
