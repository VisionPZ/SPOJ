# GEN — Text Generator (SPOJ)

<https://www.spoj.com/problems/GEN/>

## Problem

Count the strings of length `L` built from the 26 uppercase letters that contain at least one of the `N` given words as a substring. Print the count modulo 10007 for each test case.

Each test case starts with one line holding `N` and `L`. The next `N` lines hold the known words, one per line. The input holds multiple test cases and ends at EOF; the statement gives no bound on how many. A word can appear more than once in one list.

| Item | Bound |
|---|---|
| Known words `N` | 1 to 10 |
| Word length | 1 to 6 uppercase letters |
| Article length `L` | 1 to 1000000 |
| Test cases | unbounded, input ends at EOF |
| Output modulus | 10007 |
| Judge limit | 1386 ms, 1536 MB |

Only the number of test cases is unbounded, so each case must cost little.

The sample below is reproduced byte for byte.

```
2 2
A
B
2 10000
ABC
B
```

```
100
5960
```

## Idea

Treat every known word as a tripwire: an article is readable the moment its path crosses one. Count the articles that cross none, then subtract that count from all 26^L articles.

Build an Aho–Corasick automaton (a letter trie with fail links that fill every missing edge) from the words. Keep only states that have not already crossed a word. A length-t article that avoids every word ends in one of at most 61 states. One fixed 61×61 transition matrix advances the vector of path counts by one letter. The scalar avoiding count is therefore a linear sequence of order at most 61.

Berlekamp–Massey recovers the shortest recurrence from the first 2·61 terms. Kitamasa's method then raises the recurrence polynomial to the power `L` in O(61² log L) work. A cache keyed by the sorted set of words pays the automaton and recurrence cost once per distinct list.

The direct scan over all `L` letters costs O(L·S·26), and a fresh 62×62 matrix power per case costs O(S³ log L). The recurrence removes one factor of S and keeps the per-case work small.

## Why It Works

1. A state records the longest suffix of the article that is a prefix of some word.
2. Fail links fill each missing edge from the longest proper suffix, so every state has 26 exits.
3. A word end marks a state terminal; terminal states and their incoming edges leave the avoiding model.
4. `counts` records how many length-t articles avoid every word and end in each state.
5. One letter applies the fixed transition matrix, so the vector follows a linear system of dimension `stateCount`.
6. Every scalar sequence from a fixed S×S system satisfies a linear recurrence of order at most S.
7. Berlekamp–Massey finds the shortest such recurrence from 2S terms.
8. The answer is `totalCount - avoidingCount`, reduced modulo 10007.

The proof and the code use these names.

| Term | Meaning |
|---|---|
| `sequence` | avoiding counts for lengths 0 through 2·`stateCount`-1 |
| `recurrence` | coefficients of the shortest linear recurrence |
| `coefficients` | x^L reduced modulo the recurrence polynomial |
| `stateCount` | non-terminal automaton states, at most 61 |
| `avoidingCount` | strings of length L with no known word |
| `totalCount` | 26^L modulo 10007 |

Each name maps to one value in the program.

Take one word, AB, with `L` = 3. The non-terminal states are the root and A, and the transition counts form a 2×2 matrix.

| From | root | A |
|---|---|---|
| root | 25 | 1 |
| A | 24 | 1 |

The matrix trace is 26 and its determinant is 1. The avoiding sequence starts 1, 26, 675, 17524 and obeys a_n = 26·a_(n-1) − a_(n-2).

All 26³ = 17576 strings, minus 17524 avoiding strings, leave 52 readable strings.

A cell in the term DP sums at most 61 × 26 × 10006, which fits `int32`; the recurrence products use `int64` before each modulo.

## Code

The program reads the whole input once, caches one model per distinct word set, and writes every answer through one block buffer.

**Input and scanners.** `nextInt` skips non-digits, `nextWord` copies uppercase letters, and `hasDigits` stops at EOF.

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

