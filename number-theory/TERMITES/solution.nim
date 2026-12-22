{.push checks: off, stackTrace: off, lineTrace: off, assertions: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const primeLimit = 200000

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextInt(data: string, pos: var int): int64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    inc pos
  var value: int64 = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int64(int(data[pos]) - firstDigitValue)
    inc pos
  return value

var composite = newSeq[bool](primeLimit + 1)
var primes: seq[int] = @[]
for candidate in 2..primeLimit:
  if not composite[candidate]:
    primes.add candidate
    var multiple = candidate * candidate
    while multiple <= primeLimit:
      composite[multiple] = true
      multiple += candidate

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc soldiersOnOutermostRing(termites: int64): int64 =
  let ringProduct = termites * 3
  var remaining = ringProduct
  var divisors: seq[int64] = @[1'i64]
  var primeIndex = 0
  while primeIndex < primes.len and
      int64(primes[primeIndex]) * int64(primes[primeIndex]) <= remaining:
    let prime = int64(primes[primeIndex])
    if remaining mod prime == 0:
      var highestPower = 1'i64
      while remaining mod prime == 0:
        remaining = remaining div prime
        highestPower = highestPower * prime
      let baseCount = divisors.len
      var multiplier = prime
      while multiplier <= highestPower:
        for divisorIndex in 0..<baseCount:
          divisors.add divisors[divisorIndex] * multiplier
        multiplier = multiplier * prime
    inc primeIndex
  if remaining > 1:
    let baseCount = divisors.len
    for divisorIndex in 0..<baseCount:
      divisors.add divisors[divisorIndex] * remaining
  var ringCount = 1'i64
  for divisor in divisors:
    if divisor <= ringProduct div divisor and divisor > ringCount:
      ringCount = divisor
  return 4 * (ringProduct div ringCount + ringCount - 1)

while true:
  let termites = nextInt(inputData, scanPos)
  if termites <= 0:
    break
  appendOutput($soldiersOnOutermostRing(termites))
  appendOutput("\n")

stdout.write outputBuffer
outputBuffer.setLen 0
