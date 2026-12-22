# TONES — Tone Transposition (SPOJ)

<https://www.spoj.com/problems/TONES/>

## Problem

Each test case gives a list of musical chords and a semitone shift `t`. Shift every chord root by `t` steps around the 12-note sharp scale and keep its suffix unchanged.

Each case contains three lines: `n` (`n <= 1000`), `t` (`-12 <= t <= +12`), and `n` space-separated chords. Chords contain at most `15` characters using letters, digits, `(`, `)`, `#`, and `-`, with no flat roots and no bass inversions.

Input stops when `n = 0`. Print one line per case containing the transposed chords separated by single spaces.

The table below lists the problem limits and source cap.

| Item | Bound |
|---|---|
| Chords per case `n` | `1 <= n <= 1000` (ends at `0`) |
| Semitone shift `t` | `-12 <= t <= +12` (optional `+` or `-`) |
| Chord length | at most `15` characters |
| Judge limit | `10000 ms`, `1536 MB`, `50000 B` source |

The note ring is `C C# D D# E F F# G G# A A# B`. The sample below sets the output format.

```
7 
-3 
C D E F G A B 
8 
+2 
C Am Dm G C Am Dm G 
4 
+4 
F#m D A E 
5
+2 
Gmaj7 D D#dim7 Em7 C9 
0
```

Sample output:

```
A B C# D E F# G#
D Bm Em A D Bm Em A
A#m F# C# G#
Amaj7 E Fdim7 F#m7 D9
```

## Idea

Think of the twelve notes as hours on a 12-hour clock dial turned by `t` ticks. We map each chord root letter with a 7-entry array, add `1` for a leading `#`, and shift modulo `12`.

The suffix after the root copies straight into a buffered writer, so each chord costs `O(L)` work where `L <= 15`. A naive search through the note list or string-splitting pass wastes allocations and risks replacing `#` or root letters inside the suffix.

Constant-table indexing turns every chord into one arithmetic wrap and one suffix copy.

## Why It Works

Four facts guarantee exact transposition for every valid chord.

1. The seven natural letters `A` through `G` occupy fixed positions on the 12-note chromatic ring (`A=9, B=11, C=0, D=2, E=4, F=5, G=7`).
2. A `#` immediately after the root letter raises that note index by `1`; any later `#` belongs to the suffix and stays untouched.
3. Normalizing `shiftStep` into `0..11` turns negative shifts (`-12..-1`) into equivalent forward steps before adding.
4. Adding `shiftStep` modulo `12` wraps `B + 1` to `C` and `C - 1` to `B` without special branches.

The table below lists the core symbols in the program.

| Term | Meaning |
|---|---|
| `noteNames` | 12-entry array holding `C` through `B` with sharps |
| `letterOffsets` | 7-entry map from `A..G` to semitone positions |
| `shiftStep` | normalized forward shift in `0..11` |
| `suffixPos` | first index after the root letter and optional `#` |
| `flushBlockBytes` | output buffer flush threshold (`262144` bytes) |

Every lookup uses an integer offset and never allocates per chord.

Applying the rule to sample case 4 (`n = 5`, `t = +2`, `shiftStep = 2`) produces these steps.

| Input chord | Root | Base index | Suffix | New index | Output chord |
|---|---|---|---|---|---|
| `Gmaj7` | `G` | `7` | `maj7` | `(7 + 2) mod 12 = 9` (`A`) | `Amaj7` |
| `D` | `D` | `2` | `` | `(2 + 2) mod 12 = 4` (`E`) | `E` |
| `D#dim7` | `D#` | `3` | `dim7` | `(3 + 2) mod 12 = 5` (`F`) | `Fdim7` |
| `Em7` | `E` | `4` | `m7` | `(4 + 2) mod 12 = 6` (`F#`) | `F#m7` |
| `C9` | `C` | `0` | `9` | `(0 + 2) mod 12 = 2` (`D`) | `D9` |

Joining the output column yields `Amaj7 E Fdim7 F#m7 D9`, matching sample line 4 byte for byte.

## Code