proc nextWord(data: string, pos: var int): string =
  while pos < data.len and (data[pos] < 'A' or data[pos] > 'Z'):
    pos += 1
  result = ""
  while pos < data.len and data[pos] >= 'A' and data[pos] <= 'Z':
    result.add data[pos]
    pos += 1

proc hasDigits(data: string, pos: int): bool =
  var cursor = pos
  while cursor < data.len:
    if data[cursor] >= '0' and data[cursor] <= '9':
      return true
    cursor += 1
  return false
```

A separator can be a space, a tab, or a line break. `nextWord` never allocates a token buffer. `hasDigits` runs once per case.

**Output buffer and modular helpers.** Answers collect in one buffer and flush at 128 KiB; `powerModulo` also supplies the inverse modulo the prime 10007.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc powerModulo(base, exponent: int): int =
  var current = base mod moduloBase
  var remaining = exponent
  result = 1
  while remaining > 0:
    if (remaining and 1) != 0:
      result = (result * current) mod moduloBase
    current = (current * current) mod moduloBase
    remaining = remaining shr 1

proc inverseModulo(value: int): int =
  return powerModulo(value, moduloBase - 2)
```

`outputBuffer` reuses its memory with `setLen`. `powerModulo` runs O(log exponent) multiplications. `inverseModulo` uses Fermat's little theorem.

**Recurrence discovery.** `berlekampMassey` returns the recurrence coefficients, so a[n] is the dot product of those coefficients with the previous terms.

```nim
proc berlekampMassey(sequence: seq[int]): seq[int] =
  let termCount = sequence.len
  var current = newSeq[int](termCount + 1)
  var previous = newSeq[int](termCount + 1)
  current[0] = 1
  previous[0] = 1
  var order = 0
  var shift = 1
  var lastDiscrepancy = 1
  for index in 0 .. termCount - 1:
    var discrepancy = sequence[index]
    for step in 1 .. order:
      discrepancy = (discrepancy + current[step] * sequence[index - step]) mod moduloBase
    if discrepancy == 0:
      shift += 1
      continue
    let factor = (discrepancy * inverseModulo(lastDiscrepancy)) mod moduloBase
    var saved = current
    if current.len < previous.len + shift:
      current.setLen(previous.len + shift)
    for step in 0 .. previous.len - 1:
      let position = step + shift
      current[position] = (current[position] - factor * previous[step]) mod moduloBase
      if current[position] < 0:
        current[position] += moduloBase
    if 2 * order <= index:
      order = index + 1 - order
      previous = saved
      lastDiscrepancy = discrepancy
      shift = 1
    else:
      shift += 1
  result = newSeq[int](order)
  for step in 1 .. order:
    var value = -current[step] mod moduloBase
    if value < 0:
      value += moduloBase
    result[step - 1] = value
```

The discrepancy measures how far the current recurrence is from the next term. The `2 * order <= index` test decides when the order may grow. The coefficients come back negated, which is the form the caller expects.

**Recurrence exponentiation.** `combine` multiplies two polynomials modulo the recurrence, and `linearTerm` returns a[n] with binary powering.

```nim
proc combine(left, right, recurrence: seq[int]): seq[int] =
  let order = recurrence.len
  var temporary = newSeq[int64](2 * order - 1)
  for leftIndex in 0 .. order - 1:
    let leftValue = left[leftIndex]
    if leftValue == 0:
      continue
    for rightIndex in 0 .. order - 1:
      temporary[leftIndex + rightIndex] += int64(leftValue) * int64(right[rightIndex])
  for degree in countdown(2 * order - 2, order):
    let coefficient = temporary[degree] mod int64(moduloBase)
    if coefficient == 0:
      continue
    for step in 0 .. order - 1:
      temporary[degree - 1 - step] += coefficient * int64(recurrence[step])
  result = newSeq[int](order)
  for index in 0 .. order - 1:
    result[index] = int(temporary[index] mod int64(moduloBase))

proc linearTerm(sequence: seq[int], recurrence: seq[int], n: int): int =
  let order = recurrence.len
  if n < sequence.len:
    return sequence[n]
  var coefficients = newSeq[int](order)
  coefficients[0] = 1
  var base = newSeq[int](order)
  if order == 1:
    base[0] = recurrence[0]
  else:
    base[1] = 1
  var remaining = n
  while remaining > 0:
    if (remaining and 1) != 0:
      coefficients = combine(coefficients, base, recurrence)
    remaining = remaining shr 1
    if remaining > 0:
      base = combine(base, base, recurrence)
  var total = 0'i64
  for index in 0 .. order - 1:
    total += int64(coefficients[index]) * int64(sequence[index])
  return int(total mod int64(moduloBase))
```

