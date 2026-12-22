# PATT — Pattern Matching (SPOJ)

Problem URL: https://www.spoj.com/problems/PATT/

## Problem

Given a regular expression and a text line, find the leftmost matching substring. If multiple matches share that start position, pick the longest one.

The regex supports `.` for any character, `[c1-c2]` for a character range, and `[^c1-c2]` for a negated range. It also supports `*` (zero or more), `+` (one or more), and `\` to escape the next character.

### Input

- Every two lines form one pattern-matching pair: regex first, text second.
- Each line has at most `80` characters.
- A line equal to `end` stops input, and premature EOF also stops input.

### Output

- Print each text line with parentheses around its leftmost longest matching substring.
- If no substring matches, print the text line unchanged.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Line length | `<= 80` characters |
| Time limit | `5454 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

No upper bound is stated for the number of pairs.

### Sample

Input:

```text
.*
asdf
f.*d.
sefdfsde
[0-9]+
asd345dsf
[^\*-\*]
**asdf**fasd
b[a-z]*r[s-u]*
abcdefghijklmnopqrstuvwxyz
[T-F]
dfkgjf
end
```

Output:

```text
(asdf)
se(fdfsde)
asd(345)dsf
**(a)sdf**fasd
a(bcdefghijklmnopqrstu)vwxyz
dfkgjf
```

## Idea

Think of runners moving down a short track where each runner wears their starting lane number. When two runners reach the same checkpoint together, only the runner from the smallest lane stays.

This program uses a single-pass nondeterministic finite automaton (NFA) dynamic program over the compiled pattern atoms. Each character costs `O(m)` work for `m` atoms, and a naive backtracking matcher can take exponential time on stacked `*` quantifiers.

Tracking the earliest valid start index per state finds the exact leftmost longest match in one scan.

## Why It Works

1. Every pattern atom maps to a 256-bit `CharMask` (`array[4, uint64]`), so checking any byte takes constant time.
2. Splitting `+` into one exact atom followed by one `*` atom leaves only exact transitions and `*` self-loops.
3. Because there is no alternation or grouping, epsilon closure needs one forward pass from `0` to `atomCount - 1`.
4. `startPos[j]` holds the smallest start index reaching state `j` after consuming text up to `pos`.
5. Seeding `startPos[0]` only when `pos <= bestL` ignores starts strictly to the right of an existing match.
6. Whenever `startPos[atomCount]` equals `bestL` at a larger `pos`, `bestR` updates to keep the longest match.
7. Reversed ranges like `[T-F]` leave an empty mask, and negated reversed ranges like `[^T-F]` invert to all 256 bits.
8. When no active state remains with `origin <= bestL` and `pos >= bestL`, the scan stops early.

This table maps each key symbol to its role in the matching pass.

| Term | Meaning |
| --- | --- |
| `CharMask` | 256-bit set covering all byte values `0..255` |
| `isStar` | True when the atom repeats zero or more times |
| `startPos` | Earliest start index reaching each NFA state |
| `bestL`, `bestR` | Leftmost start and farthest end of the current best match |
| `infPos` | Sentinel value `textLen + 1` marking unreachable states |

Every term corresponds directly to one variable or field in the solver.

### Worked Example

Trace `f.*d.` against `sefdfsde` (`textLen = 8`). The compiled atoms are `0: f`, `1: .*`, `2: d`, `3: .`.

This table shows `startPos` after epsilon closure at each `pos`, using `-` for `infPos`.

| `pos` | `source[pos]` | `startPos` `[0,1,2,3,4]` | `(bestL, bestR)` |
| --- | --- | --- | --- |
| `0` | `s` | `[0,-,-,-,-]` | `(-,-1)` |
| `1` | `e` | `[1,-,-,-,-]` | `(-,-1)` |
| `2` | `f` | `[2,-,-,-,-]` | `(-,-1)` |
| `3` | `d` | `[3,2,2,-,-]` | `(-,-1)` |
| `4` | `f` | `[4,2,2,2,-]` | `(-,-1)` |
| `5` | `s` | `[5,2,2,-,2]` | `(2,5)` |
| `6` | `d` | `[-,2,2,-,-]` | `(2,5)` |
| `7` | `e` | `[-,2,2,2,-]` | `(2,5)` |
| `8` | `END` | `[-,2,2,-,2]` | `(2,8)` |

