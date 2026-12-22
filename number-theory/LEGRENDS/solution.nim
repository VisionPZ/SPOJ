{.push checks: off.}
{.passC: "-O3".}

const firstDigitValue = 48
const flushBlockBytes = 1 shl 18
const initialInputCap = 1 shl 21
const initialLineCap = 64

proc readAllInput(): string =
  var inputData = newStringOfCap(initialInputCap)
  var inputLine = newStringOfCap(initialLineCap)
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add '\n'
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc scanPos
  var parsed = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsed = parsed * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = parsed

proc legendreSymbol(numerator: int, primeModulus: int): int =
  var value = numerator mod primeModulus
  if value == 0:
    return 0
  if primeModulus == 2:
    return 1
  var modulus = primeModulus
  var symbol = 1
  while value != 0:
    var twoPowerOdd = 0
    while (value and 1) == 0:
      value = value shr 1
      twoPowerOdd = twoPowerOdd xor 1
    if twoPowerOdd == 1:
      let modEight = modulus and 7
      if modEight == 3 or modEight == 5:
        symbol = -symbol
    if (value and 3) == 3 and (modulus and 3) == 3:
      symbol = -symbol
    let remainder = modulus mod value
    modulus = value
    value = remainder
  result = symbol

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCaseCount = nextInt(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes + 16)
  for caseIndex in 0 ..< testCaseCount:
    let numerator = nextInt(inputData, scanPos)
    let primeModulus = nextInt(inputData, scanPos)
    let symbol = legendreSymbol(numerator, primeModulus)
    if symbol > 0:
      outputBuffer.add "1\n"
    elif symbol < 0:
      outputBuffer.add "-1\n"
    else:
      outputBuffer.add "0\n"
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
