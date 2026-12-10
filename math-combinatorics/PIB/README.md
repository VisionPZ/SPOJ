# PIB — Pibonacci (SPOJ)

<https://www.spoj.com/problems/PIB/>

## Problem

Compute Pibonacci numbers at integer arguments. The function equals 1 below 4 and otherwise satisfies P(x) = P(x-1) + P(x-pi).

Input holds several non-negative integers below 30000, one per line. A line containing -1 ends the input. For each query, print P(x). When the answer has more than 50 digits, print 50 digits per line and put the remainder on a final shorter line.

| item | bound |
|---|---|
| query value x | 0 to 29999 |
| input terminator | -1 |
| output line width | 50 digits |
| judge limit | 7000 ms, 1536 MB |

The answers grow past 50 digits, so the output needs its own line width rule.

Sample input:

```
0
4
11
-1
```

Sample output:

```
1
2
20
```

## Idea

Count the routes in the recursion tree instead of walking the tree, like counting every order in which a traveller can take one-step and pi-step stairs. A route with j unit steps and k pi steps can be ordered in C(j+k, j) ways.

For one query, only a small band of j values matters at each k. The old program rebuilt that band for every query, so a hundred queries near 29999 repeated almost the same big-integer work a hundred times. The new program treats a block of nearby queries as one walk: at each k it walks the shared j interval once, keeps C(j+k, j) with one multiply and one divide per step, and adds that value to every query whose stopping window contains j.

Sharing the walk is the whole saving. The number of binomial updates grows with the width of the query block, not with the number of separate sums.

Takeaway: one walk along the shared binomials serves a whole block of queries.

## Why It Works

1. Set T = x - 4. A recursive route stops when its total step length first exceeds T.
2. A route with j unit steps and k pi steps has C(j+k, j) orderings.
3. For k = 0 the valid j values are T-3 to T, with the value at j = T counted twice.
4. For k > 0 the valid j values are T-base-width to T-base-1, with the value at the top counted twice; here base is the integer part of k*pi and width is the integer part of the fractional part plus pi.
5. Raising T by one shifts every interval by one, so the union over a block of queries is one contiguous interval.
6. A binomial moves to the next j by multiplying by j+k+1 and dividing by j+1; it moves to the next k by multiplying by j+k+1 and dividing by k+1.
7. Queries farther apart than 64 form separate clusters, so a sparse input does not stretch the shared walk.

The answer uses exact integers, so the sum is exact.

| term | meaning |
|---|---|
| `thresholds` | sorted distinct values of x minus 4 |
| `base` | integer part of k times pi |
| `width` | number of valid j values for this k |
| `binomial` | current value of C(j+k, j) |
| `lowOffset`, `highOffset` | stopping window of a term |
| `clusterGap` | largest gap still served by one walk |

The table names the values that move through the walk.

A script trace for x = 11, so T = 7:

```
k=0  j 4..7     C(j,j) = 1 1 1 1   plus j=7 again   sum 5
k=1  j 1..3     C(j+1,j) = 2 3 4   plus j=3 again   sum 13
k=2  j 0..0     C(j+2,j) = 1       plus j=0 again   sum 2
answer 5 + 13 + 2 = 20
```

The trace matches the sample output.

Squared nothing appears here: every term is an integer, and the only growth is the number of decimal digits.

## Code

**Big integers.** Thirty-two-bit limbs keep addition and small multiplication in plain 64-bit arithmetic.

