# AMR12I — Saruman of Many Colors (SPOJ)

<https://www.spoj.com/problems/AMR12I/>

## Problem

A row of N soldiers has a wanted color at each position. One pass repaints exactly K side-by-side soldiers with one color, and a later pass covers an earlier one. Find the fewest passes that produce the wanted row, or `-1` when the row cannot be produced.

Input starts with T, the number of cases. Each case gives N and K on one line, then a string of N lowercase color letters. Print one integer per case: the minimum pass count, or `-1`.

| item | bound |
|---|---|
| test cases T | 1 to 50 |
| soldiers N | 1 to 20000 |
| pass width K | 1 to N |
| colors | lowercase `a` to `z` |
| judge limit | 2000 ms, 1536 MB |

A pass must fit inside the row, so its start index is between 0 and N-K.

Sample input:

```
2
3 2
rgg
3 3
rgg
```

Sample output:

```
2
-1
```

## Idea

Think of peeling the last coat of paint off a fence. The final pass covers K neighbors, and nothing repaints them later, so those K soldiers must all want one color.

That rule gives the whole answer. Split the row into maximal runs, which are blocks of one repeated color. A run of L soldiers needs `ceil(L / K)` passes, because one pass settles at most K of them. If every run is shorter than K, no pass can be last, so the answer is `-1`. Otherwise the answer is the sum of `ceil(L / K)` over all runs.

The scan reads each soldier once, so a case costs O(N). A start-by-start search over pass orders costs O(N × K) or worse.

Takeaway: one run length per block, one ceiling per run.

## Why It Works

1. Take the last pass of any valid sequence. Nothing repaints its K soldiers afterward, so all K want one color.
2. Removing that pass frees its K soldiers. An earlier pass may paint them any color.
3. Repeat the removal. A pass can go when every soldier it still controls in its window wants one color.
4. A run of L equal soldiers needs at least `ceil(L / K)` passes. One removal clears at most K soldiers of that run.
5. A pass that spans two runs of one color must cross a run of another color. Those crossing soldiers must be removed first, so the spanning pass saves nothing.
6. If the longest run is shorter than K, no pass can be last, so the answer is `-1`.
7. A matching sequence exists. Pick a run of at least K and paint a K-block there last. Cut every run into K-chunks and sweep from both ends toward that block. Each chunk is one pass, so the total is the sum of the ceilings.

| term | meaning |
|---|---|
| L | length of one maximal run of equal colors |
| K | soldiers painted by one pass |
| `ceil(L / K)` | passes charged to that run |
| longest run below K | no last pass, answer `-1` |
| total | sum of `ceil(L / K)` over all runs |

The table reduces the target string to its run lengths.

A script trace of four targets follows, with the runs and their charges.

| case | runs | passes per run | total | verdict |
|---|---|---|---|---|
| `rgggr`, K = 3 | r:1, g:3, r:1 | 1, 1, 1 | 3 | `3` |
| `aaab`, K = 2 | a:3, b:1 | 2, 1 | 3 | `3` |
| `abab`, K = 2 | a:1, b:1, a:1, b:1 | 1 each, no run reaches K | - | `-1` |
| `aaabbbbaaa`, K = 4 | a:3, b:4, a:3 | 1, 1, 1 | 3 | `3` |

When the longest run is below K the total is impossible, as the `abab` row shows.

The program bounds the scan with `colorLength`, the smaller of `soldierCount` and the color string length. A malformed case then cannot read past the string. A `strokeWidth` above the row length gives `-1` because no run reaches K.

## Code

**Input buffer.** The program reads all of stdin once and doubles the buffer when it fills.

```nim
const flushBlockBytes = 1 shl 17
const startingInputBytes = 1 shl 16

proc readAllInput(): string =
  var capacity = startingInputBytes
  var buffer = newString(capacity)
  var used = 0
  while true:
    if used == capacity:
      capacity = capacity * 2
      buffer.setLen(capacity)
    let bytesRead = readBuffer(stdin, addr buffer[used], capacity - used)
    if bytesRead <= 0:
      break
    used += bytesRead
  buffer.setLen(used)
  return buffer
```

