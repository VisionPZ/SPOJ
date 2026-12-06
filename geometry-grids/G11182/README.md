# G11182 — CRUZ Grado 11 (SPOJ)

<https://www.spoj.com/problems/G11182/>

## Problem

Draw double leading word crosses from lines holding four uppercase words. Each pair crosses at its earliest shared letter, with the two horizontal words on one line.

Input is a series of lines with four words, ended by a line holding a single #. For every line, print the four words in input order with single spaces, then draw the two vertical words around one shared baseline. Exactly three spaces separate the two horizontal words, and one blank line closes every output set. When either pair shares no letter, print Unable to make two crosses instead of the drawing.

The bounds that shape the drawing:

| item | bound |
|---|---|
| words per line | 4 |
| letters per word | 1 to 10 uppercase |
| input lines | until a line holding a single # |
| source limit | 50000 bytes |
| judge limit | 1000 ms, 1536 MB |

The ten-letter word length bounds every printed row.

Sample input:

```text
MATCHES CHEESECAKE PICNIC EXCUSES
PEANUT BANANA VACUUM GREEDY
#
```

Sample output:

```text
MATCHES CHEESECAKE PICNIC EXCUSES
 C
 H
 E
 E
 S
 E          E
 C          X
MATCHES   PICNIC
 K          U
 E          S
            E
            S

PEANUT BANANA VACUUM GREEDY
Unable to make two crosses

```

The empty line after the last row closes the final output set.

## Idea

Picture each vertical word as a ribbon hanging from a hook, with the shared letter at hook height. Two hooks share one horizontal baseline. The leading cross is the earliest horizontal letter found in the vertical word, paired with its earliest position there. A nested scan finds that pair, then the drawing prints letters above, on, and below the baseline. Trying every alignment would draw many invalid crosses. Find two leading pairs, then paint two letter columns on one baseline.

## Why It Works

1. The outer scan walks the horizontal letters from the left.
2. The inner scan takes the first occurrence of that letter in the vertical word.
3. The second column starts three cells after the first horizontal word.
4. Letters before the shared index sit above the baseline, and later letters sit below.
5. A missing shared letter makes the crosses impossible, so the message replaces the drawing.
6. A blank line after each set keeps consecutive output sets separated.

The names below drive the cross search and painting:

| term | meaning |
|---|---|
| `findCrossIndex` | returns the leading shared position pair |
| `firstCross` | first word pair and their shared cell |
| `secondCross` | second word pair and their shared cell |
| `firstColumn` | column of the first vertical word |
| `rightColumn` | column of the second vertical word |
| `aboveCount` | rows painted above the baseline |
| `belowCount` | rows painted below the baseline |

These values fix both vertical columns and the row counts.

A script trace from the generator:

```
cross 1: (1, 7) letter A
cross 2: (2, 2) letter C
line row: 'MATCHES   PICNIC'
hang 1 above (top to line): CHEESEC
hang 1 below the line: KE
hang 2 above: EX  below: USES
```

The trace places CHEESEC above and KE below at column 1, matching the sample drawing.

## Code

**Bulk input and buffered output.** One read fills `inputData`; one buffer holds output until 128 KiB.

```nim
{.push checks: off.}
{.passC: "-O3".}

import strutils

const flushBlockBytes = 1 shl 17
const rowCells = 128

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The whole stream is read once, so a line read does not repeat.
The buffer flushes only after 128 KiB of text.
The final flush after the driver writes the remainder.

**Leading cross search.** The nested scan returns the first shared cell and (-1, -1) when there is none.

```nim
proc findCrossIndex(horizontalWord: string, verticalWord: string): (int, int) =
  var horizontalIndex = 0
  while horizontalIndex < horizontalWord.len:
    var verticalIndex = 0
    while verticalIndex < verticalWord.len:
      if horizontalWord[horizontalIndex] == verticalWord[verticalIndex]:
        return (horizontalIndex, verticalIndex)
      verticalIndex += 1
    horizontalIndex += 1
  return (-1, -1)
```

The outer loop fixes the horizontal index.
The inner loop fixes the vertical index.
Returning at the first match gives the leading cell.

**Row painting.** A zero character marks an absent word, and trailing spaces never print.

```nim
proc appendCrossRow(leftColumn: int, leftCharacter: char, rightColumn: int, rightCharacter: char) =
  var row = repeat(' ', rowCells)
  var lastColumn = -1
  if leftCharacter != chr(0):
    row[leftColumn] = leftCharacter
    lastColumn = leftColumn
  if rightCharacter != chr(0):
    row[rightColumn] = rightCharacter
    if rightColumn > lastColumn:
      lastColumn = rightColumn
  if lastColumn >= 0:
    appendOutput(row[0 .. lastColumn])
  appendOutput("\n")
