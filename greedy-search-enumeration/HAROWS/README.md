# HAROWS — A - Crazy Rows (SPOJ)

<https://www.spoj.com/problems/HAROWS/>

## Problem

You get a square grid of zeros and ones, and you may swap neighboring rows. Move rows until every 1 sits on or below the main diagonal, using as few swaps as possible.

Input: the first line holds the number of cases. Each case starts with the grid size N, then N lines of N characters, each 0 or 1. Output: for case X, print `Case #X: K`, where K is the minimum number of adjacent row swaps. The statement guarantees that each case has a solution.

| Item | Bound |
|---|---|
| Test cases | 1 to 60 |
| Grid size N | 1 to 8 |
| Cells | 0 or 1 |
| Judge limit | 1.009 s, 1536 MB, 50000 B source |

N stays at most 8, so a factorial check fits, but the greedy pass scales and stays simple.

The sample input:

```
3
2
10
11
3
001
100
010
4
1110
1100
1100
1000
```

The sample output:

```
Case #1: 0
Case #2: 2
Case #3: 4
```

## Idea

Look at the right edge of each row: the column of its last 1. A row may sit at position p from the top exactly when that column is p or less.

That turns the grid into a list of deadlines, like tasks that must start before a given slot.

The algorithm is a greedy pass. At position p, scan down for the first row that is legal there. Bubble it up and count each swap. The work is O(N^2) per case.

The naive way tries every row order, which costs N! orders times N swaps. That stops scaling at larger N.

The takeaway: only the rightmost 1 of each row matters.

## Why It Works

1. A row with its last 1 at column c breaks the rule at position p when c > p. So c ≤ p is exactly the legal condition.
2. Moving a row up by d places costs d adjacent swaps. No order of the same rows costs fewer swaps than its inversion count.
3. At any position, the first legal row is safe to place. Swap it with whichever legal row came later in an optimal order. That exchange never raises the cost.
4. The statement guarantees a legal order exists, so the scan always finds a row.
5. By induction, the prefix is fixed after each position, and the counted swaps are minimal.

| Term | Meaning |
|---|---|
| `rightmostOne` | column of the last 1 in each row, 0 when the row is all zeros |
| `position` | row slot being filled, counted from 1 |
| `chosen` | first legal row at or below the slot |
| `swapCount` | adjacent swaps performed so far |

The table names the quantities that the code moves.

A script trace of sample cases 3 and 2:

```
rows         ['1110', '1100', '1100', '1000']
rightmostOne [3, 2, 2, 1]
position 1: moved row 3 step(s), swaps 3, order ['1000', '1110', '1100', '1100']
position 2: moved row 1 step(s), swaps 4, order ['1000', '1100', '1110', '1100']
position 3: moved row 0 step(s), swaps 4, order ['1000', '1100', '1110', '1100']
position 4: moved row 0 step(s), swaps 4, order ['1000', '1100', '1110', '1100']
answer 4

rows         ['001', '100', '010']
rightmostOne [3, 1, 2]
position 1: moved row 1 step(s), swaps 1, order ['100', '001', '010']
position 2: moved row 1 step(s), swaps 2, order ['100', '010', '001']
position 3: moved row 0 step(s), swaps 2, order ['100', '010', '001']
answer 2
```

The traces end at 4 and 2, matching the sample.

## Code

**Bulk read.** The whole input lands in one buffer, with a space after each line.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

The loop never parses during the read, so file size, not line count, sets the cost.

**Number scan.** Digits are read by hand, and any other byte is skipped as a separator.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  value
```

Spaces, tabs, CRLF and blank lines all collapse into the separator skip.

**Row scan.** Each row keeps its digits, so leading zeros survive.

```nim
proc nextRow(rowLength: int): seq[char] =
  result = newSeq[char](rowLength)
  var collected = 0
  while collected < rowLength:
    let symbol = inputData[scanPos]
    inc scanPos
    if symbol == '0' or symbol == '1':
      result[collected] = symbol
      inc collected
```

Exactly N digits are collected, and whitespace between them is ignored.

**Rightmost column.** One pass over the row records the last 1.

```nim
    var lastColumn = 0
    for columnIndex in 0..<rowCount:
      if row[columnIndex] == '1':
        lastColumn = columnIndex + 1
    rightmostOne[rowIndex] = lastColumn
```

A zero value means the row has no 1 and fits anywhere.

**Greedy placement.** The first legal row bubbles up, one swap per step.

```nim
  for position in 0..<rowCount:
    var chosen = position
    while chosen < rowCount and rightmostOne[chosen] > position + 1:
      inc chosen
    while chosen > position:
      let moved = rightmostOne[chosen]
      rightmostOne[chosen] = rightmostOne[chosen - 1]
      rightmostOne[chosen - 1] = moved
      dec chosen
      inc swapCount
```

The search and the bubble each cost O(N), so one case costs O(N^2).

**Output.** One line per case is appended to the buffer.

```nim
  appendOutput("Case #")
  appendOutput($caseIndex)
  appendOutput(": ")
  appendOutput($swapCount)
  appendOutput("\n")
```

The buffer flushes in blocks, so many cases still cost few writes.

## Complexity

The cost of each phase:

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Rightmost scan | O(N^2) per case | O(N) |
| Greedy | O(N^2) per case | O(N) |
| Output | O(total cases) | O(output bytes) |

Every phase is linear in its input, and the greedy is quadratic only in the tiny N.

| Measure | Big O |
|---|---|
| Time | O(input bytes + T * N^2) |
| Space | O(input bytes + N) |

Trying every row order would cost O(N! * N) per case, which is why the greedy pass is the better shape.
