# GSS4 — Can you answer these queries IV (SPOJ)

<https://www.spoj.com/problems/GSS4/>

## Problem

Keep a sequence of positive integers while two operations repeat: replace every number in a range with its floor square root, and report the sum of a range.

The input holds test cases until end of file. Each case gives `N`, then the `N` starting values, then `M`, then `M` operations written as `i x y` with one-based inclusive indices. Operation `0` takes the floor square root of every element from `x` to `y`. Operation `1` prints the sum over that range. The two indices may arrive in either order. Print `Case #k:` before the answers of each case, and a blank line after its last answer.

| item | bound |
|---|---|
| elements `N` | at most 100000 |
| operations `M` | at most 100000 |
| sum of one case | below 10^18 |
| judge limit | 500 ms, 1536 MB |
| source limit | 50000 bytes |

The operation count, not the value count, sets the required speed.

Sample input:

```
5
1 2 3 4 5
5
1 2 4
0 2 4
1 2 4
0 4 5
1 1 5
4
10 10 10 10
3
1 1 4
0 2 3
1 1 4
```

Sample output:

```
Case #1:
9
4
6

Case #2:
40
26

```

## Idea

Picture a list of names you cross off one at a time. A number leaves the list as soon as it reaches one, and a range update walks only the names still written.

That works because the floor square root shrinks every value above one, and six rounds take even 10^18 down to one. A link array named `nextUnsettled` points at the next position that still holds a value above one. Path compression inside `findNext` removes settled stretches, so a long run of ones costs almost nothing. A Fenwick tree (a prefix-sum array with a tree of partial sums) keeps the current values and answers each range sum with two prefix lookups. A plain rescan would touch every element of the range on every update, which costs O(N) per operation.

The whole algorithm is a skip list of live positions plus a Fenwick tree, and each element changes at most six times.

## Why It Works

1. For a positive value above one, the floor square root is at least one and strictly smaller than the value.
2. Six square-root rounds take any value below 10^18 down to one, so each position changes at most six times.
3. The entry of `nextUnsettled` at index `i` points at the first index at or after `i` that still holds a value above one, and `findNext` compresses the path.
4. A changed element adds one delta to the Fenwick tree, so every range sum stays exact.
5. A query is `prefixSum(rightIndex + 1) - prefixSum(leftIndex)`, two logarithmic walks.

| term | meaning |
|---|---|
| `values` | current number at each position |
| `nextUnsettled` | link to the next position still above one |
| `fenwickSum` | Fenwick tree of the current values |
| `integerSquareRoot` | floor square root, corrected after a float estimate |
| `caseNumber` | one-based test case label in the output |

The link array decides where work happens, and the Fenwick tree answers sums.

A trace for case one starts with `1 2 3 4 5`. The first query returns `2+3+4 = 9`. The update of `[2, 4]` changes `2 3 4` to `1 1 2`, so the next query returns `4`. The update of `[4, 5]` changes `4 5` to `1 2`, so the final query returns `6`. These numbers match the sample output.

## Code

**Input and scanning.** One read fills the byte buffer, and a pointer scan extracts each integer.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

proc hasMore(data: string, pos: int): bool =
  var cursor = pos
  while cursor < data.len:
    if data[cursor] >= '0' and data[cursor] <= '9':
      return true
    cursor += 1
  return false

proc integerSquareRoot(value: int64): int64 =
  if value <= 1:
    return value
  var guess = int64(sqrt(float64(value)))
  while (guess + 1) * (guess + 1) <= value:
    guess += 1
  while guess * guess > value:
    guess -= 1
  return guess

proc findNext(parent: var seq[int], index: int): int =
  var root = index
  while parent[root] != root:
    root = parent[root]
