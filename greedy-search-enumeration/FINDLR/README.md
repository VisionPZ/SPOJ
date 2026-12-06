# FINDLR — Find Linear Recurrence (SPOJ)

<https://www.spoj.com/problems/FINDLR/>

## Problem

Given the first 2K terms of a sequence that follows an order-K integer recurrence, report term 2K modulo M. The modulus may be composite.

Input starts with T, the number of cases. Each case has a line `K M`, followed by a line of 2K integers a0 through a(2K-1), all reduced modulo M.

Output holds one line per case: a(2K) modulo M.

| item | bound |
|---|---|
| test cases T | 1 to 4000 |
| order K | 1 to 50 |
| modulus M | 1 to 2147483647 |
| known terms | 2K integers from 0 to M-1 |
| judge limit | 5000 ms (page range 5 s to 15 s), 1536 MB |

Every input value fits in a signed 32-bit integer, but intermediate products need 64 bits.

Sample input:

```
6
1 16
4 8
1 10
4 8
2 64
13 21 34 55
2 27
13 21 7 1
3 1000000007
32 16 8 4 2 1
2 64
13 21 34 56
```

The sample has six cases with prime and composite moduli.

Sample output:

```
0
6
25
8
500000004
40
```

Each output line is the next sequence term for the matching case.

## Idea

A linear recurrence is a rule that says how to build the next term from the last K terms. The program finds that rule modulo each prime power of M, then recombines the answers.

Think of splitting a bill into several currencies. A prime currency has small change for every amount. A prime-power currency sometimes has no small change, so the program uses a different payment routine there.

Modulo a prime, every nonzero value has an inverse. Berlekamp-Massey reads the 2K terms and finds the shortest fitting rule in O(K^2) steps.

Modulo a prime power, division can fail. Gaussian elimination picks a pivot by how many copies of the prime it holds. Dividing that prime power out of the row leaves a pivot with an inverse.

The Chinese remainder theorem glues the per-prime-power answers into one residue modulo M.

A prime modulus costs O(K^2), and only prime-power moduli pay O(K^3).

Find the rule where division is safe, then recombine.

## Why It Works

1. The sequence satisfies an order-K recurrence, so the first 2K terms determine a(2K) uniquely.
2. Modulo a prime p, the terms form a field, and Berlekamp-Massey finds the shortest recurrence of order at most K.
3. Applying that recurrence once gives a(2K) modulo p.
4. Modulo p^e, the K equations have K unknown coefficients.
5. A pivot with valuation d is divisible by p^d; dividing the row by p^d leaves a pivot coprime to p.
6. Choosing the smallest valuation keeps every elimination step valid.
7. A zero column is free; the solver sets that coefficient to zero.
8. Any coefficient vector that fits the 2K terms predicts the same next term.
9. The difference between two fitting vectors satisfies the true recurrence and starts with K zeros, so it stays zero.
10. The Chinese remainder theorem combines the residues because the prime powers are coprime.

| term | meaning |
|---|---|
| `primeValuation` | count of prime factors dividing an entry |
| `connection` | current recurrence rule inside Berlekamp-Massey |
| `discrepancy` | mismatch between the rule and the next known term |
| `pivotColumns` | column holding the pivot of each elimination row |
| `coefficients` | recurrence coefficients found inside one prime-power ring |
| `combined` | result rebuilt by Chinese remaindering |

The prime-field solver returns one residue for each prime factor. The ring solver returns one residue for each prime power.

For prime M = 1000000007 and terms 0, 1, 1, 2, the equations give c1 = 1 and c1 + c2 = 2. So c2 = 1 and the next term is 3. Berlekamp-Massey finds the pair in one pass.

For case `2 64` with terms 13, 21, 34, 56, the two equations are:

| equation | left side | right side |
|---|---|---|
| n = 2 | 21 c1 + 13 c2 | 34 |
| n = 3 | 34 c1 + 21 c2 | 56 |

