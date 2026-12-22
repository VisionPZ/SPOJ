{.push checks: off.}
{.passC: "-O3".}
import algorithm

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const maxFactorPrime = 1009

proc readAllInput(): string =
  var inputBuffer = newStringOfCap(1 shl 14)
  var lineText = ""
  while readLine(stdin, lineText):
    inputBuffer.add(lineText)
    inputBuffer.add('\n')
  inputBuffer

proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let charCode = ord(inputData[scanPos])
    if charCode >= firstDigitValue and charCode <= lastDigitValue:
      break
    inc scanPos
  var value = 0'i64
  while scanPos < totalLen:
    let digitValue = ord(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    value = value * 10'i64 + int64(digitValue)
    inc scanPos
  value

proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc buildTrialPrimes(upperBound: int): seq[int64] =
  var isComposite = newSeq[bool](upperBound + 1)
  var primes = newSeqOfCap[int64](200)
  for candidate in 2 .. upperBound:
    if not isComposite[candidate]:
      primes.add(int64(candidate))
      if candidate <= upperBound div candidate:
        var multiple = candidate * candidate
        while multiple <= upperBound:
          isComposite[multiple] = true
          multiple += candidate
  primes

proc isPrimeValue(candidate: int64, trialPrimes: seq[int64]): bool =
  if candidate < 2'i64:
    return false
  for primeVal in trialPrimes:
    if primeVal * primeVal > candidate:
      return true
    if candidate mod primeVal == 0'i64:
      return candidate == primeVal
  true

proc collectDivisors(targetTotient: int64, trialPrimes: seq[int64], divisors: var seq[int64]) =
  divisors.setLen(0)
  divisors.add(1'i64)
  var remaining = targetTotient
  for primeVal in trialPrimes:
    if primeVal * primeVal > remaining:
      break
    if remaining mod primeVal == 0'i64:
      var powerCount = 0
      while remaining mod primeVal == 0'i64:
        remaining = remaining div primeVal
        inc powerCount
      let baseCount = divisors.len
      var factor = 1'i64
      for step in 1 .. powerCount:
        factor = factor * primeVal
        for baseIdx in 0 ..< baseCount:
          divisors.add(divisors[baseIdx] * factor)
  if remaining > 1'i64:
    let baseCount = divisors.len
    for baseIdx in 0 ..< baseCount:
      divisors.add(divisors[baseIdx] * remaining)
  sort(divisors, system.cmp[int64])

proc findDivisorIndex(divisors: seq[int64], targetValue: int64): int =
  var leftIndex = 0
  var rightIndex = divisors.len - 1
  while leftIndex <= rightIndex:
    let midIndex = (leftIndex + rightIndex) shr 1
    let midValue = divisors[midIndex]
    if midValue == targetValue:
      return midIndex
    if midValue < targetValue:
      leftIndex = midIndex + 1
    else:
      rightIndex = midIndex - 1
  -1

proc isTotientValue(targetTotient: int64, trialPrimes: seq[int64],
                    divisors: var seq[int64], validPrimes: var seq[int64],
                    reachable: var seq[bool], activeIndices: var seq[int]): bool =
  if targetTotient == 1'i64:
    return true
  if (targetTotient and 1'i64) == 1'i64:
    return false
  collectDivisors(targetTotient, trialPrimes, divisors)
  let divisorCount = divisors.len
  validPrimes.setLen(0)
  for divIdx in 0 ..< divisorCount:
    let candidatePrime = divisors[divIdx] + 1'i64
    if isPrimeValue(candidatePrime, trialPrimes):
      validPrimes.add(candidatePrime)
  reachable.setLen(divisorCount)
  for divIdx in 0 ..< divisorCount:
    reachable[divIdx] = false
  activeIndices.setLen(0)
  reachable[0] = true
  activeIndices.add(0)
  for primeVal in validPrimes:
    let prevCount = activeIndices.len
    let startFactor = if primeVal == 2'i64: 2'i64 else: primeVal - 1'i64
    for pos in 0 ..< prevCount:
      let baseValue = divisors[activeIndices[pos]]
      let limitValue = targetTotient div baseValue
      var factorValue = startFactor
      while factorValue <= limitValue:
        if limitValue mod factorValue == 0'i64:
          let nextValue = baseValue * factorValue
          if nextValue == targetTotient:
            return true
          let nextIndex = findDivisorIndex(divisors, nextValue)
          if not reachable[nextIndex]:
            reachable[nextIndex] = true
            activeIndices.add(nextIndex)
        if factorValue > limitValue div primeVal:
          break
        factorValue = factorValue * primeVal
  false

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  let trialPrimes = buildTrialPrimes(maxFactorPrime)
  var divisors = newSeqOfCap[int64](256)
  var validPrimes = newSeqOfCap[int64](256)
  var reachable = newSeqOfCap[bool](256)
  var activeIndices = newSeqOfCap[int](256)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    discard nextInt64(inputData, scanPos)
    discard nextInt64(inputData, scanPos)
    discard nextInt64(inputData, scanPos)
    let targetTotient = nextInt64(inputData, scanPos)
    if isTotientValue(targetTotient, trialPrimes, divisors, validPrimes, reachable, activeIndices):
      outputBuffer.add("Yes\n")
    else:
      outputBuffer.add("No\n")
    flushBuffer(outputBuffer, false)
  flushBuffer(outputBuffer, true)

main()
