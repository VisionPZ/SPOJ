{.push checks: off.}
{.passC: "-O3".}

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

var primes = newSeq[int](0)
var compositeFlags = newSeq[bool](maxFactorBase + 1)
for candidate in 2 .. maxFactorBase:
  if not compositeFlags[candidate]:
    primes.add candidate
    var multiple = candidate * 2
    while multiple <= maxFactorBase:
      compositeFlags[multiple] = true
      multiple += candidate

proc factorModulus(modulus: int64, factors: var seq[int64], exponents: var seq[int]) =
  var remaining = modulus
  for primeValue in primes:
    if int64(primeValue) * int64(primeValue) > remaining:
      break
    if remaining mod int64(primeValue) == 0:
      var exponent = 0
      while remaining mod int64(primeValue) == 0:
        remaining = remaining div int64(primeValue)
        exponent += 1
      factors.add int64(primeValue)
      exponents.add exponent
  if remaining > 1:
    factors.add remaining
    exponents.add 1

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

template solveRingCore(ElementType: typedesc, reducedTerms: seq[int64], order: int,
                       prime: int64, exponent: int, primePower: int64,
                       multiplyTable: seq[int32], valuationTable: seq[int8]): int64 =
  let width = order + 1
  let modulusValue = ElementType(primePower)
  var equations = newSeq[ElementType](order * width)
  for rowIndex in 0 .. order - 1:
    let rowBase = rowIndex * width
    let equationIndex = order + rowIndex
    for columnIndex in 0 .. order - 1:
      equations[rowBase + columnIndex] = ElementType(reducedTerms[equationIndex - 1 - columnIndex])
    equations[rowBase + order] = ElementType(reducedTerms[equationIndex])
  var pivotColumns = newSeq[int](order)
  for columnIndex in 0 .. order - 1:
    pivotColumns[columnIndex] = -1
  var pivotRow = 0
  for columnIndex in 0 .. order - 1:
    var bestRow = -1
    var bestValuation = 1000000000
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
    else:
      for rowIndex in pivotRow .. order - 1:
        let valuation = primeValuation(int64(equations[rowIndex * width + columnIndex]), prime)
        if valuation < bestValuation:
          bestValuation = valuation
          bestRow = rowIndex
          if valuation == 0:
            break
    if bestRow < 0 or bestValuation >= exponent:
      continue
    if bestRow != pivotRow:
      for updateColumn in 0 .. order:
        let savedValue = equations[bestRow * width + updateColumn]
        equations[bestRow * width + updateColumn] = equations[pivotRow * width + updateColumn]
        equations[pivotRow * width + updateColumn] = savedValue
    let pivotBase = pivotRow * width
    let divisor = powerInt(prime, bestValuation)
    let reducedModulus = primePower div divisor
    let reducedPivot = (int64(equations[pivotBase + columnIndex]) div divisor) mod reducedModulus
    let pivotInverse = ElementType(inverseMod(reducedPivot, reducedModulus))
    for rowIndex in pivotRow + 1 .. order - 1:
      let rowBase = rowIndex * width
      let reducedEntry = (int64(equations[rowBase + columnIndex]) div divisor) mod reducedModulus
      let fullFactor = ElementType(reducedEntry * int64(pivotInverse) mod reducedModulus)
      equations[rowBase + columnIndex] = ElementType(0)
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
    pivotColumns[pivotRow] = columnIndex
    pivotRow += 1
  var coefficients = newSeq[int64](order)
  var rowIndex = pivotRow
  while rowIndex > 0:
    rowIndex -= 1
    let rowBase = rowIndex * width
    let columnIndex = pivotColumns[rowIndex]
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
  var resultValue: int64 = 0
  for offset in 1 .. order:
    resultValue = (resultValue + coefficients[offset - 1] * reducedTerms[2 * order - offset]) mod primePower
  resultValue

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
