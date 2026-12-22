{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  readChunkBytes = 1 shl 20
  firstDigitValue = 48
  baseValue = 42'i64
  baseValueUint = 42'u32
  modulusValue = 1588244'i64
  modulusUint = 1588244'u32
  totientValue = 673920'i64
  totientUint = 673920'u32
  maxOutputDigits = 4
  digitAlphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef"

proc buildDigitTable(): array[256, int] =
  for i in 0 .. 255:
    result[i] = -1
  for digit in 0 .. 9:
    result[int('0') + digit] = digit
  for offset in 0 .. 25:
    result[int('A') + offset] = 10 + offset
  for offset in 0 .. 5:
    result[int('a') + offset] = 36 + offset

proc readAllInput(): string =
  var inputBuffer = newString(readChunkBytes)
  var totalRead = 0
  while true:
    if totalRead + readChunkBytes > inputBuffer.len:
      inputBuffer.setLen(inputBuffer.len * 2)
    let bytesRead = stdin.readBuffer(addr inputBuffer[totalRead], readChunkBytes)
    if bytesRead <= 0:
      break
    totalRead += bytesRead
  inputBuffer.setLen(totalRead)
  result = inputBuffer

proc skipSpaces(inputData: string, scanPos: var int, inputLen: int) =
  while scanPos < inputLen and inputData[scanPos] <= ' ':
    inc scanPos

proc nextDecimalInt(inputData: string, scanPos: var int, inputLen: int): int =
  skipSpaces(inputData, scanPos, inputLen)
  var value = 0
  while scanPos < inputLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  result = value

proc readModToken(inputData: string, scanPos: var int, inputLen: int,
                  digitTable: array[256, int]): int64 =
  skipSpaces(inputData, scanPos, inputLen)
  var remainder = 0'u32
  while scanPos < inputLen:
    let digitVal = digitTable[int(uint8(inputData[scanPos]))]
    if digitVal < 0:
      break
    remainder = (remainder * baseValueUint + uint32(digitVal)) mod modulusUint
    inc scanPos
  result = int64(remainder)

proc readExponentToken(inputData: string, scanPos: var int, inputLen: int,
                       digitTable: array[256, int]): int64 =
  skipSpaces(inputData, scanPos, inputLen)
  var expMod = 0'u32
  var atLeastTotient = false
  while scanPos < inputLen:
    let digitVal = digitTable[int(uint8(inputData[scanPos]))]
    if digitVal < 0:
      break
    let candidate = expMod * baseValueUint + uint32(digitVal)
    if candidate >= totientUint:
      atLeastTotient = true
      expMod = candidate mod totientUint
    else:
      expMod = candidate
    inc scanPos
  if atLeastTotient:
    result = int64(expMod) + totientValue
  else:
    result = int64(expMod)

proc modPow(baseInput: int64, exponentInput: int64): int64 =
  var answer = 1'i64
  var factor = baseInput
  var power = exponentInput
  while power > 0:
    if (power and 1'i64) != 0:
      answer = (answer * factor) mod modulusValue
    factor = (factor * factor) mod modulusValue
    power = power shr 1
  result = answer

proc appendBase42(outputBuffer: var string, value: int64) =
  if value == 0:
    outputBuffer.add('0')
    outputBuffer.add('\n')
    return
  var digits: array[maxOutputDigits, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0:
    digits[digitCount] = digitAlphabet[int(remaining mod baseValue)]
    inc digitCount
    remaining = remaining div baseValue
  var digitIndex = digitCount - 1
  while digitIndex >= 0:
    outputBuffer.add(digits[digitIndex])
    dec digitIndex
  outputBuffer.add('\n')

proc main() =
  let digitTable = buildDigitTable()
  let inputData = readAllInput()
  let inputLen = inputData.len
  var scanPos = 0
  let caseCount = nextDecimalInt(inputData, scanPos, inputLen)
  var outputBuffer = ""
  for caseIndex in 0 ..< caseCount:
    let leftVal = readModToken(inputData, scanPos, inputLen, digitTable)
    skipSpaces(inputData, scanPos, inputLen)
    let operatorChar = inputData[scanPos]
    inc scanPos
    var answer = 0'i64
    case operatorChar
    of '+':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = leftVal + rightVal
      if answer >= modulusValue:
        answer = answer - modulusValue
    of '-':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = leftVal - rightVal
      if answer < 0:
        answer = answer + modulusValue
    of '*':
      let rightVal = readModToken(inputData, scanPos, inputLen, digitTable)
      answer = (leftVal * rightVal) mod modulusValue
    of '^':
      let exponentVal = readExponentToken(inputData, scanPos, inputLen, digitTable)
      answer = modPow(leftVal, exponentVal)
    else:
      discard
    appendBase42(outputBuffer, answer)
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

main()
