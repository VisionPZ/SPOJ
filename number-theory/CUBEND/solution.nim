{.push checks: off.}
{.passC: "-O3".}

const
  OutputBufferCap = 1 shl 18

var
  inputData: string
  inputPos: int
  outputBuf: array[OutputBufferCap, char]
  outputPos: int

proc loadInput() =
  inputData = newString(0)
  var chunk: array[1 shl 16, char]
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], chunk.len)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunk[0], bytesRead)
  inputPos = 0

proc flushOutput() =
  var written = 0
  while written < outputPos:
    let step = writeBuffer(stdout, addr outputBuf[written], outputPos - written)
    if step <= 0:
      break
    written += step
  outputPos = 0

proc appendUint64Line(value: uint64) =
  if outputPos + 24 > OutputBufferCap:
    flushOutput()
  if value == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var digits: array[24, char]
  var count = 0
  var rem = value
  while rem > 0'u64:
    digits[count] = char(ord('0') + int(rem mod 10'u64))
    rem = rem div 10'u64
    inc count
  while count > 0:
    dec count
    outputBuf[outputPos] = digits[count]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc skipWhitespace() =
  while inputPos < inputData.len and inputData[inputPos] <= ' ':
    inc inputPos

proc readProblemCount(): int =
  skipWhitespace()
  var count = 0
  while inputPos < inputData.len:
    let ch = inputData[inputPos]
    if ch < '0' or ch > '9':
      break
    count = count * 10 + (ord(ch) - ord('0'))
    inc inputPos
  return count

proc readTarget(targetValue: var uint64, digitCount: var int): bool =
  skipWhitespace()
  if inputPos >= inputData.len:
    return false
  var value = 0'u64
  var length = 0
  while inputPos < inputData.len:
    let ch = inputData[inputPos]
    if ch < '0' or ch > '9':
      break
    value = value * 10'u64 + uint64(ord(ch) - ord('0'))
    inc length
    inc inputPos
  if length == 0:
    return false
  targetValue = value
  digitCount = length
  return true

proc mulMod(leftVal, rightVal, modulus: uint64): uint64 =
  var res = 0'u64
  var base = leftVal mod modulus
  var factor = rightVal mod modulus
  while factor > 0'u64:
    if (factor and 1'u64) != 0'u64:
      let sum = res + base
      if sum >= modulus:
        res = sum - modulus
      else:
        res = sum
    let doubled = base + base
    if doubled >= modulus:
      base = doubled - modulus
    else:
      base = doubled
    factor = factor shr 1
  return res

proc cubeMod(value, modulus: uint64): uint64 =
  let squared = mulMod(value, value, modulus)
  return mulMod(squared, value, modulus)

proc solveCubeSuffix(targetValue: uint64, digitCount: int): uint64 =
  let firstDigit = targetValue mod 10'u64
  var root = firstDigit
  if firstDigit == 3'u64:
    root = 7'u64
  elif firstDigit == 7'u64:
    root = 3'u64
  let invDigit = (10'u64 - ((3'u64 * root * root) mod 10'u64)) mod 10'u64
  var stepPower = 10'u64
  var stepIndex = 1
  while stepIndex < digitCount:
    let nextModulus = stepPower * 10'u64
    let currentCube = cubeMod(root, nextModulus)
    let targetSlice = targetValue mod nextModulus
    var diff: uint64
    if targetSlice >= currentCube:
      diff = targetSlice - currentCube
    else:
      diff = nextModulus - (currentCube - targetSlice)
    let neededDigit = diff div stepPower
    let nextDigit = (neededDigit * invDigit) mod 10'u64
    root += nextDigit * stepPower
    stepPower = nextModulus
    inc stepIndex
  return root

proc main() =
  loadInput()
  let problemCount = readProblemCount()
  var caseIndex = 0
  while caseIndex < problemCount:
    var targetValue = 0'u64
    var digitCount = 0
    if not readTarget(targetValue, digitCount):
      break
    appendUint64Line(solveCubeSuffix(targetValue, digitCount))
    inc caseIndex
  flushOutput()

main()
