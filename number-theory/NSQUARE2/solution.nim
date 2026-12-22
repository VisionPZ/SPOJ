{.push checks: off.}
{.passC: "-O3".}

const
  MaxA = 100000
  MaxSqrtA = 316
  MaxN = 100
  InputBufSize = 1 shl 18
  OutputBufSize = 1 shl 18
  CacheShift = 4
  CacheStride = 1 shl CacheShift
  FlushMargin = 220

var
  pairThird: array[MaxA + 1, int16]
  pairFourth: array[MaxA + 1, int16]
  isSumOfThree: array[MaxA + 1, bool]
  cacheBytes: array[(MaxA + 1) * CacheStride, char]
  cacheLength: array[MaxA + 1, uint8]
  zerosPrefix: array[MaxN * 2, char]
  inputBuf: array[InputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[OutputBufSize, char]
  outputPos: int

proc initTables() =
  for idx in 0 .. MaxA:
    pairThird[idx] = -1'i16
    isSumOfThree[idx] = true

  for firstPair in 0 .. MaxSqrtA:
    let firstSquare = firstPair * firstPair
    for secondPair in firstPair .. MaxSqrtA:
      let pairSum = firstSquare + secondPair * secondPair
      if pairSum > MaxA:
        break
      if pairThird[pairSum] < 0'i16:
        pairThird[pairSum] = int16(firstPair)
        pairFourth[pairSum] = int16(secondPair)

  var powerFour = 1
  while powerFour <= MaxA:
    var excludedVal = 7 * powerFour
    let stepVal = 8 * powerFour
    while excludedVal <= MaxA:
      isSumOfThree[excludedVal] = false
      excludedVal += stepVal
    powerFour = powerFour shl 2

  for idx in 0 ..< MaxN:
    let offset = idx shl 1
    zerosPrefix[offset] = '0'
    zerosPrefix[offset + 1] = ' '

proc writeUnsigned(baseOffset: int; writePos: var int; value: int) =
  var digits: array[8, char]
  var count = 0
  var cur = value
  if cur == 0:
    cacheBytes[baseOffset + writePos] = '0'
    inc writePos
    return
  while cur > 0:
    let quotient = cur div 10
    let digit = cur - quotient * 10
    digits[count] = char(ord('0') + digit)
    inc count
    cur = quotient
  while count > 0:
    dec count
    cacheBytes[baseOffset + writePos] = digits[count]
    inc writePos

proc buildCacheEntry(targetSum: int) =
  var firstVal = 0
  if not isSumOfThree[targetSum]:
    var reduced = targetSum
    var rootPower = 1
    while (reduced and 3) == 0:
      reduced = reduced shr 2
      rootPower = rootPower shl 1
    if rootPower == 1:
      firstVal = 1
    else:
      firstVal = rootPower shr 1

  let remAfterFirst = targetSum - firstVal * firstVal
  var secondVal = firstVal
  while pairThird[remAfterFirst - secondVal * secondVal] < 0'i16:
    inc secondVal

  let remAfterSecond = remAfterFirst - secondVal * secondVal
  let thirdVal = int(pairThird[remAfterSecond])
  let fourthVal = int(pairFourth[remAfterSecond])

  let baseOffset = targetSum shl CacheShift
  var writePos = 0
  writeUnsigned(baseOffset, writePos, firstVal)
  cacheBytes[baseOffset + writePos] = ' '
  inc writePos
  writeUnsigned(baseOffset, writePos, secondVal)
  cacheBytes[baseOffset + writePos] = ' '
  inc writePos
  writeUnsigned(baseOffset, writePos, thirdVal)
  cacheBytes[baseOffset + writePos] = ' '
  inc writePos
  writeUnsigned(baseOffset, writePos, fourthVal)
  cacheBytes[baseOffset + writePos] = '\n'
  inc writePos
  cacheLength[targetSum] = uint8(writePos)

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break

  var sign = 1
  if ch == '-':
    sign = -1
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos
  elif ch == '+':
    if inputPos >= inputLen:
      if not refillInput():
        return false
    ch = inputBuf[inputPos]
    inc inputPos

  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - ord('0'))
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos

  parsed = sign * acc
  result = true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeImpossible() =
  const msg = "Impossible\n"
  for idx in 0 ..< msg.len:
    outputBuf[outputPos] = msg[idx]
    inc outputPos

proc solveAll() =
  initTables()
  var queryCount = 0
  if not readNextInt(queryCount):
    return

  for queryIdx in 0 ..< queryCount:
    var squareCount = 0
    var targetSum = 0
    if not readNextInt(squareCount):
      break
    if not readNextInt(targetSum):
      break

    if outputPos + FlushMargin >= OutputBufSize:
      flushOutput()

    if squareCount < 4 or squareCount > MaxN or targetSum < 0 or targetSum > MaxA:
      writeImpossible()
      continue

    let zeroCount = squareCount - 4
    if zeroCount > 0:
      let zeroBytes = zeroCount shl 1
      copyMem(addr outputBuf[outputPos], addr zerosPrefix[0], zeroBytes)
      outputPos += zeroBytes

    if cacheLength[targetSum] == 0'u8:
      buildCacheEntry(targetSum)

    let entryLen = int(cacheLength[targetSum])
    copyMem(addr outputBuf[outputPos], addr cacheBytes[targetSum shl CacheShift], entryLen)
    outputPos += entryLen

  flushOutput()

solveAll()
