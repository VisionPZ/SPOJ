# DELCOMM — DEL Command (SPOJ)

<https://www.spoj.com/problems/DELCOMM/>

## Problem

Decide whether one MS-DOS `DEL` wildcard can delete exactly the files marked `-` and keep every file marked `+`.

Input: `M`, a blank line, then `M` datasets separated by blank lines. Each dataset lists `±NAME.EXT` lines, one file per line. Output `DEL wildcard` or `IMPOSSIBLE` per dataset, with a blank line between datasets.

| Item | Bound |
|---|---|
| Datasets `M` | unspecified |
| Files per dataset | at most 1000, at least one to delete |
| Name length | 1 to 8 capitals or digits |
| Extension length | 0 to 3 capitals or digits |
| Judge limit | 4809 ms, 1536 MB |

The 1000-file limit drives the design: a fixed amount of work per file per dataset.

The sample case:

```
1

-BP.EXE
-BPC.EXE
+TURBO.EXE

```

```
DEL ?P*.*

```

## Idea

Build the tightest wildcard that covers every file to delete, then loosen positions that still separate the kept files. Think of it as cutting a stencil to fit the deleted names, then widening holes where the kept names cannot slip through.

The program first builds a mask per component, the official "common prefix then star" rule. It then widens each mask: try `*` for the whole component, turn literals into `?`, and extend a trailing `*`. Each trial is checked against every kept file. One pass over the files costs O(1000) per trial, and trials are bounded by the 8-name and 3-extension lengths. Trying every legal wildcard would be exponential.

Takeaway: start tight, then loosen only where the kept files stay out.

## Why It Works

Three facts carry the proof.

1. A file is deleted when its name matches the name mask and its extension matches the extension mask.
2. The common-prefix mask covers every deleted file, because it uses a literal only where all deleted files agree.
3. Widening a mask never loses a deleted file, since `?` and `*` accept everything a literal accepts.

| Term | Meaning |
|---|---|
| `createMask` | common prefix of a component, with `*` when lengths differ |
| `fits` | true when a value matches a mask |
| `separates` | true when no kept file matches both masks |
| `widenComponent` | loosens one mask while `separates` stays true |

The table shows that every widen step preserves both required properties.

A script-traced example from `gen.py` uses deleted `BP.EXE`, `BPC.EXE` and kept `TURBO.EXE`:

```
base name: BP*     base ext: EXE
name whole *       TURBO matches -> reject
name pos 1 B -> ?  ?P* keeps TURBO out -> accept
ext whole *        ?P* keeps TURBO out -> accept
final: DEL ?P*.*
```

The final command deletes both marked files and leaves `TURBO.EXE`, matching the sample.

## Code

**Input reader.** The whole stream is read once; lines are split by index, not by tokens.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

One `readLine` loop captures every blank line. Dataset boundaries come from blank lines during parsing.

**Mask builder.** One literal per agreeing position, then a trailing star when lengths differ.

```nim
proc createMask(names: seq[string]): string =
  var mask = ""
  for charPos in 0 ..< nameLength:
    var sameChar = true
    var oneEnded = false
    var allEnded = true
    for name in names:
      if name.len <= charPos:
        oneEnded = true
      else:
        allEnded = false
    if allEnded or oneEnded:
      if not allEnded: mask.add '*'
      return mask
    var lastChar = ' '
    for name in names:
      if lastChar == ' ':
        lastChar = name[charPos]
      elif lastChar != name[charPos]:
        sameChar = false
    if sameChar:
      mask.add lastChar
    else:
      mask.add '?'
  return mask
```

The loop bound is 8 for names and 3 for extensions. Stopping at the first shorter name is what produces the trailing star.

**Matcher.** A star accepts the rest of the value; a question mark accepts one character.

```nim
proc fits(value: string, mask: string): bool =
  for charPos in 0 ..< mask.len:
    if mask[charPos] == '*': return true
    if charPos >= value.len: return false
    if mask[charPos] != '?' and mask[charPos] != value[charPos]:
      return false
  return value.len == mask.len
```

Without a star, lengths must match exactly. That rule is what keeps `?P*` from matching a one-character name.

**Widening.** Each loosened mask is accepted only when no kept file matches both components.

```nim
proc widenComponent(baseMask: string, isName: bool,
                    nameMask: var string, extMask: var string,
                    keepNames: seq[string], keepExts: seq[string]) =
  if baseMask == "*": return
  var candidateName = if isName: "*" else: nameMask
  var candidateExt = if isName: extMask else: "*"
  if separates(candidateName, candidateExt, keepNames, keepExts):
    if isName: nameMask = candidateName else: extMask = candidateExt
    return
  var widened = baseMask
  for charPos in 0 ..< widened.len:
    if widened[charPos] == '*': break
    if widened[charPos] == '?': continue
    let savedChar = widened[charPos]
    widened[charPos] = '?'
    candidateName = if isName: widened else: nameMask
    candidateExt = if isName: extMask else: widened
    if not separates(candidateName, candidateExt, keepNames, keepExts):
      widened[charPos] = savedChar
  for starStart in 0 ..< widened.len:
    var withStar = widened[0 ..< starStart]
    withStar.add '*'
    candidateName = if isName: withStar else: nameMask
    candidateExt = if isName: extMask else: withStar
    if separates(candidateName, candidateExt, keepNames, keepExts):
      widened = withStar
      break
  if isName: nameMask = widened else: extMask = widened
```

The first trial tries a whole-component star. Then each literal is tested in order, and finally a trailing star is extended. Every trial is checked against all kept files before it is kept.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| One dataset | at most 11 mask trials times 1000 files | lists of file components |
| Output | one write per 256 KiB block | block buffer |

The table shows that each dataset costs a small constant times the file count.

| Measure | Big O |
|---|---|
| Time | O(total files) |
| Space | O(files per dataset + block buffer) |

Enumerating every legal wildcard would be exponential in the 8-character name length. The tighten-then-widen path stays linear in the file count.