```

`nextInt` skips every non-digit, so spaces, tabs and line breaks need no special case.
`hasMore` reports whether another test case starts before the buffer ends.
`integerSquareRoot` starts from a float estimate and repairs it with exact integer comparisons.

**Skip links and prefix sums.** A link array skips settled positions, and a Fenwick tree carries the sums.

```nim
  while parent[cursor] != root:
    let following = parent[cursor]
    parent[cursor] = root
    cursor = following
  return root

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
```

`findNext` walks to the root of the link chain and compresses the path on the way back.
A settled value points at its successor, so later updates step over it in one hop.
The Fenwick tree has one cell per position and answers a prefix sum in O(log N).

**Driver.** Cases are labeled, range updates hop between live positions, and answers are buffered.

```nim
    stdout.write outputBuffer
    outputBuffer.setLen 0

var caseNumber = 0
while hasMore(inputData, scanPos):
  let valueCount = nextInt(inputData, scanPos)
  var values = newSeq[int64](valueCount)
  for valueIndex in 0 .. valueCount - 1:
    values[valueIndex] = int64(nextInt(inputData, scanPos))
  var fenwickSum = newSeq[int64](valueCount + 1)
  for valueIndex in 1 .. valueCount:
    fenwickSum[valueIndex] += values[valueIndex - 1]
    let parentIndex = valueIndex + (valueIndex and -valueIndex)
    if parentIndex <= valueCount:
      fenwickSum[parentIndex] += fenwickSum[valueIndex]
  var nextUnsettled = newSeq[int](valueCount + 1)
  nextUnsettled[valueCount] = valueCount
  for valueIndex in countdown(valueCount - 1, 0):
    if values[valueIndex] <= 1:
      nextUnsettled[valueIndex] = nextUnsettled[valueIndex + 1]
    else:
      nextUnsettled[valueIndex] = valueIndex
  let operationCount = nextInt(inputData, scanPos)
  caseNumber += 1
  appendOutput("Case #")
  appendOutput($caseNumber)
  appendOutput(":\n")
  for operationIndex in 0 .. operationCount - 1:
    let operationKind = nextInt(inputData, scanPos)
    var leftIndex = nextInt(inputData, scanPos) - 1
    var rightIndex = nextInt(inputData, scanPos) - 1
    if leftIndex > rightIndex:
      let temporary = leftIndex
      leftIndex = rightIndex
      rightIndex = temporary
    if operationKind == 0:
      var position = findNext(nextUnsettled, leftIndex)
      while position <= rightIndex:
        let currentValue = values[position]
        let rootedValue = integerSquareRoot(currentValue)
        values[position] = rootedValue
        var node = position + 1
        while node <= valueCount:
          fenwickSum[node] += rootedValue - currentValue
          node += node and -node
        if rootedValue <= 1:
          nextUnsettled[position] = findNext(nextUnsettled, position + 1)
        position = findNext(nextUnsettled, position + 1)
    else:
      var total: int64 = 0
      var node = rightIndex + 1
      while node > 0:
        total += fenwickSum[node]
        node -= node and -node
      node = leftIndex
      while node > 0:
        total -= fenwickSum[node]
        node -= node and -node
      appendOutput($total)
      outputBuffer.add '\n'
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
```

The Fenwick tree is built in one linear pass.
A range update jumps from live position to live position, and each element changes at most six times.
A query subtracts two prefix sums.
The output buffer flushes at 128 KiB blocks.

## Complexity

| phase | time | space |
|---|---|---|
| input read | one pass over the bytes | one byte buffer |
| Fenwick build | one pass over the values | one array of size N |
| updates | at most six changes per element, each O(log N) | unchanged |
| queries | two prefix sums, each O(log N) | unchanged |
| output | one pass over the answer digits | 128 KiB block |

| measure | Big O |
|---|---|
| every update over all cases | O(N log N), because each element changes at most six times |
| one query | O(log N) |
| one case | O((N + M) log N) |
| space | O(N) |

The skip links turn a range update into work proportional to the elements that still change, and each element changes a bounded number of times. Rescanning the whole range on every update would cost O(N) per operation and time out on 100000 operations.
