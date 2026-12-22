{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  maxLineBytes = 24
  smallPrimeLimit = 1000
  smallPrimeCutoff = 1009'u64 * 1009'u64
  rhoBatchSize = 128
  maxFactorSlots = 64
  maxUint64 = not 0'u64
  firstDigitCode = 48
  lastDigitCode = 57
  newlineChar = '\n'
  millerBases: array[7, uint64] = [
    2'u64, 3'u64, 5'u64, 7'u64, 11'u64, 13'u64, 17'u64
  ]

var
  outputBuffer = newString(flushBlockBytes)
  outputLen = 0

proc flushOutput() =
  if outputLen > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputLen)
    outputLen = 0

proc appendLine(value: uint64) =
  if outputLen + maxLineBytes > flushBlockBytes:
    flushOutput()
  var digits: array[maxLineBytes, char]
  var digitCount = 0
  var current = value
  if current == 0'u64:
    digits[0] = '0'
    digitCount = 1
  else:
    while current > 0'u64:
      let nextVal = current div 10'u64
      digits[digitCount] = char(firstDigitCode + int(current - nextVal * 10'u64))
      inc digitCount
      current = nextVal
  for index in countdown(digitCount - 1, 0):
    outputBuffer[outputLen] = digits[index]
    inc outputLen
  outputBuffer[outputLen] = newlineChar
  inc outputLen

proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextUint64(inputData: string, scanPos: var int): uint64 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value = 0'u64
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10'u64 + uint64(code - firstDigitCode)
    inc scanPos
  result = value

proc buildSmallPrimes(): seq[uint64] =
  var isComposite = newSeq[bool](smallPrimeLimit + 1)
  var primes = newSeq[uint64](0)
  var candidate = 2
  while candidate <= smallPrimeLimit:
    if not isComposite[candidate]:
      primes.add(uint64(candidate))
      var multiple = candidate * candidate
      while multiple <= smallPrimeLimit:
        isComposite[multiple] = true
        multiple = multiple + candidate
    inc candidate
  result = primes

proc addMod(leftVal, rightVal, modulus: uint64): uint64 {.inline.} =
  let total = leftVal + rightVal
  if total >= modulus: total - modulus else: total

proc absDiff(leftVal, rightVal: uint64): uint64 {.inline.} =
  if leftVal >= rightVal: leftVal - rightVal else: rightVal - leftVal

proc mulMod(leftVal, rightVal, modulus: uint64): uint64 {.inline.} =
  let a = leftVal mod modulus
  let b = rightVal mod modulus
  if a == 0'u64 or b == 0'u64:
    return 0'u64
  if a <= (maxUint64 div b):
    return (a * b) mod modulus
  let approxQuot = uint64(float64(a) * float64(b) / float64(modulus))
  var signedRem = cast[int64](a * b - approxQuot * modulus)
  let signedMod = cast[int64](modulus)
  while signedRem < 0'i64:
    signedRem = signedRem + signedMod
  while signedRem >= signedMod:
    signedRem = signedRem - signedMod
  result = cast[uint64](signedRem)

proc powMod(baseVal, exponentVal, modulus: uint64): uint64 =
  var acc = 1'u64
  var base = baseVal mod modulus
  var exp = exponentVal
  while exp > 0'u64:
    if (exp and 1'u64) != 0'u64:
      acc = mulMod(acc, base, modulus)
    base = mulMod(base, base, modulus)
    exp = exp shr 1
  result = acc

proc gcdUint64(leftVal, rightVal: uint64): uint64 {.inline.} =
  var a = leftVal
  var b = rightVal
  while b != 0'u64:
    let remainder = a mod b
    a = b
    b = remainder
  result = a

proc isPrime(value: uint64): bool =
  if value < 2'u64:
    return false
  for base in millerBases:
    if value == base:
      return true
    if value mod base == 0'u64:
      return false
  var oddPart = value - 1'u64
  var shiftCount = 0
  while (oddPart and 1'u64) == 0'u64:
    oddPart = oddPart shr 1
    inc shiftCount
  for base in millerBases:
    if base >= value:
      continue
    var witness = powMod(base, oddPart, value)
    if witness == 1'u64 or witness == value - 1'u64:
      continue
    var isComposite = true
    var step = 1
    while step < shiftCount:
      witness = mulMod(witness, witness, value)
      if witness == value - 1'u64:
        isComposite = false
        break
      inc step
    if isComposite:
      return false
  result = true

proc rhoStep(value, constant, modulus: uint64): uint64 {.inline.} =
  result = addMod(mulMod(value, value, modulus), constant, modulus)

proc findFactor(value: uint64): uint64 =
  if (value and 1'u64) == 0'u64:
    return 2'u64
  var constant = 1'u64
  var startVal = 2'u64
  while true:
    var hare = startVal
    var tortoise = startVal
    var savedHare = startVal
    var powerLen = 1
    var divisor = 1'u64
    var batchProd = 1'u64
    while divisor == 1'u64:
      tortoise = hare
      var advance = 0
      while advance < powerLen:
        hare = rhoStep(hare, constant, value)
        inc advance
      var walked = 0
      while walked < powerLen and divisor == 1'u64:
        savedHare = hare
        let remaining = powerLen - walked
        let chunk = if remaining < rhoBatchSize: remaining else: rhoBatchSize
        var inner = 0
        while inner < chunk:
          hare = rhoStep(hare, constant, value)
          batchProd = mulMod(batchProd, absDiff(tortoise, hare), value)
          inc inner
        divisor = gcdUint64(batchProd, value)
        walked = walked + chunk
      powerLen = powerLen shl 1
    if divisor == value:
      var probe = savedHare
      divisor = 1'u64
      while divisor == 1'u64:
        probe = rhoStep(probe, constant, value)
        divisor = gcdUint64(absDiff(tortoise, probe), value)
    if divisor != value and divisor != 1'u64:
      return divisor
    inc constant
    inc startVal
    if startVal >= value:
      startVal = 2'u64

proc countDivisors(target: uint64, smallPrimes: seq[uint64]): uint64 =
  var remaining = target
  var divisorCount = 1'u64
  for prime in smallPrimes:
    if prime * prime > remaining:
      break
    if remaining mod prime == 0'u64:
      var exponent = 0'u64
      while remaining mod prime == 0'u64:
        remaining = remaining div prime
        inc exponent
      divisorCount = divisorCount * (exponent + 1'u64)
  if remaining == 1'u64:
    return divisorCount
  if remaining < smallPrimeCutoff or isPrime(remaining):
    return divisorCount * 2'u64
  var stack: array[maxFactorSlots, uint64]
  var factors: array[maxFactorSlots, uint64]
  var stackTop = 1
  var factorCount = 0
  stack[0] = remaining
  while stackTop > 0:
    dec stackTop
    let current = stack[stackTop]
    if current == 1'u64:
      continue
    if current < smallPrimeCutoff or isPrime(current):
      factors[factorCount] = current
      inc factorCount
    else:
      let split = findFactor(current)
      stack[stackTop] = split
      inc stackTop
      stack[stackTop] = current div split
      inc stackTop
  for outer in 1 ..< factorCount:
    let key = factors[outer]
    var inner = outer - 1
    while inner >= 0 and factors[inner] > key:
      factors[inner + 1] = factors[inner]
      dec inner
    factors[inner + 1] = key
  var index = 0
  while index < factorCount:
    let currentPrime = factors[index]
    var runLen = 1'u64
    inc index
    while index < factorCount and factors[index] == currentPrime:
      inc runLen
      inc index
    divisorCount = divisorCount * (runLen + 1'u64)
  result = divisorCount

proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextUint64(inputData, scanPos))
  let smallPrimes = buildSmallPrimes()
  var caseIndex = 0
  while caseIndex < caseCount:
    let habluCount = nextUint64(inputData, scanPos)
    let forbiddenCount = int(nextUint64(inputData, scanPos))
    var hasOne = false
    var reduced = habluCount
    var memberIndex = 0
    while memberIndex < forbiddenCount:
      let member = nextUint64(inputData, scanPos)
      if not hasOne:
        if member == 1'u64:
          hasOne = true
        elif member > 1'u64 and reduced > 1'u64 and member <= reduced:
          if member > (reduced shr 1):
            if member == reduced:
              reduced = 1'u64
          else:
            while reduced mod member == 0'u64:
              reduced = reduced div member
      inc memberIndex
    if hasOne or habluCount <= 1'u64:
      appendLine(0'u64)
    else:
      let totalDivisors = countDivisors(reduced, smallPrimes)
      let answer = if reduced == habluCount: totalDivisors - 1'u64 else: totalDivisors
      appendLine(answer)
    inc caseIndex
  flushOutput()

solve()