The determinant is -1, so the coefficients are c1 = 14 and c2 = 44 modulo 64. The predicted term is 14 times 56 plus 44 times 34, which is 2280, and 2280 modulo 64 is 40.

The generator checked small composite cases by enumerating every coefficient tuple. It checked large generated cases by running the chosen recurrence forward.

A zero entry gets a large valuation so it never becomes a pivot. A right side that is not divisible by the pivot power signals inconsistent data, which the input excludes.

## Code

**Input and scanning.** The reader loads the whole input and the prime sieve is built once.

```nim
const flushBlockBytes = 1 shl 17
const maxFactorBase = 46341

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
```

The sieve bound covers the square root of the largest possible modulus.

The scanner skips whitespace between all tokens.

Values are non-negative, so the sign branch is omitted.

**Output and number theory helpers.** Buffered output, powers, and prime valuations support both solvers.

```nim
var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc powerInt(base: int64, exponent: int): int64 =
  result = 1
  for stepIndex in 1 .. exponent:
    result = result * base

proc primeValuation(value: int64, prime: int64): int =
  if value == 0:
    return 1000000000
  var current = value
  while current mod prime == 0:
    current = current div prime
    result += 1
```

The inverse uses the extended Euclidean algorithm on coprime values.

Zero entries report a valuation too large to win pivot selection.

**Inverse, tables, and factorization.** Trial division produces the coprime ring moduli.

```nim
proc extendedGcd(firstValue: int64, secondValue: int64, firstCoeff: var int64, secondCoeff: var int64): int64 =
  if secondValue == 0:
    firstCoeff = 1
    secondCoeff = 0
    return firstValue
  var previousCoeff: int64 = 0
  var otherCoeff: int64 = 0
  let divisor = extendedGcd(secondValue, firstValue mod secondValue, previousCoeff, otherCoeff)
  firstCoeff = otherCoeff
  secondCoeff = previousCoeff - (firstValue div secondValue) * otherCoeff
  return divisor

proc inverseMod(value: int64, modulus: int64): int64 =
  var firstCoeff: int64 = 0
  var secondCoeff: int64 = 0
  discard extendedGcd(value, modulus, firstCoeff, secondCoeff)
  result = firstCoeff mod modulus
  if result < 0:
    result += modulus
```

Trial division stops once the prime square exceeds the remaining value.

The remaining value is prime when the loop ends.

Small rings get lookup tables for multiplication and valuations.

```nim
proc buildValuationTable(prime: int64, primePower: int64): seq[int8] =
  result = newSeq[int8](int(primePower))
  for value in 1 .. int(primePower) - 1:
    var current = value
    var valuation = 0
    while current mod int(prime) == 0:
      current = current div int(prime)
      valuation += 1
    result[value] = int8(valuation)

proc buildMultiplyTable(primePower: int64): seq[int32] =
  let tableSize = int(primePower)
  result = newSeq[int32](tableSize * tableSize)
  for left in 0 .. tableSize - 1:
    for right in 0 .. tableSize - 1:
      result[left * tableSize + right] = int32(left * right mod tableSize)
```

The multiplication table replaces a division in the busy loop.

The valuation table turns pivot selection into one lookup.

**Prime-field solver.** Berlekamp-Massey finds the shortest recurrence modulo a prime.

