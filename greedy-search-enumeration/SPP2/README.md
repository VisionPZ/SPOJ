# SPP2 — Recursive Sequence (Version X) (SPOJ)

<https://www.spoj.com/problems/SPP2/>

## Problem

Compute one far term of a linear recurrence that has a few positions where the recurrence coefficients change. Print the answer modulo 1000000007 with a case number.

Input contains cases until end of file. Each case gives n, m, and q, then m initial values, then the order t and its t coefficients, then q exception lines with index, order, and coefficients. Output is one line per case in the form `Case X: Y`.

| item | bound |
|---|---|
| target index n | m < n to 1000000000 |
| initials m | 1 to 100 |
| exceptions q | 0 to 100 |
| recurrence orders | up to 100 |
| judge limit | 5000 ms, 1536 MB |

The large target index requires repeated squaring of the recurrence.

Sample input:

```
7 5 0
1 1 2 3 5
2 1 1
10 5 1
1 1 2 3 5
2 1 1
10 2 1 2
```

Sample output:

```
Case 1: 13
Case 2: 76
```

## Idea

A recurrence acts like a machine that advances one step at a time, but squaring its transition jumps ahead in logarithmic time. Sort the exception positions and advance from one to the next with one polynomial power. At an exception, read the last few true terms from the state vector and apply the special coefficients. Takeaway: jump between exceptions, then apply each override locally.

## Why It Works

1. A linear recurrence of order t makes each term a sum of the previous t terms.
2. The characteristic polynomial satisfies x^t = c1 x^(t-1) + ... + ct.
3. Reducing x^d by that polynomial gives the coefficients that express a far term using a known block of t terms.
4. Padding the common recurrence with trailing zeros to width `K = max(1, t, max(ti))` keeps the last `K` terms available at every exception, even when an exception looks further back than `t` or `m`.
5. After an exception, the same polynomial jumps to the next exception or to the target.

| term | meaning |
|---|---|
| `mainCoefficients` | coefficients of the common recurrence |
| `baseValues` | the known block of consecutive terms |
| `baseEndIndex` | index of the last known term |
| `stateVectorAt` | terms ending at a chosen index |
| `advanceBase` | move the known block past an exception |

A script trace for the second sample case:

```
terms 1..5 : 1 1 2 3 5
a6 = 5 + 3 = 8
a7 = 8 + 5 = 13
a8 = 21, a9 = 34
exception at 10 : a10 = a9 + 2*a8 = 34 + 42 = 76
```

Coefficients are reduced modulo `modulusValue` when read, so all later products stay in int64.

## Code

**Input and scanner.** Cases are stored as raw integers and parsed on demand.

```nim
const flushBlockBytes = 1 shl 17
const modulusValue = 1000000007'i64
const maxOrder = 100
const maxDegree = 2 * maxOrder + 5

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

The scanner skips non-digit bytes between values.
A separate check detects end of input before each case.
The buffer collects output across all cases.

**Polynomial engine.** Reduction by the characteristic polynomial drives every jump.

```nim
type
  CoefficientArray = array[maxOrder + 1, int64]
  Polynomial = array[maxOrder, int64]

var mainCoefficients: CoefficientArray
var rawOrder = 0
var recurrenceOrder = 1
var baseValues: array[maxOrder, int64]
var baseEndIndex: int64 = 0

proc multiplyPolynomials(leftPoly: Polynomial, rightPoly: Polynomial, coeffs: CoefficientArray, orderValue: int): Polynomial =
  var convolution: array[maxDegree, int64]
  for degreeIndex in 0 .. 2 * orderValue - 2:
    convolution[degreeIndex] = 0
  for leftIndex in 0 .. orderValue - 1:
    let leftVal = leftPoly[leftIndex]
    if leftVal == 0:
      continue
    for rightIndex in 0 .. orderValue - 1:
      convolution[leftIndex + rightIndex] = (convolution[leftIndex + rightIndex] + leftVal * rightPoly[rightIndex]) mod modulusValue
  var degreeIndex = 2 * orderValue - 2
  while degreeIndex >= orderValue:
    let highValue = convolution[degreeIndex]
    if highValue != 0:
      var coefficientIndex = 1
      while coefficientIndex <= rawOrder:
        convolution[degreeIndex - coefficientIndex] = (convolution[degreeIndex - coefficientIndex] + highValue * coeffs[coefficientIndex]) mod modulusValue
        coefficientIndex += 1
    degreeIndex -= 1
  for polyIndex in 0 .. orderValue - 1:
    result[polyIndex] = convolution[polyIndex]

