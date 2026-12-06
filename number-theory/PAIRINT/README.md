# PAIRINT — Pairs of Integers (SPOJ)

<https://www.spoj.com/problems/PAIRINT/>

## Problem

Find every pair of integers (X, Y) such that X + Y = N and Y is X with exactly one digit removed. X starts with a non-zero digit and has at least two digits. Y may start with a zero and has one digit fewer than X.

Input: the first value is the case count t. Each later value is one N.
Output: for each case, print the count of pairs on its own line, then each pair as `X + Y = N` with exactly one space around `+` and `=`. Pairs are sorted by ascending X. Y is printed with leading zeros to match the length of X minus one.

The bounds from the statement and the judge page:

| Item | Bound |
|---|---|
| Test cases t | 1 to 20 |
| Integer N | 10 to 1 000 000 000 |
| Judge limit | 1000 ms, 1536 MB |
| Source limit | 10000 bytes |

The sample input:

```
2
302
11
```

The sample output:

```
5
251 + 51 = 302
275 + 27 = 302
276 + 26 = 302
281 + 21 = 302
301 + 01 = 302
1
10 + 1 = 11
```

## Idea

Write X as three parts: a prefix, the deleted digit d, and a suffix of k digits. Removing d glues the prefix and suffix into Y. The equation X + Y = N becomes one expression in the prefix, the deleted digit, and the suffix, which yields a test for every deletion position k.

For a fixed k, the equation splits at 10^k. The remainder r = N mod 10^k constrains the suffix b through 2b = r (no carry) or 2b = r + 10^k (carry from the lower digit). The quotient q = N div 10^k gives 11a + d = q or 11a + d = q - 1, depending on the carry. A loop over k and the two carry cases enumerates every valid (a, d, b) and builds X and Y.

Enumeration over every possible X or every possible deletion position on every candidate X would be far slower. The algebraic test prunes all non-candidates.

## Why It Works

Three algebraic facts carry the proof.

1. Writing X = a 10^(k+1) + d 10^k + b and Y = a 10^k + b gives X + Y = 10^k (11a + d) + 2b, where b is less than 10^k.
2. The division N = q 10^k + r, with 0 ≤ r < 10^k, gives q = 11a + d + carry and 2b = r + carry 10^k, where carry is 0 or 1.
3. When a = 0 the first digit of X is d, which must be non-zero, and X must have at least two digits, so k must be at least 1 when a = 0.

The terms used in the construction:

| Term | Meaning |
|---|---|
| k | Position of the deleted digit, counting from the right starting at 0 |
| a | Prefix before the deleted digit (a 10^(k+1) term) |
| d | The deleted digit (0 to 9) |
| b | Suffix after the deleted digit (less than 10^k) |
| q | N divided by 10^k |
| r | N modulo 10^k |

A script trace for N = 302 shows the enumeration:

```
k=0: pow10=1, q=302, r=0
  carry=0: b=0, val=302, a=27, d=5 → X=275, Y=27 ✓
  carry=1: b=0... wait, r+1=1, can't divide by 2
k=1: pow10=10, q=30, r=2
  carry=0: r odd, skip
  carry=1: b=(2+10)/2=6, val=29, a=2, d=7 → X=276, Y=26 ✓
k=2: pow10=100, q=3, r=2
  carry=0: b=1, val=3, a=0, d=3 → X=301, Y=1 ✓
  carry=1: b=(2+100)/2=51, val=2, a=0, d=2 → X=251, Y=51 ✓
k=3: pow10=1000, q=0, r=302
  carry=0: b=151, val=0, a=0, d=0 → skip (d=0 with a=0)
  carry=1: b=(302+1000)/2=651≥1000, skip
```

The five valid pairs are printed in ascending X order.

## Code

**Token scanner.** Read all bytes once, then skip non-digits and build integers by index.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos += 1
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    scanPos += 1
  return value
```

The scan skips line breaks and returns pure integer values for N.

**Digit counter and Y formatter.** Count digits of X to know how many leading zeros Y needs.

```nim
proc numDigits(value: int): int =
  if value == 0:
    return 1
  result = 0
  var temp = value
  while temp > 0:
    temp = temp div 10
    result += 1

proc formatY(xValue, yValue: int): string =
  let digitCount = numDigits(xValue) - 1
  if yValue == 0:
    result = ""
    for _ in 1..digitCount:
      result.add '0'
    return
  var temp = yValue
  var digits: seq[char]
  while temp > 0:
    digits.add char(temp mod 10 + firstDigitValue)
    temp = temp div 10
  result = ""
  for _ in digits.len..<digitCount:
    result.add '0'
  for idx in countdown(digits.len - 1, 0):
    result.add digits[idx]
```

`formatY` pads Y to exactly `digitCount` digits, which matches the requirement.

**Input gathering.** Read the whole input into one string.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'
```

No intermediate token objects; one string holds everything.

**Core loop.** Try every deletion position and both carry cases.

```nim
  for digitIndex in 0..nDigits:
    if pow10 > nValue * 10:
      break
    let q = nValue div pow10
    let r = nValue mod pow10
    for carry in 0..1:
      var bValue: int
      if carry == 0:
        if (r and 1) != 0:
          continue
        bValue = r div 2
      else:
        let total = r + pow10
        if (total and 1) != 0:
          continue
        bValue = total div 2
        if bValue >= pow10:
          continue
      let val = q - carry
      if val < 0:
        continue
      let aVal = val div 11
      let dVal = val mod 11
      if dVal > 9:
        continue
      if aVal == 0 and dVal == 0:
        continue
      if aVal == 0 and dVal > 0 and digitIndex < 1:
        continue
      let xVal = aVal * pow10Next + dVal * pow10 + bValue
      let yVal = aVal * pow10 + bValue
      if xVal + yVal != nValue:
        continue
      if xVal < 10:
        continue
      var found = false
      for pairIdx in 0..<pairSet.len:
        if pairSet[pairIdx].xVal == xVal and pairSet[pairIdx].yVal == yVal:
          found = true
          break
      if not found:
        pairSet.add((xVal, yVal))
    pow10 = pow10Next
    pow10Next = pow10Next * 10
```

Each valid (x, y) passes the equality check and the constraints on digit count. A linear scan checks for duplicates.

**Sort and output.** Pairs are sorted by X, then printed with formatted Y.

```nim
  pairSet.sort(
    proc(l, r: tuple[xVal: int, yVal: int]): int =
      if l.xVal < r.xVal: return -1
      if l.xVal > r.xVal: return 1
      return 0
  )
  outputBuffer.add $pairSet.len
  outputBuffer.add '\n'
  for pairIdx in 0..<pairSet.len:
    let xVal = pairSet[pairIdx].xVal
    let yVal = pairSet[pairIdx].yVal
    outputBuffer.add $xVal
    outputBuffer.add " + "
    outputBuffer.add formatY(xVal, yVal)
    outputBuffer.add " = "
    outputBuffer.add $nValue
    outputBuffer.add '\n'
```

A linear scan over the collected pairs checks for duplicates. Sorting by X gives the required output order. Y is zero-padded through `formatY`.

## Complexity

The work is proportional to the decimal length of N times the two carry cases.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Enumeration per case | O(digits(N) * 2) | O(pair count) |
| Sorting per case | O(p log p) | O(p) |
| Output write | one write | output bytes |

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | O(t * D + t * p log p) |
| Space | O(input + p) |

Here D is the digit count of N (at most 10), t is the case count (at most 20), and p is the number of valid pairs per case (at most about 20). A search over every candidate X up to N grows far faster. The algebraic formula tests only 2D candidates per case.