```nim
proc berlekampMasseyResidue(reducedTerms: seq[int64], order: int, prime: int64, multiplyTable: seq[int32]): int64 =
  let termCount = 2 * order
  var connection = newSeq[int64](termCount + 1)
  var previous = newSeq[int64](termCount + 1)
  var saved = newSeq[int64](termCount + 1)
  connection[0] = 1
  previous[0] = 1
  var currentLength = 0
  var shift = 1
  var lastDiscrepancy: int64 = 1
  for position in 0 .. termCount - 1:
    var discrepancy = reducedTerms[position]
    if multiplyTable.len > 0:
      let primeInt = int(prime)
      for offset in 1 .. currentLength:
        discrepancy += int64(multiplyTable[int(connection[offset]) * primeInt + int(reducedTerms[position - offset])])
        if discrepancy >= prime:
          discrepancy -= prime
    else:
      for offset in 1 .. currentLength:
        discrepancy = (discrepancy + connection[offset] * reducedTerms[position - offset]) mod prime
    if discrepancy == 0:
      shift += 1
      continue
    let scale = discrepancy * inverseMod(lastDiscrepancy, prime) mod prime
    for index in 0 .. termCount:
      saved[index] = connection[index]
    if multiplyTable.len > 0:
      let primeInt = int(prime)
      let scaleBase = int(scale) * primeInt
      for index in 0 .. termCount - shift:
        var updated = connection[index + shift] - int64(multiplyTable[scaleBase + int(previous[index])])
        if updated < 0:
          updated += prime
        connection[index + shift] = updated
    else:
      for index in 0 .. termCount - shift:
        var updated = (connection[index + shift] - scale * previous[index]) mod prime
        if updated < 0:
          updated += prime
        connection[index + shift] = updated
    if 2 * currentLength <= position:
      currentLength = position + 1 - currentLength
      for index in 0 .. termCount:
        previous[index] = saved[index]
      lastDiscrepancy = discrepancy
      shift = 1
    else:
      shift += 1
  if currentLength > order:
    return -1
  var resultValue: int64 = 0
  for index in 0 .. currentLength - 1:
    let coefficient = (prime - connection[index + 1]) mod prime
    resultValue = (resultValue + coefficient * reducedTerms[2 * order - 1 - index]) mod prime
  resultValue
```

One discrepancy pass costs O(K), and the total is O(K^2).

A zero discrepancy leaves the current rule unchanged.

The final rule is applied once to the last K terms.

**Prime-power solver.** Pivots with the smallest prime valuation keep elimination valid.

```nim
    if exponent == 1:
      for rowIndex in pivotRow .. order - 1:
        if equations[rowIndex * width + columnIndex] != ElementType(0):
          bestRow = rowIndex
          bestValuation = 0
          break
    elif valuationTable.len > 0:
      for rowIndex in pivotRow .. order - 1:
        let entry = int(equations[rowIndex * width + columnIndex])
        let valuation = if entry == 0: 1000000000 else: int(valuationTable[entry])
        if valuation < bestValuation:
          bestValuation = valuation
          bestRow = rowIndex
          if valuation == 0:
            break
```

A prime factor takes the first nonzero pivot.

A prime power takes the entry with the fewest prime factors.

```nim
      if multiplyTable.len > 0:
        let tableBase = int(fullFactor) * int(primePower)
        for updateColumn in columnIndex + 1 .. order:
          var updated = int(equations[rowBase + updateColumn]) - int(multiplyTable[tableBase + int(equations[pivotBase + updateColumn])])
          if updated < 0:
            updated += int(primePower)
          equations[rowBase + updateColumn] = ElementType(updated)
      else:
        for updateColumn in columnIndex + 1 .. order:
          var updated = (equations[rowBase + updateColumn] - fullFactor * equations[pivotBase + updateColumn]) mod modulusValue
          if updated < ElementType(0):
            updated += modulusValue
          equations[rowBase + updateColumn] = updated
```

The pivot column becomes zero by construction.

The table path replaces each multiplication and modulo with one load.

```nim
    let valuation = primeValuation(int64(equations[rowBase + columnIndex]), prime)
    let divisor = powerInt(prime, valuation)
    let reducedModulus = primePower div divisor
    var rightSide = int64(equations[rowBase + order])
    for laterColumn in columnIndex + 1 .. order - 1:
      rightSide = (rightSide - int64(equations[rowBase + laterColumn]) * coefficients[laterColumn]) mod primePower
      if rightSide < 0:
        rightSide += primePower
    let reducedRightSide = (rightSide div divisor) mod reducedModulus
    let reducedPivot = (int64(equations[rowBase + columnIndex]) div divisor) mod reducedModulus
    coefficients[columnIndex] = reducedRightSide * inverseMod(reducedPivot, reducedModulus) mod reducedModulus
```

