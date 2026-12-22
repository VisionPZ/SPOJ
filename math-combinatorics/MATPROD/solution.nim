{.push checks: off.}
{.passC: "-O3".}

const
  maxMatrixSize = 100
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48
  modValue = 1000000007'i64

var
  inputBuf: array[inputBufSize, char]
  inputPos: int
  inputLen: int
  outputBuf: array[outputBufSize, char]
  outputPos: int
  matrix: array[maxMatrixSize, array[maxMatrixSize, int16]]
  pairProd: array[maxMatrixSize, int16]
  tripleProd: array[maxMatrixSize, int16]

proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], inputBufSize)
  result = inputLen > 0

proc nextByte(ch: var char): bool {.inline.} =
  if inputPos >= inputLen:
    if not refillInput():
      return false
  ch = inputBuf[inputPos]
  inc inputPos
  return true

proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNeg = false
  if ch == '-':
    isNeg = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if isNeg:
    acc = -acc
  parsed = acc
  return true

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuf[0], outputPos)
    outputPos = 0

proc writeAnswer(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos

proc solveForTwo(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in 0 ..< size:
      total += int64(matrix[idxA][idxB])
  total = total mod modValue
  if total < 0:
    total += modValue
  result = total

proc solveForThree(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in idxA ..< size:
      let prodAB = int32(matrix[idxA][idxB])
      let multAB = if idxA == idxB: 1 else: 2
      var sumC: int64 = 0
      for idxC in idxB ..< size:
        let multABC = if idxC == idxB: (if idxB == idxA: 1 else: 3) else: (multAB * 3)
        let prod = int64(prodAB * int32(matrix[idxA][idxC]) * int32(matrix[idxB][idxC]))
        sumC += int64(multABC) * prod
      total = (total + sumC) mod modValue
  if total < 0:
    total += modValue
  result = total

proc solveForFour(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in idxA ..< size:
      let prodAB = int32(matrix[idxA][idxB])
      for colIdx in idxB ..< size:
        pairProd[colIdx] = matrix[idxA][colIdx] * matrix[idxB][colIdx]
      let multAB = if idxA == idxB: 1 else: 2
      var sumC: int64 = 0
      for idxC in idxB ..< size:
        let prodABC = int64(prodAB * int32(pairProd[idxC]))
        let multABC = if idxC == idxB: (if idxB == idxA: 1 else: 3) else: (multAB * 3)
        let runEq = if idxC == idxB: (if idxB == idxA: 3 else: 2) else: 1
        let multGt = multABC * 4
        let multEq = multGt div (runEq + 1)
        var sumD: int32 = 0
        for idxD in idxC + 1 ..< size:
          sumD += int32(pairProd[idxD]) * int32(matrix[idxC][idxD])
        sumC += prodABC * (int64(multGt) * int64(sumD) + int64(multEq) * int64(pairProd[idxC]) * int64(matrix[idxC][idxC]))
      total = (total + sumC) mod modValue
  if total < 0:
    total += modValue
  result = total

proc solveForFive(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in idxA ..< size:
      let prodAB = int32(matrix[idxA][idxB])
      for colIdx in idxB ..< size:
        pairProd[colIdx] = matrix[idxA][colIdx] * matrix[idxB][colIdx]
      let multAB = if idxA == idxB: 1 else: 2
      for idxC in idxB ..< size:
        let prodABC = prodAB * int32(pairProd[idxC])
        for colIdx in idxC ..< size:
          tripleProd[colIdx] = pairProd[colIdx] * matrix[idxC][colIdx]
        let multABC = if idxC == idxB: (if idxB == idxA: 1 else: 3) else: (multAB * 3)
        var sumD: int64 = 0
        for idxD in idxC ..< size:
          let prodABCD = int64(prodABC * int32(tripleProd[idxD]))
          let runEq = if idxD == idxC: (if idxC == idxB: (if idxB == idxA: 4 else: 3) else: 2) else: 1
          let multABCD = (multABC * 4) div runEq
          let multGt = multABCD * 5
          let multEq = multGt div (runEq + 1)
          var sumE: int32 = 0
          for idxE in idxD + 1 ..< size:
            sumE += int32(tripleProd[idxE]) * int32(matrix[idxD][idxE])
          sumD += prodABCD * (int64(multGt) * int64(sumE) + int64(multEq) * int64(tripleProd[idxD]) * int64(matrix[idxD][idxD]))
        total = (total + sumD) mod modValue
  if total < 0:
    total += modValue
  result = total

proc main() =
  var size = 0
  var tupleLen = 0
  if not readNextInt(size):
    return
  if not readNextInt(tupleLen):
    return
  for rowIdx in 0 ..< size:
    for colIdx in 0 ..< size:
      var cellValue = 0
      discard readNextInt(cellValue)
      matrix[rowIdx][colIdx] = int16(cellValue)
  var answer: int64 = 0
  if tupleLen == 2:
    answer = solveForTwo(size)
  elif tupleLen == 3:
    answer = solveForThree(size)
  elif tupleLen == 4:
    answer = solveForFour(size)
  else:
    answer = solveForFive(size)
  writeAnswer(answer)
  flushOutput()

main()
