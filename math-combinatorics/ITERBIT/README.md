# ITERBIT — Iterated Bitcount Function (SPOJ)

<https://www.spoj.com/problems/ITERBIT/>

## Problem

For a number x, let f(x) be the count of 1-bits in its binary form, and repeat f until the value is 1. Count the numbers x from 1 to N whose chain needs exactly K applications.

Input starts with the number of test cases T. Each of the next T lines holds a decimal N and a small K. Output one line per test case with the count modulo 1000000007.

| Item | Bound |
|---|---|
| Test cases T | 1 to 1000 |
| N | 1 to 10^500, up to 501 decimal digits |
| K | 1 to 10 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The size of N drives the design: 500 digits is about 1661 bits, so no solution may touch each x once.

The sample case:

```
6
1 1
2 1
3 1
3 2
13 3
20 2
```

```
1
2
2
1
3
10
```

## Idea

The chain length depends only on the 1-bit count, so group numbers by that count instead of walking them. Picture a binary digit DP as counting houses on a long street by address digits: at each bit you count whole blocks below your address, then step into the block that contains it, using rows `H(m, s)` precomputed per K for m free bits and s bits already set. One pass over the bits of N per test case beats trying every x up to 10^500, and the takeaway is that a huge range collapses into a small table indexed by bit count and prefix.

## Why It Works

1. f(x) is the 1-bit count, and every x of at least 1 reaches 1, because the count strictly drops while it is above 1.
2. The chain length from x equals `reach` of the 1-bit count of x, with `reach(1) = 1` and `reach(p) = 1 + reach` of the 1-bit count of p.
3. For x at most N, write N in binary. Numbers below N split by the first bit where they differ: at a set bit i with s 1-bits above, choosing 0 there leaves i free bits.
4. With `w(p) = 1` when `reach(p)` equals K and 0 otherwise, those numbers contribute the sum over t of `C(i, t) * w(s + t)`, which is exactly `H(i, s)`.
5. Pascal's rule gives `H(m, s) = H(m-1, s) + H(m-1, s+1)`, so each row is built from the previous row in one linear pass.
6. Summing over all set bits and adding `w` of the 1-bit count of N counts each x from 0 to N once, and `w(0) = 0` drops 0.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `p` | a possible 1-bit count |
| `w(p)` | 1 when `reach(p)` equals K, else 0 |
| `H(m, s)` | sum over t of `C(m, t) * w(s + t)`, the weight of m free bits after s set bits |
| `C(m, t)` | binomial coefficient: ways to place t 1-bits in m positions |
| `s` | 1-bits above the current bit of N |
| `i` | position of a set bit of N |

The table names every quantity in the walk.

A script-traced example for N = 13 and K = 3:

```
N=13 K=3 binary=1101
  bit 3 is 1: add H(3,0) = 1
  bit 2 is 1: add H(2,1) = 1
  bit 1 is 0: skip
  bit 0 is 1: add H(0,2) = 0
  include N itself: w(3) = 1
  total = 3
```

The total 3 matches the sample line for `13 3`.

## Code

**Bulk read.** All of stdin lands in one buffer.

```nim
while readLine(stdin, lineBuffer):
  inputData.add lineBuffer
  inputData.add ' '
```

The loop appends one space per line, so the scanner sees a uniform separator. The cost is one pass over the input.

**Decimal to binary limbs.** Each decimal digit is folded into a base 2^32 integer.

```nim
proc toLimbs(numberText: string): seq[uint32] =
  result = @[0'u32]
  for character in numberText:
    var carry = uint64(int(character) - 48)
    for limbIndex in 0..<result.len:
      let current = uint64(result[limbIndex]) * 10 + carry
      result[limbIndex] = uint32(current and 0xffffffff'u64)
      carry = current shr 32
    while carry > 0'u64:
      result.add uint32(carry and 0xffffffff'u64)
      carry = carry shr 32
```

The work per digit is the number of 32-bit limbs, so a 500-digit N stays cheap.

**Chain length table.** `reach` records how many steps a 1-bit count needs.

```nim
var reach = newSeq[int](maxBits + 2)
for value in 1..(maxBits + 1):
  if value == 1:
    reach[value] = 1
  else:
    reach[value] = 1 + reach[popSmall[value]]
```

The 1-bit count of a value is smaller than the value, so the loop fills the table in increasing order.

**Pascal rows.** Row m is the weight of m free bits at every prefix count.

```nim
  for step in 1..maxBits:
    var nextRow = newSeq[int](rowSize)
    for value in 0..maxBits:
      nextRow[value] = (currentRow[value] + currentRow[value + 1]) mod modulus
    rows[step] = nextRow
    currentRow = nextRow
```

Each row costs one linear pass, and rows are held for one K at a time.

**Answer walk.** Set bits of N add one row entry and advance the prefix count.

```nim
    var onesAbove = 0
    var total = 0
    if caseBits[index] > 0:
      for position in countdown(caseBits[index] - 1, 0):
        if bitAt(caseLimbs[index], position) == 1:
          total += rows[position][onesAbove]
          inc onesAbove
    total += rows[0][onesAbove]
    answers[index] = total mod modulus
```

The loop visits each bit once. A set bit adds one lookup, and the final line adds N itself.

**Output.** One buffer and one write for all answers.

```nim
var outputBuffer = ""
for index in 0..<caseCount:
  outputBuffer.add $answers[index]
  outputBuffer.add '\n'
stdout.write outputBuffer
```

## Complexity

Every phase is linear in bits except the per-K table, which is quadratic.

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Decimal to binary | O(digits × limbs) per case | O(limbs) per case |
| Pascal rows | O(bits²) per distinct K | O(bits²) |
| Answer walk | O(bits) per case | O(1) |
| Output | O(T) | O(T) |

At 1661 bits the quadratic table is about 2.8 million cells for one K.

| Measure | Big O |
|---|---|
| Time | O(T × bits + distinctK × bits²) |
| Space | O(bits² + total input digits) |

Trying every x up to 10^500 cannot finish, so a table quadratic in the bit length is the small price for an exact count.