At `pos = 5`, the matcher finds `fdf` at `(2, 5)`. Because state `1` keeps start `2`, the scan reaches `pos = 8` and extends the answer to `se(fdfsde)`.

## Code

Bulk input reads stdin once into a single string with a chunked buffer.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

This avoids per-line allocation and syscall overhead across large inputs. The loop stops cleanly when `readBuffer` returns `0` or less. Total cost is `O(totalBytes)`.

The pattern compiler parses literals, escapes, dots, character classes, and quantifiers into a flat atom list.

```nim
proc compilePattern(source: string, patStart, patEnd: int,
                    parsed, atoms: var seq[RegexAtom]) =
  parsed.setLen(0)
  var idx = patStart
  while idx < patEnd:
    let ch = source[idx]
    if ch == '*' or ch == '+':
      if parsed.len > 0:
        let lastIdx = parsed.len - 1
        if ch == '*':
          parsed[lastIdx].quant = 1'u8
        elif parsed[lastIdx].quant == 0'u8:
          parsed[lastIdx].quant = 2'u8
        idx += 1
      else:
        var atom: RegexAtom
        clearMask(atom.mask)
        setMaskBit(atom.mask, ord(ch))
        atom.quant = 0'u8
        parsed.add(atom)
        idx += 1
    elif ch == '.':
      var atom: RegexAtom
      fillMask(atom.mask)
      atom.quant = 0'u8
      parsed.add(atom)
      idx += 1
    elif ch == '\\':
      var atom: RegexAtom
      clearMask(atom.mask)
      let code = readEscapedByte(source, idx, patEnd)
      setMaskBit(atom.mask, code)
      atom.quant = 0'u8
      parsed.add(atom)
    elif ch == '[':
      idx += 1
      var negated = false
      if idx < patEnd and source[idx] == '^':
        negated = true
        idx += 1
      var atom: RegexAtom
      clearMask(atom.mask)
      while idx < patEnd and source[idx] != ']':
        let lowCode = readEscapedByte(source, idx, patEnd)
        if idx < patEnd and source[idx] == '-' and
           idx + 1 < patEnd and source[idx + 1] != ']':
          idx += 1
          let highCode = readEscapedByte(source, idx, patEnd)
          var code = lowCode
          while code <= highCode:
            setMaskBit(atom.mask, code)
            code += 1
        else:
          setMaskBit(atom.mask, lowCode)
      if idx < patEnd and source[idx] == ']':
        idx += 1
      if negated:
        invertMask(atom.mask)
      atom.quant = 0'u8
      parsed.add(atom)
    else:
      var atom: RegexAtom
      clearMask(atom.mask)
      setMaskBit(atom.mask, ord(ch))
      atom.quant = 0'u8
      parsed.add(atom)
      idx += 1

  atoms.setLen(0)
  for i in 0 ..< parsed.len:
    var atom = parsed[i]
    if atom.quant == 0'u8:
      atom.isStar = false
      atoms.add(atom)
    elif atom.quant == 1'u8:
      atom.isStar = true
      atoms.add(atom)
    else:
      atom.isStar = false
      atoms.add(atom)
      atom.isStar = true
      atoms.add(atom)
```

Combining stacked quantifiers keeps `*` dominant over `+`. Expanding `+` into exact plus `*` simplifies the matcher to two transition rules. Reusing `parsed` and `atoms` avoids heap churn per pair.

The matcher runs the single-pass earliest-start NFA scan over the text slice.

