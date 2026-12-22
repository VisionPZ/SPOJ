# TERMITES — Termites strike back (SPOJ)

<https://www.spoj.com/problems/TERMITES/>

## Problem

A colony defends itself with rings of ants. Each termite needs twelve ants, so n attacking termites need 12n ants. The ants stand in concentric rings. The innermost ring holds a multiple of four ants, and every ring holds exactly eight ants more than the ring inside it. Use all 12n ants and make the number of rings as large as possible. Print the size of the outermost ring.

Input is a stream of integers, one per line, each one n, ended by a line holding 0. For each n print one number: the outermost ring size.

| Item | Bound |
|---|---|
| Termites n | 1 <= n < 2^32 |
| Cases | many, until n = 0 |
| Answer | below 12 * 2^32, fits in a 64-bit integer |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample, written one number per line because the page renders it collapsed:

```
1
2
33
0
```

```
12
16
76
```

## Idea

Count the rings from the inside out in units of four ants. Suppose there are k rings and the innermost ring holds 4b ants. Each next ring adds eight ants, so the total is 4k(b + k - 1). This total must equal 12n, so k(b + k - 1) = 3n.

The aha moment: k is a divisor of 3n. A ring needs at least four ants, so b >= 1, which forces k² <= 3n. The largest ring count is therefore the largest divisor of 3n that does not exceed the square root of 3n. With k known, the outermost ring is 4(3n/k + k - 1).

The program sieves primes up to 200,000 once, factors 3n per case, and builds every divisor from those factors. Checking each candidate ring count against 3n instead is the naive way, and it scans up to the square root per case.

The takeaway: the ring picture collapses into one divisor question.

## Why It Works

1. n termites at twelve ants each need 12n ants, and the plan uses all of them.
2. With k rings and innermost ring 4b, ring j holds 4b + 8(j - 1) ants.
3. Summing the rings gives 4k(b + k - 1), so k(b + k - 1) = 3n.
4. The product form shows k divides 3n, with b = 3n/k - (k - 1).
5. A ring holds at least four ants, so b >= 1, which means k² <= 3n.
6. Each divisor k with k² <= 3n yields a valid b, so the best k is the largest such divisor.
7. The outermost ring is 4b + 8(k - 1) = 4(3n/k + k - 1).

The main terms:

| Term | Meaning |
|---|---|
| `n` | number of termites |
| `ringProduct` | 3n, the value that must equal k(b + k - 1) |
| `ringCount` | k, the number of rings |
| `b` | innermost ring size divided by four |
| `4b` | innermost ring size |
| `4(ringProduct / k + k - 1)` | outermost ring size |

The table names each quantity the code uses.

A script trace on four values:

```
n = 1
  m = 3n = 3
  divisors of m at most sqrt(m): [1]
  k = 1, b = 3
  outermost = 4 * (3 + 1 - 1) = 12
n = 2
  m = 3n = 6
  divisors of m at most sqrt(m): [1, 2]
  k = 2, b = 2
  outermost = 4 * (3 + 2 - 1) = 16
n = 33
  m = 3n = 99
  divisors of m at most sqrt(m): [1, 3, 9]
  k = 9, b = 3
  outermost = 4 * (11 + 9 - 1) = 76
n = 1000000007
  m = 3n = 3000000021
  divisors of m at most sqrt(m): [1, 3]
  k = 3, b = 1000000005
  outermost = 4 * (1000000007 + 3 - 1) = 4000000036
```

The first three rows are the sample, and the last row is a prime n.

## Code

**Input scan.** The whole stream is read once, then a hand scanner pulls the integers.

```nim
proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    inc pos
  return value
```

The scanner stops at any non-digit, so newlines, spaces, tabs and CRLF all separate numbers. It walks the buffer once and allocates nothing.

**Prime sieve.** Primes up to 200,000 cover every square root, since sqrt(3 * 2^32) is about 113,500.

```nim
var composite = newSeq[bool](primeLimit + 1)
var primes: seq[int] = @[]
for candidate in 2..primeLimit:
  if not composite[candidate]:
    primes.add candidate
    var multiple = candidate * candidate
    while multiple <= primeLimit:
      composite[multiple] = true
      multiple += candidate
```

A `seq[bool]` is used because a fixed `array` of this size overflows a bitset in old Nim. The sieve runs once and costs a few milliseconds.

**Factor and choose.** Divisors are grown from each prime power, then the largest one at most the square root is kept.

```nim
proc soldiersOnOutermostRing(termites: int64): int64 =
  let ringProduct = termites * 3
  var remaining = ringProduct
  var divisors: seq[int64] = @[1'i64]
  var primeIndex = 0
  while primeIndex < primes.len and
      int64(primes[primeIndex]) * int64(primes[primeIndex]) <= remaining:
    let prime = int64(primes[primeIndex])
    if remaining mod prime == 0:
      var highestPower = 1'i64
      while remaining mod prime == 0:
        remaining = remaining div prime
        highestPower = highestPower * prime
      let baseCount = divisors.len
      var multiplier = prime
      while multiplier <= highestPower:
        for divisorIndex in 0..<baseCount:
          divisors.add divisors[divisorIndex] * multiplier
        multiplier = multiplier * prime
    inc primeIndex
  if remaining > 1:
    let baseCount = divisors.len
    for divisorIndex in 0..<baseCount:
      divisors.add divisors[divisorIndex] * remaining
  var ringCount = 1'i64
  for divisor in divisors:
    if divisor <= ringProduct div divisor and divisor > ringCount:
      ringCount = divisor
  return 4 * (ringProduct div ringCount + ringCount - 1)
```

The loop stops at the square root of what is left. Dividing by `divisor` instead of multiplying keeps the comparison inside 64 bits, since the square of a divisor can overflow.

**Output.** Answers go into one buffer that flushes in blocks.

```nim
proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

The buffer caps memory at 256 KiB, and one final write flushes the rest.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input read | O(input bytes) | O(input bytes) |
| Sieve once | O(P log log P), P = 200000 | O(P) |
| Factor one case | O(pi(sqrt n)) worst case | O(number of divisors) |
| Output | O(answer digits) | O(block buffer) |

The table shows the sieve is shared and each case pays only its own factoring.

| Measure | Big O |
|---|---|
| Time | O(input bytes + cases * 2^17) |
| Space | O(input bytes + 200000) |

Scanning every candidate ring count costs about 10^5 steps per case, while the sieve shares its primes.
