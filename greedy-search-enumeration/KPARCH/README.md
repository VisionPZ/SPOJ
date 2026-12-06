# KPARCH — Archiver (SPOJ)

<https://www.spoj.com/problems/KPARCH/>

## Problem

Count every substring of the input text that can be written as two identical halves one after the other, that is, as `AA`. Letter case matters, and newlines are not letters. Print one count.

Input holds only Latin letters and the text length is at most 200000. Output has one integer: the number of square substrings.

| item | bound |
|---|---|
| text length | at most 200000 letters |
| alphabet | 52 case-sensitive Latin letters |
| answer size | up to about 10^10 |
| judge limit | 1000 ms, 1536 MB |

The statement samples are reproduced below.

```
abcdefg
```

```
0
```

```
blabla
```

```
1
```

```
aCacaacaa
```

```
4
```

## Idea

Fold the text at its middle and count the folds whose two sides match, then fold each half and repeat. That is the Main–Lorentz divide-and-conquer algorithm. A square crossing the seam is counted in linear time with four Z-functions; recursion handles the squares that lie wholly on one side.

The Z-function reports a matching length in constant time after one linear scan. For a fixed center, two match lengths bound the possible splits into a leading and a trailing piece, and every split inside the bounds gives one square. Checking every start and every half-length would cost `O(n^3)` comparisons and cannot pass.

The takeaway: count seam-crossing squares once from match lengths, then recurse on both halves.

## Why It Works

1. A square has a fixed half-length once its center is chosen.
2. The match length to the left of the seam and the match length to the right bound the legal splits.
3. Every split inside those bounds produces one valid square.
4. A Z-function over the reversed left part, the right part, and their combinations returns the two bounds after one linear pass.
5. Recursing on the left and right halves covers every square that does not cross the seam.
6. A 64-bit integer holds the answer, because 200000 equal letters produce about 10^10 squares.

| term | meaning |
|---|---|
| `textData` | the input letters with whitespace removed |
| `halfLength` | half of a candidate square |
| `firstMatch` | matching letters before the seam |
| `secondMatch` | matching letters after the seam |
| `countAtCenter` | number of valid splits for one center |
| `countCrossing` | seam squares plus both recursive halves |

A script listed every square in the third sample string.

| start | half | substring |
|---|---|---|
| 2 | 3 | `acaaca` |
| 3 | 3 | `caacaa` |
| 4 | 1 | `aa` |
| 7 | 1 | `aa` |

The count is 4, matching the sample.

## Code

**Letter filter.** Only uppercase and lowercase letters reach the algorithm.

```nim
var textData = ""
for inputChar in inputData:
  if (inputChar >= 'A' and inputChar <= 'Z') or (inputChar >= 'a' and inputChar <= 'z'):
    textData.add inputChar
```

Newlines and other whitespace disappear before counting.

Case is preserved, so `X` and `x` stay different.

**Z-function.** The sliding match window keeps the scan linear.

```nim
proc zFunction(source: string): seq[int] =
  let sourceLength = source.len
  var zValues = newSeq[int](sourceLength)
  var matchLeft = 0
  var matchRight = 0
  var position = 1
  while position < sourceLength:
    if position <= matchRight:
      var candidate = matchRight - position + 1
      if zValues[position - matchLeft] < candidate:
        candidate = zValues[position - matchLeft]
      zValues[position] = candidate
    while position + zValues[position] < sourceLength and
          source[zValues[position]] == source[position + zValues[position]]:
      zValues[position] += 1
    if position + zValues[position] - 1 > matchRight:
      matchLeft = position
      matchRight = position + zValues[position] - 1
    position += 1
  return zValues
```

`matchLeft` and `matchRight` bound the segment already known to match a prefix.

Each comparison advances either the position or the right boundary, so the total is linear.

**Split count.** The overlap of the two match lengths gives the number of valid splits.

```nim
proc countAtCenter(isLeftSide: bool, halfLength: int, firstMatch: int,
                   secondMatch: int): int64 =
  var lowSplit = halfLength - secondMatch
  if lowSplit < 1:
    lowSplit = 1
  var highSplit = firstMatch
  if highSplit > halfLength:
    highSplit = halfLength
  if highSplit < lowSplit:
    return 0
  var foundCount = highSplit - lowSplit + 1
  if isLeftSide and highSplit == halfLength:
    foundCount -= 1
  return int64(foundCount)
```

The lower bound comes from the right match, the upper bound from the left match.

The last subtraction avoids counting a square that lies wholly inside the left half.

**Divide and conquer.** Each call counts its seam squares, then recurses on both halves.

```nim
proc countCrossing(text: string, shiftValue: int): int64 =
  let textLength = text.len
  if textLength <= 1:
    return 0
  let leftLength = textLength div 2
  let rightLength = textLength - leftLength
  let leftPart = text[0 ..< leftLength]
  let rightPart = text[leftLength ..< textLength]
  var reversedLeft = ""
  var reversedRight = ""
  var reverseIndex = leftLength - 1
  while reverseIndex >= 0:
    reversedLeft.add leftPart[reverseIndex]
    reverseIndex -= 1
  reverseIndex = rightLength - 1
  while reverseIndex >= 0:
    reversedRight.add rightPart[reverseIndex]
    reverseIndex -= 1

  var total = countCrossing(leftPart, shiftValue) +
              countCrossing(rightPart, shiftValue + leftLength)

  let zReversedLeft = zFunction(reversedLeft)
  let zAcross = zFunction(rightPart & "#" & leftPart)
  let zBothReversed = zFunction(reversedLeft & "#" & reversedRight)
  let zRight = zFunction(rightPart)
```

The separator `#` never appears in the input, so no Z-match crosses it.

`shiftValue` carries the absolute start of the current slice, keeping the recursion honest without extra indexing.

**Center scan.** Every character can be the middle of a crossing square.

```nim
  var centerIndex = 0
  while centerIndex < textLength:
    var halfLength: int
    var firstMatch: int
    var secondMatch: int
    if centerIndex < leftLength:
      halfLength = leftLength - centerIndex
      firstMatch = zValueAt(zReversedLeft, leftLength - centerIndex)
      secondMatch = zValueAt(zAcross, rightLength + 1 + centerIndex)
    else:
      halfLength = centerIndex - leftLength + 1
      firstMatch = zValueAt(zBothReversed, leftLength + rightLength -
                            (centerIndex - leftLength))
      secondMatch = zValueAt(zRight, centerIndex - leftLength + 1)
    if firstMatch + secondMatch >= halfLength:
      total += countAtCenter(centerIndex < leftLength, halfLength,
                             firstMatch, secondMatch)
    centerIndex += 1
  return total
```

Centers on the left use the reversed-left Z array; centers on the right use the reversed-both array.

A center contributes only when the two matches together cover its half-length.

## Complexity

The recurrence is `T(n) = 2T(n/2) + O(n)`.

| phase | time | space |
|---|---|---|
| letter filter | `O(n)` | one text string |
| Z-functions per seam | `O(n)` | four Z arrays |
| recursion | two halves per level | `O(n log n)` peak allocations |
| answer | one integer | constant |

| measure | Big O |
|---|---|
| time | `O(n log n)` |
| space | `O(n log n)` peak, comfortably inside the limit |

Checking every substring by direct comparison would cost `O(n^3)`, which is far beyond 200000 letters.
