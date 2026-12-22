# ADV04B1 — Upper Right King (Hard) (SPOJ)

<https://www.spoj.com/problems/ADV04B1/>

## Problem

A king walks from the lower-left corner of an n×n board to the upper-right corner, moving one square right, one square up, or one square diagonally up-right. For each board size, count the routes modulo 1000003.

The input starts with the number of cases T; each of the next T lines holds one board size n. The output has one line per case with the route count modulo 1000003.

| Item | Bound |
|---|---|
| Test cases | 1 ≤ T ≤ 10000 |
| Board size | 1 ≤ n ≤ 1000000 |
| Modulus | 1000003 (prime) |
| Judge limit | 1.183 s, 1536 MB |

The million-wide board and the ten thousand queries drive the design.

The sample case:

```
2
2
3
```

```
3
13
```

## Idea

The king's route is a lattice path where each step is right, up, or diagonal, so the count is a Delannoy number. Picture a staircase where each move climbs one stair, two stairs, or takes a diagonal shortcut past a corner. The number of ways to climb m stairs this way is the central Delannoy number a(m). A board of size n needs m = n − 1.

The algorithm precomputes a(m) for every m up to the largest query. It uses the two-term recurrence m·a(m) = 3(2m−1)·a(m−1) − (m−1)·a(m−2). Modular inverses turn the division by m into one multiply. Each step is O(1), and each query is then one array lookup.

The naive way expands the binomial sum C(m,k)² 2^k for every query, which is O(n) per case and reaches 10^10 operations on the worst input. Precomputation pays that cost once and answers everything after it in constant time.

## Why It Works

1. Every route is a grid path whose move changes one coordinate by 1 or both by 1. That is a Delannoy path. The n×n board has m = n − 1 steps in each direction, so the answer is D(m,m).
2. The central Delannoy numbers have generating function (1 − 6x + x²)^(−1/2), and differentiating it gives the two-term recurrence used in the code.
3. The modulus 1000003 is prime and every m ≤ 999999 is smaller. So m is invertible modulo 1000003, and the division in the recurrence is a multiply by inv(m).
4. The inverse table uses inv(m) = −(p div m)·inv(p mod m) mod p, and p mod m < m, so one forward pass fills it.
5. Precomputing every a(m) once answers all T queries with no repeated work.

| Term | Meaning |
|---|---|
| a(m) | routes on an (m+1)×(m+1) board |
| m = n − 1 | steps available in each direction |
| p | 1000003, the prime modulus |
| inv(m) | modular inverse of m modulo p |
| 3(2m−1)a(m−1) | weighted term from the previous count |
| (m−1)a(m−2) | weighted term from the count two back |

The table names each quantity in the recurrence.

A script-traced example:

```
m  a(m)   recurrence m*a(m) = 3(2m-1)a(m-1) - (m-1)a(m-2)
0       1   base case
1       3   base case
2      13   26 = (9*3 - 1*1) = 26   exact: True
3      63   189 = (15*13 - 2*3) = 189   exact: True
4     321   1284 = (21*63 - 3*13) = 1284   exact: True
5    1683   8415 = (27*321 - 4*63) = 8415   exact: True
```

The trace reproduces the sample: board n = 2 gives m = 1 and 3 routes, board n = 3 gives m = 2 and 13 routes.

## Code

**Read the whole input once.** All of stdin lands in one string, so no line costs a syscall.
- The loop appends a space after every line, keeping tokens separated.
- `scanPos` walks that one buffer; nothing is re-read.

```nim
var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add ' '

var scanPos = 0
```

**Scan integers by hand.** Digits are consumed straight from the buffer with no token objects.
- `firstDigitValue` is 48, the code of the character '0'.
- Non-digits are skipped, so spaces, tabs and CRLF all parse the same way.

```nim
proc nextInt(): int =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  value
```

**Fill the recurrence table.** One pass computes every inverse and every route count up to the largest query.
- `oddTerm` and `evenTerm` stay below p², which fits in a 64-bit int.
- The `current < 0` branch turns a negative difference back into the range 0..p−1 before the multiply.
- The index `modulus mod step` is already filled because a remainder is smaller than its divisor.

```nim
for step in 2..maxStep:
  modularInverse[step] = (modulus - (modulus div step) * modularInverse[modulus mod step] mod modulus) mod modulus
  let oddTerm = (3 * (2 * step - 1)) mod modulus
  var current = (oddTerm * pathCount[step - 1]) mod modulus
  let evenTerm = ((step - 1) * pathCount[step - 2]) mod modulus
  current = current - evenTerm
  if current < 0:
    current = current + modulus
  pathCount[step] = (current * modularInverse[step]) mod modulus
```

**Write in blocks.** Answers gather in a buffer that flushes at 256 KiB.
- The buffer caps memory even when the output grows without bound.
- The final write drains the remainder after the loop.

```nim
for index in 0..<caseCount:
  outputBuffer.add $pathCount[boardSizes[index] - 1]
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
outputBuffer.setLen 0
```

## Complexity

The cost splits into one linear precomputation and constant work per query.

| Phase | Time | Space |
|---|---|---|
| Input read | one pass over input bytes | input bytes |
| Precompute | O(max n) modular steps | O(max n) for two tables |
| Per query | O(1) lookup | none |
| Output | one write per 256 KiB block | 256 KiB block |

The precomputation dominates and the queries are free after it.

| Measure | Big O |
|---|---|
| Time | O(max n + T) |
| Space | O(max n) |

The naive binomial sum per query is O(T·n), up to 10^10 operations, while this program does one linear pass and then constant work per case.
