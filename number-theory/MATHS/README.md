# MATHS — Mathematics (SPOJ)

<https://www.spoj.com/problems/MATHS/>

## Problem

The input asks about Farey sequences. These are the fractions between 0 and 1, in lowest terms, with denominator at most N, listed from smallest to largest. For each query pair (N, P) the program prints the P-th fraction of that list and then the total number of fractions in it.

Input: several lines, each holding two integers `N` and `P`, terminated by a line `0 0` that is not processed.

Output: one line per query, `<numerator>/<denominator> <count>`. The fraction is the P-th term of the Farey sequence of order N, and the count is the sequence length.

| Item | Bound |
|---|---|
| Order N | 2 ≤ N ≤ 10^6 |
| Position P | 1 ≤ P ≤ 10^4 |
| Queries | until the `0 0` line, a few hundred in the judge data |
| Judge limit | 3.295 s, 1536 MB, source 50000 B |

The count reaches about 3·10^11 at N = 10^6, so it needs 64-bit arithmetic.

Sample input:

```
2 2
6 12
14 35
0 0
```

Sample output:

```
1/2 3
5/6 13
6/11 65
```

## Idea

The whole Farey list is expensive to build. Its first terms are cheap to walk. Each fraction follows from the two before it with one division and a few multiplications. Think of a queue of dominoes where each new tile is placed by looking at the last two.

The program uses two classic tools. A sieve fills the Euler totient values, and their prefix sums give the sequence length in constant time per query. The next-term recurrence then walks P − 1 steps to reach the requested fraction. The walk costs O(P) per query, and the sieve costs O(N log log N) once, for the largest order seen.

The naive way lists every fraction with denominator up to N, sorts them, and indexes. That is O(N²) terms, about 3·10^11 at the maximum, far past any time limit.

In short: sieve once for the length, walk the recurrence for the term.

## Why It Works

1. The Farey sequence of order N holds every reduced fraction with denominator at most N, and no others.
2. The length is `1 + phi(1) + phi(2) + ... + phi(N)`, because each denominator d contributes phi(d) new fractions, plus the value 0.
3. If `a/b` and `c/d` are neighbors in the list, the next term is `(k·c − a)/(k·d − b)` with `k = floor((N + b)/d)`.
4. That `k` is the largest integer that keeps the new denominator at or below N, so the step lands exactly on the next Farey term.
5. Starting from `0/1` and `1/N` and repeating step 3 gives the terms in order, so P − 1 steps reach the P-th one.

| Term | Meaning |
|---|---|
| `totient` | for each value v, how many numbers 1..v share no factor with v |
| `fareyLength` | running prefix of the totients plus one |
| `step` | floor((N + leftDen) / rightDen) |
| `nextNum`, `nextDen` | the fraction after the current pair |

The totient prefix is the length, and the recurrence is the position, so the two halves answer each query.

A script-traced example for N = 6, P = 12:

```
order 6, position 12, |F_6| = 1 + sum phi = 13
start pair 0/1, 1/6
step  9: step=2 -> term 10 = 3/4, next 4/5
step 10: step=2 -> term 11 = 4/5, next 5/6
step 11: step=1 -> term 12 = 5/6, next 1/1
answer 5/6 13
```

After 11 steps the left fraction is `5/6`, matching the sample line `5/6 13`.

## Code

**Bulk input and a digit scanner.** The whole stream is read once, then parsed by index with no per-token allocation.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - zeroDigitValue
    inc pos
  value
```

The scanner skips every non-digit, so spaces, tabs and `CR` need no special branch. One pass over the input costs O(input bytes).

**Totient sieve and length prefix.** The sieve runs only up to the largest order in the input.

```nim
var totient = newSeq[int32](largestOrder + 1)
var fareyLength = newSeq[int64](largestOrder + 1)
for value in 2..largestOrder:
  totient[value] = int32(value)
for prime in 2..largestOrder:
  if totient[prime] == int32(prime):
    let primeValue = int32(prime)
    var multiple = prime
    while multiple <= largestOrder:
      totient[multiple] = totient[multiple] - totient[multiple] div primeValue
      multiple += prime
if largestOrder >= 1:
  totient[1] = 1
  fareyLength[0] = 1
  for value in 1..largestOrder:
    fareyLength[value] = fareyLength[value - 1] + int64(totient[value])
```

`fareyLength` is 64-bit because the count at N = 10^6 is about 3·10^11. The inner loop runs once per prime multiple, the usual O(N log log N).

**Next-term walk.** P − 1 steps move the window `leftNum/leftDen`, `rightNum/rightDen` forward.

```nim
  var leftNum = 0
  var leftDen = 1
  var rightNum = 1
  var rightDen = queryOrder
  var termIndex = 1
  while termIndex < queryPosition:
    let step = (queryOrder + leftDen) div rightDen
    let nextNum = step * rightNum - leftNum
    let nextDen = step * rightDen - leftDen
    leftNum = rightNum
    leftDen = rightDen
    rightNum = nextNum
    rightDen = nextDen
    inc termIndex
```

The loop runs P − 1 times, at most 9999, and every value stays below 2·10^6.

**Block output.** Lines collect in one buffer and leave in 256 KiB blocks.

```nim
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

One write per block keeps the write cost off the per-query path.

## Complexity

Let M be the largest order in the input and let the queries have positions P1, P2, ..., PT.

| Phase | Time | Space |
|---|---|---|
| Input read and scan | O(input bytes) | input buffer |
| Totient sieve | O(M log log M) | M entries |
| Length prefix | O(M) | M entries |
| Term walk | O(P) per query | constant |
| Output | O(output bytes) | 256 KiB block |

| Measure | Big O |
|---|---|
| Time | O(M log log M + ΣP) |
| Space | O(M + input bytes) |

The naive method that lists and sorts every fraction costs O(N²) time, while this one pays O(M log log M) once and O(P) per query.
