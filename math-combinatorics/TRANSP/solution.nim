{.push checks: off.}
{.passC: "-O3".}

const modulusValue = 1000003
const flushBlockBytes = 1 shl 18

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos = pos + 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - 48
    pos = pos + 1
  return value

proc greatestCommonDivisor(leftValue, rightValue: int): int =
  var firstValue = leftValue
  var secondValue = rightValue
  while secondValue != 0:
    let remainder = firstValue mod secondValue
    firstValue = secondValue
    secondValue = remainder
  return firstValue

let caseCount = nextInt(inputData, scanPos)
var rowExponents = newSeq[int](caseCount)
var columnExponents = newSeq[int](caseCount)
var largestExponent = 0
for caseIndex in 0 .. caseCount - 1:
  rowExponents[caseIndex] = nextInt(inputData, scanPos)
  columnExponents[caseIndex] = nextInt(inputData, scanPos)
  let exponentSum = rowExponents[caseIndex] + columnExponents[caseIndex]
  if exponentSum > largestExponent:
    largestExponent = exponentSum

var totient = newSeq[int](largestExponent + 1)
var smallestFactor = newSeq[int](largestExponent + 1)
var powerOfTwo = newSeq[int](largestExponent + 1)
var inverseMod = newSeq[int](largestExponent + 1)
for index in 0 .. largestExponent:
  totient[index] = index
powerOfTwo[0] = 1
for exponent in 1 .. largestExponent:
  powerOfTwo[exponent] = powerOfTwo[exponent - 1] * 2 mod modulusValue
if largestExponent >= 1:
  inverseMod[1] = 1
for index in 2 .. largestExponent:
  inverseMod[index] = modulusValue -
    (modulusValue div index) * inverseMod[modulusValue mod index] mod modulusValue
for prime in 2 .. largestExponent:
  if smallestFactor[prime] == 0:
    smallestFactor[prime] = prime
    totient[prime] = prime - 1
    var multiple = 2 * prime
    while multiple <= largestExponent:
      if smallestFactor[multiple] == 0:
        smallestFactor[multiple] = prime
      totient[multiple] = totient[multiple] div prime * (prime - 1)
      multiple = multiple + prime

var divisors = newSeq[int]()
var outputBuffer = ""
for caseIndex in 0 .. caseCount - 1:
  let exponentSum = rowExponents[caseIndex] + columnExponents[caseIndex]
  if exponentSum == 0:
    outputBuffer.add "0\n"
  else:
    let cycleLength = greatestCommonDivisor(rowExponents[caseIndex], exponentSum)
    let groupOrder = exponentSum div cycleLength
    divisors.setLen 0
    divisors.add 1
    var remainder = groupOrder
    while remainder > 1:
      let factor = smallestFactor[remainder]
      var power = 1
      while remainder mod factor == 0:
        remainder = remainder div factor
        power = power * factor
      let oldLength = divisors.len
      var multiplier = factor
      while multiplier <= power:
        for divisorIndex in 0 .. oldLength - 1:
          divisors.add divisors[divisorIndex] * multiplier
        multiplier = multiplier * factor
    var cycleSum = int64(0)
    for divisor in divisors:
      cycleSum = (cycleSum + int64(totient[divisor]) *
        int64(powerOfTwo[exponentSum div divisor])) mod int64(modulusValue)
    let cycleCount = int(int64(cycleSum) * int64(inverseMod[groupOrder]) mod
      int64(modulusValue))
    let answer = (powerOfTwo[exponentSum] - cycleCount + modulusValue) mod modulusValue
    outputBuffer.add $answer
    outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
