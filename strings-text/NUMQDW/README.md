# NUMQDW — Number of quite different words (SPOJ)

<https://www.spoj.com/problems/NUMQDW/>

## Problem

Count words of length `n` over the first `c` capital letters that share no two-letter subsequence with a given word `w`.

Input gives the case count, then `n` and `c` on one line and `w` on the next. Output the count modulo 4242, one line per case.

| Item | Bound |
|---|---|
| Test cases | at most 20 |
| `n` | non-negative, fits a signed 32-bit integer |
| `c` | 1 to 6 |
| `w` length | at most 10000 |
| Judge limit | 2712 ms |

The large value of `n` forces counting by powers, not by scanning positions one at a time.

The sample case:

```
3
3 3
ABC
4 4
CADDCAD
100 3
A
```

```
10
13
2223
```

## Idea

Think of stacking colored blocks. If two colors occur in the same order in both stacks, a two-letter subsequence appears. So shared letters must stack in opposite orders.

The algorithm counts states by subset. A state holds the letters already used in the candidate word. Adding a free letter keeps the state; adding a shared letter appends it at the opposite end of the order. Matrix exponentiation applies the transitions `n` times.

The state count is at most 2 raised to 6, which is 64. Listing all words would cost `c` raised to `n`, far beyond the limit.

Exponentiation over small subsets turns a huge word count into a few matrix squares.

## Why It Works

Four facts carry the proof.

1. Take two different letters in a candidate word. If they occur in the same order in `w`, that pair is a common subsequence. Their order must therefore oppose the order in `w`.
2. Letter `x` precedes `y` in `w` only when the first `x` comes after the last `y`. When both directions hold, the two letters cannot share a candidate word.
3. A letter appearing twice in `w` can appear once in a candidate. Its block length must stay one.
4. Letters absent from `w` create no subsequence pair. They act as free insertions at every step.

These terms describe one case:

| Term | Meaning |
|---|---|
| `firstPos[letter]` | first index of that letter in `w`, or minus one |
| `lastPos[letter]` | last index of that letter in `w` |
| `firstPos[x] > lastPos[y]` | `x` must precede `y` in the candidate |
| `state` | bit mask of shared letters already used |
| `selfLoops` | free letters plus one when the last letter is repeatable |

The mask records which letters are used; the transition decides what may come next.

A script traced `n = 3`, `c = 3`, `w = ABC`. All letters are shared, so no free letter exists.

```
first = [0, 1, 2]  last = [0, 1, 2]  free = 0
chain A: 1    chain B: 1    chain C: 1
chain B,A: 2   chain C,B: 2   chain C,A: 2
chain C,B,A: 1
total = 10
```

Each chain name lists shared letters in `w` order; candidate words use the reverse order. The total matches the first sample answer.

## Code

**Input and scanners.** Bulk read, then hand-scan integers and word tokens.

```nim
const modulusValue = 4242
const alphabetOffset = 65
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
```

`nextToken` returns a slice of the input buffer. `scanPos` moves through the whole stream once.

**Transition table.** One row per subset, with a self-loop and a few forward edges.

