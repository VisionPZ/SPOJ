# TRANSP — Transposing is Fun (SPOJ)

<https://www.spoj.com/problems/TRANSP/>

## Problem

Find the fewest cell swaps needed to transpose a 2ᵃ by 2ᵇ array stored row by
row in memory. Print the count modulo 1,000,003.

Input: c, then c lines of a and b. Output: one remainder per line.

| Item | Bound |
|---|---|
| Test cases c | 1 ≤ c ≤ 100 |
| Exponent sum a + b | 0 ≤ a + b ≤ 500,000 |
| Modulus | 1,000,003, a prime |
| Judge limit | 27.97 s, 1536 MB |

A large exponent sum rules out any walk over the actual array.

The sample case:

```
3
1 1
2 2
5 7
```

```
1
6
3744
```

## Idea

Read each cell index as a word of a + b bits: the row bits come first, then the
column bits. Transposing swaps the two fields, which rotates the whole word.
This is like counting distinct necklaces before cutting them into pieces.

A permutation needs one swap per cycle element except the last, so the answer
is the element count minus the cycle count. Burnside's lemma counts cycles of a
rotation using Euler's totient and divisors of the rotation order. Tables of
totients, powers of two and modular inverses are built once.

| Step | Cost |
|---|---|
| Sieve and power tables | O(n log log n) up to the largest exponent sum |
| Divisors of the rotation order | O(d(m)) per case |
| Simulating all cells | O(2ⁿ), impossible here |

Each case then costs a short divisor walk.

## Why It Works

1. A cell at row r and column s has index made of the a bits of r followed by
   the b bits of s. After transposition it sits at index given by those fields
   swapped, a rotation by a positions.
2. A cycle of length L needs L − 1 swaps, so the total is 2ⁿ minus the number
   of cycles.
3. Rotation by a generates the same orbits as rotation by g = gcd(a, n). The
   generated group has order m = n / g.
4. Burnside's lemma averages fixed points over the group. A rotation fixes 2ᴳ
   words when G is the number of orbits of its bit positions. Grouping equal
   values gives cycles = (1/m) × sum over t dividing m of phi(t) × 2ⁿ⁄ᵗ.
5. Since m is below the prime modulus, multiplying by its modular inverse
   performs the division safely.

| Term | Meaning |
|---|---|
| n | a + b, the number of index bits |
| g | gcd(a, n), the effective rotation step |
| m | n / g, the rotation group order |
| `phi` | Euler totient, count of coprime residues |
| `cycleCount` | number of rotation orbits |
| `answer` | 2ⁿ − cycleCount, modulo the prime |

The table carries the Burnside formula into the program.

Script-traced values from the oracle:

```
a=1 b=1  n=2  g=1 m=2  sum=1*4+1*2=6    cycles=3    answer=4-3=1
a=2 b=2  n=4  g=2 m=2  sum=1*16+1*4=20  cycles=10   answer=16-10=6
a=5 b=7  n=12 g=1 m=12 sum=4224         cycles=352  answer=4096-352=3744
```

All three agree with the statement sample.

## Code

**Reader and gcd.** Bulk input, hand scanner and Euclid's algorithm.

```nim
const modulusValue = 1000003
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value

proc greatestCommonDivisor(leftValue, rightValue: int): int =
  var firstValue = leftValue
  var secondValue = rightValue
  while secondValue != 0:
    let remainder = firstValue mod secondValue
    firstValue = secondValue
    secondValue = remainder
  return firstValue
```

All exponent sums are known before the tables are built. Euclid's loop finds g.

**Case storage.** Read pairs first to size the shared tables.

```nim
let caseCount = nextInt(inputData, scanPos)
var rowExponents = newSeq[int](caseCount)
var columnExponents = newSeq[int](caseCount)
var largestExponent = 0
for caseIndex in 0 .. caseCount - 1:
  rowExponents[caseIndex] = nextInt(inputData, scanPos)
  columnExponents[caseIndex] = nextInt(inputData, scanPos)
  let exponentSum = rowExponents[caseIndex] + columnExponents[caseIndex]
  if exponentSum > largestExponent:
    largestExponent = exponentSum
```

One maximum replaces a full sieve to the statement bound when inputs are small.

**Shared tables.** Totients, powers of two, inverses and smallest factors.

```nim
var totient = newSeq[int](largestExponent + 1)
var smallestFactor = newSeq[int](largestExponent + 1)
var powerOfTwo = newSeq[int](largestExponent + 1)
var inverseMod = newSeq[int](largestExponent + 1)
for index in 0 .. largestExponent:
  totient[index] = index
powerOfTwo[0] = 1
for exponent in 1 .. largestExponent:
  powerOfTwo[exponent] = powerOfTwo[exponent - 1] * 2 mod modulusValue
if largestExponent >= 1:
  inverseMod[1] = 1
for index in 2 .. largestExponent:
  inverseMod[index] = modulusValue -
    (modulusValue div index) * inverseMod[modulusValue mod index] mod modulusValue
for prime in 2 .. largestExponent:
  if smallestFactor[prime] == 0:
    smallestFactor[prime] = prime
    totient[prime] = prime - 1
    var multiple = 2 * prime
    while multiple <= largestExponent:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = prime
      totient[multiple] = totient[multiple] div prime * (prime - 1)
      multiple = multiple + prime
```

The inverse recurrence needs only the prime modulus. The sieve also records the
smallest factor used to split the group order.

**Divisor walk.** Build divisors of m and apply Burnside's sum.

```nim
var divisors = newSeq[int]()
var outputBuffer = ""
for caseIndex in 0 .. caseCount - 1:
  let exponentSum = rowExponents[caseIndex] + columnExponents[caseIndex]
  if exponentSum == 0:
    outputBuffer.add "0\n"
  else:
    let cycleLength = greatestCommonDivisor(rowExponents[caseIndex], exponentSum)
    let groupOrder = exponentSum div cycleLength
    divisors.setLen 0
    divisors.add 1
    var remainder = groupOrder
    while remainder > 1:
      let factor = smallestFactor[remainder]
      var power = 1
      while remainder mod factor == 0:
        remainder = remainder div factor
        power = power * factor
      let oldLength = divisors.len
      var multiplier = factor
      while multiplier <= power:
        for divisorIndex in 0 .. oldLength - 1:
          divisors.add divisors[divisorIndex] * multiplier
        multiplier = multiplier * factor
    var cycleSum = int64(0)
    for divisor in divisors:
      cycleSum = (cycleSum + int64(totient[divisor]) *
        int64(powerOfTwo[exponentSum div divisor])) mod int64(modulusValue)
    let cycleCount = int(int64(cycleSum) * int64(inverseMod[groupOrder]) mod
      int64(modulusValue))
    let answer = (powerOfTwo[exponentSum] - cycleCount + modulusValue) mod modulusValue
    outputBuffer.add $answer
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
```

The zero case is a one-cell array and needs no swaps. Otherwise the divisor list
is reused across cases, so no per-case large allocation occurs.

## Complexity

Precomputation is shared, and each case only walks the divisors of m.

| Phase | Time | Space |
|---|---|---|
| Read cases | one pass over input bytes | two arrays of c |
| Sieve and tables | O(n log log n) | four arrays of n |
| One case | O(d(m)) | divisor list |
| Output | one write per 256 KiB block | block buffer |

The 100 cases add only a few hundred divisor steps.

| Measure | Big O |
|---|---|
| Time | O(n log log n + c × d(m)) |
| Space | O(n + c) |

Simulating the array costs O(2ⁿ) swaps and cannot handle the large bound.
