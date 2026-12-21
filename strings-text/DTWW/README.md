# DTWW — Doing The Word Wrap (SPOJ)

<https://www.spoj.com/problems/DTWW/>

## Problem

A textarea shows a sequence of words in lines of width W, one space between words on the same line. It fills a line greedily until the next word does not fit, then starts a new line. Given the text and a line limit L, find the smallest W that needs at most L lines.

Input holds several test cases. Each case is a line with L and N, then a line with N words separated by any number of spaces. The input ends with `-1 -1`. Output is one width per case.

| Item | Bound |
|---|---|
| Line limit L | 1 to 10^8 |
| Words N | 1 to 10^5 |
| Word length | 1 to 25 letters |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
1 2
hello     word
2 2
racing club
-1 -1
```

The sample output:

```
10
6
```

With one line allowed, `hello word` needs width 10. With two lines, `racing` and `club` fit at width 6.

## Idea

A wider textarea never needs more lines, so the line count falls as W grows. That monotonicity is the whole trick: binary search W between the longest word and the whole text on one line, and keep the smallest width that still fits in L lines.

The check is the statement's own greedy: put words on the current line while they fit, then start a new line. Each check scans the words once, so a case costs `O(N log(total width))`, about 22 checks at the maximum.

The aha moment is that a feasibility question replaces a minimization: instead of constructing the best wrap, ask "does width W fit?" and let the search find the boundary. Trying every width from the longest word upward costs `O(N * width)` and is millions of checks at the maximum.

The takeaway: when the answer is monotone, binary search plus a linear check beats any direct construction.

## Why It Works

1. If width W fits the text in at most L lines, every width above W also fits, because the greedy can only pack more words per line.
2. The greedy packer minimizes the number of lines for a fixed width: it never leaves a line earlier than necessary, so any later word would overflow the same line.
3. Binary search on a monotone predicate finds the smallest feasible W exactly.
4. The lower bound is the longest word, because a word is never broken.
5. The upper bound is the sum of all word lengths plus the N-1 spaces, which fits the whole text on one line.
6. The line count is at most N, so L >= N always admits the lower bound.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `lineLimit` | L, the maximum number of lines |
| `wordLength[i]` | length of word i |
| `maximumWordLength` | the lower bound of the search |
| `totalLength + wordCount - 1` | the one-line upper bound |
| `linesNeeded(width)` | greedy line count for a width |
| answer | the smallest width with `linesNeeded <= lineLimit` |

The table shows how the bounds and the predicate fit together.

A script trace of the second sample case follows:

```
lengths [6, 4], L=2, search [6, 11]
width 8: lines 2 ([6, 4]) fits
width 7: lines 2 ([6, 4]) fits
width 6: lines 2 ([6, 4]) fits
answer 6
```

Three probes shrink the range to the longest word.

## Code

**Integer scan.** The scanner skips separators and keeps the sign for the `-1` terminator.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9', '-'}:
    inc scanPos
  if scanPos >= inputData.len:
    return -1
  var sign = 1
  if inputData[scanPos] == '-':
    sign = -1
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  sign * value
```

The end-of-input guard returns -1, so a missing terminator still ends the loop. Any whitespace separates tokens.

**Word length.** Only lengths matter, so words are measured, not stored.

```nim
proc nextWordLength(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'a'..'z'}:
    inc scanPos
  result = 0
  while scanPos < inputData.len and inputData[scanPos] in {'a'..'z'}:
    inc result
    inc scanPos
```

The scan costs one pass over the word, and the array holds at most 10^5 entries.

**Binary search with greedy check.** Each probe packs the words and counts lines.

```nim
  var low = maximumWordLength
  var high = totalLength + wordCount - 1
  while low < high:
    let width = (low + high) shr 1
    var lines = 0
    var index = 0
    while index < wordCount:
      var currentLength = wordLength[index]
      inc index
      while index < wordCount and currentLength + 1 + wordLength[index] <= width:
        currentLength += 1 + wordLength[index]
        inc index
      inc lines
    if lines <= lineLimit:
      high = width
    else:
      low = width + 1
```

The inner loop appends a word only when the extra space and the word fit. Every word is visited once per probe, and the probe count is at most 22 at the maximum width.

**Output.** One width per case, buffered.

```nim
  outputBuffer.add $low
  outputBuffer.add '\n'
  lineLimit = nextInt()
  wordCount = nextInt()
stdout.write outputBuffer
```

The buffer holds at most a few hundred bytes, and one write flushes it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Scan words | `O(N)` | `O(N)` |
| One feasibility check | `O(N)` | `O(1)` |
| Binary search | `O(N log(total width))` | `O(1)` |
| Output | `O(cases)` | `O(cases)` |

The table separates the linear check from the logarithmic number of probes.

| Measure | Big O |
|---|---|
| Time | `O(total words * log(maximum width))` |
| Space | `O(maximum words)` |

Scanning every width upward is `O(N * width)`, which is why the monotone search matters.
