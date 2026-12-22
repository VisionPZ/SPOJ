{.push checks: off.}
{.passC: "-O3".}

const smallPrimes = [
  2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64, 19'u64, 23'u64,
  29'u64, 31'u64, 37'u64, 41'u64, 43'u64, 47'u64, 53'u64, 59'u64, 61'u64,
  67'u64, 71'u64, 73'u64, 79'u64, 83'u64, 89'u64, 97'u64
]

const millerBases = [2'u64, 7'u64, 61'u64]
const outputCapacity = 1 shl 18

var inputBuffer = newSeq[char](1 shl 18)
var inputLength = 0
var inputCursor = 0
var outputBuffer: array[outputCapacity, char]
var outputLength = 0

proc loadInput() =
  while true:
    if inputLength + 65536 > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len shl 1)
    let bytesRead = stdin.readBuffer(addr inputBuffer[inputLength], 65536)
    if bytesRead <= 0:
      break
    inputLength = inputLength + bytesRead

proc nextUint64(): uint64 =
  while inputCursor < inputLength and inputBuffer[inputCursor] <= ' ':
    inc inputCursor
  var value = 0'u64
  while inputCursor < inputLength and inputBuffer[inputCursor] >= '0' and inputBuffer[inputCursor] <= '9':
    value = value * 10'u64 + uint64(ord(inputBuffer[inputCursor]) - ord('0'))
    inc inputCursor
  return value

proc flushOutput() =
  var writtenTotal = 0
  while writtenTotal < outputLength:
    let writtenNow = stdout.writeBuffer(addr outputBuffer[writtenTotal], outputLength - writtenTotal)
    if writtenNow <= 0:
      break
    writtenTotal = writtenTotal + writtenNow
  outputLength = 0