```nim
type BigInt = object
  limbs: array[maxLimbs, uint32]
  length: int

proc addAssign(target: var BigInt, source: var BigInt) =
  let sourceLength = source.length
  let targetLength = target.length
  if targetLength < sourceLength:
    for index in targetLength ..< sourceLength:
      target.limbs[index] = 0
    target.length = sourceLength
  var carry = 0'u64
  var index = 0
  while index < sourceLength:
    let total = uint64(target.limbs[index]) + uint64(source.limbs[index]) + carry
    target.limbs[index] = uint32(total)
    carry = total shr 32
    index += 1
  while carry != 0'u64 and index < target.length:
    let total = uint64(target.limbs[index]) + carry
    target.limbs[index] = uint32(total)
    carry = total shr 32
    index += 1
  if carry != 0'u64:
    target.limbs[target.length] = uint32(carry)
    target.length += 1

proc multiplySmall(value: var BigInt, factor: uint32) =
  var carry = 0'u64
  let factorValue = uint64(factor)
  for index in 0 ..< value.length:
    let product = uint64(value.limbs[index]) * factorValue + carry
    value.limbs[index] = uint32(product)
    carry = product shr 32
  while carry != 0'u64:
    value.limbs[value.length] = uint32(carry)
    value.length += 1
    carry = carry shr 32

proc divideSmall(value: var BigInt, divisor: uint32) =
  var remainder = 0'u64
  let divisorValue = uint64(divisor)
  var index = value.length - 1
  while index >= 0:
    let current = (remainder shl 32) or uint64(value.limbs[index])
    value.limbs[index] = uint32(current div divisorValue)
    remainder = current mod divisorValue
    index -= 1
  while value.length > 0 and value.limbs[value.length - 1] == 0:
    value.length -= 1
```

A limb holds 32 bits. Addition and multiplication carry with a shift; only the small division needs a real divide. Each routine walks the limbs once.

**Decimal output.** Repeated division by one billion produces nine digits per step.

```nim
proc decimalText(value: BigInt): string =
  if value.length == 0:
    return "0"
  var copy = value
  var chunks = newSeq[uint32](0)
  while copy.length > 0:
    var remainder = 0'u64
    var index = copy.length - 1
    while index >= 0:
      let current = (remainder shl 32) or uint64(copy.limbs[index])
      copy.limbs[index] = uint32(current div digitBase)
      remainder = current mod digitBase
      index -= 1
    while copy.length > 0 and copy.limbs[copy.length - 1] == 0:
      copy.length -= 1
    chunks.add uint32(remainder)
  result = $chunks[chunks.len - 1]
  var index = chunks.len - 2
  while index >= 0:
    var chunk = $chunks[index]
    while chunk.len < 9:
      chunk = "0" & chunk
    result.add chunk
    index -= 1
```

The most significant chunk prints without padding. Every later chunk prints nine digits.

**Binomial moves.** One step changes j or k by one and keeps the value exact.

```nim
proc moveRight(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j + k + 1))
  divideSmall(binomial, uint32(j + 1))

proc moveLeft(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j))
  divideSmall(binomial, uint32(j + k))

proc moveUp(binomial: var BigInt, j, k: int) =
  multiplySmall(binomial, uint32(j + k + 1))
  divideSmall(binomial, uint32(k + 1))

proc moveTo(binomial: var BigInt, fromJ, fromK, toJ, toK: int) =
  var j = fromJ
  var k = fromK
  while j < toJ:
    moveRight(binomial, j, k)
    j += 1
  while j > toJ:
    moveLeft(binomial, j, k)
    j -= 1
  while k < toK:
    moveUp(binomial, j, k)
    k += 1
```

Moving right uses the ratio (j+k+1)/(j+1). Moving up uses (j+k+1)/(k+1). Every division is exact because the result is a binomial coefficient.

**Shared walk.** One cluster of nearby thresholds is solved in one pass over k.

