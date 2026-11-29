# PARTPALI — Particular Palindromes (SPOJ)

<https://www.spoj.com/problems/PARTPALI/>

## Problem

For each pair `m s`, count the positive palindromes with `s` digits that `m` divides.

Input starts with the case count. Each following line gives two positive integers, `m` and `s`. Output one count per line, in the same order.

| Item | Bound |
|---|---|
| Divisor `m` | `1 < m < 1000` |
| Digit count `s` | `s < 20` |
| Palindromes of length `s` | fewer than 2^32 |
| Judge limit | 583 ms |

The largest length drives the design, since enumerating palindromes grows as a power of ten.

The sample case:

```
5
3 1
25 3
12 4
30 3
81 6
```

```
3
2
7
0
0
```

## Idea

A palindrome is like a license plate: choose the left half, and the right half is forced. So count choices for the first half, not for all digits.

The algorithm is digit dynamic programming over remainders modulo `m`. Each half-digit adds a fixed contribution to the palindrome's remainder. The program keeps a count for every remainder after each position. Work is 10 choices times `m` remainders per half-digit.

Listing every palindrome costs 9 times 10 raised to the half length, which explodes at length 19. The DP counts whole groups at once.

Counting half-digits by remainder beats listing palindromes one by one.

## Why It Works

Three facts carry the proof.

1. Digits after the middle mirror earlier digits. Choosing the first `h = ceil(s / 2)` digits fixes the whole palindrome.
2. Each chosen digit appears once or twice at fixed place values. Its contribution modulo `m` is a constant weight, independent of the other digits.
3. Adding a digit shifts a prefix remainder by that weight. The DP records how many prefixes reach each remainder. The final remainder zero gives the answer.

These terms describe one case:

| Term | Meaning |
|---|---|
| `h` | `(digitCount + 1) div 2`, the number of chosen digits |
| `powerOfTen[index]` | 10 raised to `index`, reduced modulo `divisor` |
| `digitWeight[index]` | contribution of digit `index` to the palindrome remainder |
| `reachable[remainder]` | chosen prefixes whose digits sum to that remainder |

The weight folds the mirrored places into one number per chosen digit.

A script traced `divisor = 12`, `digitCount = 4`. The place powers modulo 12 are `[1, 10, 4, 4]`.

```
digitWeight = [5, 2]
after position 0: remainder 1:1  3:1  4:1  5:1  6:1  8:1  9:1  10:1  11:1
after position 1: remainder 0:7  1:8  2:6  3:9  4:6  5:9  6:6  7:8  8:7  9:8  10:8  11:8
answer = reachable[0] = 7
palindromes = 2112 2772 4224 4884 6336 6996 8448
```

The first digit never contributes zero, and the trace matches the seven palindromes from the statement.

## Code

**Input and scanner.** Bulk read, then hand-scan integers.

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
```

`inputData` holds every line including newlines. `scanPos` survives across calls as a `var` parameter. The scanner reads `digitCount` values for each case.

**Remainder DP.** Weights fold mirrored places, then one pass counts prefixes.

```nim
proc countPalindromes(divisor, digitCount: int): int64 =
  if digitCount == 0: return 0
  let halfLength = (digitCount + 1) div 2
  var powerOfTen = newSeq[int](digitCount)
  powerOfTen[0] = 1 mod divisor
  for index in 1 ..< digitCount:
    powerOfTen[index] = powerOfTen[index - 1] * 10 mod divisor
  var digitWeight = newSeq[int](halfLength)
  for index in 0 ..< halfLength:
    digitWeight[index] = (powerOfTen[digitCount - 1 - index] + powerOfTen[index]) mod divisor
  if digitCount mod 2 == 1:
    digitWeight[halfLength - 1] = powerOfTen[halfLength - 1]
  var reachable = newSeq[int64](divisor)
  reachable[0] = 1
  for index in 0 ..< halfLength:
    var following = newSeq[int64](divisor)
    let smallestDigit = if index == 0: 1 else: 0
    for remainder in 0 ..< divisor:
      let ways = reachable[remainder]
      if ways == 0: continue
      for digit in smallestDigit .. 9:
        let nextRemainder = (remainder + digit * digitWeight[index]) mod divisor
        following[nextRemainder] += ways
    reachable = following
  return reachable[0]
```

The first branch keeps leading zeros out. Odd lengths count the middle digit once. The loop runs `halfLength` times and stores `divisor` counts.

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
  let divisor = nextInt(inputData, scanPos)
  let digitCount = nextInt(inputData, scanPos)
  appendOutput($(countPalindromes(divisor, digitCount)))
  outputBuffer.add "\n"

stdout.write outputBuffer
```

`appendOutput` avoids a write per line. The final write covers the tail, including an empty tail.

## Complexity

One case builds weights, then sweeps the first half.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Weights | `s` modular steps | `s` integers |
| Remainder DP | `h` times `divisor` times 10 | `divisor` counts |
| Output | one write per block | block buffer |

The DP dominates each case, and `h` is at most 10.

| Measure | Big O |
|---|---|
| Time per case | `O(s + h * m * 10)` |
| Space per case | `O(s + m)` |

Enumerating all palindromes costs `O(9 * 10^(h-1))`, which is slower at every legal length above three.
