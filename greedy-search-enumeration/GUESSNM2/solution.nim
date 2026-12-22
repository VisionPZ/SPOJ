{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  OpAdd = 1
  OpSub = 2
  OpMul = 3

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  exprBuf: array[32, char]
  exprPos = 0
  leafCount = 0
  instCount = 0
  commCount = 0
  srcLeft: array[8, int]
  srcRight: array[8, int]
  opCode: array[8, int]
  commLeft: array[4, int]
  commRight: array[4, int]
  slots: array[16, int64]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendLine(text: string) {.inline.} =
  outputBuffer.add(text)
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc readNextInt(value: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10'i64 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc readNextExpr(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var length = 0
  while scanPos < dataLen and ord(inputData[scanPos]) > 32:
    if length < 32:
      exprBuf[length] = inputData[scanPos]
      inc length
    inc scanPos
  return length

proc compileNode(unknownCount: int): int =
  if exprBuf[exprPos] == '(':
    inc exprPos
    let leftNode = compileNode(unknownCount)
    let opChar = exprBuf[exprPos]
    inc exprPos
    let rightNode = compileNode(unknownCount)
    inc exprPos
    var code = OpMul
    if opChar == '+':
      code = OpAdd
    elif opChar == '-':
      code = OpSub
    if code != OpSub and leftNode < unknownCount and rightNode < unknownCount:
      commLeft[commCount] = leftNode
      commRight[commCount] = rightNode
      inc commCount
    let slot = unknownCount + instCount
    srcLeft[instCount] = leftNode
    srcRight[instCount] = rightNode
    opCode[instCount] = code
    inc instCount
    return slot
  let leafSlot = leafCount
  inc leafCount
  inc exprPos
  return leafSlot

proc sortPrefix(count: int) {.inline.} =
  for i in 1 ..< count:
    let key = slots[i]
    var j = i - 1
    while j >= 0 and slots[j] > key:
      slots[j + 1] = slots[j]
      dec j
    slots[j + 1] = key

proc nextPermutation(count: int): bool {.inline.} =
  var pivot = count - 2
  while pivot >= 0 and slots[pivot] >= slots[pivot + 1]:
    dec pivot
  if pivot < 0:
    return false
  var successor = count - 1
  while slots[successor] <= slots[pivot]:
    dec successor
  let temp = slots[pivot]
  slots[pivot] = slots[successor]
  slots[successor] = temp
  var leftIdx = pivot + 1
  var rightIdx = count - 1
  while leftIdx < rightIdx:
    let swapVal = slots[leftIdx]
    slots[leftIdx] = slots[rightIdx]
    slots[rightIdx] = swapVal
    inc leftIdx
    dec rightIdx
  return true

proc canReachTarget(unknownCount: int; targetValue: int64): bool =
  sortPrefix(unknownCount)
  if unknownCount == 1:
    return slots[0] == targetValue
  exprPos = 0
  leafCount = 0
  instCount = 0
  commCount = 0
  let rootSlot = compileNode(unknownCount)
  while true:
    var symmetricOk = true
    for k in 0 ..< commCount:
      if slots[commLeft[k]] > slots[commRight[k]]:
        symmetricOk = false
        break
    if symmetricOk:
      for i in 0 ..< instCount:
        let leftVal = slots[srcLeft[i]]
        let rightVal = slots[srcRight[i]]
        let code = opCode[i]
        var resVal: int64
        if code == OpAdd:
          resVal = leftVal + rightVal
        elif code == OpSub:
          resVal = leftVal - rightVal
        else:
          resVal = leftVal * rightVal
        slots[unknownCount + i] = resVal
      if slots[rootSlot] == targetValue:
        return true
    if not nextPermutation(unknownCount):
      break
  return false

proc main() =
  inputData = readAllStdin()
  var unknownCount64: int64 = 0
  while readNextInt(unknownCount64):
    let unknownCount = int(unknownCount64)
    if unknownCount == 0:
      break
    for i in 0 ..< unknownCount:
      var val: int64 = 0
      if not readNextInt(val):
        flushOutput()
        return
      slots[i] = val
    var targetValue: int64 = 0
    if not readNextInt(targetValue):
      break
    if readNextExpr() == 0:
      break
    if canReachTarget(unknownCount, targetValue):
      appendLine("YES\n")
    else:
      appendLine("NO\n")
  flushOutput()

main()
