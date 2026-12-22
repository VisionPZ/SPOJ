# HAALPHA — Alphabetomials (SPOJ)

<https://www.spoj.com/problems/HAALPHA/>

## Problem

The input describes a small polynomial over the 26 letters and a dictionary of words. For each d from 1 to K, compute the sum of the polynomial over all phrases of exactly d dictionary words, modulo 10009.

A phrase is d dictionary words joined by single spaces. Each variable stands for the number of times its letter appears in the phrase. The polynomial is a sum of at most five terms, and each term is a sorted product of one to four letters.

The input contract: the first line holds T. Each case gives the expression and K on one line, then n, then n distinct words, one per line.

The output contract: one line per case, `Case #X: sum1 sum2 ... sumK`, with every sum modulo 10009.

| Item | Bound |
|---|---|
| Test cases T | 100 |
| Terms per polynomial | 5, each 1–4 letters |
| Dictionary words n | 100, each at most 50 letters |
| Phrase length K | 10 |
| Judge limit | 0.709 s, 1536 MB |

The phrase count grows as n^K, so the design must avoid listing phrases.

Sample input:

```
2
ehw+hwww 5
6
where
when
what
whether
who
whose
a+e+i+o+u 3
4
apple
orange
watermelon
banana
```

Sample output:

```
Case #1: 15 1032 7522 6864 253
Case #2: 12 96 576
```

## Idea

Only a few numbers per letter pattern matter, because the polynomial's degree is at most 4. Instead of listing every phrase, count how many phrases share each small pattern of letter positions.

Think of counting d-card hands from a deck by rank pattern instead of dealing every hand.

For one term, each letter position picks one of the d phrase slots. Positions that pick the same slot share a word. For a group of positions, the sum over words of the product of their letter counts is a moment. Group positions into blocks: a partition with g blocks sits in d slots in (d)_g ways (a falling factorial), and the other d−g slots hold any of n words, giving n^(d−g).

At most Bell(4) = 15 groupings exist per term. Each grouping touches n words, so one term costs O(15·4·n) work per case. Listing all phrases costs n^K, up to 100^10 at the limit.

Takeaway: block moments replace the exponential phrase list.

## Why It Works

1. The value p(S) depends only on the 26 letter counts of S, never on word order.
2. A d-phrase count vector is the sum of d dictionary word vectors.
3. For one term, the product of (sum over slots) expands into one product per assignment of positions to slots.
4. Positions in the same slot share a word, so their sum is the block moment; different slots are independent.
5. Assignments with the same partition collapse into (d)_g · n^(d−g) equal terms.

| Symbol | Meaning |
|---|---|
| `moment(B)` | sum over words of the product of the block's letter counts |
| `(d)_g` | falling factorial d·(d−1)···(d−g+1), zero when g exceeds d |
| `n^(d−g)` | free choices for the slots that no position uses |

The table gives one contribution per partition, so the term sum is exact.

A script-traced example from the sample:

```
case 2: p = a+e+i+o+u, words = apple orange watermelon banana
moments: a=6 e=4 i=0 o=2 u=0  (total 12)
d=1: 12 * (1)_1 * 4^0 = 12
d=2: 12 * (2)_1 * 4^1 = 96
d=3: 12 * (3)_1 * 4^2 = 576
matches the sample: Case #2: 12 96 576
```

Each line multiplies the d=1 total by its placement count, and the trace matches the sample line.

## Code

**Input layer.** Reads all of stdin once into one buffer; parsing never runs per line.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

Every later scan walks this buffer by index, so a last line without a newline still parses. Cost: one pass over the input bytes.

**Token scanner.** Skips separators, then reads a digit run or a whitespace-delimited run.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and inputData[scanPos] notin {'0'..'9'}:
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] in {'0'..'9'}:
    value = value * 10 + (int(inputData[scanPos]) - 48)
    inc scanPos
  value
```

The digit value is the char code minus 48, and tabs, CR and LF all count as separators. Cost: one pass per token.

**Block moment.** Sums the product of letter counts over the dictionary for one block of positions.

```nim
proc blockMoment(blockPositions: seq[int], termLetters: seq[int],
                 wordCounts: seq[array[letterCount, int]]): int =
  var total = 0
  for wordIndex in 0 ..< wordCounts.len:
    var product = 1
    for position in blockPositions:
      product = (product * wordCounts[wordIndex][termLetters[position]]) mod modulus
    total = (total + product) mod modulus
  total