`startingInputBytes` is the first capacity. `readBuffer` returns zero at end of file. `capacity` doubles, so the total copy work stays linear.

**Scanners.** One position walks the shared input buffer, and one integer or one color word comes out per call.

```nim
let inputData = readAllInput()
let inputLength = inputData.len
let colorCharacters = cast[ptr UncheckedArray[char]](cstring(inputData))
var scanPos = 0

proc nextInteger(): int =
  while scanPos < inputLength and (colorCharacters[scanPos] < '0' or colorCharacters[scanPos] > '9'):
    scanPos += 1
  var parsedValue = 0
  while scanPos < inputLength and colorCharacters[scanPos] >= '0' and colorCharacters[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int(colorCharacters[scanPos]) - 48
    scanPos += 1
  return parsedValue

proc nextColor(): string =
  while scanPos < inputLength and (colorCharacters[scanPos] == ' ' or colorCharacters[scanPos] == '\n' or colorCharacters[scanPos] == '\r' or colorCharacters[scanPos] == '\t'):
    scanPos += 1
  let colorStart = scanPos
  while scanPos < inputLength and colorCharacters[scanPos] != ' ' and colorCharacters[scanPos] != '\n' and colorCharacters[scanPos] != '\r' and colorCharacters[scanPos] != '\t':
    scanPos += 1
  return inputData[colorStart ..< scanPos]
```

`scanPos` advances once per byte. `colorCharacters` gives direct character access with no copy. `nextInteger` skips non-digits, so spaces and line breaks cost nothing extra. `nextColor` returns one color word.

**Output buffer.** Answers go into one block buffer, and the digits are written by hand.

```nim
var outputBuffer = newString(flushBlockBytes)
var outputLength = 0

proc flushOutput() =
  if outputLength > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLength)
    outputLength = 0

proc writeByte(writtenByte: char) =
  if outputLength == flushBlockBytes:
    flushOutput()
  outputBuffer[outputLength] = writtenByte
  outputLength += 1

proc writeInteger(writtenValue: int) =
  if writtenValue < 0:
    writeByte('-')
    writeInteger(-writtenValue)
    return
  if writtenValue >= 10:
    writeInteger(writtenValue div 10)
  writeByte(char(48 + writtenValue mod 10))
```

`outputBuffer` holds `flushBlockBytes` bytes. `writeByte` flushes a full block before it stores the next byte. `writeInteger` emits decimal digits without building a string. `flushOutput` sends the tail once at the end.

**Run scan.** Each maximal run is charged `ceil(L / K)` passes.

```nim
let testCount = nextInteger()
for testIndex in 0 .. testCount - 1:
  let soldierCount = nextInteger()
  let strokeWidth = nextInteger()
  let colorText = nextColor()
  let colorLength = min(soldierCount, colorText.len)
  var longestRun = 0
  var strokeCount = 0
  var runStart = 0
  while runStart < colorLength:
    var runEnd = runStart + 1
    while runEnd < colorLength and colorText[runEnd] == colorText[runStart]:
      runEnd += 1
    let runLength = runEnd - runStart
    if runLength > longestRun:
      longestRun = runLength
    strokeCount += (runLength + strokeWidth - 1) div strokeWidth
    runStart = runEnd
  if longestRun < strokeWidth:
    writeInteger(-1)
  else:
    writeInteger(strokeCount)
  writeByte('\n')
flushOutput()
```

`runEnd` finds the end of the current run. `runLength` feeds one ceiling charge into `strokeCount`. `longestRun` records the widest block. `longestRun < strokeWidth` prints `-1`.

## Complexity

Each soldier enters one run, so the scan is linear in the row length.

| phase | time | space |
|---|---|---|
| input read | O(total input bytes) | one input buffer |
| run scan | O(N) per case | O(1) extra |
| output | one line per case | one 128 KiB block |

| measure | Big O |
|---|---|
| time per case | O(N) |
| time for all cases | O(sum of N) |
| extra space | O(1) |

A search over pass orders costs O(N × K) per case. The run scan touches each soldier once.
