# TRANSL — Translations (SPOJ)

<https://www.spoj.com/problems/TRANSL/>

## Problem

Recover the word-by-word translation that turns one sorted list of two-word phrases into the other sorted list.

Each input set gives `n`, then `n` phrases in language one and `n` translated phrases in language two. Stop at a line containing `0`. Output one `word1/word2` line per distinct language-one word, sorted by that word, with a blank line between sets.

| Item | Bound |
|---|---|
| Phrases per set | positive, at most 250 |
| Distinct words per set | at most 25 |
| Occurrences of a word in one position | at most 10 |
| Word characters | upper or lower case letters |
| Judge limit | 3324 ms |

The phrase count drives the cost; the word count caps the search space.

The sample case:

```
4
arlo zym
flub pleve
pleve dourm
pleve zym
bus seat
bus stop
hot seat
school bus
2
iv otas
otas re
ec t
eg ec
0
```

```
arlo/hot
dourm/stop
flub/school
pleve/bus
zym/seat

iv/eg
otas/ec
re/t
```

## Idea

Treat each phrase as an arrow between two words. The two sorted lists are the same arrow diagram with the vertex names erased. Finding the translation is matching the two diagrams.

The algorithm is constraint propagation with backtracking. A bit mask holds the possible translations of each word. Counts of incoming and outgoing arrows give the first masks, then phrase pairs remove impossible choices. When masks stay ambiguous, try one choice and propagate again.

Checking every permutation of 25 words is impossible. Propagation settles most words, so the search branches rarely.

Matching arrow diagrams by elimination beats trying every word ordering.

## Why It Works

Four facts carry the proof.

1. A translation maps words one to one and sends every phrase in list one to a phrase in list two. The two arrow diagrams are identical after renaming vertices.
2. A word's outgoing and incoming arrow counts survive renaming. Words with different counts can never translate each other.
3. If `x` might translate to `u`, then for each phrase starting with `x`, some phrase starting with `u` must have a matching second word. That test removes choices without losing the true translation.
4. A word with one remaining choice cannot be reused. If a target word has only one possible source, that source must take it.

The masks hold one bit per language-two word:

| Term | Meaning |
|---|---|
| `candidates[word]` | bit mask of possible translations |
| `outFirst`, `inFirst` | outgoing and incoming phrase counts in list one |
| `allowedSource` | images that can start a matching phrase |
| `allowedTarget` | images that can end a matching phrase |
| `branchWord` | word whose mask is narrowed first during search |

Each mask bit stands for one candidate translation, so tests are integer operations.

A script traced the first sample set. Counts are outgoing, then incoming.

```
arlo  (1,0) -> hot, school
dourm (0,1) -> stop
flub  (1,0) -> hot, school
pleve (2,1) -> bus
zym   (0,2) -> seat
phrase arlo zym needs an image pair ending in seat -> hot seat
arlo -> hot, so flub -> school
```

The arrow `arlo zym` fixes two masks at once. The rest follow by elimination.

## Code

**Input and words.** Bulk read, hand-scan tokens, and give each distinct word an index.

```nim
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add "\n"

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
  let start = pos
  while pos < data.len and data[pos] > ' ':
    pos += 1
  if start == pos: return ""
  return data[start .. pos - 1]

proc findWord(words: seq[string], token: string): int =
  for index in 0 ..< words.len:
    if words[index] == token: return index
  return -1

proc internWord(words: var seq[string], token: string): int =
  let existing = findWord(words, token)
  if existing >= 0: return existing
  words.add token
  return words.len - 1

proc bitCount(value: int): int =
  var current = value
  result = 0
  while current != 0:
    result += current and 1
    current = current shr 1
```

`nextToken` keeps the words intact; sorting phrase lines would destroy nothing. `internWord` reuses an index for repeated words. A mask fits in one integer because 25 words need 25 bits.

**Propagation.** Narrow masks until no phrase or one-to-one rule applies.

```nim
proc propagate(candidates: var seq[int], leftFirst: seq[int],
               rightFirst: seq[int], leftSecond: seq[int],
               rightSecond: seq[int], countFirst: int, countSecond: int): bool =
  while true:
    var changed = false
    for edge in 0 ..< leftFirst.len:
      let source = leftFirst[edge]
      let target = rightFirst[edge]
      var allowedSource = 0
      var allowedTarget = 0
      for other in 0 ..< leftSecond.len:
        let imageSource = leftSecond[other]
        let imageTarget = rightSecond[other]
        if (candidates[target] and (1 shl imageTarget)) != 0:
          allowedSource = allowedSource or (1 shl imageSource)
        if (candidates[source] and (1 shl imageSource)) != 0:
          allowedTarget = allowedTarget or (1 shl imageTarget)
      let narrowedSource = candidates[source] and allowedSource
      let narrowedTarget = candidates[target] and allowedTarget
      if narrowedSource != candidates[source]:
        candidates[source] = narrowedSource
        changed = true
      if narrowedTarget != candidates[target]:
        candidates[target] = narrowedTarget
        changed = true
      if candidates[source] == 0 or candidates[target] == 0: return false
    for word in 0 ..< countFirst:
      if bitCount(candidates[word]) == 1:
        let onlyBit = candidates[word]
        for other in 0 ..< countFirst:
          if other != word and (candidates[other] and onlyBit) != 0:
            candidates[other] = candidates[other] and (not onlyBit)
            changed = true
            if candidates[other] == 0: return false
    for image in 0 ..< countSecond:
      let imageBit = 1 shl image
      var holder = -1
      var holderCount = 0
      for word in 0 ..< countFirst:
        if (candidates[word] and imageBit) != 0:
          holder = word
          holderCount += 1
      if holderCount == 0: return false
      if holderCount == 1 and bitCount(candidates[holder]) > 1:
        candidates[holder] = imageBit
        changed = true
    if not changed: break
  return true
```