Back substitution treats non-pivot columns as zero.

After dividing the pivot power out, the reduced pivot is invertible.

**Dispatch and case driver.** Prime factors take the fast solver; prime powers take the ring solver.

```nim
proc solveForPrimePower(terms: seq[int64], order: int, prime: int64, exponent: int): int64 =
  let primePower = powerInt(prime, exponent)
  var reducedTerms = newSeq[int64](terms.len)
  for termIndex in 0 .. terms.len - 1:
    reducedTerms[termIndex] = terms[termIndex] mod primePower
  if exponent == 1:
    let multiplyTable = if primePower <= 64: buildMultiplyTable(primePower) else: newSeq[int32](0)
    let primeResidue = berlekampMasseyResidue(reducedTerms, order, prime, multiplyTable)
    if primeResidue >= 0:
      return primeResidue
  let valuations = if exponent > 1 and primePower <= 4096: buildValuationTable(prime, primePower) else: newSeq[int8](0)
  if primePower <= 64:
    let tables = buildMultiplyTable(primePower)
    solveRingCore(int32, reducedTerms, order, prime, exponent, primePower, tables, valuations)
  elif primePower <= 46340:
    solveRingCore(int32, reducedTerms, order, prime, exponent, primePower, newSeq[int32](0), valuations)
  else:
    solveRingCore(int64, reducedTerms, order, prime, exponent, primePower, newSeq[int32](0), valuations)
```

An exponent of one means a prime ring, where Berlekamp-Massey applies.

Larger elements use 64-bit arithmetic; smaller ones stay in 32 bits.

The Chinese remainder step uses an inverse because the ring moduli are coprime.

```nim
let testCount = nextInt(inputData, scanPos)
for caseIndex in 0 .. testCount - 1:
  let order = nextInt(inputData, scanPos)
  let modulus = int64(nextInt(inputData, scanPos))
  var terms = newSeq[int64](2 * order)
  for termIndex in 0 .. 2 * order - 1:
    terms[termIndex] = int64(nextInt(inputData, scanPos)) mod modulus
  var factors = newSeq[int64](0)
  var exponents = newSeq[int](0)
  factorModulus(modulus, factors, exponents)
  var combined: int64 = 0
  var currentModulus: int64 = 1
  for factorIndex in 0 .. factors.len - 1:
    let primePower = powerInt(factors[factorIndex], exponents[factorIndex])
    let residue = solveForPrimePower(terms, order, factors[factorIndex], exponents[factorIndex])
    let inverse = inverseMod(currentModulus mod primePower, primePower)
    var difference = (residue - combined) mod primePower
    if difference < 0:
      difference += primePower
    let adjustment = difference * inverse mod primePower
    combined = (combined + currentModulus * adjustment) mod (currentModulus * primePower)
    currentModulus = currentModulus * primePower
  appendOutput($combined)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

The final residue is printed through the shared output buffer.

A modulus of one has no factors, so its answer is zero.

## Complexity

Factorization runs once per case. The prime-field solver runs once per distinct prime factor. The ring solver runs once per distinct prime power.

| phase | time | space |
|---|---|---|
| sieve | one pass up to 46341 | flag array |
| factorization | trial division up to square root of M | factor lists |
| prime-field solving | O(K^2) per prime factor | O(K) |
| prime-power solving | O(K^3) per prime power | K by K matrix |
| recombination | one inverse per prime power | output buffer |

A squarefree modulus with nine small primes is the common worst case, and all nine rings take the O(K^2) path.

| measure | Big O |
|---|---|
| factorization | O(sqrt M) worst case |
| prime-field solving | O(K^2) per prime factor |
| prime-power solving | O(K^3) per prime power |
| space | O(K^2) |

At K equal to 50 the matrices stay small, so all cases finish quickly.

Solving the system directly modulo a composite M without splitting would need a harder normal form.

Splitting the modulus keeps the arithmetic ordinary and the implementation short.
