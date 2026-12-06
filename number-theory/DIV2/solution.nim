{.push checks: off.}
{.passC: "-O3".}

const maxValue = 1000000
const printStep = 108
const flushBlockBytes = 1 shl 18

var squareFree = newSeq[bool](maxValue + 1)
var primeFactorCount = newSeq[byte](maxValue + 1)
var residual = newSeq[int](maxValue + 1)
var composite = newSeq[bool](maxValue + 1)
for value in 1 .. maxValue:
  squareFree[value] = true
  residual[value] = value

var rootLimit = 1000
for prime in 2 .. rootLimit:
  if not composite[prime]:
    var squareMultiple = prime * prime
    while squareMultiple <= maxValue:
      squareFree[squareMultiple] = false
      squareMultiple = squareMultiple + prime * prime
    var multiple = prime
    while multiple <= maxValue:
      primeFactorCount[multiple] = primeFactorCount[multiple] + 1
      var leftover = multiple
      while leftover mod prime == 0:
        leftover = leftover div prime
      residual[multiple] = leftover
      multiple = multiple + prime
    multiple = prime * prime
    while multiple <= maxValue:
      composite[multiple] = true
      multiple = multiple + prime

var outputBuffer = ""
var acceptedCount = 0
for value in 2 .. maxValue:
  let factorNumber = int(primeFactorCount[value]) + int(residual[value] > 1)
  if squareFree[value] and factorNumber >= 2:
    acceptedCount = acceptedCount + 1
    if acceptedCount mod printStep == 0:
      outputBuffer.add $value
      outputBuffer.add '\n'
      if outputBuffer.len >= flushBlockBytes:
        stdout.write outputBuffer
        outputBuffer.setLen 0
stdout.write outputBuffer
