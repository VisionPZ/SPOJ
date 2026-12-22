# HARANGES — F - Interesting Ranges (SPOJ)

<https://www.spoj.com/problems/HARANGES/>

## Problem

Count the subranges of [L, R] that hold an even number of palindromes, modulo 1000000007. A palindrome reads the same forwards and backwards, like 363 or 4884.

Input: one line with the number of queries T, then T lines with two positive integers L and R. Output: one line per query, `Case #x: y`.

| Item | Bound |
|---|---|
| Queries T | 1 to 120 |
| L, R | 1 <= L <= R <= 10^100 |
| Answer | modulo 1000000007 |
| Judge | 1.666 s, 1536 MB, 50000 B source |

The sample input:

```
3
1 2
1 7
12 110
```

The sample output:

```
Case #1: 1
Case #2: 12
Case #3: 2466
```

## Idea

Picture a coin that flips at every palindrome. A subrange is interesting exactly when the coin shows the same face at both ends.

Track the parity of the palindrome count from 1 to x, and call it p(x). A subrange [a, b] is interesting iff p(b) = p(a-1). So take the positions L-1 to R, count how many have even parity (e) and odd parity (o), and return C(e, 2) + C(o, 2).

The hard part is p(x) for x up to 10^100. A d-digit palindrome is fixed by its first half: P(h) = h * 10^floor(d/2) + t(h). Inside one half group the parity flips once, at P(h), so the group total is 2t(h) - M. Summing over halves needs only digit sums like the sum of (-1)^h * h_j, and those have closed forms.

Cost: O(digits) per bound, after an O(digits^2) table build. The naive way tries every subrange, which is O(n^2), and it cannot even list the palindromes.

## Why It Works

1. p(x) changes only when x is a palindrome, so it is a step function.
2. A subrange [a, b] is interesting iff p(b) = p(a-1).
3. Among e even and o odd positions, equal-parity pairs number C(e, 2) + C(o, 2).
4. The count of palindromes below d digits is odd only for d = 2, so the carry parity is known.
5. For d-digit x, the d-digit palindromes at most x are h - 10^(H-1) plus one boundary check, with H = ceil(d/2).
6. Inside a half group, x < P(h) gives one parity and x >= P(h) the other, so the group total is 2t(h) - M.
7. The sum of (-1)^h for h from 0 to X is 1 when X is even, else 0.
8. The sum of (-1)^h * h_j is the digit at place j when the last digit is even, plus one closed term for j = 0.
9. Combining both gives Delta = T(R) - T(L-2) and answer = (len^2 + Delta^2 - 2*len) / 4.

The main terms:

| Term | Meaning |
|---|---|
| p(x) | parity of the palindrome count in [1, x] |
| T(B) | sum of (-1)^p(x) for x = 0 to B |
| Delta | T(R) - T(L-2) |
| len | R - L + 2, the number of prefix positions |
| answer | (len^2 + Delta^2 - 2*len) / 4 |

A script trace for the range [10, 30] follows:

```
parities of positions 9..30:
9:1 10:1 11:0 12:0 13:0 14:0 15:0 16:0 17:0 18:0 19:0 20:0 21:0
22:1 23:1 24:1 25:1 26:1 27:1 28:1 29:1 30:1
palindromes inside the range: 11, 22
even positions: 11, odd positions: 11
answer: C(11,2) + C(11,2) = 55 + 55 = 110
```

The parity flips at 11 and at 22, and the two counts match, so Delta is 0.

## Code

**Input scan.** The whole stream lands in one buffer.

```nim
  while readLine(stdin, lineBuffer):
    inputData.add lineBuffer
    inputData.add ' '
```

One read per line, then one buffer for all later scans.

**Number cleanup.** Leading zeros are removed before any comparison.

```nim
proc normalize(text: string): string =
  var start = 0
  while start + 1 < text.len and text[start] == '0':
    inc start
  result = text[start .. ^1]
```

The loop stops at the last character, so a zero keeps one digit.

**Modular value.** A decimal string becomes a residue in one pass.

```nim
proc modValue(text: string): int64 =
  var value = 0'i64
  for index in 0 ..< text.len:
    value = (value * 10 + int64(int(text[index]) - 48)) mod modulus
  value
```