```nim
proc findLeftmostLongest(source: string, textStart, textEnd: int,
                         atoms: seq[RegexAtom],
                         startPos, nextPos: var seq[int],
                         bestLeft, bestRight: var int): bool =
  let textLen = textEnd - textStart
  let atomCount = atoms.len
  let stateCount = atomCount + 1
  if startPos.len < stateCount:
    startPos.setLen(stateCount)
    nextPos.setLen(stateCount)
  let infPos = textLen + 1
  for j in 0 .. atomCount:
    startPos[j] = infPos
  var bestL = infPos
  var bestR = -1
  var pos = 0
  while true:
    if pos <= bestL and pos < startPos[0]:
      startPos[0] = pos
    for j in 0 ..< atomCount:
      if atoms[j].isStar and startPos[j] < startPos[j + 1]:
        startPos[j + 1] = startPos[j]
    let acceptStart = startPos[atomCount]
    if acceptStart < bestL:
      bestL = acceptStart
      bestR = pos
    elif acceptStart == bestL and bestL <= textLen:
      bestR = pos
    if pos == textLen:
      break
    for j in 0 .. atomCount:
      nextPos[j] = infPos
    let code = ord(source[textStart + pos])
    let wordIdx = code shr 6
    let bitMask = 1'u64 shl (code and 63)
    var limitStart = bestL
    if limitStart > textLen:
      limitStart = textLen
    var anyActive = false
    for j in 0 ..< atomCount:
      let origin = startPos[j]
      if origin <= limitStart and (atoms[j].mask[wordIdx] and bitMask) != 0'u64:
        anyActive = true
        if atoms[j].isStar:
          if origin < nextPos[j]:
            nextPos[j] = origin
        else:
          if origin < nextPos[j + 1]:
            nextPos[j + 1] = origin
    swap(startPos, nextPos)
    if not anyActive and pos >= bestL:
      break
    pos += 1
  if bestL <= textLen:
    bestLeft = bestL
    bestRight = bestR
    return true
  return false
```

Clamping `limitStart` to `textLen` stops unreachable `infPos` entries from matching. The early exit stops work once no candidate start at or before `bestL` survives. Total cost is `O(textLen * atomCount)`.

The line reader and buffered writer process pairs without copying lines or flushing per line.

```nim
proc readNextLine(source: string, cursor: var int,
                  lineStart, lineEnd: var int): bool =
  let totalLen = source.len
  if cursor >= totalLen:
    return false
  lineStart = cursor
  var pos = cursor
  while pos < totalLen and source[pos] != '\n':
    pos += 1
  lineEnd = pos
  if lineEnd > lineStart and source[lineEnd - 1] == '\r':
    lineEnd -= 1
  if pos < totalLen:
    cursor = pos + 1
  else:
    cursor = totalLen
  return true

proc isEndLine(source: string, lineStart, lineEnd: int): bool =
  result = (lineEnd - lineStart == 3) and
           source[lineStart] == 'e' and
           source[lineStart + 1] == 'n' and
           source[lineStart + 2] == 'd'

proc solve() =
  let inputData = readAllInput()
  var outBuf = newStringOfCap(outChunkBytes)
  var parsed = newSeqOfCap[RegexAtom](128)
  var atoms = newSeqOfCap[RegexAtom](128)
  var startPos = newSeqOfCap[int](128)
  var nextPos = newSeqOfCap[int](128)
  var cursor = 0
  var patStart = 0
  var patEnd = 0
  var textStart = 0
  var textEnd = 0
  while readNextLine(inputData, cursor, patStart, patEnd):
    if isEndLine(inputData, patStart, patEnd):
      break
    if not readNextLine(inputData, cursor, textStart, textEnd):
      break
    compilePattern(inputData, patStart, patEnd, parsed, atoms)
    var bestLeft = 0
    var bestRight = 0
    if findLeftmostLongest(inputData, textStart, textEnd, atoms,
                           startPos, nextPos, bestLeft, bestRight):
      appendSlice(outBuf, inputData, textStart, textStart + bestLeft)
      appendChar(outBuf, '(')
      appendSlice(outBuf, inputData, textStart + bestLeft, textStart + bestRight)
      appendChar(outBuf, ')')
      appendSlice(outBuf, inputData, textStart + bestRight, textEnd)
      appendChar(outBuf, '\n')
    else:
      appendSlice(outBuf, inputData, textStart, textEnd)
      appendChar(outBuf, '\n')
  flushOutput(outBuf)

solve()
```

Stripping one trailing `\r` handles CRLF line endings without touching spaces. Both `end` and premature EOF terminate the loop cleanly. The final `flushOutput` writes any remaining buffered bytes.

## Complexity

Let `P` be the pattern length, `N` be the text length, and `m <= P` be the expanded atom count.

This table lists time and space cost for each phase and the full program.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk read | `O(totalBytes)` | `O(totalBytes)` |
| Compile pattern | `O(P)` per pair | `O(m)` |
| NFA scan | `O(N * m)` per pair | `O(m)` |
| Buffered write | `O(totalOutputBytes)` | `O(outChunkBytes)` |
| Total per pair | `O(P + N * m)` | `O(m)` |

With `P <= 80` and `N <= 80`, each pair executes at most a few thousand integer operations. A naive backtracking matcher instead risks exponential time on repeated quantifiers such as `a*a*...b`.