proc powerPolynomial(exponentValue: int64): Polynomial =
  var powerPoly: Polynomial
  for polyIndex in 0 .. recurrenceOrder - 1:
    powerPoly[polyIndex] = 0
  if recurrenceOrder == 1:
    powerPoly[0] = mainCoefficients[1]
  else:
    powerPoly[1] = 1
  var resultPoly: Polynomial
  for polyIndex in 0 .. recurrenceOrder - 1:
    resultPoly[polyIndex] = 0
  resultPoly[0] = 1
  var exponentLeft = exponentValue
  while exponentLeft > 0:
    if (exponentLeft and 1'i64) != 0:
      resultPoly = multiplyPolynomials(resultPoly, powerPoly, mainCoefficients, recurrenceOrder)
    exponentLeft = exponentLeft div 2
    if exponentLeft > 0:
      powerPoly = multiplyPolynomials(powerPoly, powerPoly, mainCoefficients, recurrenceOrder)
  return resultPoly
```

Reduction walks degrees from high to low using only the non-zero `rawOrder` coefficients.
Binary exponentiation squares the polynomial at each bit.
The order-one case treats x as the single coefficient.

**State movement.** A state vector gives the `recurrenceOrder` terms ending at any index.

```nim
proc multiplyByX(poly: Polynomial, coeffs: CoefficientArray, orderValue: int): Polynomial =
  for polyIndex in 0 .. orderValue - 1:
    result[polyIndex] = 0
  let highValue = poly[orderValue - 1]
  var polyIndex = orderValue - 1
  while polyIndex >= 1:
    result[polyIndex] = poly[polyIndex - 1]
    polyIndex -= 1
  if highValue != 0:
    var coefficientIndex = 1
    while coefficientIndex <= rawOrder:
      result[orderValue - coefficientIndex] = (result[orderValue - coefficientIndex] + highValue * coeffs[coefficientIndex]) mod modulusValue
      coefficientIndex += 1
  return result

proc stateVectorAt(targetIndex: int64): array[maxOrder, int64] =
  let offsetValue = targetIndex - baseEndIndex
  if offsetValue == 0:
    for stateIndex in 0 .. recurrenceOrder - 1:
      result[stateIndex] = baseValues[stateIndex]
    return result
  if offsetValue <= int64(recurrenceOrder):
    for stateIndex in 0 .. recurrenceOrder - 1:
      result[stateIndex] = baseValues[stateIndex]
    for step in 1 .. int(offsetValue):
      var nextVal: int64 = 0
      var coefficientIndex = 1
      while coefficientIndex <= rawOrder:
        nextVal = (nextVal + mainCoefficients[coefficientIndex] * result[recurrenceOrder - coefficientIndex]) mod modulusValue
        coefficientIndex += 1
      for stateIndex in 0 .. recurrenceOrder - 2:
        result[stateIndex] = result[stateIndex + 1]
      result[recurrenceOrder - 1] = nextVal
    return result
  var shiftedPoly = powerPolynomial(offsetValue)
  for stateIndex in 0 .. recurrenceOrder - 1:
    var totalValue: int64 = 0
    for polyIndex in 0 .. recurrenceOrder - 1:
      totalValue = (totalValue + shiftedPoly[polyIndex] * baseValues[polyIndex]) mod modulusValue
    result[stateIndex] = totalValue
    shiftedPoly = multiplyByX(shiftedPoly, mainCoefficients, recurrenceOrder)
  return result

proc valueAt(targetIndex: int64): int64 =
  let offsetValue = targetIndex - baseEndIndex
  if offsetValue == 0:
    return baseValues[recurrenceOrder - 1]
  if offsetValue <= int64(recurrenceOrder):
    let stateValues = stateVectorAt(targetIndex)
    return stateValues[recurrenceOrder - 1]
  let poly = powerPolynomial(offsetValue + int64(recurrenceOrder - 1))
  var totalValue: int64 = 0
  for polyIndex in 0 .. recurrenceOrder - 1:
    totalValue = (totalValue + poly[polyIndex] * baseValues[polyIndex]) mod modulusValue
  return totalValue

proc advanceBase(eventIndex: int64, specialOrder: int, specialCoeffs: CoefficientArray) =
  let previousState = stateVectorAt(eventIndex - 1)
  var specialValue: int64 = 0
  var coefficientIndex = 1
  while coefficientIndex <= specialOrder:
    specialValue = (specialValue + specialCoeffs[coefficientIndex] * previousState[recurrenceOrder - coefficientIndex]) mod modulusValue
    coefficientIndex += 1
  for baseIndex in 0 .. recurrenceOrder - 2:
    baseValues[baseIndex] = previousState[baseIndex + 1]
  baseValues[recurrenceOrder - 1] = specialValue
  baseEndIndex = eventIndex
```

Multiplication by x is a shift plus one reduction step.
Short gaps advance directly without polynomial powering.
Because `recurrenceOrder` is at least every exception order, `previousState` always holds all terms an exception needs.

**Driver.** The loop parses a case, sorts exceptions, fills the initial window, and writes one answer.

```nim
var specialIndexes = newSeq[int64](0)
var specialOrders = newSeq[int](0)
var specialCoefficients = newSeq[CoefficientArray](0)

var caseIndex = 0
while hasMoreData(inputData, scanPos):
  let targetIndex = int64(nextInt(inputData, scanPos))
  let initialCount = nextInt(inputData, scanPos)
  let specialCount = nextInt(inputData, scanPos)
  var initialValues = newSeq[int64](initialCount + 1)
  for initialIndex in 1 .. initialCount:
    initialValues[initialIndex] = int64(nextInt(inputData, scanPos)) mod modulusValue
  rawOrder = nextInt(inputData, scanPos)
  for coefficientIndex in 0 .. maxOrder:
    mainCoefficients[coefficientIndex] = 0
  for coefficientIndex in 1 .. rawOrder:
    mainCoefficients[coefficientIndex] = int64(nextInt(inputData, scanPos)) mod modulusValue
  specialIndexes.setLen(specialCount)
  specialOrders.setLen(specialCount)
  specialCoefficients.setLen(specialCount)
  var windowSize = rawOrder
  if windowSize < 1:
    windowSize = 1
  for specialIndex in 0 .. specialCount - 1:
    specialIndexes[specialIndex] = int64(nextInt(inputData, scanPos))
    specialOrders[specialIndex] = nextInt(inputData, scanPos)
    if specialIndexes[specialIndex] <= targetIndex and specialOrders[specialIndex] > windowSize:
      windowSize = specialOrders[specialIndex]
    for coefficientIndex in 0 .. maxOrder:
      specialCoefficients[specialIndex][coefficientIndex] = 0
    for coefficientIndex in 1 .. specialOrders[specialIndex]:
      specialCoefficients[specialIndex][coefficientIndex] = int64(nextInt(inputData, scanPos)) mod modulusValue
  var sortIndex = 1
  while sortIndex < specialCount:
    let keyIndex = specialIndexes[sortIndex]
    let keyOrder = specialOrders[sortIndex]
    let keyCoefficients = specialCoefficients[sortIndex]
    var scanBack = sortIndex - 1
    while scanBack >= 0 and specialIndexes[scanBack] > keyIndex:
      specialIndexes[scanBack + 1] = specialIndexes[scanBack]
      specialOrders[scanBack + 1] = specialOrders[scanBack]
      specialCoefficients[scanBack + 1] = specialCoefficients[scanBack]
      scanBack -= 1
    specialIndexes[scanBack + 1] = keyIndex
    specialOrders[scanBack + 1] = keyOrder
    specialCoefficients[scanBack + 1] = keyCoefficients
    sortIndex += 1
  caseIndex += 1
  var answerValue: int64 = 0
  if targetIndex <= int64(initialCount):
    answerValue = initialValues[int(targetIndex)]
  else:
    recurrenceOrder = windowSize
    var prefixLimit = initialCount
    if recurrenceOrder > prefixLimit:
      prefixLimit = recurrenceOrder
    if int64(prefixLimit) > targetIndex:
      prefixLimit = int(targetIndex)
    var prefixValues = newSeq[int64](prefixLimit + 1)
    for initialIndex in 1 .. initialCount:
      prefixValues[initialIndex] = initialValues[initialIndex]
    var eventIndex = 0
    while eventIndex < specialCount and specialIndexes[eventIndex] <= int64(initialCount):
      eventIndex += 1
    for pos in initialCount + 1 .. prefixLimit:
      var termValue: int64 = 0
      if eventIndex < specialCount and specialIndexes[eventIndex] == int64(pos):
        var coefficientIndex = 1
        while coefficientIndex <= specialOrders[eventIndex]:
          termValue = (termValue + specialCoefficients[eventIndex][coefficientIndex] * prefixValues[pos - coefficientIndex]) mod modulusValue
          coefficientIndex += 1
        eventIndex += 1
      else:
        var coefficientIndex = 1
        while coefficientIndex <= rawOrder:
          if pos - coefficientIndex >= 1:
            termValue = (termValue + mainCoefficients[coefficientIndex] * prefixValues[pos - coefficientIndex]) mod modulusValue
          coefficientIndex += 1
      prefixValues[pos] = termValue
    if int64(prefixLimit) == targetIndex:
      answerValue = prefixValues[prefixLimit]
    else:
      let firstBaseIndex = prefixLimit - recurrenceOrder + 1
      for baseIndex in 0 .. recurrenceOrder - 1:
        baseValues[baseIndex] = prefixValues[firstBaseIndex + baseIndex]
      baseEndIndex = int64(prefixLimit)
      while eventIndex < specialCount and specialIndexes[eventIndex] <= targetIndex:
        advanceBase(specialIndexes[eventIndex], specialOrders[eventIndex], specialCoefficients[eventIndex])
        eventIndex += 1
      answerValue = valueAt(targetIndex)
  appendOutput("Case " & $caseIndex & ": " & $answerValue)
  outputBuffer.add '\n'

stdout.write outputBuffer
outputBuffer.setLen 0
```

Targets within the initial block return the given value.
Insertion sort orders the exceptions by index.
Each case produces exactly one labeled line.

## Complexity

Polynomial powering dominates each jump between exceptions.

| phase | time | space |
|---|---|---|
| input read | one pass over case integers | one input string |
| polynomial power | O(t^2 log gap) per jump | two polynomials |
| exception apply | O(t^2) per exception | one state vector |
| output | one line per case | block buffer |

The gap shrinks as exceptions are processed in order.

| measure | Big O |
|---|---|
| time | O((q+1) t^2 log n) per case |
| space | O(t) |

Advancing one step at a time would take O(n t) work per case. Takeaway: polynomial jumps keep billion-index targets small.