An empty mask fails immediately. The loop ends once a full pass changes nothing.

**Backtracking.** Try the most constrained word when propagation stops.

```nim
proc solveMapping(candidates: var seq[int], leftFirst: seq[int],
                  rightFirst: seq[int], leftSecond: seq[int],
                  rightSecond: seq[int], countFirst: int, countSecond: int): bool =
  if not propagate(candidates, leftFirst, rightFirst, leftSecond,
                   rightSecond, countFirst, countSecond): return false
  var branchWord = -1
  var branchCount = countSecond + 1
  for word in 0 ..< countFirst:
    let options = bitCount(candidates[word])
    if options > 1 and options < branchCount:
      branchCount = options
      branchWord = word
  if branchWord == -1: return true
  let options = candidates[branchWord]
  for image in 0 ..< countSecond:
    if (options and (1 shl image)) != 0:
      var trial = candidates
      trial[branchWord] = 1 shl image
      if solveMapping(trial, leftFirst, rightFirst, leftSecond,
                      rightSecond, countFirst, countSecond):
        candidates = trial
        return true
  return false
```

The branch word has the fewest choices. Each trial gets its own mask copy, so a failed branch leaves no trace.

**Driver.** Build masks, solve, sort words, and write answers.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

var caseIndex = 0
while true:
  let phraseCount = nextInt(inputData, scanPos)
  if phraseCount == 0: break
  var wordsFirst: seq[string]
  var wordsSecond: seq[string]
  var leftFirst: seq[int]
  var rightFirst: seq[int]
  var leftSecond: seq[int]
  var rightSecond: seq[int]
  for phrase in 0 ..< phraseCount:
    let firstWord = nextToken(inputData, scanPos)
    let secondWord = nextToken(inputData, scanPos)
    leftFirst.add internWord(wordsFirst, firstWord)
    rightFirst.add internWord(wordsFirst, secondWord)
  for phrase in 0 ..< phraseCount:
    let firstWord = nextToken(inputData, scanPos)
    let secondWord = nextToken(inputData, scanPos)
    leftSecond.add internWord(wordsSecond, firstWord)
    rightSecond.add internWord(wordsSecond, secondWord)
  let countFirst = wordsFirst.len
  let countSecond = wordsSecond.len
  var outFirst = newSeq[int](countFirst)
  var inFirst = newSeq[int](countFirst)
  var outSecond = newSeq[int](countSecond)
  var inSecond = newSeq[int](countSecond)
  for edge in 0 ..< phraseCount:
    outFirst[leftFirst[edge]] += 1
    inFirst[rightFirst[edge]] += 1
    outSecond[leftSecond[edge]] += 1
    inSecond[rightSecond[edge]] += 1
  var candidates: seq[int]
  for word in 0 ..< countFirst:
    var allowed = 0
    for image in 0 ..< countSecond:
      if outFirst[word] == outSecond[image] and inFirst[word] == inSecond[image]:
        allowed = allowed or (1 shl image)
    candidates.add allowed
  discard solveMapping(candidates, leftFirst, rightFirst, leftSecond,
                       rightSecond, countFirst, countSecond)
  var order: seq[int]
  for word in 0 ..< countFirst: order.add word
  for index in 1 ..< order.len:
    let key = order[index]
    var previous = index - 1
    while previous >= 0 and wordsFirst[order[previous]] > wordsFirst[key]:
      order[previous + 1] = order[previous]
      previous -= 1
    order[previous + 1] = key
  if caseIndex > 0: outputBuffer.add "\n"
  for position in order:
    var image = 0
    while (candidates[position] and (1 shl image)) == 0: image += 1
    appendOutput(wordsFirst[position] & "/" & wordsSecond[image] & "\n")
  caseIndex += 1

stdout.write outputBuffer
```

The insertion sort uses plain string comparison. The blank line goes before every set except the first.

## Complexity

Propagation cost depends on phrase count and the number of refinement passes.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Degree masks | `words` squared | degree arrays |
| One propagation pass | n squared plus v squared | mask array |
| Backtracking | one pass per tried choice | one mask copy per depth |
| Output | one write per block | block buffer |

At the stated bounds, phrases are 250 and words are 25, so each pass is small.

| Measure | Big O |
|---|---|
| Time per set | `O(passes * (n^2 + v^2))` plus search branches |
| Space per set | `O(n + v)` |

Permutation search costs up to 25 factorial orderings, which no judge limit allows.
