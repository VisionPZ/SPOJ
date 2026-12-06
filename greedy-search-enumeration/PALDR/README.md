# PALDR — Even Palindrome (SPOJ)

<https://www.spoj.com/problems/PALDR/>

## Problem

Decide whether each given string can be cut into pieces that are palindromes of even length.

Input starts with the test count T. The next T lines hold one string each. A line may be empty, and a line may end with a carriage return. Output one verdict per line: `YES` when a cut exists, `NO` otherwise.

| Item | Bound |
|---|---|
| Test cases | below 100 |
| String length | up to 10^6 characters |
| Source limit | 50000 bytes |
| Judge limit | 1000 ms, 1536 MB |

Total input length drives the design, since one string can hold a million characters.

Sample input:

```
3
madam
aA
aabb
```

This asks for three verdicts.

Sample output:

```
NO
NO
YES
```

The third string cuts into `aa` and `bb`.

## Idea

Cut the string like a ribbon at mirror points: every piece must fold onto itself, and every piece must have even length.

The algorithm stands at the left edge and cuts the shortest even palindrome that starts there, then repeats from its right edge. Manacher's even-palindrome radius finds those pieces fast. One pass records, for every gap between two characters, how far the string matches itself outward from that gap. A piece of half-length `halfLength` starting at `position` is an even palindrome exactly when the radius at the gap `position + halfLength` reaches `halfLength`.

Each candidate piece costs one comparison, and each character is charged once, so a string is settled in linear time. Testing every substring or every cut point separately costs quadratic time per character and is far slower.

## Why It Works

1. A legal piece is an even palindrome, so it reads the same forwards and backwards.
2. Manacher's pass fills `evenRadius` with the matching length around every gap, so a candidate piece is accepted in one test.
3. The shortest piece at the current edge is always safe. If some cut starts with a longer piece W, W begins with the shortest palindrome Q. Both are palindromes, so W reads as Q Y Q with Y an even palindrome.
4. Cutting Q leaves Y Q, two even palindromes, followed by the unchanged rest of the cut.
5. Greedy cutting therefore succeeds whenever any cut exists.
6. Every rejected half-length belongs to the piece that is finally cut, so the cutting loop stays linear.
7. An empty line is a cut of zero pieces, so it answers `YES`.

| Term | Meaning |
|---|---|
| `evenRadius[c]` | matching length around the gap before character c |
| `halfLength` | half the length of the candidate piece |
| `position` | left edge of the next piece |

The radius array turns every candidate piece into a single array lookup.

A script-generated trace of the cutting loop:

```
aabb   radius [0 1 0 1 0]      cut "aa", cut "bb"        YES
abba   radius [0 0 2 0 0]      cut "abba"                YES
abbcca radius [0 0 1 0 1 0 0]  no half-length fits at 0   NO
abab   radius [0 0 0 0 0]      no half-length fits at 0   NO
```

The trace shows the two answers: a chain of cuts reaches the end, or the first edge has no piece.

## Code

**Input read.** The whole stream is stored once, and a trailing carriage return is dropped from each line.

```nim
const flushBlockBytes = 1 shl 17

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  if inputLine.len > 0 and inputLine[inputLine.len - 1] == '\r':
    inputLine.setLen inputLine.len - 1
  inputData.add inputLine
  inputData.add '\n'
```

One read per line, one copy into `inputData`.
A line that ends with `\r` is cleaned before matching.

**Radius pass.** One linear Manacher pass records the even-palindrome reach of every gap.

```nim
proc computeEvenRadius(data: string, startIndex, endIndex: int) =
  let textLength = endIndex - startIndex
  evenRadius.setLen(textLength + 1)
  var leftEdge = 0
  var rightEdge = -1
  for center in 0 .. textLength:
    var grow = 0
    if center <= rightEdge:
      grow = min(evenRadius[leftEdge + rightEdge - center + 1], rightEdge - center + 1)
    while center + grow < textLength and center - grow - 1 >= 0 and
          data[startIndex + center + grow] == data[startIndex + center - grow - 1]:
      grow += 1
    evenRadius[center] = grow
    if center + grow - 1 > rightEdge:
      leftEdge = center - grow
      rightEdge = center + grow - 1
```

The mirror lookup `evenRadius[leftEdge + rightEdge - center + 1]` reuses work already done.
Only characters past `rightEdge` are compared again.
The pass touches each character a constant number of times.

**Cutting loop.** Each step takes the shortest even palindrome that starts at the current edge.

```nim
proc tilesIntoEvenPalindromes(data: string, startIndex, endIndex: int): bool =
  let textLength = endIndex - startIndex
  if textLength == 0:
    return true
  computeEvenRadius(data, startIndex, endIndex)
  var position = 0
  while position < textLength:
    var halfLength = 1
    while true:
      if 2 * halfLength > textLength - position:
        return false
      if evenRadius[position + halfLength] >= halfLength:
        break
      halfLength += 1
    position += 2 * halfLength
  return true
```

The guard `2 * halfLength > textLength - position` ends the search at the string end.
A failed `halfLength` is retried one step wider.
An empty line returns `true` before any radius work.

**Buffered output.** Verdicts collect in one string and flush in large blocks.

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The block size is 131072 bytes.
No per-line write occurs.

**Count scanner.** The test count is parsed by hand from the first digits of the stream.

```nim
proc readCount(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value
```

The scanner starts at the first digit and stops at the first non-digit.
A count of three digits costs three steps.

**Case driver.** Each line is passed to the cutter and the verdict is buffered.

```nim
let caseCount = readCount(inputData, scanPos)
while scanPos < inputData.len and inputData[scanPos] != '\n':
  scanPos += 1
if scanPos < inputData.len:
  scanPos += 1

for caseIndex in 0 .. caseCount - 1:
  var lineEnd = scanPos
  while lineEnd < inputData.len and inputData[lineEnd] != '\n':
    lineEnd += 1
  var finishIndex = lineEnd
  if finishIndex > scanPos and inputData[finishIndex - 1] == '\r':
    finishIndex -= 1
  if tilesIntoEvenPalindromes(inputData, scanPos, finishIndex):
    appendOutput("YES\n")
  else:
    appendOutput("NO\n")
  scanPos = lineEnd + 1
```

The scanner starts at the first digit and stops at the first non-digit.
Each case is the slice from `scanPos` to `lineEnd`.
A missing line reads as an empty string, which answers `YES`.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over all input bytes | one input string |
| Radius pass | one comparison per character | radius array of ints |
| Cutting loop | one test per half-step | no extra space |
| Output | one write per block | block buffer |

The table shows that input size alone sets the cost.

| Measure | Big O |
|---|---|
| Time | O(total input length) |
| Space | O(longest string) |

Trying every even substring as a piece costs O(n^2) per string, so the radius pass removes a full factor of the string length.
