{.passC: "-O3".}
{.push checks: off, assertions: off, stackTrace: off, lineTrace: off.}

const firstDigitValue = 48
const rootLimit = 9999
const totalWords = 781250
const segmentWords = 4096
const patternWords = 15015
const sampleStep = 100
const flushBlockBytes = 1 shl 17
const wordZeroPrimeMask =
  (1'u64 shl 1) or (1'u64 shl 2) or (1'u64 shl 3) or (1'u64 shl 5) or (1'u64 shl 6)

var presievePattern: array[patternWords, uint64]
var compositeBits: array[segmentWords, uint64]
var sievePrimes: array[1230, int32]
var squareOddIdx: array[1230, int32]
var nextOddIdx: array[1230, int32]
var primeTotal = 0
var outputChunk: array[flushBlockBytes + 32, char]
var outPos = 0

proc countTrailingZeros64(val: uint64): cint {.importc: "__builtin_ctzll", nodecl.}

proc popcount64(val: uint64): int {.inline.} =
  var x = val - ((val shr 1) and 0x5555555555555555'u64)
  x = (x and 0x3333333333333333'u64) + ((x shr 2) and 0x3333333333333333'u64)
  x = (x + (x shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  return int((x * 0x0101010101010101'u64) shr 56)

proc flushOutput() {.inline.} =
  if outPos > 0:
    discard stdout.writeBuffer(addr outputChunk[0], outPos)
    outPos = 0

proc appendPrime(primeVal: int) {.inline.} =
  var digits: array[12, char]
  var digitLen = 0
  var rem = primeVal
  while rem > 0:
    digits[digitLen] = char(firstDigitValue + (rem mod 10))
    rem = rem div 10
    digitLen += 1
  for i in countdown(digitLen - 1, 0):
    outputChunk[outPos] = digits[i]
    outPos += 1
  outputChunk[outPos] = '\n'
  outPos += 1
  if outPos >= flushBlockBytes:
    flushOutput()

proc initPresieveAndBasePrimes() =
  const smallPrimes = [3, 5, 7, 11, 13]
  const patternBits = patternWords shl 6
  for smallPrime in smallPrimes:
    var oddIdx = smallPrime shr 1
    while oddIdx < patternBits:
      presievePattern[oddIdx shr 6] =
        presievePattern[oddIdx shr 6] or (1'u64 shl (oddIdx and 63))
      oddIdx += smallPrime

  var rootComposite: array[rootLimit + 1, bool]
  var candidate = 3
  while candidate <= rootLimit:
    if not rootComposite[candidate]:
      if candidate >= 17:
        sievePrimes[primeTotal] = int32(candidate)
        squareOddIdx[primeTotal] = int32((candidate * candidate) shr 1)
        primeTotal += 1
      var multiple = candidate * candidate
      while multiple <= rootLimit:
        rootComposite[multiple] = true
        multiple += candidate shl 1
    candidate += 2

initPresieveAndBasePrimes()

outputChunk[0] = '2'
outputChunk[1] = '\n'
outPos = 2

var wordCursor = 0
var patternOffset = 0
var activeCount = 0
var emitCountdown = sampleStep

while wordCursor < totalWords:
  var segWords = segmentWords
  if wordCursor + segWords > totalWords:
    segWords = totalWords - wordCursor
  let globalOddBase = wordCursor shl 6
  let segBits = segWords shl 6
  let globalOddEnd = globalOddBase + segBits

  var copied = 0
  while copied < segWords:
    var chunkLen = patternWords - patternOffset
    if chunkLen > segWords - copied:
      chunkLen = segWords - copied
    copyMem(addr compositeBits[copied], addr presievePattern[patternOffset], chunkLen * 8)
    copied += chunkLen
    patternOffset += chunkLen
    if patternOffset == patternWords:
      patternOffset = 0

  if wordCursor == 0:
    compositeBits[0] = (compositeBits[0] and (not wordZeroPrimeMask)) or 1'u64

  while activeCount < primeTotal and int(squareOddIdx[activeCount]) < globalOddEnd:
    nextOddIdx[activeCount] = int32(int(squareOddIdx[activeCount]) - globalOddBase)
    activeCount += 1

  for i in 0 ..< activeCount:
    let step = int(sievePrimes[i])
    var markIdx = int(nextOddIdx[i])
    let unrollLimit = segBits - step * 3
    while markIdx < unrollLimit:
      let m1 = markIdx + step
      let m2 = markIdx + step * 2
      let m3 = markIdx + step * 3
      compositeBits[markIdx shr 6] = compositeBits[markIdx shr 6] or (1'u64 shl (markIdx and 63))
      compositeBits[m1 shr 6] = compositeBits[m1 shr 6] or (1'u64 shl (m1 and 63))
      compositeBits[m2 shr 6] = compositeBits[m2 shr 6] or (1'u64 shl (m2 and 63))
      compositeBits[m3 shr 6] = compositeBits[m3 shr 6] or (1'u64 shl (m3 and 63))
      markIdx += step * 4
    while markIdx < segBits:
      compositeBits[markIdx shr 6] = compositeBits[markIdx shr 6] or (1'u64 shl (markIdx and 63))
      markIdx += step
    nextOddIdx[i] = int32(markIdx - segBits)

  for w in 0 ..< segWords:
    var primeBits = not compositeBits[w]
    let wordPrimeCount = popcount64(primeBits)
    if wordPrimeCount < emitCountdown:
      emitCountdown -= wordPrimeCount
    else:
      var skip = emitCountdown - 1
      while skip > 0:
        primeBits = primeBits and (primeBits - 1'u64)
        skip -= 1
      let bitPos = int(countTrailingZeros64(primeBits))
      let primeVal = ((globalOddBase + (w shl 6) + bitPos) shl 1) or 1
      appendPrime(primeVal)
      primeBits = primeBits and (primeBits - 1'u64)
      emitCountdown = sampleStep - popcount64(primeBits)

  wordCursor += segWords

flushOutput()
