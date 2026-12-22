{.push checks: off.}
{.passC: "-O3".}

const
  MaxCoeffs = 300
  MaxDigits = 128
  OutputFlushThreshold = (1 shl 18) - 512

var
  inputData: string
  cursor: int
  outputBuffer: string
  coeffs: array[MaxCoeffs, int32]
  digits: array[MaxCoeffs, char]
  leftOnes: array[MaxDigits, int]
  rightOnes: array[MaxDigits, int]

proc readAllInput() =
  var chunk = newString(1 shl 16)
  inputData = newStringOfCap(1 shl 18)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], chunk.len)
    if bytesRead <= 0:
      break
    let prevLen = inputData.len
    inputData.setLen(prevLen + bytesRead)
    copyMem(addr inputData[prevLen], addr chunk[0], bytesRead)

proc skipWhitespace() =
  let totalLen = inputData.len
  while cursor < totalLen and ord(inputData[cursor]) <= 32:
    inc cursor

proc readInt(): int =
  skipWhitespace()
  let totalLen = inputData.len
  var parsed = 0
  while cursor < totalLen:
    let ch = inputData[cursor]
    if ch < '0' or ch > '9':
      break
    parsed = parsed * 10 + (ord(ch) - ord('0'))
    inc cursor
  result = parsed

proc readOperator(): char =
  skipWhitespace()
  let opChar = inputData[cursor]
  inc cursor
  result = opChar

proc readOnePositions(positions: var array[MaxDigits, int]): int =
  skipWhitespace()
  let totalLen = inputData.len
  let tokenStart = cursor
  while cursor < totalLen and ord(inputData[cursor]) > 32:
    inc cursor
  let tokenEnd = cursor
  var firstOne = tokenStart
  while firstOne < tokenEnd and inputData[firstOne] == '0':
    inc firstOne
  var count = 0
  var pos = tokenEnd - 1
  while pos >= firstOne:
    if inputData[pos] == '1':
      positions[count] = tokenEnd - 1 - pos
      inc count
    dec pos
  result = count

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc writeResult(lastNonZero: int) =
  if outputBuffer.len >= OutputFlushThreshold:
    flushOutput()
  if lastNonZero < 0:
    outputBuffer.add('0')
    outputBuffer.add('\n')
  else:
    let startLen = outputBuffer.len
    let count = lastNonZero + 1
    outputBuffer.setLen(startLen + count + 1)
    for i in 0 .. lastNonZero:
      outputBuffer[startLen + i] = digits[lastNonZero - i]
    outputBuffer[startLen + count] = '\n'

proc solve() =
  readAllInput()
  outputBuffer = newStringOfCap(1 shl 18)
  let testCount = readInt()
  for caseIndex in 0 ..< testCount:
    let leftCount = readOnePositions(leftOnes)
    let opChar = readOperator()
    let rightCount = readOnePositions(rightOnes)
    var maxIndex = -1
    if opChar == '+':
      for i in 0 ..< leftCount:
        let pos = leftOnes[i]
        inc coeffs[pos]
        if pos > maxIndex:
          maxIndex = pos
      for i in 0 ..< rightCount:
        let pos = rightOnes[i]
        inc coeffs[pos]
        if pos > maxIndex:
          maxIndex = pos
    elif opChar == '-':
      for i in 0 ..< leftCount:
        let pos = leftOnes[i]
        inc coeffs[pos]
        if pos > maxIndex:
          maxIndex = pos
      for i in 0 ..< rightCount:
        let pos = rightOnes[i]
        dec coeffs[pos]
        if pos > maxIndex:
          maxIndex = pos
    else:
      if leftCount > 0 and rightCount > 0:
        for i in 0 ..< leftCount:
          let leftPos = leftOnes[i]
          for j in 0 ..< rightCount:
            inc coeffs[leftPos + rightOnes[j]]
        maxIndex = leftOnes[leftCount - 1] + rightOnes[rightCount - 1]
    var idx = 0
    var lastNonZero = -1
    while idx <= maxIndex:
      let value = int(coeffs[idx])
      coeffs[idx] = 0
      if value != 0:
        let bit = value and 1
        let carry = (value - bit) div 2
        if carry != 0:
          coeffs[idx + 1] -= int32(carry * 2)
          coeffs[idx + 2] -= int32(carry)
          if idx + 2 > maxIndex:
            maxIndex = idx + 2
        if bit != 0:
          lastNonZero = idx
          digits[idx] = '1'
        else:
          digits[idx] = '0'
      else:
        digits[idx] = '0'
      inc idx
    writeResult(lastNonZero)
  flushOutput()

solve()
