{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const modValue = 1000000007'i64
const flushBlockBytes = 1 shl 17

proc nextInt64(inputData: string, scanPos: var int): int64 =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    scanPos = scanPos + 1
  var value = 0'i64
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10'i64 + int64(int(inputData[scanPos]) - firstDigitValue)
    scanPos = scanPos + 1
  return value

proc fibMod(targetIdx: int64): int64 =
  if targetIdx <= 0'i64:
    return 0'i64
  var curFib = 0'i64
  var nextFib = 1'i64
  var bitMask = 1'i64 shl 31
  while (targetIdx and bitMask) == 0'i64:
    bitMask = bitMask shr 1
  while bitMask > 0'i64:
    let twiceNextMinusCur = (2'i64 * nextFib - curFib + modValue) mod modValue
    let doubled = (curFib * twiceNextMinusCur) mod modValue
    let doubledNext = (curFib * curFib + nextFib * nextFib) mod modValue
    if (targetIdx and bitMask) == 0'i64:
      curFib = doubled
      nextFib = doubledNext
    else:
      curFib = doubledNext
      nextFib = (doubled + doubledNext) mod modValue
    bitMask = bitMask shr 1
  return curFib

var inputData = ""
var line = ""
while readLine(stdin, line):
  inputData.add line
  inputData.add "\n"

var scanPos = 0
let caseCount = int(nextInt64(inputData, scanPos))
var outputBuffer = ""
for _ in 1 .. caseCount:
  let leftIdx = nextInt64(inputData, scanPos)
  let rightIdx = nextInt64(inputData, scanPos)
  let answer = (fibMod(rightIdx + 2'i64) - fibMod(leftIdx + 1'i64) + modValue) mod modValue
  outputBuffer.add $answer
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
