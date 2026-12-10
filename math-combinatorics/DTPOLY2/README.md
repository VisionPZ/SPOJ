# DTPOLY2 — Divide Polygon Hard (SPOJ)

<https://www.spoj.com/problems/DTPOLY2/>

## Problem

Count the ways to split a labeled convex N-gon into K pieces using non-crossing vertex-to-vertex diagonals, and report the count modulo M. Cutting order is ignored, and each vertex is distinct.

Input has no leading count. Each line holds N, K, and M, and reading stops at end of file. Print one answer per line. Every pair (N, K) in one input is different.

| item | bound |
|---|---|
| vertices N | at least 3 |
| sum of N over cases | at most 100000000 |
| pieces K | 1 to N-2 |
| modulus M | 1 < M < 2^60 |
| judge limit | 6000 ms, 1536 MB |

The modulus drives the design because it need not be prime.

Sample input:

```
4 2 100
6 3 100
10000000 2 1000000007
10000000 5000000 1000000014000000049
```

Sample output:

```
2
21
984650007
780127215155143528
```

The first two lines are small enough to check by hand.

## Idea

A closed form turns a dissection count into two binomial coefficients divided by K, like pricing a crate by weight instead of counting every item. Legendre's formula gives the prime exponent of each factorial, so no large integer is ever built. Subtracting the exponent of K makes the quotient exact, and modular powers rebuild the answer under any modulus.

Two shortcuts cut the work. A wheel sieve keeps only eight residues per block of thirty, so it never marks a multiple of 2, 3, or 5. A prime above the square root of N+K-2 needs one division and three corrections instead of six factorial sums.

Each prime up to N+K-2 is visited once per case, and most cost one division plus one multiply. Enumerating dissections would grow exponentially with N. The formula replaces that enumeration with one sieve and short exponent loops.

## Why It Works

1. The number of dissections into K pieces is binomial(N+K-2, K-1) times binomial(N-3, K-1), divided by K.
2. Legendre's formula gives the exponent of prime p in any factorial as a sum of floor divisions.
3. A binomial exponent is the exponent of the top factorial minus the two lower factorials.
4. Subtracting the exponent of K leaves a nonnegative exponent for every prime.
5. Multiplying prime powers modulo M gives the answer without dividing by a non-invertible value.
6. A block of thirty holds eight numbers coprime to 30, so the wheel stores 1/30 as many slots as the plain sieve.
7. Above max(K-1, N-K-2) and above the square root of L = N+K-2, each factorial term is one floor.
8. The large-prime exponent is then floor(L/p) minus the prime counts of K, N-1, and N-2.
9. One piece gives 1, and two pieces give N(N-3)/2.

| term | meaning |
|---|---|
| `polygonSize` | N vertices |
| `pieceCount` | K pieces |
| `primeFactorCount` | Legendre exponent of a factorial |
| `integerFactorCount` | exponent of a prime in a plain integer |
| `netExponent` | final exponent after cancellation |
| `fastStart` | first prime handled by the one-division shortcut |

The table lists the input values and the exponent helpers.

A script trace for the first two sample lines follows:

```
N=4 K=2: C(4,1)=4, C(1,1)=1, 4*1/2=2
N=6 K=3: C(7,2)=21, C(3,2)=3, 21*3/3=21
N=6 K=3, p=5: floor(7/5)=1, but 5 divides N-1=5, so the exponent is 0
Powers are reduced modulo 100, so both answers stay 2 and 21
```

The trace matches the sample output.

The modular multiply uses a 128-bit intermediate, which guards against overflow when M nears 2^60.

## Code

**Input and modular multiply.** Tokens are read once and products use a wide intermediate.

