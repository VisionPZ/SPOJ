import sequtils

const maxLimit = 99999999
const rootLimit = 9999
const segmentOdds = 1 shl 15
const sampleStep = 100
const flushBlockBytes = 1 shl 17

proc buildOddBasePrimes(): seq[int] =
  var composite = repeat(false, rootLimit + 1)
  var primes: seq[int]
  var candidate = 3
  while candidate <= rootLimit:
    if not composite[candidate]:
      primes.add candidate
      var multiple = candidate * candidate
      while multiple <= rootLimit:
        composite[multiple] = true
        multiple = multiple + candidate * 2
    candidate = candidate + 2
  return primes

let basePrimes = buildOddBasePrimes()
var marked = repeat(false, segmentOdds)
var outputBuffer = "2\n"
var primeCount = 1
var nextEmitCount = 1 + sampleStep
var segLow = 3

while segLow <= maxLimit:
  var segHigh = segLow + (segmentOdds - 1) * 2
  if segHigh > maxLimit:
    segHigh = maxLimit
  let segLen = (segHigh - segLow) div 2 + 1
  for idx in 0 ..< segLen:
    marked[idx] = false
  for basePrime in basePrimes:
    let sq = basePrime * basePrime
    if sq > segHigh:
      break
    var firstOdd = ((segLow + basePrime - 1) div basePrime) * basePrime
    if firstOdd < sq:
      firstOdd = sq
    if (firstOdd and 1) == 0:
      firstOdd = firstOdd + basePrime
    var markIdx = (firstOdd - segLow) shr 1
    while markIdx < segLen:
      marked[markIdx] = true
      markIdx = markIdx + basePrime
  for idx in 0 ..< segLen:
    if not marked[idx]:
      primeCount = primeCount + 1
      if primeCount == nextEmitCount:
        outputBuffer.add $(segLow + idx * 2)
        outputBuffer.add "\n"
        nextEmitCount = nextEmitCount + sampleStep
        if outputBuffer.len >= flushBlockBytes:
          stdout.write outputBuffer
          outputBuffer.setLen 0
  segLow = segHigh + 2

if outputBuffer.len > 0:
  stdout.write outputBuffer
