# CPRMT — Common Permutation (SPOJ)

<https://www.spoj.com/problems/CPRMT/>

## Problem

Each case is a pair of lines. From both lines together, print the longest word that can be spelled with letters of either line, taking no letter more often than the smaller supply allows, and among all such words print the alphabetically first one.

The input has no case count. Lines are read until end of input, and each two consecutive lines form one case. A line holds at most 1000 lowercase letters, and a line may be empty. Print one answer line per complete pair, in the same order. An empty pair answer is an empty line.

| item | bound |
|---|---|
| line length | 0 to 1000 lowercase letters |
| pair count | unbounded, ends at end of input |
| answer order | alphabetical |
| judge limit | 1000 ms |

The smaller supply of each letter decides the answer.

Sample input:

```
pretty
women
walking
down
the
street
```

Sample output:

```
e
nw
et
```

## Idea

Order is free, so only the letter counts matter: keep the smaller stack of each letter, like two kitchens pooling the ingredients they both hold.

The program counts each line into 26 slots, takes the smaller count per letter, then writes the letters from a to z. A line read is one pass over its bytes and one short pass over 26 slots. Enumerating permutations would cost factorial time for no benefit.

Counting turns a word-building puzzle into a per-letter minimum.

## Why It Works

1. A word can be built from a line exactly when the line holds at least as many copies of every letter.
2. Any letter order is allowed, so the counts alone decide which words are legal.
3. The longest legal word takes `min(firstLetterCounts[letterIndex], secondLetterCounts[letterIndex])` copies of each letter.
4. Writing those copies from `a` to `z` gives the alphabetically first longest word.

| term | meaning |
|---|---|
| `firstLetterCounts` | copies of each letter in the first line of the pair |
| `secondLetterCounts` | copies of each letter in the second line of the pair |
| `sharedCount` | the smaller of the two counts for one letter |
| `letterOffset` | the slot index of a byte, its letter code minus `firstLetterCode` |
| `pairPhase` | 0 while the first line is due, 1 while the second line is due |
| `contentEnd` | the line end after a trailing carriage return is removed |

One pair of counts and one minimum decide every output character.

A worked trace for the pair `aabbc` and `abbcc`:

| letter | first | second | kept | used |
|---|---|---|---|---|
| a | 2 | 1 | 1 | yes |
| b | 2 | 2 | 2 | yes |
| c | 1 | 2 | 1 | yes |

The kept column reads 1, 2, 1, so the answer is `abbc`. Letters missing from either line keep zero copies and never reach the output.

## Code

**Constants, bulk read, output buffer.** The whole file lands in one string, sized by doubling, and output collects in one block buffer.

```nim
{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 17
const initialBufferBytes = 1 shl 16
const letterCount = 26
const firstLetterCode = 97

var inputData = newString(initialBufferBytes)
var inputLength = 0
while true:
  if inputLength == inputData.len:
    inputData.setLen inputData.len * 2
  let bytesRead = stdin.readBuffer(addr inputData[inputLength], inputData.len - inputLength)
  if bytesRead <= 0:
    break
  inputLength += bytesRead
inputData.setLen inputLength

var outputBuffer = ""
```

Doubling keeps the read linear, so a large file costs one pass. `readBuffer` returns 0 at end of input, which ends the loop without a case count. The buffer is flushed in 128 KiB blocks below.

**Line walk.** Bytes are split on `\n`, a trailing `\r` is dropped, and an empty line stays a line.

```nim
if inputLength > 0:
  let inputBytes = cast[ptr UncheckedArray[char]](addr inputData[0])
  var firstLetterCounts: array[letterCount, int]
  var secondLetterCounts: array[letterCount, int]
  var pairPhase = 0
  var scanPos = 0
  while scanPos <= inputLength:
    var lineEnd = scanPos
    while lineEnd < inputLength and inputBytes[lineEnd] != '\n':
      lineEnd += 1
    if lineEnd == inputLength and scanPos == inputLength:
      break
    var contentEnd = lineEnd
    if contentEnd > scanPos and inputBytes[contentEnd - 1] == '\r':
      contentEnd -= 1
```

`UncheckedArray` reads a byte by index with no bounds test. A line ends at the next newline or at end of file, so the last line needs no trailing newline. A blank line leaves `contentEnd` equal to `scanPos`, which counts zero letters and keeps the pair count correct.

**Count, answer, flush.** Each line fills one count array, and a second line closes the pair.

```nim
    if pairPhase == 0:
      for letterIndex in 0 ..< letterCount:
        firstLetterCounts[letterIndex] = 0
      for position in scanPos ..< contentEnd:
        let letterOffset = int(inputBytes[position]) - firstLetterCode
        if letterOffset >= 0 and letterOffset < letterCount:
          firstLetterCounts[letterOffset] += 1
      pairPhase = 1
    else:
      for letterIndex in 0 ..< letterCount:
        secondLetterCounts[letterIndex] = 0
      for position in scanPos ..< contentEnd:
        let letterOffset = int(inputBytes[position]) - firstLetterCode
        if letterOffset >= 0 and letterOffset < letterCount:
          secondLetterCounts[letterOffset] += 1
      for letterIndex in 0 ..< letterCount:
        let sharedCount = min(firstLetterCounts[letterIndex], secondLetterCounts[letterIndex])
        for repeatIndex in 0 ..< sharedCount:
          outputBuffer.add chr(firstLetterCode + letterIndex)
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
      pairPhase = 0
    scanPos = lineEnd + 1
```

The slot test skips bytes outside `a` to `z`, so a stray carriage return or space cannot pollute a count. The 26 slots are cleared per line, which costs 26 steps against at most 1000 counted letters. `pairPhase` returns to 0, so the next line starts a fresh pair.

**Final flush.** One write releases the tail of the output.

```nim
stdout.write outputBuffer
```

The last block is short because the loop already flushed every 128 KiB. The program never writes inside the per-letter loop, so the write cost stays near one pass over the output.

## Complexity

Each byte is read once and counted once, and each pair pays one fixed pass over 26 slots.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | one input string |
| line count | one step per byte | two arrays of 26 counters |
| answer write | one step per output byte | one 128 KiB block buffer |

The table shows that input plus output bytes set the total cost.

| measure | Big O |
|---|---|
| time | O(total bytes + 26 times pairs) |
| space | O(total bytes) |

Trying every permutation of a line would cost factorial time, while counting letters stays linear.