```nim
const flushBlockBytes = 1 shl 17
const wheelResidues = [1, 7, 11, 13, 17, 19, 23, 29]
const wheelGaps = [6, 4, 2, 4, 2, 4, 6, 2]

proc mulmod128(leftValue, rightValue, modulusValue: uint64): uint64 {.importc: "mulmod128_c", nodecl.}
{.emit: """
static inline unsigned long long mulmod128_c(unsigned long long leftValue, unsigned long long rightValue, unsigned long long modulusValue) {
  return (unsigned long long)(((__int128)leftValue * (__int128)rightValue) % (__int128)modulusValue);
}
""".}

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

There is no leading test count.
The wide product keeps residues below M.
Buffered writes avoid per-line flushing.

**Exponent and search helpers.** Legendre sums and modular powers stay in 64-bit integers.

```nim
proc powerMod(baseValue, exponentValue, modulusValue: uint64): uint64 =
  var powerResult = 1'u64
  var currentBase = baseValue mod modulusValue
  var currentExponent = exponentValue
  while currentExponent > 0'u64:
    if (currentExponent and 1'u64) == 1'u64:
      powerResult = mulmod128(powerResult, currentBase, modulusValue)
    currentExponent = currentExponent shr 1
    if currentExponent > 0'u64:
      currentBase = mulmod128(currentBase, currentBase, modulusValue)
  return powerResult

proc primeFactorCount(factorialArgument, primeValue: int): int =
  var totalCount = 0
  var primePower = primeValue
  while primePower <= factorialArgument:
    totalCount += factorialArgument div primePower
    if primePower > factorialArgument div primeValue:
      break
    primePower *= primeValue
  return totalCount

proc integerFactorCount(value, primeValue: int): int =
  var remaining = value
  var totalCount = 0
  while remaining mod primeValue == 0:
    remaining = remaining div primeValue
    totalCount += 1
  return totalCount

proc buildWheelRank(): array[30, int] =
  for index in 0 .. 29:
    result[index] = -1
  for index in 0 .. 7:
    result[wheelResidues[index]] = index

proc firstPrimeAbove(primeValues: seq[uint32], bound: int): int =
  var low = 0
  var high = primeValues.len
  while low < high:
    let middle = (low + high) shr 1
    if int64(primeValues[middle]) <= int64(bound):
      low = middle + 1
    else:
      high = middle
  return low

proc firstSquareAbove(primeValues: seq[uint32], argument: int): int =
  var low = 0
  var high = primeValues.len
  while low < high:
    let middle = (low + high) shr 1
    let primeValue = int64(primeValues[middle])
    if primeValue * primeValue <= int64(argument):
      low = middle + 1
    else:
      high = middle
  return low
```

Squaring drives the powers logarithmically.
The two searches split each case's primes by value and by square.
The wheel rank maps a residue mod 30 to its slot.

**Wheel sieve and case loop.** One sieve serves every test case, and large primes take the short path.

```nim
var polygonSizes = newSeq[int]()
var pieceCounts = newSeq[int]()
var moduli = newSeq[int]()
var largestArgument = 0
while scanPos < inputData.len:
  let polygonSize = nextInt(inputData, scanPos)
  let pieceCount = nextInt(inputData, scanPos)
  let modulusValue = nextInt(inputData, scanPos)
  if polygonSize == 0 and pieceCount == 0 and modulusValue == 0:
    break
  polygonSizes.add polygonSize
  pieceCounts.add pieceCount
  moduli.add modulusValue
  let upperArgument = polygonSize + pieceCount - 2
  if upperArgument > largestArgument:
    largestArgument = upperArgument

var primeValues = newSeq[uint32]()
var isComposite = newSeq[uint8](0)
if largestArgument >= 2:
  primeValues.add 2'u32
  if largestArgument >= 3:
    primeValues.add 3'u32
  if largestArgument >= 5:
    primeValues.add 5'u32
  let wheelSlots = (largestArgument div 30 + 1) * 8
  isComposite = newSeq[uint8]((wheelSlots shr 3) + 1)
  isComposite[0] = 1'u8
  let wheelRank = buildWheelRank()
  var candidateSlot = 1
  while candidateSlot < wheelSlots:
    let byteIndex = candidateSlot shr 3
    if ((isComposite[byteIndex] shr (candidateSlot and 7)) and 1'u8) == 0'u8:
      let candidate = (candidateSlot shr 3) * 30 + wheelResidues[candidateSlot and 7]
      if candidate > largestArgument:
        break
      primeValues.add uint32(candidate)
      if int64(candidate) * int64(candidate) <= int64(largestArgument):
        var steps: array[8, int]
        let candidateResidue = candidate mod 30
        for multiplierClass in 0 .. 7:
          let fromResidue = (candidateResidue * wheelResidues[multiplierClass]) mod 30
          let total = fromResidue + candidate * wheelGaps[multiplierClass]
          let toResidue = total mod 30
          steps[multiplierClass] = (total div 30) * 8 + wheelRank[toResidue] - wheelRank[fromResidue]
        var slot = ((candidate * candidate) div 30) * 8 + wheelRank[(candidate * candidate) mod 30]
        var multiplierClass = wheelRank[candidateResidue]
        while slot < wheelSlots:
          isComposite[slot shr 3] = isComposite[slot shr 3] or (1'u8 shl (slot and 7))
          slot += steps[multiplierClass]
          multiplierClass = (multiplierClass + 1) and 7
    candidateSlot += 1
isComposite.setLen 0

for caseIndex in 0 .. polygonSizes.len - 1:
  let polygonSize = polygonSizes[caseIndex]
  let pieceCount = pieceCounts[caseIndex]
  let modulusValue = uint64(moduli[caseIndex])
  var answer = 1'u64
  if pieceCount == 2:
    let numerator = (uint64(polygonSize) * uint64(polygonSize - 3)) shr 1
    answer = numerator mod modulusValue
  elif pieceCount >= 3:
    let argument = polygonSize + pieceCount - 2
    let leftArgument = pieceCount - 1
    let rightArgument = polygonSize - pieceCount - 2
    var smallBound = leftArgument
    if rightArgument > smallBound:
      smallBound = rightArgument
    let fullySmall = firstPrimeAbove(primeValues, smallBound)
    let squareSmall = firstSquareAbove(primeValues, argument)
    var fastStart = fullySmall
    if squareSmall > fastStart:
      fastStart = squareSmall
    var primeIndex = 0
    while primeIndex < fastStart:
      let primeValue = int(primeValues[primeIndex])
      if primeValue > argument:
        break
      let netExponent = primeFactorCount(argument, primeValue) -
                        2 * primeFactorCount(leftArgument, primeValue) -
                        primeFactorCount(rightArgument, primeValue) -
                        integerFactorCount(pieceCount, primeValue) -
                        integerFactorCount(polygonSize - 1, primeValue) -
                        integerFactorCount(polygonSize - 2, primeValue)
      if netExponent == 1:
        answer = mulmod128(answer, uint64(primeValue), modulusValue)
      elif netExponent > 1:
        answer = mulmod128(answer, powerMod(uint64(primeValue), uint64(netExponent), modulusValue), modulusValue)
      primeIndex += 1
    while primeIndex < primeValues.len:
      let primeValue = int(primeValues[primeIndex])
      if primeValue > argument:
        break
      var netExponent = argument div primeValue
      if pieceCount == primeValue:
        netExponent -= 1
      if (polygonSize - 1) mod primeValue == 0:
        netExponent -= 1
      if (polygonSize - 2) mod primeValue == 0:
        netExponent -= 1
      if netExponent == 1:
        answer = mulmod128(answer, uint64(primeValue), modulusValue)
      elif netExponent > 1:
        answer = mulmod128(answer, powerMod(uint64(primeValue), uint64(netExponent), modulusValue), modulusValue)
      primeIndex += 1
  appendOutput($answer)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The wheel never stores a multiple of 2, 3, or 5.
The sieve bound is the largest N+K-2.
The final flush emits all answers together.

## Complexity

The sieve runs once for the largest N+K-2 over all cases. Each case then visits every prime up to its own N+K-2, and the large-prime shortcut replaces six valuations with one division.

| phase | time | space |
|---|---|---|
| input read | one pass over triples | arrays of cases |
| sieve | one wheel pass to the largest bound | one bit per wheel slot |
| exponent loop | prime count per case | prime list |
| output | one buffered write | block buffer |

The phase table separates shared sieve work from per-case work.

| measure | Big O |
|---|---|
| time | O(L log log L + sum of pi(N+K-2)) |
| space | O(L/30 + pi(L)) |

L is the largest N+K-2 and pi is the prime count. Enumerating dissections gives exponential time. The closed form and Legendre exponents replace that growth with a sieve and short exponent loops.
