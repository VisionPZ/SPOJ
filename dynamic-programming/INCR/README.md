# INCR — Increasing Subsequences (SPOJ)

<https://www.spoj.com/problems/INCR/>

## Problem

Count the permutations of 1 to N whose longest increasing subsequence has exactly
B elements. Return each count modulo 1,000,000,000.

Input: T, then T lines of N and B. Output: one remainder per line.

| Item | Bound |
|---|---|
| Test cases T | 1 ≤ T ≤ 60 |
| Permutation size N | 1 ≤ N ≤ 40 |
| Degree B | 1 ≤ B ≤ 5 |
| Judge limit | 5.314 s, 1536 MB |

Small B keeps the shape set small; N sets the table size.

The sample case:

```
1
3 2
```

```
4
```

## Idea

Turn each permutation into a pair of Young tableau shapes, then count pairs whose
shape has B columns in its top row. Think of dealing cards into rows: the first
row records the longest run you can read in order.

The RSK correspondence gives the bijection. The count for a shape is the square
of its standard tableau count. A corner recurrence computes that count by
addition only, so the non-prime modulus needs no division.

| Step | Cost |
|---|---|
| Precompute all shapes up to N = 40 | about 17,000 memoized states |
| Answer one case | one table lookup |
| Enumerate N! permutations | factorial time |

The precomputation runs once; each test case then costs one lookup.

## Why It Works

1. RSK pairs every permutation with two standard Young tableaux of one shape.
2. The first row of that shape equals the longest increasing subsequence length.
3. For a fixed shape with N cells, the number of tableaux is f, so the number of
   permutations of that shape is f squared.
4. Removing the last cell of any row leaves a smaller tableau. Each row ending
   gives one corner, so f is the sum of f over those smaller shapes.
5. Every operation is addition or multiplication, which works modulo any base.
   Storing shapes as counts of rows of length 1 to 5 keeps the table compact.

| Term | Meaning |
|---|---|
| shape | row lengths of a Young diagram, largest part at most B |
| f(shape) | number of standard Young tableaux of that shape |
| corner | last cell in a row, removable without breaking the shape |
| countModulus | 1,000,000,000 |

The table defines the objects used in the proof and in the code.

Script-traced counts from the oracle:

```
N=3 B=2 shape (2,1)      f=2  f squared=4   answer=4
N=4 B=2 shape (2,2)      f=2  f squared=4
N=4 B=2 shape (2,1,1)    f=3  f squared=9   answer=13
N=4 B=3 shape (3,1)      f=3  f squared=9   answer=9
```

Each answer adds one square per shape with top row B.

## Code

**Setup.** Constants and a memo table keyed by encoded shapes.

```nim
import tables

const countModulus = 1000000000
const maxTotal = 40
const maxPart = 5
const baseEncoding = 41

var memoTable = initTable[int, int]()
```

Base 41 packs five row counts below 41 into one integer key.

**Shape encoding.** Pack and unpack row counts of lengths 1 to 5.

```nim
proc encodeShape(counts: array[5, int]): int =
  return counts[0] + baseEncoding * (counts[1] + baseEncoding *
    (counts[2] + baseEncoding * (counts[3] + baseEncoding * counts[4])))

proc decodeShape(shapeCode: int, counts: var array[5, int]) =
  var remainderCode = shapeCode
  for sizeIndex in 0 .. 4:
    counts[sizeIndex] = remainderCode mod baseEncoding
    remainderCode = remainderCode div baseEncoding
```

Each slot holds the number of rows of one length. The code fits in one int.

**Corner recurrence.** Add counts of all shapes reached by removing a corner.

```nim
proc tableauCount(shapeCode: int): int =
  if shapeCode == 0: return 1
  if memoTable.hasKey(shapeCode): return memoTable[shapeCode]
  var counts: array[5, int]
  decodeShape(shapeCode, counts)
  var cornerSum = 0
  for sizeIndex in 0 .. 4:
    if counts[sizeIndex] > 0:
      var smallerShape = counts
      smallerShape[sizeIndex] = smallerShape[sizeIndex] - 1
      if sizeIndex > 0:
        smallerShape[sizeIndex - 1] = smallerShape[sizeIndex - 1] + 1
      cornerSum = cornerSum + tableauCount(encodeShape(smallerShape))
  cornerSum = cornerSum mod countModulus
  memoTable[shapeCode] = cornerSum
  return cornerSum
```

Shortening a row of length j creates one row of length j minus one. Memoization
makes each shape cost five transitions at most.

**Shape enumeration.** Build one answer for each N and top-row length.

```nim
proc accumulateShapes(largestPartIndex, sizeIndex, remaining: int,
                      counts: var array[5, int], accumulator: var int) =
  if sizeIndex == 0:
    counts[0] = remaining
    let ways = tableauCount(encodeShape(counts))
    accumulator = (accumulator + ways * ways) mod countModulus
    return
  let partSize = sizeIndex + 1
  var amount = 0
  if sizeIndex == largestPartIndex: amount = 1
  while partSize * amount <= remaining:
    counts[sizeIndex] = amount
    accumulateShapes(largestPartIndex, sizeIndex - 1,
                     remaining - partSize * amount, counts, accumulator)
    amount = amount + 1

var answerTable: array[maxTotal + 1, array[maxPart + 1, int]]
for totalSize in 1 .. maxTotal:
  for largestPart in 1 .. maxPart:
    var counts: array[5, int]
    var accumulator = 0
    accumulateShapes(largestPart - 1, largestPart - 1, totalSize,
                     counts, accumulator)
    answerTable[totalSize][largestPart] = accumulator
```

The top-row count starts at one, so only shapes with that top row are visited.
The table covers all legal inputs before reading stdin.

**Driver.** Read all cases, then emit the precomputed answers.

```nim
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value

var outputBuffer = ""
let caseCount = nextInt(inputData, scanPos)
for caseIndex in 1 .. caseCount:
  let permutationSize = nextInt(inputData, scanPos)
  let degree = nextInt(inputData, scanPos)
  outputBuffer.add $answerTable[permutationSize][degree]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The hand scanner skips spaces and newlines without building token strings.
One buffer flushes in 256 KiB blocks, and the last write emits the tail.

## Complexity

Precomputation dominates; answer retrieval is constant time.

| Phase | Time | Space |
|---|---|---|
| Shape enumeration | O(shapes × B) | answer table |
| Tableau memoization | O(17,000 states) | memo table |
| One case | O(1) | none |
| Output | one write per 256 KiB block | block buffer |

The table serves all 60 cases without repeated work.

| Measure | Big O |
|---|---|
| Time | O(S) precompute plus O(T) answers, S about 17,000 |
| Space | O(S) |

Enumerating all N! permutations costs factorial time, far above this table.
