# SUBS — String it out (SPOJ)

<https://www.spoj.com/problems/SUBS/>

## Problem

For each pair of strings X and Y, find the largest M. Repeat every character of X exactly M times. That expanded string must be a subsequence of Y.

Input starts with t ≤ 20. Each case gives X on one line and Y on the next line. Output one integer per case: the largest M.

| Item | Bound |
|---|---|
| Test cases t | at most 20 |
| Length of X and Y | at most 500 010 characters each |
| Alphabet | lowercase letters 'a' to 'z' |
| Judge limit | 4.823 s, 1536 MB |

Sum of string lengths drives the scan design.

The sample case:

```
3
abc
aabbcc
abc
bbccc
abcdef
abc
```

```
2
0
0
```

## Idea

Treat X^M as a long shopping list that Y must fill in order. Check off the next needed letter whenever Y offers it.

Binary search on M with a greedy subsequence check. Each check walks Y once and consumes M copies of each character of X. The cost is O(|X| + |Y|) per check. Searching for every occurrence from scratch repeats that walk many times.

One scan per candidate, and at most about 19 candidates, settle each case.

## Why It Works

1. X^M holds M copies of each character of X, in the order of X's positions.
2. Taking the earliest matching letter of Y never blocks a later group.
3. Feasibility is monotone: if M works, every smaller M also works.
4. Character counts give a safe upper bound before the search starts.

The search terms and their meanings:

| Term | Meaning |
|---|---|
| `patternFreq` | count of each letter inside X |
| `sourceFreq` | count of each letter inside Y |
| `upperBound` | smallest count ratio, capped by `source.len div pattern.len` |
| `canEmbed` | true when Y supplies all groups in order |
| `lowerBound` | largest feasible M found so far |

The ratios and the ratio bound decide the search range.

A worked example:

```
pattern = aba     source = aabaa
source counts: a=4, b=1
pattern counts: a=2, b=1
upper bound = min(4/2, 1/1) = 1
check M=1: a -> source[0], b -> source[2], a -> source[3]
result: feasible, answer 1
```

The trace shows why one b caps the answer at one copy.

## Code

**Token reader and checker.** The next two procedures parse words and test one candidate.

```nim
proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  let startPos = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  return data[startPos ..< pos]

proc canEmbed(pattern, source: string, copies: int): bool =
  if copies == 0: return true
  var sourcePos = 0
  for wanted in pattern:
    var needed = copies
    while needed > 0 and sourcePos < source.len:
      if source[sourcePos] == wanted: needed -= 1
      sourcePos += 1
    if needed > 0: return false
  return true
```

`nextToken` skips whitespace and returns one slice of the input buffer. `canEmbed` moves `sourcePos` only forward. The loop costs O(|X| + |Y|) per call.

**Buffered output.** One string collects every answer line.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

`appendOutput` writes when the buffer reaches `flushBlockBytes`. `setLen 0` reuses the same allocation. A final write emits the tail.

**Driver.** The program bounds the answer, then searches it.

```nim
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let pattern = nextToken(inputData, scanPos)
  let source = nextToken(inputData, scanPos)
  var patternFreq = repeat(0, alphabetSize)
  var sourceFreq = repeat(0, alphabetSize)
  for wanted in pattern:
    patternFreq[int(wanted) - firstLetterValue] += 1
  for seen in source:
    sourceFreq[int(seen) - firstLetterValue] += 1
  var upperBound = source.len div pattern.len
  for letter in 0 ..< alphabetSize:
    if patternFreq[letter] > 0:
      let ratio = sourceFreq[letter] div patternFreq[letter]
      if ratio < upperBound: upperBound = ratio
  var lowerBound = 0
  while lowerBound < upperBound:
    let middle = (lowerBound + upperBound + 1) div 2
    if canEmbed(pattern, source, middle):
      lowerBound = middle
    else:
      upperBound = middle - 1
  appendOutput($lowerBound)
  outputBuffer.add '\n'
```

The upper bound uses all 26 letter counts. The midpoint test calls `canEmbed` once. Each case appends exactly one line with `appendOutput`.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over lines | input bytes |
| Frequency count | one pass over X and Y | 26 integers |
| Binary search | about log of the answer checks | constant |
| Output | one write per block | 256 KiB |

The input read and the checks dominate the run.

| Measure | Big O |
|---|---|
| Time per case | O((|X| + |Y|) log(|Y| / |X|)) |
| Space per case | O(|X| + |Y|) for input and buffers |

Expanding X^M for every candidate would cost one full scan per copy, up to |Y| / |X| times.
