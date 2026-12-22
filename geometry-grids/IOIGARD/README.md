# IOIGARD — Garden 2005 (SPOJ)

<https://www.spoj.com/problems/IOIGARD/>

## Problem

A garden is an l × w grid of unit squares holding n roses, and one square may hold several. Choose two disjoint axis-aligned rectangles of squares, each with exactly k roses, and minimize their total perimeter. Print NO when no such pair exists.

The input gives l and w, then n and k, then n lines with the 1-based column and row of each rose. The output is one line: the minimum total perimeter, or the word NO.

| Item | Bound |
|---|---|
| Garden sides l, w | 1 to 250 |
| Roses n | 2 to 5000 |
| Roses per area k | 1 to n / 2 |
| Roses in one square | any number |
| Judge limits | 1 s, 1536 MB, 50000 B source |

The sample input:

```
6 5
7 3
3 4
3 3
6 1
1 1
5 5
5 5
3 1
```

The sample output:

```
22
```

## Idea

Two disjoint rectangles can always be pulled apart by one straight cut, vertical or horizontal. Picture two islands that never overlap: a straight shipping lane fits between them in at least one direction.

The program tries every cut and keeps the cheapest k-rose rectangle fully on each side. Within a side it sweeps bands of columns. For one band the roses per row form a short list, and the cheapest rectangle is the shortest run of rows summing to exactly k, found with a sliding window. Running minima over right and left band edges then answer every cut in one pass.

The cost is about l²·w + w²·l inner steps, near 31 million at the maximum garden. Listing every rectangle and every pair is far slower, because the rectangles alone number O(l²·w²).

The takeaway: a disjoint pair always has a separating line, so solve one side at a time.

## Why It Works

1. Two rectangles that shared a column range and a row range would share a square. So at least one range is disjoint, and a separating cut exists.
2. For a fixed cut, every rectangle counted on the left lies fully left of every rectangle counted on the right. The chosen pair is therefore disjoint.
3. Every valid pair has a separating cut, and both rectangles appear in the two side sets there. So the minimum over cuts is at most the best pair.
4. Inside one band, a rectangle's rose count is a sum of consecutive row counts. The shortest run with sum k gives the smallest perimeter for that band width.
5. Row counts are nonnegative, so the sliding window never moves its left edge back, and it finds the shortest exact-k run.
6. `rightBest` holds the best rectangle ending at each column, and its running minimum is the best inside each prefix. `leftBest` with a reverse running minimum does the same for suffixes.
7. The minimum over all vertical and horizontal cuts is exactly the answer. The sentinel `infinitePerimeter` survives exactly when no pair exists.

The main terms:

| Term | Meaning |
|---|---|
| `gardenLength`, `gardenWidth` | the two garden sides |
| `rosesPerArea` | k, the roses needed in each area |
| `rowCounts` | roses per row inside one band |
| `span` | shortest run of rows with exactly k roses |
| `perimeter` | twice the band width plus twice the span |
| `rightBest`, `leftBest` | best perimeter per right and left band edge |
| `prefixBest`, `suffixBest` | best rectangle inside a prefix or suffix |

The table names each quantity in the sweep.

A script trace on a 3 × 3 garden with k = 2 and roses at (1,1), (1,2), (2,3), (3,3):

```
column 1: [1, 1, 0]
column 2: [0, 0, 1]
column 3: [0, 0, 1]
band 1..1 rows [1, 1, 0] span 2 perimeter 6
band 1..2 rows [1, 1, 1] span 2 perimeter 8
band 2..3 rows [0, 0, 2] span 1 perimeter 6
band 1..3 rows [1, 1, 2] span 1 perimeter 8
rightBest  [6, 8, 6]
leftBest   [6, 6, INF]
prefixBest [6, 6, 6]
suffixBest [6, 6, INF]
cut after 1: 6 + 6 = 12
answer 12
```

The trace ends at 12, and the horizontal sweep also returns 12.

## Code

**Input scanner.** One buffer holds the whole stream, and the scanner walks it once.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Any whitespace separates tokens, so spaces, tabs, CRLF and blank lines all parse. A token costs one pass over its digits.

**Shortest row run.** For one band, find the shortest row window with exactly k roses.

```nim
proc shortestRowSpan(rowCounts: var array[maxSide, int], rowTotal, target: int): int =
  var start = 0
  var windowSum = 0
  result = infinitePerimeter
  for finish in 0..<rowTotal:
    windowSum += rowCounts[finish]
    while windowSum > target:
      windowSum -= rowCounts[start]
      inc start
    if windowSum == target:
      while rowCounts[start] == 0:
        inc start
      let span = finish - start + 1
      if span < result:
        result = span
```

The window grows at `finish` and shrinks from `start` while its sum is too large. Leading zero rows are dropped so the span is truly shortest. Counts are nonnegative, so the left edge never needs to move back.

**Band sweep.** Every band of columns updates its row counts and its best rectangle.

```nim
    for left in countdown(right, 0):
      let columnBase = left * sideB
      for line in 0..<sideB:
        rowCounts[line] += cellCounts[columnBase + line]
      let span = shortestRowSpan(rowCounts, sideB, target)
      if span < infinitePerimeter:
        let perimeter = 2 * (right - left + 1) + 2 * span
        if perimeter < rightBest[right]:
          rightBest[right] = perimeter
        if perimeter < leftBest[left]:
          leftBest[left] = perimeter
```

Adding one column costs O(w). The perimeter updates `rightBest` and `leftBest` at once, so one sweep fills both tables.

**Prefix and suffix minima.** Running minima turn the edge tables into side answers.

```nim
  prefixBest[0] = rightBest[0]
  for index in 1..<sideA:
    prefixBest[index] = min(prefixBest[index - 1], rightBest[index])
  suffixBest[sideA - 1] = leftBest[sideA - 1]
  for index in countdown(sideA - 2, 0):
    suffixBest[index] = min(suffixBest[index + 1], leftBest[index])
```

`prefixBest` reads left to right, and `suffixBest` reads right to left. Each entry is the best rectangle fully inside that side.

**Both orientations.** The same sweep runs on the transposed grid.

```nim
  collectBest(cellCounts, gardenLength, gardenWidth, rosesPerArea, verticalPrefix, verticalSuffix)
  for split in 0..<gardenLength - 1:
    if verticalPrefix[split] < infinitePerimeter and verticalSuffix[split + 1] < infinitePerimeter:
      answer = min(answer, verticalPrefix[split] + verticalSuffix[split + 1])
```

A vertical cut splits columns, and the transposed call splits rows. One call costs O(side² · other side).

**Output.** One integer or the word NO.

```nim
if answer >= infinitePerimeter:
  stdout.write "NO\n"
else:
  stdout.write $answer
  stdout.write "\n"
```

The sentinel is larger than any real perimeter, so the comparison is the no-pair guard.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read and fill the grid | O(n + l·w) | O(l·w) |
| Vertical sweep | O(l²·w) | O(l + w) |
| Horizontal sweep | O(w²·l) | O(w + l) |
| Cut combination | O(l + w) | O(l + w) |

The table shows each phase at the maximum garden.

| Measure | Big O |
|---|---|
| Time | O(l²·w + w²·l + n) |
| Space | O(l·w) |

At 250 × 250 the sweeps do about 31 million inner steps. The naive form lists O(l²·w²) rectangles, near 3.9 billion at the maximum, before it pairs any of them.

The takeaway: two linear sweeps over band widths replace a search over rectangle pairs.