**Constants and chromatic lookup tables.** Stores the 12 note names and the 7 natural-letter offsets in static arrays.

```nim
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const firstUpperLetter = 65
const semitoneCount = 12
const noteNames: array[semitoneCount, string] = [
  "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"
]
const letterOffsets: array[7, int] = [9, 11, 0, 2, 4, 5, 7]
```

Static sizing avoids runtime setup and keeps every note lookup at `O(1)`.

**Whitespace and signed integer scanner.** Skips spaces, tabs, carriage returns, and newlines, then parses optional `+` or `-` signs without allocating tokens.

```nim
proc skipWhitespace(inputData: string, scanPos: var int, inputLength: int) =
  while scanPos < inputLength and inputData[scanPos] <= ' ':
    inc scanPos

proc nextInt(inputData: string, scanPos: var int, inputLength: int): int =
  skipWhitespace(inputData, scanPos, inputLength)
  var signValue = 1
  if scanPos < inputLength:
    if inputData[scanPos] == '-':
      signValue = -1
      inc scanPos
    elif inputData[scanPos] == '+':
      inc scanPos
  var parsedValue = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return signValue * parsedValue
```

Handling `+` explicitly avoids misreading shifts such as `+2` or `+12`, and each byte scans at most once.

**Chord transposition writer.** Extracts the root letter and optional leading `#`, wraps modulo `12`, and copies the suffix verbatim into `outputBuffer`.

```nim
proc appendTransposedChord(outputBuffer: var string, inputData: string, chordStart, chordEnd, shiftStep: int) =
  let rootIndex = int(inputData[chordStart]) - firstUpperLetter
  var noteIndex = letterOffsets[rootIndex]
  var suffixPos = chordStart + 1
  if suffixPos < chordEnd and inputData[suffixPos] == '#':
    inc noteIndex
    inc suffixPos
  let targetIndex = (noteIndex + shiftStep) mod semitoneCount
  outputBuffer.add noteNames[targetIndex]
  for charIndex in suffixPos ..< chordEnd:
    outputBuffer.add inputData[charIndex]
```

Checking `#` only at `chordStart + 1` protects `#`, `b`, and root letters inside suffixes, at cost `O(chordEnd - chordStart)`.

**Bulk reader, main loop, and block writer.** Loads stdin once, normalizes `shiftStep` into `0..11`, processes each chord in place, and flushes every `262144` bytes.

```nim
proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add '\n'
  let inputLength = inputData.len
  var scanPos = 0
  var outputBuffer = ""
  while true:
    let chordCount = nextInt(inputData, scanPos, inputLength)
    if chordCount == 0:
      break
    let rawShift = nextInt(inputData, scanPos, inputLength)
    var shiftStep = rawShift mod semitoneCount
    if shiftStep < 0:
      shiftStep = shiftStep + semitoneCount
    for chordIndex in 0 ..< chordCount:
      skipWhitespace(inputData, scanPos, inputLength)
      let chordStart = scanPos
      while scanPos < inputLength and inputData[scanPos] > ' ':
        inc scanPos
      if chordIndex > 0:
        outputBuffer.add ' '
      appendTransposedChord(outputBuffer, inputData, chordStart, scanPos, shiftStep)
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
    outputBuffer.add '\n'
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Appending `'\n'` after every read line handles missing trailing newlines at EOF, and the final flush drains any remaining bytes.

## Complexity

Total runtime scales linearly with total input byte count `B` across all cases.

The table below gives time and space for each phase.

| Phase | Time | Space |
|---|---|---|
| Bulk input load | `O(B)` | `O(B)` |
| Case scanning and root wrap | `O(B)` | `O(1)` |
| Block-buffered output | `O(B)` | `O(flushBlockBytes)` |
| Total | `O(B)` | `O(B + flushBlockBytes)` |

Every byte is read once and written at most once, with output chord length bounded by `16` bytes. Naive token splitting also runs in `O(B)` time, but allocates per chord and pays per-line flush overhead.

Linear scanning and constant-table lookup match the byte lower bound.
