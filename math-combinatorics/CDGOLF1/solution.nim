{.push checks: off.}
{.passC: "-O3".}

const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var
  inputData = ""
  inputLine = ""
  outputBuffer = ""
  scanPos = 0

proc readNextInt(value: var int): bool =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  if scanPos >= inputData.len:
    return false
  value = 0
  while scanPos < inputData.len and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + int(inputData[scanPos]) - firstDigitValue
    inc scanPos
  return true

proc readNextBit(): char =
  while scanPos < inputData.len and inputData[scanPos] <= ' ':
    inc scanPos
  result = inputData[scanPos]
  inc scanPos

proc flushIfLarge() =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

while readLine(stdin, inputLine):
  inputData.add inputLine
  inputData.add '\n'

var caseCount = 0
if readNextInt(caseCount):
  for caseIndex in 0 ..< caseCount:
    var arrayLength = 0
    if not readNextInt(arrayLength):
      break
    var onesCount = 0
    var balance = 0
    var minBalance = 0
    var maxBalance = 0
    for bitIndex in 0 ..< arrayLength:
      if readNextBit() == '1':
        inc onesCount
        dec balance
        if balance < minBalance:
          minBalance = balance
      else:
        inc balance
        if balance > maxBalance:
          maxBalance = balance
    let zerosCount = arrayLength - onesCount
    let aliceMoves = onesCount + minBalance
    let bobMoves = zerosCount - maxBalance
    if aliceMoves < bobMoves:
      outputBuffer.add "Alice "
      outputBuffer.add $aliceMoves
      outputBuffer.add '\n'
    elif bobMoves < aliceMoves:
      outputBuffer.add "Bob "
      outputBuffer.add $bobMoves
      outputBuffer.add '\n'
    else:
      outputBuffer.add "Draw\n"
    flushIfLarge()

if outputBuffer.len > 0:
  stdout.write outputBuffer
