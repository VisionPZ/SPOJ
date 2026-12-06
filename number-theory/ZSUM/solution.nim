{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const modValue = 10000007'i64
const flushBlockBytes = 1 shl 17

proc nextInt64(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos = scanPos + 1
  return value

proc modPow(baseVal, expVal: int64): int64 =
  var base = baseVal mod modValue
  var exp = expVal
  var res = 1'i64
  while exp > 0'i64:
    if (exp and 1'i64) != 0'i64:
      res = (res * base) mod modValue
    base = (base * base) mod modValue
    exp = exp shr 1
  return res

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
var outputBuffer = ""
while true:
  let nVal = nextInt64(inputData, scanPos)
  let kVal = nextInt64(inputData, scanPos)
  if nVal == 0'i64 and kVal == 0'i64:
    break
  let prev = nVal - 1'i64
  let total = (modPow(nVal, kVal) + 2'i64 * modPow(prev, kVal) + modPow(nVal, nVal) + 2'i64 * modPow(prev, prev)) mod modValue
  outputBuffer.add $total
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