```nim
proc solveCluster(thresholds: seq[int], startIndex, endIndex: int,
                  answers: var seq[BigInt]) =
  let lowestThreshold = thresholds[startIndex]
  let highestThreshold = thresholds[endIndex]
  var binomial: BigInt
  binomial.length = 1
  binomial.limbs[0] = 1
  var previousJ = 0
  var previousK = 0
  var firstRow = true
  var k = 0
  while true:
    var base = 0
    var width = 4
    if k > 0:
      let scaled = float(k) * piValue
      base = int(floor(scaled))
      if base > highestThreshold:
        break
      width = int(floor((scaled - float(base)) + piValue))
    var firstJ: int
    var lastJ: int
    var lowOffset: int
    var highOffset: int
    if k == 0:
      firstJ = max(0, lowestThreshold - 3)
      lastJ = highestThreshold
      lowOffset = 0
      highOffset = 3
    else:
      firstJ = max(0, lowestThreshold - base - width)
      lastJ = highestThreshold - base - 1
      lowOffset = base + 1
      highOffset = base + width
    if firstJ <= lastJ:
      if not firstRow:
        let targetJ = if (k and 1) == 0: firstJ else: lastJ
        moveTo(binomial, previousJ, previousK, targetJ, k)
      firstRow = false
      var j = if (k and 1) == 0: firstJ else: lastJ
      let step = if (k and 1) == 0: 1 else: -1
      while true:
        let lowT = j + lowOffset
        let highT = j + highOffset
        var index = lowerBound(thresholds, lowT)
        if index < startIndex:
          index = startIndex
        while index <= endIndex and thresholds[index] <= highT:
          addAssign(answers[index], binomial)
          if thresholds[index] == lowT:
            addAssign(answers[index], binomial)
          index += 1
        if j == (if (k and 1) == 0: lastJ else: firstJ):
          break
        if step > 0:
          moveRight(binomial, j, k)
        else:
          moveLeft(binomial, j, k)
        j += step
      previousJ = j
      previousK = k
    k += 1
```

Even rows walk j upward and odd rows walk it downward, so the walk never jumps across the interval. A term is added to every threshold inside its window, and the window's lower end receives it twice.

**Driver.** Queries are read once, deduplicated, split into clusters, and printed in input order.

```nim
var thresholdList = newSeq[int](0)
for query in queries:
  if query >= 4:
    thresholdList.add query - 4
thresholdList.sort(compareInts)
var distinctThresholds = newSeq[int](0)
for value in thresholdList:
  if distinctThresholds.len == 0 or distinctThresholds[distinctThresholds.len - 1] != value:
    distinctThresholds.add value

var answerTexts = newSeq[string](distinctThresholds.len)
if distinctThresholds.len > 0:
  var answers = newSeq[BigInt](distinctThresholds.len)
  var clusterStart = 0
  var index = 1
  while index <= distinctThresholds.len:
    if index == distinctThresholds.len or
       distinctThresholds[index] - distinctThresholds[index - 1] > clusterGap:
      solveCluster(distinctThresholds, clusterStart, index - 1, answers)
      clusterStart = index
    index += 1
  for answerIndex in 0 .. answers.high:
    answerTexts[answerIndex] = decimalText(answers[answerIndex])

for query in queries:
  var answerText = "1"
  if query >= 4:
    let threshold = query - 4
    let answerIndex = lowerBound(distinctThresholds, threshold)
    answerText = answerTexts[answerIndex]
  var digitPos = 0
  while digitPos < answerText.len:
    let chunkLength = min(50, answerText.len - digitPos)
    appendOutput(answerText.substr(digitPos, digitPos + chunkLength - 1))
    outputBuffer.add '\n'
    digitPos += chunkLength
```

Duplicate queries share one answer, and the final loop prints each answer in 50-digit lines. The output buffer flushes in blocks.

## Complexity

Let T be the largest threshold, B the width of a query block, m the number of distinct queries, and D the number of limbs in an answer.

| phase | time | space |
|---|---|---|
| input read | one pass over the query lines | one input string |
| shared walk | O((T/pi) * (B + pi)) binomial steps | one binomial |
| answer additions | O(m * T) big-integer additions | one answer per query |
| output | one pass over the digits | block buffer |

The two costs trade places: the walk is shared, the additions are per query.

| measure | Big O |
|---|---|
| time | O(D * ((T/pi) * (B + pi) + m * T)) |
| space | O(m * D) |

Expanding the recursion builds quadratically many intermediate arguments. Computing each query alone repeats the binomial walk m times; the shared walk replaces that with one pass over the block.