`temporary` holds the product before reduction, so each cell pays one modulo. Each entry of `coefficients` multiplies one stored base term in `sequence`. A short `n` is read straight from the stored terms.

**Automaton and cache key.** `sortedUnique` builds the key, and `buildModel` inserts the words, fills fail links, and marks word ends.

```nim
proc sortedUnique(words: seq[string]): seq[string] =
  for word in words:
    var position = 0
    while position < result.len and result[position] < word:
      position += 1
    if position < result.len and result[position] == word:
      continue
    result.setLen(result.len + 1)
    for index in countdown(result.len - 1, position + 1):
      result[index] = result[index - 1]
    result[position] = word

type
  CachedModel = tuple[sequence: seq[int], recurrence: seq[int]]

proc buildModel(words: seq[string], key: string, cache: var Table[string, CachedModel]): CachedModel =
  if cache.hasKey(key):
    return cache[key]
  var transitionTable: seq[seq[int]] = @[]
  var failLinks: seq[int] = @[]
  var wordEnds: seq[bool] = @[]
  transitionTable.add repeat(-1, alphabetSize)
  failLinks.add 0
  wordEnds.add false
  for knownWord in words:
    var nodeIndex = 0
    for character in knownWord:
      let letterIndex = int(character) - firstLetterCode
      if transitionTable[nodeIndex][letterIndex] == -1:
        transitionTable[nodeIndex][letterIndex] = transitionTable.len
        transitionTable.add repeat(-1, alphabetSize)
        failLinks.add 0
        wordEnds.add false
      nodeIndex = transitionTable[nodeIndex][letterIndex]
    wordEnds[nodeIndex] = true
  var automatonQueue: seq[int] = @[]
  for letterIndex in 0 .. alphabetSize - 1:
    let childNode = transitionTable[0][letterIndex]
    if childNode == -1:
      transitionTable[0][letterIndex] = 0
    else:
      failLinks[childNode] = 0
      automatonQueue.add childNode
  var queueFront = 0
  while queueFront < automatonQueue.len:
    let nodeIndex = automatonQueue[queueFront]
    queueFront += 1
    if wordEnds[failLinks[nodeIndex]]:
      wordEnds[nodeIndex] = true
    for letterIndex in 0 .. alphabetSize - 1:
      let childNode = transitionTable[nodeIndex][letterIndex]
      if childNode == -1:
        transitionTable[nodeIndex][letterIndex] = transitionTable[failLinks[nodeIndex]][letterIndex]
      else:
        failLinks[childNode] = transitionTable[failLinks[nodeIndex]][letterIndex]
        automatonQueue.add childNode
```

`sortedUnique` keeps the key independent of word order and duplicates. The BFS fills each missing edge from the fail target. `wordEnds` spreads along fail links, so a suffix word also ends the longer word.

**Sparse transitions and first terms.** Terminal states are dropped, equal letters merge into one weighted edge, and the 2S terms feed Berlekamp–Massey.

