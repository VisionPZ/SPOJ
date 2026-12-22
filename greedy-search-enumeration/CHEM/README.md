# CHEM — Chemistry (SPOJ)

<https://www.spoj.com/problems/CHEM/>

## Problem

A table marks which chemist is needed for each experiment, and the experiments must be reordered so every chemist's duties form one consecutive block. The first column stays first, and the valid order is guaranteed to be unique.

The input holds several cases, separated by blank lines, and ends with a `0 0` line. Each case starts with the chemist count C and the experiment count E, then C lines of E characters, each `0` or `1`.

For each case, print one line with the E original column numbers in the required order, starting with `1`.

| Item | Bound |
|---|---|
| Chemists C | 1 to 400 |
| Experiments E | 1 to 400 |
| Matrix entries | `0` or `1` |
| Cases | until the `0 0` line |
| Judge limit | 7.058 s, 1536 MB, 50000 B source |

The 400 by 400 bound means one case carries at most 160000 matrix characters.

Sample input:

```
6 5
00010
01000
10101
10100
00011
00101

0 0
```

Sample output:

```
1 3 5 4 2
```

## Idea

Picture a long table where each group of friends must sit together: once a group starts, every next seat has to belong to it until the whole group is seated.

Scan the columns left to right and track every chemist in one of three states: not started, open (some 1s placed, more to come), or finished. The next column must contain every open chemist, since dropping one splits its block. Try each column that obeys the rule, and backtrack when a choice leads nowhere. The statement promises one valid order, so wrong branches die quickly.

A single candidate test costs O(C). Testing all E! column orders is hopeless by comparison.

## Why It Works

1. A finished order gives every row one block of 1s.
2. While a row is open, more 1s remain, so the next column must contain it.
3. A row that is open and absent from the next column would be split, so that column is rejected.
4. Any prefix that obeys the rule can still lead to a valid order, and the search tries all of them.
5. The guaranteed unique order is the only complete one, so the search returns it.

| Term | Meaning |
|---|---|
| `placedInRow` | 1s of a chemist already placed |
| `rowTotal` | 1s of a chemist in the whole row |
| open row | `placedInRow` between 1 and `rowTotal - 1` |
| `pendingRows` | open rows with at least two 1s left |

Open and finished are the two states that drive every choice.

A script trace of the sample:

```
step 1: column 1, open chemists [3, 4]
step 2: column 3, open chemists [3, 6]
step 3: column 5, open chemists [5]
step 4: column 4, open chemists []
step 5: column 2, open chemists []
order: 1 3 5 4 2
```

Each step lists the placed column and the chemists still waiting for more experiments. The last line is the sample answer.

## Code

**Read all input once.** One buffer holds the whole stream.

```nim
var inputData = ""
var lineBuffer = ""
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add '\n'
```

Reading once avoids a syscall per line and keeps the parser simple.

**Parse integers.** The scanner skips any non-digit separator.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

Blank lines, tabs and `\r` all act as separators, so one scanner accepts every layout.

**Load the matrix.** Each column becomes a bitset of the rows that need it, and each row counts its 1s.

```nim
  for rowIndex in 0..<chemistCount:
    var readColumns = 0
    while readColumns < mixtureCount and scanPos < inputData.len:
      while scanPos < inputData.len and inputData[scanPos] != '0' and inputData[scanPos] != '1':
        inc scanPos
      if scanPos >= inputData.len:
        break
      if inputData[scanPos] == '1':
        columnRows[readColumns][rowIndex div wordBits] =
          columnRows[readColumns][rowIndex div wordBits] or
          (1'u64 shl (rowIndex mod wordBits))
        inc rowTotal[rowIndex]
      inc scanPos
      inc readColumns
```

One bit per row keeps a column inside seven 64-bit words at the 400 row bound.

**Check one candidate.** The consecutive-ones rule in one loop.

```nim
      var fits = true
      for rowIndex in 0..<chemistCount:
        if (columnRows[columnIndex][rowIndex div wordBits] and
            (1'u64 shl (rowIndex mod wordBits))) == 0'u64:
          if placedInRow[rowIndex] > 0 and placedInRow[rowIndex] < rowTotal[rowIndex]:
            fits = false
            break
```

A column that skips an open row is rejected at the first such row.

**Look ahead.** Every open row with two or more 1s left must still fit in some unused column.

```nim
  proc feasibleAhead(): bool =
    var pendingCount = 0
    for wordIndex in 0..<rowWords:
      pendingRows[wordIndex] = 0
    for rowIndex in 0..<chemistCount:
      if placedInRow[rowIndex] > 0 and placedInRow[rowIndex] < rowTotal[rowIndex] and
          rowTotal[rowIndex] - placedInRow[rowIndex] >= 2:
        pendingRows[rowIndex div wordBits] =
          pendingRows[rowIndex div wordBits] or (1'u64 shl (rowIndex mod wordBits))
        inc pendingCount
    if pendingCount == 0:
      return true
    for columnIndex in 0..<mixtureCount:
      if usedColumn[columnIndex]:
        continue
      var containsAll = true
      for wordIndex in 0..<rowWords:
        if (columnRows[columnIndex][wordIndex] and pendingRows[wordIndex]) != pendingRows[wordIndex]:
          containsAll = false
          break
      if containsAll:
        return true
    false
```

This check cuts a branch before the search spends more time on it.

**Place and undo.** The counts move with the recursion.

```nim
      usedColumn[columnIndex] = true
      for rowIndex in 0..<chemistCount:
        if (columnRows[columnIndex][rowIndex div wordBits] and
            (1'u64 shl (rowIndex mod wordBits))) != 0'u64:
          inc placedInRow[rowIndex]
      answer[position] = columnIndex
      if feasibleAhead():
        search(position + 1)
```

Each placement updates the row counts, and each backtrack restores them.

**Emit the order.** The numbers are the original 1-based positions.

```nim
  var answerLine = ""
  for position in 0..<mixtureCount:
    if position > 0:
      answerLine.add ' '
    answerLine.add $(answer[position] + 1)
  outputBuffer.add answerLine
  outputBuffer.add '\n'
```

One line per case goes into the output buffer.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Matrix load | O(C * E) | O(C * E / 64) |
| Candidate test | O(C) | O(1) |
| Search node | O(E * C) | O(C + E) |
| Output | O(E) | O(E) |

The table shows one search node; the unique order keeps the node count small.

| Measure | Big O |
|---|---|
| Time | O(V * E * C) for V visited prefixes |
| Space | O(C * E / 64 + E) |

Trying every column order is O(E!), which is why the pruning rule matters.