```

At most 100 words and 4 positions per block, so one moment costs O(n·|block|). The modulus is applied at every step, so no product overflows.

**Partition walk.** Extends an existing block with the next position, or opens a new block, then records the weight per block count.

```nim
proc accumulatePartitions(index: int, termLetters: seq[int],
                          wordCounts: seq[array[letterCount, int]],
                          blocks: var seq[seq[int]],
                          coefficientBySize: var array[maxTermLength + 1, int]) =
  if index == termLetters.len:
    var weight = 1
    for blockPositions in blocks:
      weight = (weight * blockMoment(blockPositions, termLetters, wordCounts)) mod modulus
    coefficientBySize[blocks.len] = (coefficientBySize[blocks.len] + weight) mod modulus
    return
  for blockIndex in 0 ..< blocks.len:
    blocks[blockIndex].add index
    accumulatePartitions(index + 1, termLetters, wordCounts, blocks, coefficientBySize)
    blocks[blockIndex].setLen(blocks[blockIndex].len - 1)
  blocks.add @[index]
  accumulatePartitions(index + 1, termLetters, wordCounts, blocks, coefficientBySize)
  blocks.setLen(blocks.len - 1)
```

Every set partition of at most 4 positions is produced once, and the recursion depth is at most 4.

**Term assembly.** Turns block weights into an answer for every d, using the falling factorial and n^(d−g).

```nim
proc addTerm(termLetters: seq[int], maxDegree: int, wordCount: int,
             wordCounts: seq[array[letterCount, int]],
             answerByDegree: var seq[int]) =
  var coefficientBySize: array[maxTermLength + 1, int]
  for size in 0 .. maxTermLength:
    coefficientBySize[size] = 0
  var blocks: seq[seq[int]] = @[]
  accumulatePartitions(0, termLetters, wordCounts, blocks, coefficientBySize)
  for groupSize in 1 .. termLetters.len:
    if coefficientBySize[groupSize] == 0:
      continue
    for degree in 1 .. maxDegree:
      if groupSize > degree:
        continue
      var falling = 1
      for step in 0 ..< groupSize:
        falling = (falling * (degree - step)) mod modulus
      var powerOfWords = 1
      for step in 0 ..< (degree - groupSize):
        powerOfWords = (powerOfWords * wordCount) mod modulus
      let termValue = (((coefficientBySize[groupSize] * falling) mod modulus) * powerOfWords) mod modulus
      answerByDegree[degree] = (answerByDegree[degree] + termValue) mod modulus
```

The skip `groupSize > degree` keeps the falling factorial non-negative. Each term costs O(15·4·n + 10·4).

**Case driver.** Reads the dictionary, counts letters, splits the expression on '+', and builds one output line.

```nim
let caseCount = nextInt()
var outputBuffer = ""
for caseIndex in 1 .. caseCount:
  let expression = nextToken()
  let maxDegree = nextInt()
  let wordCount = nextInt()
  var wordCounts = newSeq[array[letterCount, int]](wordCount)
  for wordIndex in 0 ..< wordCount:
    let word = nextToken()
    for ch in word:
      inc wordCounts[wordIndex][int(ch) - firstLetterCode]
  var answerByDegree = newSeq[int](maxDegree + 1)
  var termLetters: seq[int] = @[]
  for ch in expression:
    if ch == '+':
      addTerm(termLetters, maxDegree, wordCount, wordCounts, answerByDegree)
      termLetters = @[]
    else:
      termLetters.add(int(ch) - firstLetterCode)
  addTerm(termLetters, maxDegree, wordCount, wordCounts, answerByDegree)
```

The letter counts are computed once per word, and every term reuses them.

**Output buffer.** Appends every line to one buffer and flushes in 256 KiB blocks.

```nim
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ":"
  for degree in 1 .. maxDegree:
    outputBuffer.add ' '
    outputBuffer.add $answerByDegree[degree]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0
```

One buffer avoids a write per number, and the final flush empties it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | O(L) for L input bytes | O(L) |
| Word counting | O(total word letters) | O(26·n) |
| Moments | O(15·4·n) per term | O(4) |
| Assembly | O(K·4) per term | O(K) |
| Output | O(K) per case | O(256 KiB) |

| Measure | Big O |
|---|---|
| Time | O(T·(L + 5·(15·4·n + 10·4))) |
| Space | O(L + 26·n + K) |

A naive kit lists n^K phrases and dies at the limit; the moments keep the work linear in n.
