{.push checks: off.}
{.passC: "-O3".}

{.emit: """
static unsigned long long irecsqrt_mul_mod(unsigned long long a, unsigned long long b, unsigned long long m) {
  return (unsigned long long)(((unsigned __int128)a * b) % m);
}
""".}

const flushBlockBytes = 1 shl 17
const unsignedMaximum = 18446744073709551615'u64
const modulusThirdLimit = unsignedMaximum div 3

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0

proc nextUInt(data: string, pos: var int): uint64 =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0'u64
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10'u64 + uint64(int(data[pos]) - 48)
    pos += 1
  return value

var outputBuffer = ""

proc appendOutput(text: string) =
  outputBuffer.add text
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc mulMod(leftValue, rightValue, modulus: uint64): uint64 {.
    importc: "irecsqrt_mul_mod", nodecl.}

proc addMod(leftValue, rightValue, modulus: uint64): uint64 =
  if leftValue >= modulus - rightValue:
    return leftValue - (modulus - rightValue)
  return leftValue + rightValue

proc subMod(leftValue, rightValue, modulus: uint64): uint64 =
  if leftValue >= rightValue:
    return leftValue - rightValue
  return modulus - (rightValue - leftValue)

proc powMod(baseValue, exponentValue, modulus: uint64): uint64 =
  var resultValue = 1'u64 mod modulus
  var factor = baseValue mod modulus
  var exponentLeft = exponentValue
  while exponentLeft > 0'u64:
    if (exponentLeft and 1'u64) == 1'u64:
      resultValue = mulMod(resultValue, factor, modulus)
    factor = mulMod(factor, factor, modulus)
    exponentLeft = exponentLeft shr 1
  return resultValue

proc inverseThree(modulus: uint64): uint64 =
  let quotient = modulus div 3
  if modulus mod 3 == 1'u64:
    return 2'u64 * quotient + 1'u64
  return quotient + 1'u64

proc multiplyPoly(leftPoly, rightPoly: array[3, uint64],
                  modulus: uint64): array[3, uint64] =
  let lowLow = mulMod(leftPoly[0], rightPoly[0], modulus)
  let lowMiddle = addMod(mulMod(leftPoly[0], rightPoly[1], modulus),
                         mulMod(leftPoly[1], rightPoly[0], modulus), modulus)
  let middle = addMod(addMod(mulMod(leftPoly[0], rightPoly[2], modulus),
                             mulMod(leftPoly[1], rightPoly[1], modulus), modulus),
                      mulMod(leftPoly[2], rightPoly[0], modulus), modulus)
  let highMiddle = addMod(mulMod(leftPoly[1], rightPoly[2], modulus),
                          mulMod(leftPoly[2], rightPoly[1], modulus), modulus)
  let high = mulMod(leftPoly[2], rightPoly[2], modulus)
  result[0] = addMod(addMod(lowLow, mulMod(highMiddle, 8'u64, modulus), modulus),
                     mulMod(high, 56'u64, modulus), modulus)
  result[1] = subMod(subMod(lowMiddle, mulMod(highMiddle, 14'u64, modulus), modulus),
                     mulMod(high, 90'u64, modulus), modulus)
  result[2] = addMod(addMod(middle, mulMod(highMiddle, 7'u64, modulus), modulus),
                     mulMod(high, 35'u64, modulus), modulus)

proc kitamasaTerm(exponentValue, modulus: uint64): uint64 =
  var resultPoly = [1'u64, 0'u64, 0'u64]
  var basePoly = [0'u64, 1'u64, 0'u64]
  var exponentLeft = exponentValue
  while exponentLeft > 0'u64:
    if (exponentLeft and 1'u64) == 1'u64:
      resultPoly = multiplyPoly(resultPoly, basePoly, modulus)
    exponentLeft = exponentLeft shr 1
    if exponentLeft > 0'u64:
      basePoly = multiplyPoly(basePoly, basePoly, modulus)
  return addMod(addMod(resultPoly[0], mulMod(resultPoly[1], 2'u64, modulus), modulus),
                mulMod(resultPoly[2], 5'u64, modulus), modulus)

proc sequenceTerm(exponentValue, modulus: uint64): uint64 =
  if modulus <= 1'u64:
    return 0'u64
  if exponentValue == 0'u64:
    return 1'u64 mod modulus
  if modulus mod 3'u64 != 0'u64:
    let currentPower = powMod(2'u64, exponentValue, modulus)
    let previousPower = powMod(2'u64, exponentValue - 1'u64, modulus)
    let productValue = mulMod((currentPower + 1'u64) mod modulus,
                              (previousPower + 1'u64) mod modulus, modulus)
    return mulMod(productValue, inverseThree(modulus), modulus)
  if modulus <= modulusThirdLimit:
    let tripledModulus = modulus * 3'u64
    let currentPower = powMod(2'u64, exponentValue, tripledModulus)
    let previousPower = powMod(2'u64, exponentValue - 1'u64, tripledModulus)
    let productValue = mulMod((currentPower + 1'u64) mod tripledModulus,
                              (previousPower + 1'u64) mod tripledModulus,
                              tripledModulus)
    return productValue div 3'u64
  return kitamasaTerm(exponentValue, modulus)

let caseCount = nextUInt(inputData, scanPos)
for caseIndex in 0 .. int(caseCount) - 1:
  let exponentValue = nextUInt(inputData, scanPos)
  let modulus = nextUInt(inputData, scanPos)
  appendOutput($sequenceTerm(exponentValue, modulus))
  outputBuffer.add '\n'
stdout.write outputBuffer
outputBuffer.setLen 0
