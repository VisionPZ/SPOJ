# CPRMT — Common Permutation (SPOJ)

<https://www.spoj.com/problems/CPRMT/>

## Problem

Two lowercase strings are given. Build the longest word using letters found in both strings, counting each letter no more often than in either string. Print the alphabetically first word among all valid answers.

The input has no case count. Each pair of consecutive lines forms one case. Each line holds a lowercase string of at most 1000 letters. Print one answer line per pair.

| item | bound |
|---|---|
| string length | at most 1000 lowercase letters |
| pair count | until end of input |
| answer order | alphabetical |
| judge limit | 1000 ms |

The longest common word uses the smaller supply of every letter.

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

Think of two boxes of letter tiles and keep the smaller stack of each letter, like making one sandwich from whatever both kitchens have.

The algorithm counts letters in each string and keeps a 26-bit mask of the letters it has seen. It then writes each letter present in both masks in alphabetical order as many times as the smaller count. Counting costs one pass over each string and one short pass over the shared letters per pair. Trying all permutations or all subsequences would take exponential time.

Counting letters turns the permutation rule into a simple minimum per letter.

## Why It Works

1. A permutation of the answer is a subsequence of a string exactly when that string contains enough copies of every letter.
2. The order of letters inside the answer does not matter, since any permutation may be chosen.
3. The longest valid answer uses min(count in first, count in second) copies of each letter.
4. Writing those letters from a to z gives the alphabetically first answer.

| term | meaning |
|---|---|
| `firstLetterCounts` | how many times each letter appears in the first string |
| `secondLetterCounts` | how many times each letter appears in the second string |
| `firstLetterMask` | one bit set for each letter the first string contains |
| `secondLetterMask` | one bit set for each letter the second string contains |
| `sharedMask` | bits set only for letters both strings contain |
| `sharedCount` | the smaller of the two counts for one letter |

The table shows that one count pair and one shared bit decide each output character.

A trace for the first sample pair:

```
letter a_count b_count shared
e      1       1       1
```

Letters p, r, t, y appear only in the first word and w, o, m, n only in the second, so those bits are cleared from the other mask. The shared count for e is one, so the answer for that pair is e.

## Code

**Input and buffering.** All input is read in 1 MiB chunks, and output is held in one block buffer.

```nim
const flushBlockBytes = 1 shl 17
const readChunkBytes = 1 shl 20

var inputData = newString(0)
var readChunk = newString(readChunkBytes)
while true:
  let bytesRead = stdin.readBuffer(addr readChunk[0], readChunk.len)
  if bytesRead <= 0:
    break
  readChunk.setLen bytesRead
  inputData.add readChunk
  readChunk.setLen readChunkBytes

var outputBuffer = ""
```

The reader stops at end of input because no case count exists.
Chunks leave the whole file in one string, so the scan never splits a word.
The buffer flushes after 128 KiB, then once more at the end.

**Pair processing.** Each pair counts its two words, then writes the shared letters from the mask.

```nim
var firstLetterCounts: array[26, int]
var secondLetterCounts: array[26, int]
var firstLetterMask = 0
var secondLetterMask = 0
var scanPos = 0
var pairPosition = 0

while scanPos < inputData.len:
  while scanPos < inputData.len and (inputData[scanPos] < 'a' or inputData[scanPos] > 'z'):
    scanPos += 1
  if scanPos >= inputData.len:
    break
  if pairPosition == 0:
    while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
      let letterIndex = int(inputData[scanPos]) - 97
      firstLetterCounts[letterIndex] += 1
      firstLetterMask = firstLetterMask or (1 shl letterIndex)
      scanPos += 1
    pairPosition = 1
  else:
    while scanPos < inputData.len and inputData[scanPos] >= 'a' and inputData[scanPos] <= 'z':
      let letterIndex = int(inputData[scanPos]) - 97
      secondLetterCounts[letterIndex] += 1
      secondLetterMask = secondLetterMask or (1 shl letterIndex)
      scanPos += 1
    var sharedMask = firstLetterMask and secondLetterMask
    while sharedMask != 0:
      let lowBit = sharedMask and (-sharedMask)
      let letterIndex = countTrailingZeroBits(lowBit)
      let sharedCount = min(firstLetterCounts[letterIndex], secondLetterCounts[letterIndex])
      for repeatIndex in 0 ..< sharedCount:
        outputBuffer.add chr(97 + letterIndex)
      sharedMask = sharedMask xor lowBit
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
    var touchedMask = firstLetterMask or secondLetterMask
    while touchedMask != 0:
      let lowBit = touchedMask and (-touchedMask)
      let letterIndex = countTrailingZeroBits(lowBit)
      firstLetterCounts[letterIndex] = 0
      secondLetterCounts[letterIndex] = 0
      touchedMask = touchedMask xor lowBit
    firstLetterMask = 0
    secondLetterMask = 0
    pairPosition = 0

stdout.write outputBuffer
outputBuffer.setLen 0
```

The scan groups consecutive lowercase letters into one word.
Whitespace-only lines are skipped, so the trailing blank in the sample is harmless.
`countTrailingZeroBits` always takes the lowest set bit, so shared letters leave the mask from a to z.
Only the letters that appeared are cleared before the next pair starts.
Each pair costs one pass over its letters plus one pass over its shared letters.

## Complexity

The work is one pass over the input letters plus one short pass over the shared letters of each pair.

| phase | time | space |
|---|---|---|
| input read | one pass over all bytes | one input string |
| pair answer | one pass over letters plus one pass over shared letters | two arrays of 26 counts and two masks |
| output | one line per pair | block buffer |

The phase table shows that output size sets the total cost for long inputs.

| measure | Big O |
|---|---|
| time | O(total letters + 26 times pairs) |
| space | O(total letters) |

Trying permutations would take factorial time, while counting letters stays linear.
