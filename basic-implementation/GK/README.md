# GK — G Key (SPOJ)

<https://www.spoj.com/problems/GK/>

## Problem

A song is a list of note names, and the program draws it as an ASCII music score. Each staff line holds sixteen notes in four groups of four, and every note sits at a height fixed by its name.

Input is a series of test cases, each line holding `N` followed by `N` note names, ended by a line with `-1`. Output is the drawn score for every case, then a blank line, even after the last case.

| Item | Bound |
|---|---|
| Test cases | until the `-1` line |
| Notes per case | 1 to 100 |
| Note names | A, A#, B, C, C#, D, D#, E, F, F#, G, G# |
| Staff rows | 11 per line of 16 notes |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The open case count is why the program streams the output in blocks.

The sample input:

```
36 E F F# G G# A A# B C C# D D# E F F# G G# A A# B C C# D D# E F F# G G# A A# B C C# D D#
-1
```

The sample output, one case drawn on three staff lines:

```
||                        |                        |                        |                        |
||------------------------|------------------------|--------------|\----|\--|------------------------|
||                        |                        |  |\    |\    |     |   |                        |
||------------------------|--------------------|\--|--|-----|----x|---#x|---|------------------------|
||                        |        |\    |\    |   | x|   #x|               |                        |
||--------------------|\--|--|\----|-----|----x|---|------------------------|--------------------|\--|
||        |\    |\    |   |  |    x|   #x|         |                        |        |\    |\    |   |
||--|\----|-----|----x|---|#x|---------------------|------------------------|--|\----|-----|----x|---|
||  |    x|   #x|         |                        |                        |  |    x|   #x|         |
||-x|---------------------|------------------------|------------------------|-x|---------------------|
||                        |                        |                        |                        |
 |                        |                        |                        |                        |
 |------------------------|--------------|\----|\--|------------------------|------------------------|
 |                        |  |\    |\    |     |   |                        |                        |
 |--------------------|\--|--|-----|----x|---#x|---|------------------------|--------------------|\--|
 |        |\    |\    |   | x|   #x|               |                        |        |\    |\    |   |
 |--|\----|-----|----x|---|------------------------|--------------------|\--|--|\----|-----|----x|---|
 |  |    x|   #x|         |                        |        |\    |\    |   |  |    x|   #x|         |
 |#x|---------------------|------------------------|--|\----|-----|----x|---|#x|---------------------|
 |                        |                        |  |    x|   #x|         |                        |
 |------------------------|------------------------|-x|---------------------|------------------------|
 |                        |                        |                        |                        |
 |                        |                        |                        |                        ||
 |--------------|\----|\--|------------------------|------------------------|------------------------||
 |  |\    |\    |     |   |                        |                        |                        ||
 |--|-----|----x|---#x|---|------------------------|------------------------|------------------------||
 | x|   #x|               |                        |                        |                        ||
 |------------------------|------------------------|------------------------|------------------------||
 |                        |                        |                        |                        ||
 |------------------------|------------------------|------------------------|------------------------||
 |                        |                        |                        |                        ||
 |------------------------|------------------------|------------------------|------------------------||
 |                        |                        |                        |                        ||
```

## Idea

Think of ruled paper: the staff lines are printed once, and a note is only stamped at its own height. A sharp keeps the height of its letter and adds one `#` character in front of the head.

The program is a direct table-driven renderer. Each note name maps to one row, each position maps to one column, and the glyph is three rows tall. Every note costs `O(1)` work, so a case costs `O(N)`.

A naive attempt would search for free columns or shift notes to avoid overlap. The fixed grid makes that unnecessary: a slot is six columns wide and a glyph uses four, so nothing ever collides.

Takeaway: when the layout is fixed, the solution is indexing, not simulation.

## Why It Works

1. Sixteen notes fill one staff line, so `blockIndex` and `slotIndex` follow from the note position by division.
2. The row depends only on the letter: E is 9, F is 8, G is 7, A is 6, B is 5, C is 4 and D is 3, counted from the bottom.
3. A sharp shares the row of its letter, so F and F# are both row 8.
4. The glyph has three parts: the head at `noteRow`, the stem at `noteRow - 1`, and the stem top with the flag at `noteRow - 2`.
5. Even rows use spaces and odd rows use dashes, so the same stamp works on both.
6. The left border is doubled in the first block and the right border in the last block, which marks the start and the end of the score.

| Term | Meaning |
|---|---|
| `blockIndex` | which staff line of sixteen notes |
| `slotIndex` | which of the four notes in a group |
| `noteRow` | the row holding the note head |
| `diatonicIndex` | steps above E, from 0 to 6 |
| `background` | space on even rows, dash on odd rows |

The table names each quantity used in the drawing.

A script trace of five notes:

```
note  diatonicIndex  noteRow  stem rows  head cell
E     0              9        8, 7       -x|---
F     1              8        7, 6        x|
F#    1              8        7, 6       #x|
G     2              7        6, 5       -x|---
D#    6              3        2, 1       #x|
```

The sharp notes and their letters share a row, and only the head cell changes.

## Code

**Token scan.** The input is read once and cut into tokens.

```nim
proc nextToken(): string =
  while scanPos < inputLength and inputData[scanPos] in {' ', '\t', '\r', '\n'}:
    inc scanPos
  result = ""
  while scanPos < inputLength and inputData[scanPos] notin {' ', '\t', '\r', '\n'}:
    result.add inputData[scanPos]
    inc scanPos
```

Any whitespace separates tokens, so spaces, tabs, CRLF and blank lines all parse. It costs one pass over the buffer.

**Height table.** The row counts down from E.

```nim
proc diatonicIndex(letter: char): int =
  case letter
  of 'E': 0
  of 'F': 1
  of 'G': 2
  of 'A': 3
  of 'B': 4
  of 'C': 5
  of 'D': 6
  else: 0
```

`lowestNoteRow` is 9, so the head row is nine minus this index, a constant-time lookup.

**Glyph stamp.** One note writes its head, stem and flag.

```nim
          for columnIndex in 0 ..< slotWidth:
            var drawn = background
            if columnIndex == 0 and isSharp and rowIndex == noteRow:
              drawn = '#'
            elif columnIndex == 1 and rowIndex == noteRow:
              drawn = 'x'
            elif columnIndex == 2:
              if rowIndex == noteRow or rowIndex == noteRow - 1 or rowIndex == noteRow - 2:
                drawn = '|'
            elif columnIndex == 3 and rowIndex == noteRow - 2:
              drawn = '\\'
            outputBuffer.add drawn
```

The six columns are fixed, so each column decides from the row alone. No collision check is needed.

**Borders and flush.** The doubled borders mark the ends.

```nim
      if blockIndex == 0:
        outputBuffer.add '|'
      else:
        outputBuffer.add ' '
      outputBuffer.add '|'
```

The first block keeps the extra left border and every later block starts with a space. The buffer flushes at `outputFlushThreshold` bytes.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(input bytes)` |
| Draw | `O(N)` per case | `O(1)` per note |
| Output | `O(N)` per case | `O(block buffer)` |

Each note touches at most 11 rows, so the work per note is constant.

| Measure | Big O |
|---|---|
| Time | `O(total notes)` |
| Space | `O(input bytes)` |

A per-note search for free columns would cost `O(N^2)`; the fixed grid removes it.