Each step keeps the value below the modulus, so no overflow happens.

**Digit sum at place zero.** This is the closed term for the units digit.

```nim
  if place == 0:
    var higher = "0"
    if text.len > 1:
      higher = text[0 .. ^2]
    var partial = 0'i64
    for digit in 0 .. int(remainderDigit):
      if digit mod 2 == 0:
        partial += int64(digit)
      else:
        partial -= int64(digit)
```

Full blocks of ten cancel, and only the last partial block survives.

**Half group sum.** One group of numbers sharing a first half.

```nim
proc fullGroupSum(startHalf, endHalf: string, halfLength: int, oddLength: bool, groupSize: int64): int64 =
  let endMinus = subtractOne(startHalf)
  let parityOffset = signSum(endHalf) - signSum(endMinus)
  var reversedSum = 0'i64
  for place in 0 ..< halfLength:
    var difference = digitWeightSum(endHalf, place) - digitWeightSum(endMinus, place)
    difference = difference mod modulus
    if difference < 0:
      difference += modulus
    var weight = 0'i64
    if oddLength:
      if place >= 1:
        weight = powersOfTen[halfLength - 1 - place]
    else:
      weight = powersOfTen[halfLength - 1 - place]
    reversedSum = (reversedSum + weight * difference) mod modulus
  var value = (2 * reversedSum - groupSize * parityOffset) mod modulus
  if value < 0:
    value += modulus
  if halfLength == 1 and value != 0:
    value = modulus - value
  value
```

The weights reverse the half digits, which builds t(h) from its digit sum.

**Boundary group.** The last half group is cut at the bound itself.

```nim
  let lowerPart = text[halfLength .. ^1]
  let includedCount = addOne(lowerPart)
  var windowSum = 0'i64
  if compareNumber(includedCount, reversedHalf) <= 0:
    windowSum = modValue(includedCount)
  else:
    windowSum = (2 * modValue(reversedHalf) - modValue(includedCount)) mod modulus
    if windowSum < 0:
      windowSum += modulus
```

Before the palindrome the parity is one value, after it the other, so the sum is a difference of counts.

**Prefix parity sum.** T(B), the alternating sum over [0, B].

```nim
proc prefixAlternatingSum(text: string): int64 =
  if text.len == 1 and text[0] == '0':
    return 1
  let digitCount = text.len
  result = 1
  result = (result + contributionPrefix[digitCount - 1]) mod modulus
  var top = topLengthContribution(text)
  if digitCount == 2:
    if top != 0:
      top = modulus - top
  result = (result + top) mod modulus
```

Shorter lengths use a precomputed prefix, and only the top length is built.

**Answer arithmetic.** Pairs of equal parity, then the closed form.

```nim
  let rangeLength = ((modValue(right) - modValue(left) + 2) mod modulus + modulus) mod modulus
  let rightSum = prefixAlternatingSumAt(right)
  var beforeLeft = 0'i64
  if compareNumber(left, "1") > 0:
    let twoBelow = subtractOne(subtractOne(left))
    beforeLeft = prefixAlternatingSumAt(twoBelow)
  let difference = (rightSum - beforeLeft + modulus) mod modulus
  var numerator = (rangeLength * rangeLength + difference * difference) mod modulus
  numerator = (numerator - 2 * rangeLength) mod modulus
  if numerator < 0:
    numerator += modulus
  (numerator * inverseOfFour) mod modulus
```

Four is invertible modulo the prime, so the division is one multiplication.

**Output.** One buffered line per query.

```nim
    outputBuffer.add "Case #"
    outputBuffer.add $caseIndex
    outputBuffer.add ": "
    outputBuffer.add $answer
    outputBuffer.add '\n'
```

The buffer flushes once at the end.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(input bytes) | O(input bytes) |
| Table build | O(D^2) once | O(D) |
| One prefix parity | O(D) | O(D) |
| One query | O(D) | O(D) |

Here D is the digit count, at most 100.

| Measure | Big O |
|---|---|
| Time | O(D) per query, O(D^2) setup |
| Space | O(D) |

Trying every subrange costs O(n^2) on a range of n numbers, and n can reach 10^100.