proc writeUint64Line(value: uint64) =
  if outputLength + 32 > outputCapacity:
    flushOutput()
  var digits: array[24, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0'u64:
    digits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0'u64:
      digits[digitCount] = char(ord('0') + int(remaining mod 10'u64))
      inc digitCount
      remaining = remaining div 10'u64
  while digitCount > 0:
    dec digitCount
    outputBuffer[outputLength] = digits[digitCount]
    inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength

proc writeImpossibleLine() =
  if outputLength + 4 > outputCapacity:
    flushOutput()
  outputBuffer[outputLength] = '-'
  inc outputLength
  outputBuffer[outputLength] = '1'
  inc outputLength
  outputBuffer[outputLength] = '\n'
  inc outputLength

proc computeGcd(firstValue, secondValue: uint64): uint64 =
  var a = firstValue
  var b = secondValue
  while b != 0'u64:
    let remainder = a mod b
    a = b
    b = remainder
  return a

proc modPow(baseValue, exponentValue, modulus: uint64): uint64 =
  var resultValue = 1'u64
  var base = baseValue mod modulus
  var exponent = exponentValue
  while exponent > 0'u64:
    if (exponent and 1'u64) != 0'u64:
      resultValue = (resultValue * base) mod modulus
    base = (base * base) mod modulus
    exponent = exponent shr 1
  return resultValue

proc isPrime(candidate: uint64): bool =
  var oddPart = candidate - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for base in millerBases:
    var current = modPow(base, oddPart, candidate)
    if current == 1'u64 or current == candidate - 1'u64:
      continue
    var foundWitness = true
    var step = 1
    while step < shiftCount:
      current = (current * current) mod candidate
      if current == candidate - 1'u64:
        foundWitness = false
        break
      inc step
    if foundWitness:
      return false
  return true

proc pollardBrent(composite: uint64): uint64 =
  if (composite and 1'u64) == 0'u64:
    return 2'u64
  var addend = 1'u64
  while true:
    var y = 2'u64
    var span = 1
    var product = 1'u64
    var divisor = 1'u64
    var savedY = 0'u64
    var anchorX = 0'u64
    while divisor == 1'u64:
      anchorX = y
      var step = 0
      while step < span:
        y = (y * y + addend) mod composite
        inc step
      var progressed = 0
      while progressed < span and divisor == 1'u64:
        savedY = y
        var chunk = span - progressed
        if chunk > 32:
          chunk = 32
        var inner = 0
        while inner < chunk:
          y = (y * y + addend) mod composite
          let gap = if anchorX > y: anchorX - y else: y - anchorX
          product = (product * gap) mod composite
          inc inner
        divisor = computeGcd(product, composite)
        progressed = progressed + chunk
      span = span shl 1
    if divisor == composite:
      divisor = 1'u64
      while divisor == 1'u64:
        savedY = (savedY * savedY + addend) mod composite
        let gap = if anchorX > savedY: anchorX - savedY else: savedY - anchorX
        divisor = computeGcd(gap, composite)
    if divisor != composite:
      return divisor
    inc addend

proc appendFactor[N: static[int]](target: var array[N, uint64], count: var int, value: uint64) =
  target[count] = value
  inc count

proc factorize[N: static[int]](value: uint64, target: var array[N, uint64], count: var int) =
  var remaining = value
  for prime in smallPrimes:
    if prime * prime > remaining:
      break
    while remaining mod prime == 0'u64:
      appendFactor(target, count, prime)
      remaining = remaining div prime
  if remaining == 1'u64:
    return
  var stack: array[32, uint64]
  var stackTop = 1
  stack[0] = remaining
  while stackTop > 0:
    dec stackTop
    let current = stack[stackTop]
    if current < 10201'u64 or isPrime(current):
      appendFactor(target, count, current)
    else:
      let divisor = pollardBrent(current)
      stack[stackTop] = divisor
      inc stackTop
      stack[stackTop] = current div divisor
      inc stackTop

proc insertionSort[N: static[int]](values: var array[N, uint64], count: int) =
  var i = 1
  while i < count:
    let key = values[i]
    var j = i - 1
    while j >= 0 and values[j] > key:
      values[j + 1] = values[j]
      dec j
    values[j + 1] = key
    inc i

proc multiplicativeOrder(deckSize, pileCount: uint64): uint64 =
  let modulus = deckSize + 1'u64
  if pileCount == deckSize:
    return 2'u64
  let base = pileCount mod modulus
  if computeGcd(base, modulus) != 1'u64:
    return 0'u64
  var modFactors: array[32, uint64]
  var modFactorCount = 0
  factorize(modulus, modFactors, modFactorCount)
  insertionSort(modFactors, modFactorCount)
  var totient = modulus
  var orderFactors: array[48, uint64]
  var orderFactorCount = 0
  var index = 0
  while index < modFactorCount:
    let prime = modFactors[index]
    var exponent = 0
    while index < modFactorCount and modFactors[index] == prime:
      inc exponent
      inc index
    totient = (totient div prime) * (prime - 1'u64)
    if exponent >= 2:
      appendFactor(orderFactors, orderFactorCount, prime)
    if prime > 2'u64:
      factorize(prime - 1'u64, orderFactors, orderFactorCount)
  insertionSort(orderFactors, orderFactorCount)
  var order = totient
  var previousPrime = 0'u64
  index = 0
  while index < orderFactorCount:
    let prime = orderFactors[index]
    inc index
    if prime == previousPrime:
      continue
    previousPrime = prime
    while order mod prime == 0'u64 and modPow(base, order div prime, modulus) == 1'u64:
      order = order div prime
  return order

proc main() =
  loadInput()
  let testCases = nextUint64()
  var caseIndex = 0'u64
  while caseIndex < testCases:
    let deckSize = nextUint64()
    let pileCount = nextUint64()
    let answer = multiplicativeOrder(deckSize, pileCount)
    if answer == 0'u64:
      writeImpossibleLine()
    else:
      writeUint64Line(answer)
    inc caseIndex
  flushOutput()

main()