```

`appendCrossRow` writes one drawing row.
A zero character means the word has no letter on that row.
Only the cells up to the last painted column leave the buffer.

**Word echo, placement, and drawing.** Four words print with single spaces, then both columns paint on one baseline.

```nim
var scanPos = 0
while scanPos < inputData.len:
  var lineStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] != '\n':
    scanPos += 1
  var lineEnd = scanPos
  if scanPos < inputData.len:
    scanPos += 1
  while lineEnd > lineStart and (inputData[lineEnd - 1] == '\r' or inputData[lineEnd - 1] == ' ' or inputData[lineEnd - 1] == '\t'):
    lineEnd -= 1
  while lineStart < lineEnd and (inputData[lineStart] == ' ' or inputData[lineStart] == '\t'):
    lineStart += 1
  if lineEnd == lineStart:
    continue
  if lineEnd - lineStart == 1 and inputData[lineStart] == '#':
    break

  var words = newSeq[string](0)
  var tokenStart = lineStart
  while tokenStart < lineEnd and words.len < 4:
    while tokenStart < lineEnd and (inputData[tokenStart] == ' ' or inputData[tokenStart] == '\t'):
      tokenStart += 1
    var tokenEnd = tokenStart
    while tokenEnd < lineEnd and inputData[tokenEnd] != ' ' and inputData[tokenEnd] != '\t':
      tokenEnd += 1
    if tokenEnd > tokenStart:
      words.add inputData[tokenStart ..< tokenEnd]
    tokenStart = tokenEnd
  if words.len != 4:
    continue

  appendOutput(words[0])
  appendOutput(" ")
  appendOutput(words[1])
  appendOutput(" ")
  appendOutput(words[2])
  appendOutput(" ")
  appendOutput(words[3])
  appendOutput("\n")

  let firstCross = findCrossIndex(words[0], words[1])
  let secondCross = findCrossIndex(words[2], words[3])
  if firstCross[0] < 0 or secondCross[0] < 0:
    appendOutput("Unable to make two crosses\n")
    appendOutput("\n")
    continue

  let firstColumn = firstCross[0]
  let firstVerticalIndex = firstCross[1]
  let secondColumn = secondCross[0]
  let secondVerticalIndex = secondCross[1]
  let rightColumn = words[0].len + 3 + secondColumn

  let aboveCount = max(firstVerticalIndex, secondVerticalIndex)
  var rowOffset = 0
  while rowOffset < aboveCount:
    let firstIndex = rowOffset - (aboveCount - firstVerticalIndex)
    let secondIndex = rowOffset - (aboveCount - secondVerticalIndex)
    let leftCharacter = if firstIndex >= 0: words[1][firstIndex] else: chr(0)
    let rightCharacter = if secondIndex >= 0: words[3][secondIndex] else: chr(0)
    appendCrossRow(firstColumn, leftCharacter, rightColumn, rightCharacter)
    rowOffset += 1

  appendOutput(words[0])
  appendOutput("   ")
  appendOutput(words[2])
  appendOutput("\n")

  let belowFirst = words[1].len - firstVerticalIndex - 1
  let belowSecond = words[3].len - secondVerticalIndex - 1
  let belowCount = max(belowFirst, belowSecond)
  rowOffset = 0
  while rowOffset < belowCount:
    let firstIndex = firstVerticalIndex + 1 + rowOffset
    let secondIndex = secondVerticalIndex + 1 + rowOffset
    let leftCharacter = if firstIndex < words[1].len: words[1][firstIndex] else: chr(0)
    let rightCharacter = if secondIndex < words[3].len: words[3][secondIndex] else: chr(0)
    appendCrossRow(firstColumn, leftCharacter, rightColumn, rightCharacter)
    rowOffset += 1
  appendOutput("\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

A blank line is skipped, and a trimmed line holding only # ends the input.
Words split on spaces and tabs, four at a time.
Every set ends with one blank line, including the last.
The two vertical columns share the baseline row.

## Complexity

Each line pays one bounded search and one bounded painting pass.

| phase | time | space |
|---|---|---|
| input read | one pass over the input text | one input string |
| cross search | at most 100 letter comparisons per pair | four word strings |
| painting | at most nineteen rows per set | one fixed row buffer |

The word length keeps both the search and the painted rows small.

| measure | Big O |
|---|---|
| time | O(L) per line for L input characters |
| space | O(L) for one line and one row |

Trying every alignment for each pair would multiply work by word length.