```nim
  var compactIndex = newSeq[int](transitionTable.len)
  var stateCount = 0
  for stateIndex in 0 .. transitionTable.len - 1:
    if wordEnds[stateIndex]:
      compactIndex[stateIndex] = -1
    else:
      compactIndex[stateIndex] = stateCount
      stateCount += 1
  var edgeCounts = newSeq[int32](stateCount * stateCount)
  for stateIndex in 0 .. transitionTable.len - 1:
    if wordEnds[stateIndex]:
      continue
    let rowIndex = compactIndex[stateIndex]
    for letterIndex in 0 .. alphabetSize - 1:
      let destination = compactIndex[transitionTable[stateIndex][letterIndex]]
      if destination >= 0:
        edgeCounts[rowIndex * stateCount + destination] += 1
  var edgeStart = newSeq[int](stateCount + 1)
  var edgeDestination = newSeq[int32](0)
  var edgeMultiplicity = newSeq[int32](0)
  for rowIndex in 0 .. stateCount - 1:
    for columnIndex in 0 .. stateCount - 1:
      let multiplicity = edgeCounts[rowIndex * stateCount + columnIndex]
      if multiplicity > 0:
        edgeDestination.add int32(columnIndex)
        edgeMultiplicity.add multiplicity
    edgeStart[rowIndex + 1] = edgeDestination.len
  let termCount = 2 * stateCount
  var sequence = newSeq[int](termCount)
  var counts = newSeq[int32](stateCount)
  var nextCounts = newSeq[int32](stateCount)
  counts[0] = 1
  sequence[0] = 1
  for step in 1 .. termCount - 1:
    for stateIndex in 0 .. stateCount - 1:
      nextCounts[stateIndex] = 0
    for stateIndex in 0 .. stateCount - 1:
      let count = counts[stateIndex]
      if count == 0:
        continue
      for edgeIndex in edgeStart[stateIndex] .. edgeStart[stateIndex + 1] - 1:
        nextCounts[edgeDestination[edgeIndex]] += count * edgeMultiplicity[edgeIndex]
    var total = 0
    for stateIndex in 0 .. stateCount - 1:
      nextCounts[stateIndex] = nextCounts[stateIndex] mod moduloBase32
      total += int(nextCounts[stateIndex])
    sequence[step] = total mod moduloBase
    for stateIndex in 0 .. stateCount - 1:
      counts[stateIndex] = nextCounts[stateIndex]
  result = (sequence, berlekampMassey(sequence))
  cache[key] = result
```

`compactIndex` drops terminal states and numbers the rest from zero. `edgeMultiplicity` merges letters that share a destination. `int32` is safe because a cell sums at most 61×26×10006. The model enters `modelCache` before the next case.

**Main loop.** Each case builds or reuses its model, computes the avoiding count, and subtracts it from 26^L.

```nim
var modelCache = initTable[string, CachedModel]()

while hasDigits(inputData, scanPos):
  let wordCount = nextInt(inputData, scanPos)
  let articleLength = nextInt(inputData, scanPos)
  var words = newSeq[string](wordCount)
  for wordIndex in 0 .. wordCount - 1:
    words[wordIndex] = nextWord(inputData, scanPos)
  let key = sortedUnique(words).join("|")
  let model = buildModel(words, key, modelCache)
  let avoidingCount = linearTerm(model.sequence, model.recurrence, articleLength)
  let totalCount = powerModulo(alphabetSize, articleLength)
  appendOutput($((totalCount - avoidingCount + moduloBase) mod moduloBase))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The cache key is the sorted word set, so a repeated list skips the automaton. `linearTerm` handles `L` below the stored term count directly. The difference is normalized into 0..10006.

## Complexity

The work splits into one model build per distinct word set and one short evaluation per case.

| Phase | Time | Space |
|---|---|---|
| Input | O(input size) | one input string |
| Model build, new word set | O(S²·26) | O(S·26) |
| Model reuse | O(1) key lookup | one cache entry |
| Per test case | O(r² log L) | O(r) |
| Output | O(1) per answer | one block buffer |

The Big O view below drops constants.

| Measure | Big O |
|---|---|
| Time per new word set | O(S²·26) |
| Time per repeated case | O(r² log L) |
| Space | O(S·26 + r) |

Here S ≤ 61 and r ≤ S. The naive scan over all L positions costs O(L·S·26) per case, and a fresh matrix power costs O(S³ log L). The recurrence makes the per-case cost depend on L only through its logarithm.
