{.push checks: off.}
{.passC: "-O3".}

const
  MaxNodes = 300
  MaxWords = 5
  BufferSize = 1 shl 18

var
  inputBuffer: array[BufferSize, char]
  inputPos = 0
  inputLen = 0
  inputDone = false
  outputBuffer: array[BufferSize, char]
  outputPos = 0
  matrix: array[MaxNodes, array[MaxWords, uint64]]

proc nextByte(): int =
  if inputPos >= inputLen:
    if inputDone:
      return -1
    inputLen = readBuffer(stdin, addr inputBuffer[0], BufferSize)
    inputPos = 0
    if inputLen <= 0:
      inputDone = true
      return -1
  result = ord(inputBuffer[inputPos])
  inc inputPos

proc readInt(): int =
  var byteVal = nextByte()
  while byteVal >= 0 and byteVal <= 32:
    byteVal = nextByte()
  var value = 0
  while byteVal >= ord('0') and byteVal <= ord('9'):
    value = value * 10 + (byteVal - ord('0'))
    byteVal = nextByte()
  result = value

proc readBit(): uint64 =
  var byteVal = nextByte()
  while byteVal >= 0 and byteVal != ord('0') and byteVal != ord('1'):
    byteVal = nextByte()
  if byteVal == ord('1'):
    result = 1'u64
  else:
    result = 0'u64

proc flushOutput() =
  if outputPos > 0:
    discard writeBuffer(stdout, addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeLine(text: string) =
  for index in 0 ..< text.len:
    if outputPos >= BufferSize:
      flushOutput()
    outputBuffer[outputPos] = text[index]
    inc outputPos
  if outputPos >= BufferSize:
    flushOutput()
  outputBuffer[outputPos] = '\n'
  inc outputPos

proc isFullRankModTwo(nodeCount: int): bool =
  let wordCount = (nodeCount + 63) shr 6
  for pivotCol in 0 ..< nodeCount:
    let wordIndex = pivotCol shr 6
    let bitMask = 1'u64 shl (pivotCol and 63)
    var pivotRow = -1
    for candidateRow in pivotCol ..< nodeCount:
      if (matrix[candidateRow][wordIndex] and bitMask) != 0'u64:
        pivotRow = candidateRow
        break
    if pivotRow == -1:
      return false
    if pivotRow != pivotCol:
      for word in wordIndex ..< wordCount:
        swap(matrix[pivotRow][word], matrix[pivotCol][word])
    for targetRow in (pivotCol + 1) ..< nodeCount:
      if (matrix[targetRow][wordIndex] and bitMask) != 0'u64:
        for word in wordIndex ..< wordCount:
          matrix[targetRow][word] = matrix[targetRow][word] xor matrix[pivotCol][word]
  result = true

proc solveCase() =
  let nodeCount = readInt()
  let wordCount = (nodeCount + 63) shr 6
  for row in 0 ..< nodeCount:
    for word in 0 ..< wordCount:
      matrix[row][word] = 0'u64
    for col in 0 ..< nodeCount:
      if readBit() != 0'u64:
        let wordIndex = col shr 6
        matrix[row][wordIndex] = matrix[row][wordIndex] or (1'u64 shl (col and 63))
  if isFullRankModTwo(nodeCount):
    writeLine("Odd")
  else:
    writeLine("Even")

proc main() =
  let testCount = readInt()
  for caseIndex in 0 ..< testCount:
    solveCase()
  flushOutput()

main()
