# IITD5 — Expected Cycle Sums (SPOJ)

<https://www.spoj.com/problems/IITD5/>

## Problem

Shuffle N distinct numbers into a random permutation and split it into cycles. Average the cycle sum of each number over all shuffles, then report the smallest average.

The input starts with the number of cases T. Each case gives N and then N distinct integers. The output is one line per case, with the answer written to exactly one decimal place.

The bounds from the statement:

| Item | Bound |
|---|---|
| Cases T | 1 to 500 |
| Elements N per case | 1 to 5000 |
| Element value | 0 to 100000, distinct inside one case |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The element count drives the design: up to 2.5 million numbers arrive in one stream.

The sample input:

```
2
1
1
2
1 2
```

The sample output:

```
1.0
2.0
```

## Idea

In a random shuffle, every other number shares your cycle exactly half the time. So a value v expects the cycle sum `(total + v) / 2`, and the smallest value wins.

Think of dealing cards into rings: any one card joins your ring on a 50/50 coin.

The program reads each case once, tracking the running total and the minimum, then prints half of their sum. That costs O(1) per element. Trying every one of the N! permutations costs far more, and it collapses to this same average.

Takeaway: an expectation over random permutations is often a one-line average, not an enumeration.

## Why It Works

1. The cycle containing a fixed element has length k with probability 1/N, because `C(N-1,k-1)(k-1)!(N-k)! = (N-1)!` permutations give each k.
2. The expected length is therefore (N+1)/2.
3. By symmetry each of the other N-1 elements joins the cycle with probability 1/2.
4. So the expected sum is v + (total - v)/2 = (total + v)/2.
5. This grows with v, so the minimum sits at the smallest value.
6. The result is always a whole number or a half, so one decimal place is exact and no rounding rule can change it.

The main terms:

| Term | Meaning |
|---|---|
| `totalSum` | sum of all values in one case |
| v | one value |
| (total - v)/2 | expected contribution of the other values |
| (total + v)/2 | expected sum of v's cycle |
| `minimumValue` | the value that gives the smallest line |

The table names each quantity used by the formula.

A script trace for S = [0, 1, 2, 3] enumerates all 24 permutations:

```
S = [0, 1, 2, 3]   total = 6   permutations = 24
  value 0: average cycle sum = 3 = (6 + 0) / 2
  value 1: average cycle sum = 7/2 = (6 + 1) / 2
  value 2: average cycle sum = 4 = (6 + 2) / 2
  value 3: average cycle sum = 9/2 = (6 + 3) / 2
minimum = 3
```

The enumeration matches the formula on every value, and the minimum is 3.0.

## Code

**Input read.** One pass over stdin, then digits are parsed by hand.

```nim
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

The scanner skips any separator, so spaces, tabs, CRLF and blank lines all parse. It never allocates a token, so 2.5 million numbers cost one pass.

**Block output.** Lines collect in one buffer and leave in 256 KiB blocks.

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

One write per block beats one write per line. The final flush below empties the buffer.

**Per case.** Track the total and the minimum, then format the half.

```nim
for caseIndex in 0..<caseCount:
  let elementCount = nextInt(inputData, scanPos)
  let firstValue = nextInt(inputData, scanPos)
  var totalSum = firstValue
  var minimumValue = firstValue
  for elementIndex in 1..<elementCount:
    let value = nextInt(inputData, scanPos)
    totalSum += value
    if value < minimumValue:
      minimumValue = value
  let doubledAnswer = totalSum + minimumValue
  var answerLine = $(doubledAnswer div 2)
  if (doubledAnswer mod 2) == oddRemainder:
    answerLine.add ".5"
  else:
    answerLine.add ".0"
  answerLine.add '\n'
  appendOutput(answerLine)
```

The inner loop runs N-1 times after the first value. Keeping `doubledAnswer` as an integer avoids floating point, and the parity split prints ".0" or ".5" exactly. The cost is O(N) per case.

**Final flush.**

```nim
stdout.write outputBuffer
outputBuffer.setLen 0
```

The last block leaves after the loop, and the buffer is reset for the next run.

## Complexity

The phase table breaks the cost down:

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Per case scan | O(N) | O(1) extra |
| Output | O(T) lines | O(256 KiB) block |

Every phase is linear in the data it touches.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(total elements) |
| Space | O(input bytes) |

Enumerating permutations would cost O(N! × N) per case, which is why the closed form matters.