```nim
proc countQuiteDifferent(wordLength: int, alphabetSize: int, word: string): int =
  var firstPos = newSeq[int](alphabetSize)
  var lastPos = newSeq[int](alphabetSize)
  var occurrences = newSeq[int](alphabetSize)
  for letter in 0 ..< alphabetSize:
    firstPos[letter] = -1
    lastPos[letter] = -1
  for index in 0 ..< word.len:
    let letter = int(word[index]) - alphabetOffset
    if letter >= 0 and letter < alphabetSize:
      if firstPos[letter] == -1: firstPos[letter] = index
      lastPos[letter] = index
      occurrences[letter] += 1
  var restricted: seq[int]
  for letter in 0 ..< alphabetSize:
    if firstPos[letter] >= 0: restricted.add letter
  let restrictedCount = restricted.len
  let freeCount = alphabetSize - restrictedCount
  let stateCount = 1 shl restrictedCount
  var transition = newSeq[seq[int]](stateCount)
  for state in 0 ..< stateCount:
    transition[state] = newSeq[int](stateCount)
  for state in 0 ..< stateCount:
    var chainValid = true
    var lastLetter = -1
    for posA in 0 ..< restrictedCount:
      if (state and (1 shl posA)) == 0: continue
      let letterA = restricted[posA]
      var isLast = true
      for posB in 0 ..< restrictedCount:
        if posA == posB or (state and (1 shl posB)) == 0: continue
        let letterB = restricted[posB]
        let aBeforeB = firstPos[letterA] > lastPos[letterB]
        let bBeforeA = firstPos[letterB] > lastPos[letterA]
        if aBeforeB == bBeforeA: chainValid = false
        if not bBeforeA: isLast = false
      if isLast: lastLetter = letterA
    if not chainValid: continue
    var selfLoops = freeCount
    if lastLetter >= 0 and occurrences[lastLetter] == 1: selfLoops += 1
    transition[state][state] = selfLoops mod modulusValue
    for posX in 0 ..< restrictedCount:
      if (state and (1 shl posX)) != 0: continue
      let letterX = restricted[posX]
      var canAdd = true
      for posY in 0 ..< restrictedCount:
        if (state and (1 shl posY)) == 0: continue
        let letterY = restricted[posY]
        if not (firstPos[letterY] > lastPos[letterX]): canAdd = false
      if canAdd: transition[state][state or (1 shl posX)] += 1
```

The mask has one bit per shared letter, so `stateCount` is at most 64. Invalid subsets get no outgoing edge. The self-loop counts free insertions and repeated middle letters.

**Exponentiation.** Square the table once per bit of `n`.

```nim
  var vector = newSeq[int](stateCount)
  vector[0] = 1
  var power = transition
  var exponent = wordLength
  while exponent > 0:
    if (exponent and 1) == 1:
      var nextVector = newSeq[int](stateCount)
      for fromState in 0 ..< stateCount:
        let weight = vector[fromState]
        if weight == 0: continue
        for toState in 0 ..< stateCount:
          let step = power[fromState][toState]
          if step != 0:
            nextVector[toState] = (nextVector[toState] + weight * step) mod modulusValue
      vector = nextVector
    exponent = exponent div 2
    if exponent > 0:
      var nextPower = newSeq[seq[int]](stateCount)
      for state in 0 ..< stateCount:
        nextPower[state] = newSeq[int](stateCount)
      for fromState in 0 ..< stateCount:
        for midState in 0 ..< stateCount:
          let firstStep = power[fromState][midState]
          if firstStep == 0: continue
          for toState in 0 ..< stateCount:
            let secondStep = power[midState][toState]
            if secondStep == 0: continue
            nextPower[fromState][toState] =
              (nextPower[fromState][toState] + firstStep * secondStep) mod modulusValue
      power = nextPower
  var answer = 0
  for value in vector: answer = (answer + value) mod modulusValue
  return answer
```

Zero entries are skipped, so each square touches only reachable mask pairs. There are at most 31 squares for a signed 32-bit `n`.

**Driver.** One output buffer, flushed in blocks.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

let caseCount = nextInt(inputData, scanPos)
for caseIndex in 0 ..< caseCount:
  let wordLength = nextInt(inputData, scanPos)
  let alphabetSize = nextInt(inputData, scanPos)
  let givenWord = nextToken(inputData, scanPos)
  appendOutput($(countQuiteDifferent(wordLength, alphabetSize, givenWord)))
  outputBuffer.add "\n"

stdout.write outputBuffer
```

The final write covers the tail. All answers go through one buffer.

## Complexity

Building the table touches each pair of masks; exponentiation costs 31 sparse squares.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Intervals and table | `2^d` masks times `d^2` | `2^d` squared entries |
| Exponentiation | 31 squares of sparse rows | one matrix |
| Output | one write per block | block buffer |

Sparse rows keep the squares small even at 64 states.

| Measure | Big O |
|---|---|
| Time per case | `O(log n * 2^(3d))` worst case |
| Space per case | `O(2^(2d))` |

Enumerating all `c` raised to `n` words grows far faster than the mask table.
