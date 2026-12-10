# AUTOMATA — GAME2 (SPOJ)

<https://www.spoj.com/problems/AUTOMATA/>

## Problem

A pattern describes a set of words. Lowercase letters stand for themselves, `?` stands for zero or one arbitrary character, and `*` stands for any run of characters, including an empty run. Decide whether the whole subject word belongs to that set. A substring match does not count.

The input starts with the case count T. Each case gives the pattern L on one line and the subject S on the next line. Print `Yes` when S belongs to L, otherwise `No`.

| item | bound |
|---|---|
| test cases T | 1 to 50 |
| pattern length | 1 to 10000 |
| subject length | 1 to 10000 |
| pattern alphabet | a-z, `?`, `*` |
| subject alphabet | a-z |
| judge limit | 1000 ms, 1536 MB |
| source limit | 50000 bytes |

Sample input:

```
5
a?b
acb
a?b
abbb
a*b
abbbb
a*b
asbdfuisdhfsbdfsdfb
abb

bb
```

Sample output:

```
Yes
No
Yes
Yes
No
```

The optional character is real: `a?b` accepts `ab`, `acb`, and `abb`, but rejects `abbb`. The sample's blank line is layout only; the scanner treats it as a separator.

## Idea

Treat the pattern as a row of switches and keep a checklist of the subject positions the pattern can reach. This is bit-parallel dynamic programming: bit j records whether the pattern read so far can match the first j characters of the subject. A letter keeps only shifted bits that land on the same letter, `?` keeps both the unshifted and the shifted bits, and `*` fills every later bit because it can swallow any gap. Each pattern character costs O(subject length / 64) word operations, while the plain table costs one cell per pattern-subject pair.

## Why It Works

1. Bit j means the pattern prefix read so far matches exactly the first j subject characters.
2. A letter c moves a reachable position j to j+1 when subject[j] equals c.
3. A `?` keeps j reachable when it consumes nothing and adds j+1 when it consumes one character.
4. A `*` makes every position at or after the lowest reachable position reachable, because the star can swallow the gap.
5. After the last pattern character, the answer is `Yes` only when bit n is reachable, where n is the subject length.

| pattern character | bit j becomes reachable when |
|---|---|
| letter c | bit j-1 was reachable and subject[j-1] equals c |
| `?` | bit j or bit j-1 was reachable |
| `*` | some bit k with k <= j was reachable |

The table below traces the two cases that separate optional matching from a single-character wildcard.

| step | `a?b` against `ab` | `a?b` against `abbb` |
|---|---|---|
| start | {0} | {0} |
| a | {1} | {1} |
| ? | {1, 2} | {1, 2} |
| b | {2} | {2, 3} |
| accept bit | 2 is set, `Yes` | 4 is not set, `No` |

In `ab`, the `?` may consume one character or none, and the final `b` lands on position 2. In `abbb`, the pattern can cover at most three characters, so the final bit stays unset.

## Code

**Constants.** One flush threshold and one all-ones word.

```nim
const flushBlockBytes = 1 shl 17
const allBits = not 0'u64
```

**Input and tokens.** The reader loads stdin once and returns whitespace-delimited strings.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc nextToken(data: string, pos: var int): string =
  while pos < data.len and data[pos] <= ' ':
    pos += 1
  result = ""
  while pos < data.len and data[pos] > ' ':
    result.add data[pos]
    pos += 1
```

The scanner skips every whitespace byte, so blank lines between cases cost nothing.

**Matcher.** One bit row per pattern character; `?` is optional and `*` closes a prefix.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc wildcardMatch(pattern: string, text: string): bool =
  let wordCount = text.len div 64 + 1
  var charMask = newSeq[uint64](26 * wordCount)
  for textPos in 0 ..< text.len:
    let charIndex = int(text[textPos]) - 97
    let slot = charIndex * wordCount + (textPos + 1) div 64
    charMask[slot] = charMask[slot] or (1'u64 shl ((textPos + 1) and 63))
  var current = newSeq[uint64](wordCount)
  var following = newSeq[uint64](wordCount)
  current[0] = 1'u64
  for patternPos in 0 ..< pattern.len:
    let token = pattern[patternPos]
    if token == '*':
      var startWord = -1
      var startBit = 0
      for wordIndex in 0 ..< wordCount:
        if current[wordIndex] != 0'u64:
          startWord = wordIndex
          while (current[wordIndex] and (1'u64 shl startBit)) == 0'u64:
            startBit += 1
          break
      if startWord < 0:
        return false
      for wordIndex in 0 ..< startWord:
        following[wordIndex] = 0'u64
      following[startWord] = allBits shl startBit
      for wordIndex in startWord + 1 ..< wordCount:
        following[wordIndex] = allBits
    elif token == '?':
      var carry = 0'u64
      var alive = 0'u64
      for wordIndex in 0 ..< wordCount:
        let word = current[wordIndex]
        let shifted = word or (word shl 1) or carry
        following[wordIndex] = shifted
        carry = word shr 63
        alive = alive or shifted
      if alive == 0'u64:
        return false
    else:
      let base = (int(token) - 97) * wordCount
      var carry = 0'u64
      var alive = 0'u64
      for wordIndex in 0 ..< wordCount:
        let word = current[wordIndex]
        let shifted = ((word shl 1) or carry) and charMask[base + wordIndex]
        following[wordIndex] = shifted
        carry = word shr 63
        alive = alive or shifted
      if alive == 0'u64:
        return false
    swap(current, following)
  return ((current[text.len div 64] shr (text.len and 63)) and 1'u64) != 0'u64
```

An empty row returns early. The letter masks cost 26 rows of words; `?` and the letters overwrite every word, and `*` fills from its lowest reachable bit.

**Driver.** Each case appends one answer line to the shared buffer.

```nim
let testCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. testCount - 1:
  let language = nextToken(inputData, scanPos)
  let subject = nextToken(inputData, scanPos)
  if wildcardMatch(language, subject):
    appendOutput("Yes\n")
  else:
    appendOutput("No\n")
stdout.write outputBuffer
outputBuffer.setLen 0
```

No per-line writes happen inside the loop. A single final flush emits all answers.

## Complexity

The scan walks each pattern character once and updates one bit row.

| phase | time | space |
|---|---|---|
| input read | one pass over all tokens | one input string |
| one case match | O(pattern length x subject words) | 26 letter masks plus two bit rows |
| output | one line per case | one block buffer |

| measure | Big O |
|---|---|
| time | O(pattern length x subject length / 64) per case |
| space | O(subject length) words |

A plain dynamic-programming table spends O(pattern length x subject length) cells on every case. The bit-parallel row keeps the same rule but tests 64 subject positions per word operation.
