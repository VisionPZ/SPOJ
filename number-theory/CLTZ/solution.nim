{.push checks: off.}
{.passC: "-O3".}

const baseValue = 1000000000
const chunkDigits = 9
const firstDigitValue = 48
const flushBlockBytes = 1 shl 18

proc parseBigInteger(text: string): seq[int32] =
  var limbs: seq[int32] = @[]
  var endPos = text.len
  while endPos > 0:
    let startPos = max(0, endPos - chunkDigits)
    var limbValue = 0
    for digitPos in startPos ..< endPos:
      limbValue = limbValue * 10 + int(text[digitPos]) - firstDigitValue
    limbs.add int32(limbValue)
    endPos = startPos
  while limbs.len > 1 and limbs[limbs.len - 1] == 0:
    limbs.setLen(limbs.len - 1)
  return limbs

proc isOdd(limbs: seq[int32]): bool =
  return limbs[0] mod 2 == 1

proc isUnit(limbs: seq[int32]): bool =
  return limbs.len == 1 and limbs[0] == 1

proc halve(limbs: var seq[int32]) =
  var carry = 0.int64
  for limbIndex in countdown(limbs.len - 1, 0):
    let currentValue = int64(limbs[limbIndex]) + carry * int64(baseValue)
    limbs[limbIndex] = int32(currentValue div 2)
    carry = currentValue mod 2
  while limbs.len > 1 and limbs[limbs.len - 1] == 0:
    limbs.setLen(limbs.len - 1)

proc tripleAndIncrement(limbs: var seq[int32]) =
  var carry = 1.int64
  for limbIndex in 0 ..< limbs.len:
    let currentValue = int64(limbs[limbIndex]) * 3 + carry
    limbs[limbIndex] = int32(currentValue mod int64(baseValue))
    carry = currentValue div int64(baseValue)
  while carry > 0:
    limbs.add int32(carry mod int64(baseValue))
    carry = carry div int64(baseValue)

proc nextDigits(inputData: string, scanPos: var int): string =
  while scanPos < inputData.len and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    scanPos = scanPos + 1
  let tokenStart = scanPos
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    scanPos = scanPos + 1
  return inputData.substr(tokenStart, scanPos - 1)

var inputData = ""
var inputLine = ""
while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var scanPos = 0
var outputBuffer = ""
while scanPos < inputData.len:
  let numberText = nextDigits(inputData, scanPos)
  if numberText.len == 0: continue
  var value = parseBigInteger(numberText)
  var stepCount = 1
  while not isUnit(value):
    if isOdd(value):
      tripleAndIncrement(value)
    else:
      halve(value)
    stepCount = stepCount + 1
  outputBuffer.add $stepCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
stdout.write outputBuffer
